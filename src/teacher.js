/* teacher.js — whose classroom is on this device?
   Lets many teachers use the same site without touching each other.

   - account: signed in with Google / Microsoft / Yahoo / GitHub (auth.js).
   - own:     a private random "classroom code", no sign-in.
   - legacy:  a device that already held data before codes existed. Nothing
              changes there: original roster, original cloud group.
   - welcome: a brand-new device; shows the welcome screen.
   The profile is device-local and never synced.
   Must load before the config.js consumers (auth.js, sync.js, students.js, script.js). */
(function () {
  const KEY = "rewards.profile.v1", PARKED = "rewards.parked.v1", THEME = "rewards.theme.v1";
  const LEGACY_GROUP = "chris-rewards-9f2a1c7e-sync-v1";
  const cfg = (window.REWARDS_CONFIG = window.REWARDS_CONFIG || {});
  const STARTER = [{ id: "my-class", label: "My Class", tier: "young", startTime: "09:00" }];
  const syncable = k => window.RewardsMerge.isSyncable(k);
  window.REWARDS_TEACHER = { mode: "legacy", code: null };

  function read(key) { try { return JSON.parse(localStorage.getItem(key) || "null"); } catch (e) { return null; } }
  function classroomKeys() {
    try { return Object.keys(localStorage).filter(k => syncable(k) && k !== THEME); } catch (e) { return []; }
  }
  const hasData = () => classroomKeys().length > 0;
  function save(p) { localStorage.setItem(KEY, JSON.stringify(p)); }
  function newCode() {
    const abc = "abcdefghjkmnpqrstuvwxyz23456789";
    let s = "";
    while (s.length < 12) {                       // skip values that would favour some letters
      const n = crypto.getRandomValues(new Uint8Array(1))[0];
      if (n < 248) s += abc[n % abc.length];
    }
    return "class-" + s.slice(0, 4) + "-" + s.slice(4, 8) + "-" + s.slice(8, 12);
  }
  const clean = c => String(c || "").trim().toLowerCase().replace(/\s+/g, "");
  const valid = c => /^class-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4}$/.test(c) || c === LEGACY_GROUP;
  const profileForCode = c => c === LEGACY_GROUP
    ? { mode: "legacy", restore: true } : { mode: "own", code: c, joined: true, createdAt: Date.now() };

  let profile = read(KEY);
  if (!profile && hasData()) { profile = { mode: "legacy" }; save(profile); }   // existing teacher: untouched
  if (profile && (profile.mode === "own" || profile.mode === "account")) {
    window.REWARDS_TEACHER = { mode: profile.mode, code: profile.code || null, email: profile.email || "", name: profile.name || "" };
    if (profile.mode === "own") cfg.sync = Object.assign({}, cfg.sync, { groupId: "tch-" + profile.code });
    const mine = read("rewards.myClasses.v1");
    cfg.classes = Array.isArray(mine) && mine.length ? mine : STARTER;
  } else if (!profile) {
    window.REWARDS_TEACHER = { mode: "welcome", code: null };
    cfg.sync = Object.assign({}, cfg.sync, { enabled: false });          // no sync until a choice is made
    cfg.classes = STARTER;
  }

  /* ---------- Parking: put a classroom aside on this device, never delete it ---------- */
  const parkedList = () => { const l = read(PARKED); return Array.isArray(l) ? l : []; };
  function clearClassroom() {
    classroomKeys().concat([KEY, "rewards.syncBase.v1", "rewards.activeClass.v1"]).forEach(k => localStorage.removeItem(k));
    try { sessionStorage.clear(); } catch (e) {}
  }
  function park() {
    const data = {};
    classroomKeys().forEach(k => { data[k] = localStorage.getItem(k); });
    if (Object.keys(data).length) {
      localStorage.setItem(PARKED, JSON.stringify(parkedList().concat({ profile: read(KEY), data, savedAt: Date.now() })));
    }
    clearClassroom();                             // only after the copy above was stored
  }
  function unpark(index) {
    const list = parkedList(), item = list[index];
    if (!item) return;
    clearClassroom();
    localStorage.setItem(PARKED, JSON.stringify(list.filter((_, i) => i !== index)));
    Object.keys(item.data).forEach(k => localStorage.setItem(k, item.data[k]));
    if (item.profile) save(item.profile);
    location.reload();
  }

  /* ---------- Screens ---------- */
  function node(tag, cls, text) { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function screen(emoji, title, text) {
    document.querySelectorAll("#teacher-welcome").forEach(n => n.remove());
    const wrap = node("div"), card = node("div", "tw-card");
    wrap.id = "teacher-welcome";
    wrap.setAttribute("role", "dialog"); wrap.setAttribute("aria-modal", "true"); wrap.setAttribute("aria-label", title);
    card.append(node("div", "tw-emoji", emoji), node("h1", null, title), node("p", "tw-sub", text));
    wrap.appendChild(card);
    document.body.appendChild(wrap);
    return card;
  }
  function btn(card, label, primary, onClick) {
    const b = node("button", "tw-btn" + (primary ? " tw-primary" : ""), label);
    b.type = "button"; b.addEventListener("click", onClick); card.appendChild(b); return b;
  }
  function signInButtons(host) {
    const A = window.RewardsAuth;
    A.providers().forEach(p => {
      const b = btn(host, "", false, () => { b.disabled = true; A.signIn(p.name); });
      b.classList.add("tw-provider"); b.dataset.provider = p.name;
      const icon = node("span", "tw-provider-icon", p.icon);
      icon.style.background = p.color; icon.setAttribute("aria-hidden", "true");
      b.append(icon, node("span", null, "Continue with " + p.label));
    });
  }
  function message(title, text) {
    btn(screen("🙈", title, text), "OK", true, () => location.reload());
  }

  function showWelcome() {
    const accounts = window.RewardsAuth && window.RewardsAuth.enabled;
    const card = screen("🌟", "Welcome to Rewards", "A classroom reward tracker. Your students and points are private to you.");
    parkedList().forEach((item, i) => btn(card,
      "📦 Open the classroom kept on this device (" + new Date(item.savedAt).toLocaleDateString("en-US", { month: "short", day: "numeric" }) + ")", false, () => unpark(i)));
    if (accounts) {
      signInButtons(card);
      card.append(node("p", "tw-small", "Signing in creates your free account and keeps your classes on all your devices."), node("div", "tw-or", "or"));
    }
    btn(card, accounts ? "Start without an account" : "✨ Start my classroom", !accounts, () => {
      const code = newCode();
      save({ mode: "own", code, createdAt: Date.now() });
      showCode(code);
    }).id = "tw-new";
    card.appendChild(node("p", "tw-small", "Already have a classroom code from another device?"));
    const input = node("input", "tw-input");
    input.id = "tw-code"; input.placeholder = "class-xxxx-xxxx-xxxx"; input.autocomplete = "off"; input.spellcheck = false;
    input.setAttribute("autocapitalize", "off"); input.setAttribute("aria-label", "Classroom code");
    card.appendChild(input);
    const err = node("p", "tw-err"); err.hidden = true; err.setAttribute("role", "alert");
    btn(card, "Join my classroom", false, () => {
      const c = clean(input.value);
      if (!valid(c)) { err.hidden = false; err.textContent = "That code doesn't look right. It looks like class-abcd-efgh-jkmn."; return; }
      save(profileForCode(c));
      location.reload();
    }).id = "tw-join";
    card.appendChild(err);
  }
  function showCode(code) {
    const card = screen("🔑", "Your classroom code", "Save this code. It is the only way to open your classroom on another device or if this browser is cleared. Anyone with the code can see your class, so keep it private.");
    card.appendChild(node("div", "tw-code", code));
    const copy = btn(card, "📋 Copy code", false, async () => {
      try { await navigator.clipboard.writeText(code); copy.textContent = "✓ Copied"; } catch (e) { prompt("Copy your code:", code); }
    });
    btn(card, "Let's go →", true, () => location.reload()).id = "tw-go";
  }

  /* ---------- Joining a device to an account ---------- */
  /* The original classroom's roster and class list live in code, not storage.
     Write them into storage so they travel into the account. */
  function writeOutBuiltIns() {
    if (window.REWARDS_TEACHER.mode !== "legacy") return;
    const custom = read("rewards.roster.custom.v1") || [], have = new Set(custom.map(s => s.id));
    const shipped = (window.DEFAULT_STUDENTS || []).filter(s => !have.has(s.id)).map(s => {
      const c = CLASSES.find(c => isStudentInClass(s, c));               // script.js knows the class rules
      return Object.assign({}, s, { classId: s.classId || (c && c.id) });
    });
    localStorage.setItem("rewards.roster.custom.v1", JSON.stringify(shipped.concat(custom)));
    if (!read("rewards.myClasses.v1")) localStorage.setItem("rewards.myClasses.v1", JSON.stringify(CLASSES));
  }
  /* Called by auth.js right after a first sign-in on this device. */
  function linkAccount(user, cloudData) {
    const accountProfile = { mode: "account", userId: user.id, email: user.email, name: user.name, createdAt: Date.now() };
    const open = () => { save(accountProfile); location.reload(); };
    const accountHasData = Object.keys(window.RewardsMerge.onlySyncable(cloudData)).some(k => k !== THEME);
    if (!hasData()) { open(); return; }
    if (accountHasData) { park(); open(); return; }   // the account's classroom wins; this one is kept aside
    const card = screen("🎒", "Bring your classroom along?",
      "This device already has a classroom. Copy it into the account " + (user.email || "you just opened") + "?");
    btn(card, "Yes, copy it to my account", true, () => {
      writeOutBuiltIns();
      localStorage.removeItem("rewards.syncBase.v1");
      open();
    }).id = "tw-import";
    btn(card, "No, start with an empty classroom", false, () => { park(); open(); }).id = "tw-fresh";
    card.appendChild(node("p", "tw-small", "If you start empty, the old classroom stays on this device and you can open it again after signing out."));
  }
  /* False if the teacher chose to stay because not everything was uploaded. */
  async function signOutAccount() {
    const saved = await window.RewardsSync.flush();
    if (!saved && !confirm("Some changes on this device are not saved to your account yet. Sign out anyway and lose them?")) return false;
    await window.RewardsAuth.signOut();
    clearClassroom();
    location.reload();
    return true;
  }
  async function deleteAccount() {
    await window.RewardsAuth.deleteAccount();
    clearClassroom();
    location.reload();
  }

  if (window.REWARDS_TEACHER.mode === "welcome") {
    document.addEventListener("DOMContentLoaded", () => {
      if (!(window.RewardsAuth && window.RewardsAuth.returning)) showWelcome();
    });
  }

  /* Used by Settings. */
  const classes = () => (cfg.classes || []).slice();
  function saveClasses(list) { localStorage.setItem("rewards.myClasses.v1", JSON.stringify(list)); }
  window.RewardsTeacher = {
    classes, linkAccount, signOutAccount, deleteAccount, message, signInButtons,
    addClass(label, startTime) {
      const list = classes();
      const base = String(label).trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "") || "class";
      let id = base, n = 2; while (list.some(c => c.id === id)) id = base + "-" + n++;
      list.push({ id, label: String(label).trim().slice(0, 30), tier: "young", startTime: startTime || "09:00" });
      saveClasses(list); return id;
    },
    renameClass(id, label, startTime) {
      saveClasses(classes().map(c => c.id === id ? Object.assign({}, c, { label: String(label).trim().slice(0, 30) || c.label, startTime: startTime || c.startTime }) : c));
    },
    removeClass(id) {
      const list = classes().filter(c => c.id !== id);
      if (!list.length) return false;
      saveClasses(list); return true;
    },
    mode: () => window.REWARDS_TEACHER.mode,
    code: () => window.REWARDS_TEACHER.code,
    email: () => window.REWARDS_TEACHER.email,
    profile: () => read(KEY),
    validCode: code => valid(clean(code)),
    /* Open another classroom code here; the current one is kept on the device. */
    switchTo(code) {
      const c = clean(code);
      if (!valid(c)) return false;
      park();
      save(profileForCode(c));
      return true;
    },
  };
})();
