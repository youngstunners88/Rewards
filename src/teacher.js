/* teacher.js — lets many teachers use the same site without touching each other.
   No accounts or passwords. Each teacher has a private "classroom code".

   - Existing devices (they already hold rewards.* data, or were set up before
     this file existed) are "legacy": nothing changes, they keep the original
     roster and original cloud group.
   - A brand-new device shows a welcome screen:
       * Start my classroom  -> new random private code, EMPTY roster/classes
       * Join with a code    -> same code on a second device of the same teacher
   - The profile key is device-local and NEVER synced, so it cannot leak.
   Must load before config.js consumers (sync.js, students.js, script.js). */
(function () {
  const KEY = "rewards.profile.v1";            // device-local; excluded from sync below
  const LEGACY_GROUP = "chris-rewards-9f2a1c7e-sync-v1";
  const cfg = (window.REWARDS_CONFIG = window.REWARDS_CONFIG || {});
  window.REWARDS_TEACHER = { mode: "legacy", code: null };

  function hasData() {
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (k && k.startsWith("rewards.") && k !== KEY && k !== "rewards.theme.v1") return true;
      }
    } catch (e) {}
    return false;
  }
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } }
  function save(p) { localStorage.setItem(KEY, JSON.stringify(p)); }
  function newCode() {
    const a = new Uint8Array(12); (window.crypto || window.msCrypto).getRandomValues(a);
    const abc = "abcdefghjkmnpqrstuvwxyz23456789";
    let s = ""; a.forEach(n => { s += abc[n % abc.length]; });
    return "class-" + s.slice(0, 4) + "-" + s.slice(4, 8) + "-" + s.slice(8, 12);
  }
  const clean = c => String(c || "").trim().toLowerCase().replace(/\s+/g, "");
  const valid = c => /^class-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4}$/.test(c) || c === LEGACY_GROUP;

  let profile = load();
  if (!profile) {
    if (hasData()) { profile = { mode: "legacy" }; save(profile); }      // existing teacher: untouched
  }
  if (profile && profile.mode === "own") {
    window.REWARDS_TEACHER = { mode: "own", code: profile.code, name: profile.name || "" };
    cfg.sync = Object.assign({}, cfg.sync, { groupId: "tch-" + profile.code });
    // a fresh teacher starts with their own empty roster and one starter class
    window.DEFAULT_STUDENTS = [];
    window.DEFAULT_CLASSES_OVERRIDE = true;
    let mine = null;
    try { mine = JSON.parse(localStorage.getItem("rewards.myClasses.v1") || "null"); } catch (e) {}
    cfg.classes = (Array.isArray(mine) && mine.length) ? mine
      : [{ id: "my-class", label: "My Class", tier: "young", startTime: "09:00" }];
    cfg.lessonSummaryEndpoint = cfg.lessonSummaryEndpoint || null;
  } else if (!profile) {
    window.REWARDS_TEACHER = { mode: "welcome", code: null };
    cfg.sync = Object.assign({}, cfg.sync, { enabled: false });          // no sync until a choice is made
    window.DEFAULT_STUDENTS = [];
    cfg.classes = [{ id: "my-class", label: "My Class", tier: "young", startTime: "09:00" }];
  }

  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

  function showWelcome() {
    const wrap = document.createElement("div");
    wrap.id = "teacher-welcome";
    wrap.innerHTML = `
      <div class="tw-card">
        <div class="tw-emoji">🌟</div>
        <h1>Welcome to Rewards</h1>
        <p class="tw-sub">A classroom reward tracker. Your students and points are private to you.</p>
        <button class="tw-btn tw-primary" id="tw-new">✨ Start my classroom</button>
        <div class="tw-or">or</div>
        <p class="tw-small">Already set up on another device? Enter your classroom code:</p>
        <input id="tw-code" class="tw-input" placeholder="class-xxxx-xxxx-xxxx" autocapitalize="off" autocomplete="off" spellcheck="false" />
        <button class="tw-btn" id="tw-join">Join my classroom</button>
        <p class="tw-err" id="tw-err" hidden></p>
      </div>`;
    document.body.appendChild(wrap);
    document.getElementById("tw-new").onclick = () => {
      const code = newCode();
      save({ mode: "own", code, createdAt: Date.now() });
      showCode(code, wrap);
    };
    document.getElementById("tw-join").onclick = () => {
      const c = clean(document.getElementById("tw-code").value);
      const err = document.getElementById("tw-err");
      if (!valid(c)) { err.hidden = false; err.textContent = "That code doesn't look right. It looks like class-abcd-efgh-jkmn."; return; }
      save(c === LEGACY_GROUP ? { mode: "legacy", restore: true } : { mode: "own", code: c, joined: true, createdAt: Date.now() });
      location.reload();
    };
  }
  function showCode(code, wrap) {
    wrap.querySelector(".tw-card").innerHTML = `
      <div class="tw-emoji">🔑</div>
      <h1>Your classroom code</h1>
      <p class="tw-sub">Save this code. It is the only way to open your classroom on another device or if this browser is cleared. Anyone with the code can see your class, so keep it private.</p>
      <div class="tw-code">${esc(code)}</div>
      <button class="tw-btn" id="tw-copy">📋 Copy code</button>
      <button class="tw-btn tw-primary" id="tw-go">Let's go →</button>`;
    document.getElementById("tw-copy").onclick = () => { try { navigator.clipboard.writeText(code); document.getElementById("tw-copy").textContent = "✓ Copied"; } catch (e) { prompt("Copy your code:", code); } };
    document.getElementById("tw-go").onclick = () => location.reload();
  }
  if (window.REWARDS_TEACHER.mode === "welcome") {
    document.addEventListener("DOMContentLoaded", showWelcome);
  }

  /* Used by Settings -> Classroom code. */
  function saveClasses(list) { localStorage.setItem("rewards.myClasses.v1", JSON.stringify(list)); }
  window.RewardsTeacher = {
    classes: () => (window.REWARDS_CONFIG.classes || []).slice(),
    addClass(label, startTime) {
      const list = (window.REWARDS_CONFIG.classes || []).slice();
      const base = String(label).trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "") || "class";
      let id = base, n = 2; while (list.some(c => c.id === id)) id = base + "-" + n++;
      list.push({ id, label: String(label).trim().slice(0, 30), tier: "young", startTime: startTime || "09:00" });
      saveClasses(list); return id;
    },
    renameClass(id, label, startTime) {
      const list = (window.REWARDS_CONFIG.classes || []).map(c => c.id === id ? Object.assign({}, c, { label: String(label).trim().slice(0, 30) || c.label, startTime: startTime || c.startTime }) : c);
      saveClasses(list);
    },
    removeClass(id) {
      const list = (window.REWARDS_CONFIG.classes || []).filter(c => c.id !== id);
      if (!list.length) return false; saveClasses(list); return true;
    },
    mode: () => window.REWARDS_TEACHER.mode,
    code: () => window.REWARDS_TEACHER.code,
    profileKey: KEY,
    switchTo(code) {
      const c = clean(code);
      if (!valid(c)) return false;
      save(c === LEGACY_GROUP ? { mode: "legacy", restore: true } : { mode: "own", code: c, joined: true, createdAt: Date.now() });
      return true;
    },
    signOut() {            // forget this device's classroom (cloud copy stays safe under the code)
      const keep = ["rewards.theme.v1"];
      Object.keys(localStorage).filter(k => k.startsWith("rewards.") && !keep.includes(k)).forEach(k => localStorage.removeItem(k));
      try { sessionStorage.clear(); } catch (e) {}
    },
  };
})();
