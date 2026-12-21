/* crowns.js — rare 800-point crowns (per class).
   A student with CROWN_POINTS all-time points may choose ONE crown that sits on
   their avatar. Only a handful exist and they are GLOBAL: once a crown is taken
   by any student in any class, nobody else can pick it. Claims live in
   rewards.crownClaims.v1 as { studentId: "<slug>@<timestamp>" } and sync with
   the other rewards.* keys. If two devices claim the same crown, the earliest
   timestamp wins (ties by student id), so every device derives the same owner. */
(function () {
  const CROWN_POINTS = Number(window.REWARDS_CONFIG && window.REWARDS_CONFIG.crownPoints) || 800;
  const LS = "rewards.crownClaims.v1";
  const CROWNS = [
    { slug: "royal-gold",    name: "Royal Gold Crown",    blurb: "Classic gold with a ruby heart",     c1: "#ffe27a", c2: "#e0a100", gem: "#e63946", gem2: "#4cc9f0" },
    { slug: "diamond-ice",   name: "Diamond Ice Crown",   blurb: "Frozen diamond that sparkles",       c1: "#e8fbff", c2: "#7fd3f0", gem: "#ffffff", gem2: "#a0e7ff" },
    { slug: "emerald-leaf",  name: "Emerald Laurel",      blurb: "Golden leaves and emerald gems",     c1: "#c8f27a", c2: "#2f9e44", gem: "#10d070", gem2: "#ffe27a" },
    { slug: "amethyst-star", name: "Amethyst Star Crown", blurb: "Purple magic with a star on top",    c1: "#e0b3ff", c2: "#8e44ec", gem: "#ff6bd6", gem2: "#ffe27a" },
    { slug: "flame-king",    name: "Flame Crown",         blurb: "A blazing crown of fire",            c1: "#ffd166", c2: "#ef476f", gem: "#ff9f1c", gem2: "#fff3b0" },
    { slug: "sapphire-sky",  name: "Sapphire Sky Crown",  blurb: "Deep blue with sky-bright gems",     c1: "#9ec5ff", c2: "#2b59c3", gem: "#00b4d8", gem2: "#ffffff" },
    { slug: "rose-quartz",   name: "Rose Quartz Crown",   blurb: "Soft pink sparkle and pearls",       c1: "#ffd1e8", c2: "#e8579a", gem: "#ff85c0", gem2: "#fff0f7" },
    { slug: "sunburst",      name: "Sunburst Crown",      blurb: "Bright orange rays like the sun",    c1: "#ffe08a", c2: "#ff8c1a", gem: "#ffd60a", gem2: "#ff5400" },
    { slug: "midnight-star", name: "Midnight Star Crown", blurb: "Night-sky blue with silver stars",   c1: "#8d99ff", c2: "#1d1f6b", gem: "#e0e7ff", gem2: "#c0c8ff" },
    { slug: "jade-dragon",   name: "Jade Dragon Crown",   blurb: "Teal jade with dragon-gold trim",    c1: "#8ff0d0", c2: "#0b8a6a", gem: "#ffd166", gem2: "#b7ffe8" },
    { slug: "ruby-blaze",    name: "Ruby Blaze Crown",    blurb: "Fierce red rubies, pure power",      c1: "#ff9aa2", c2: "#b3122b", gem: "#ff2d55", gem2: "#ffd166" },
    { slug: "rainbow-royal", name: "Rainbow Royal Crown", blurb: "Every colour in one super crown",    c1: "#ffd6fb", c2: "#6c8cff", gem: "#ff4d6d", gem2: "#4dff9a" },
  ];
  const SLOTS = CROWNS.length;

  function load() {
    let raw = {};
    try { raw = JSON.parse(localStorage.getItem(LS) || "{}"); } catch { raw = {}; }
    const out = [];
    for (const [studentId, v] of Object.entries(raw)) {
      if (typeof v !== "string") continue;
      const at = v.lastIndexOf("@");
      const slug = at > 0 ? v.slice(0, at) : v;
      const ts = at > 0 ? Number(v.slice(at + 1)) : 0;
      if (CROWNS.some(c => c.slug === slug)) out.push({ studentId, slug, ts: Number.isFinite(ts) ? ts : 0 });
    }
    return out;
  }
  /* Crowns are per CLASS: every class has its own full set. A crown is locked
     to one student within their class; other classes can still pick it. */
  function classOf(studentId) {
    try { return typeof studentClassId === "function" ? studentClassId(studentId) : "all"; } catch (e) { return "all"; }
  }
  function resolve(classId) {
    const claims = load().sort((a, b) => a.ts - b.ts || a.studentId.localeCompare(b.studentId));
    const owners = {}, takenSlugs = new Set();
    for (const c of claims) {
      if (classId && classOf(c.studentId) !== classId) continue;
      if (owners[c.studentId]) continue;       // one crown per student
      if (takenSlugs.has(c.slug)) continue;    // earlier claimant in this class owns it
      owners[c.studentId] = c.slug;
      takenSlugs.add(c.slug);
    }
    return { owners, takenSlugs, left: SLOTS - takenSlugs.size };
  }
  function crownFor(studentId) {
    const slug = resolve(classOf(studentId)).owners[studentId];
    return slug ? CROWNS.find(c => c.slug === slug) : null;
  }
  function claim(studentId, slug, totalPts) {
    if (totalPts < CROWN_POINTS) return false;
    const cid = classOf(studentId);
    const r = resolve(cid);
    if (r.owners[studentId] || r.takenSlugs.has(slug) || !CROWNS.some(c => c.slug === slug)) return false;
    let raw = {};
    try { raw = JSON.parse(localStorage.getItem(LS) || "{}"); } catch { raw = {}; }
    raw[studentId] = `${slug}@${Date.now()}`;
    localStorage.setItem(LS, JSON.stringify(raw));
    return resolve(cid).owners[studentId] === slug;
  }
  function svg(crown, cls) {
    const id = "cg-" + crown.slug;
    return `<svg class="${cls || "crown-svg"}" viewBox="0 0 100 70" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${crown.c1}"/><stop offset="1" stop-color="${crown.c2}"/></linearGradient></defs>
      <path d="M8 58 L4 18 L28 36 L50 8 L72 36 L96 18 L92 58 Z" fill="url(#${id})" stroke="#7a5200" stroke-width="3" stroke-linejoin="round"/>
      <rect x="8" y="52" width="84" height="12" rx="4" fill="url(#${id})" stroke="#7a5200" stroke-width="3"/>
      <circle cx="4" cy="18" r="5" fill="${crown.gem2}" stroke="#7a5200" stroke-width="2"/>
      <circle cx="50" cy="8" r="6" fill="${crown.gem2}" stroke="#7a5200" stroke-width="2"/>
      <circle cx="96" cy="18" r="5" fill="${crown.gem2}" stroke="#7a5200" stroke-width="2"/>
      <path d="M50 28 L58 40 L50 52 L42 40 Z" fill="${crown.gem}" stroke="#7a5200" stroke-width="2"/>
      <circle cx="24" cy="58" r="3.5" fill="${crown.gem}"/><circle cx="76" cy="58" r="3.5" fill="${crown.gem}"/>
      <path d="M14 56 L16 28" stroke="#fff" stroke-opacity=".55" stroke-width="3" stroke-linecap="round"/>
    </svg>`;
  }
  /* Overlay for the avatar frame / detail avatar. */
  function badgeHtml(studentId) {
    const c = crownFor(studentId);
    return c ? `<span class="avatar-crown" title="${c.name}">${svg(c)}</span><span class="card-crown" title="${c.name}" aria-label="Crown: ${c.name}">${svg(c)}</span>` : "";
  }
  /* Special crown-holder celebration: a 2.4s spin-hop-pose routine plus a ring of sparkles. */
  function heroDance(frameEl) {
    if (!frameEl || !frameEl.isConnected) return;
    if (frameEl.dataset.heroBusy === "1") return;          // never stack runs on one avatar
    frameEl.dataset.heroBusy = "1";
    const target = frameEl.querySelector(":scope > img.avatar, :scope > .avatar-placeholder");
    if (target) { target.classList.remove("hero-dance"); void target.offsetWidth; target.classList.add("hero-dance"); }
    frameEl.classList.add("glory-burst");
    const sparks = document.createElement("div");
    sparks.className = "glory-sparks";
    sparks.innerHTML = Array.from({ length: 10 }, (_, i) => `<i style="--a:${i * 36}deg;--d:${i % 2 ? 46 : 58}px"></i>`).join("");
    frameEl.appendChild(sparks);
    setTimeout(() => {
      if (target) target.classList.remove("hero-dance");
      frameEl.classList.remove("glory-burst"); sparks.remove(); delete frameEl.dataset.heroBusy;
    }, 2500);
  }
  window.Crowns = { classOf, heroDance, CROWN_POINTS, CROWNS, SLOTS, resolve, crownFor, claim, svg, badgeHtml };
})();
