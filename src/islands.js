/* islands.js — magical islands for students at 900+ points.
   A student with ISLAND_POINTS all-time points picks ONE island in their class.
   Each class has 12; once taken, nobody else in that class can have it. The
   island then GROWS as the student earns more points (a new build every 100):
   hut -> garden -> tower -> bridge -> castle -> sky-rainbow.
   Claims: rewards.islandClaims.v1 = { studentId: "<slug>@<timestamp>" } (synced).
   Earliest timestamp wins a race, so every device derives the same owner. */
(function () {
  const ISLAND_POINTS = Number(window.REWARDS_CONFIG && window.REWARDS_CONFIG.islandPoints) || 900;
  const STEP = 100;
  const LS = "rewards.islandClaims.v1";
  const ISLANDS = [
    { slug: "crystal-cove",   name: "Crystal Cove",     blurb: "Glowing crystals and a hidden lagoon",     sky: ["#1b1f5e", "#6a4cff"], land: "#5ee0c8", land2: "#1c9c86", accent: "#b7f3ff" },
    { slug: "candy-cliffs",   name: "Candy Cliffs",     blurb: "Sugar cliffs and lollipop trees",          sky: ["#ff9ad5", "#ffd6f1"], land: "#ffb3d9", land2: "#e0559f", accent: "#fff3a8" },
    { slug: "dragon-peak",    name: "Dragon Peak",      blurb: "A volcano where a baby dragon sleeps",     sky: ["#3a0d1a", "#ff6a3d"], land: "#7a4a3a", land2: "#3d2118", accent: "#ffb703" },
    { slug: "cloud-garden",   name: "Cloud Garden",     blurb: "A floating garden above the clouds",       sky: ["#7ec8ff", "#eaf7ff"], land: "#9be86a", land2: "#4ea63a", accent: "#ffffff" },
    { slug: "starlight-atoll",name: "Starlight Atoll",  blurb: "A ring of sand under a sky full of stars", sky: ["#070b2e", "#2a2f7a"], land: "#f3dfa2", land2: "#c9a85a", accent: "#fff6a8" },
    { slug: "jungle-jewel",   name: "Jungle Jewel",     blurb: "Giant leaves, waterfalls and parrots",     sky: ["#0c4d3a", "#42d392"], land: "#2fbf5a", land2: "#146b34", accent: "#ffd166" },
    { slug: "frost-fortress", name: "Frost Fortress",   blurb: "Ice towers and dancing aurora lights",     sky: ["#0b2a55", "#7fe0ff"], land: "#d6f2ff", land2: "#7fb8d6", accent: "#9dffd8" },
    { slug: "sunset-sands",   name: "Sunset Sands",     blurb: "Golden dunes and a glowing oasis",         sky: ["#ff7b3d", "#ffd27a"], land: "#f2c46b", land2: "#c98b2e", accent: "#4cd9ff" },
    { slug: "mushroom-moor",  name: "Mushroom Moor",    blurb: "Spotted giant mushrooms and fireflies",    sky: ["#2a1146", "#8b4fd6"], land: "#b58cff", land2: "#6a3fb8", accent: "#ff7ab8" },
    { slug: "coral-kingdom",  name: "Coral Kingdom",    blurb: "A reef island with a pearl palace",        sky: ["#0a5a8a", "#4fd0e0"], land: "#ff8fa3", land2: "#d6455f", accent: "#fff0b3" },
    { slug: "thunder-tor",    name: "Thunder Tor",      blurb: "A storm-crowned rock that crackles",       sky: ["#232a4a", "#6b7bb3"], land: "#8f9bb8", land2: "#4a5578", accent: "#ffe45e" },
    { slug: "rainbow-reef",   name: "Rainbow Reef",     blurb: "Every colour, everywhere, always",         sky: ["#ffd6fb", "#8fd3ff"], land: "#7dffb0", land2: "#2fcf7a", accent: "#ff4d9d" },
  ];
  const SLOTS = ISLANDS.length;
  const BUILDS = ["Cozy hut", "Magic garden", "Wizard tower", "Rainbow bridge", "Glory castle", "Sky rainbow & fireworks"];

  function classOf(studentId) {
    try { return typeof studentClassId === "function" ? studentClassId(studentId) : "all"; } catch (e) { return "all"; }
  }
  function load() {
    let raw = {};
    try { raw = JSON.parse(localStorage.getItem(LS) || "{}"); } catch { raw = {}; }
    const out = [];
    for (const [studentId, v] of Object.entries(raw)) {
      if (typeof v !== "string") continue;
      const at = v.lastIndexOf("@");
      const slug = at > 0 ? v.slice(0, at) : v;
      const ts = at > 0 ? Number(v.slice(at + 1)) : 0;
      if (ISLANDS.some(i => i.slug === slug)) out.push({ studentId, slug, ts: Number.isFinite(ts) ? ts : 0 });
    }
    return out;
  }
  function resolve(classId) {
    const claims = load().sort((a, b) => a.ts - b.ts || a.studentId.localeCompare(b.studentId));
    const owners = {}, takenSlugs = new Set();
    for (const c of claims) {
      if (classId && classOf(c.studentId) !== classId) continue;
      if (owners[c.studentId] || takenSlugs.has(c.slug)) continue;
      owners[c.studentId] = c.slug; takenSlugs.add(c.slug);
    }
    return { owners, takenSlugs, left: SLOTS - takenSlugs.size };
  }
  function islandFor(studentId) {
    const slug = resolve(classOf(studentId)).owners[studentId];
    return slug ? ISLANDS.find(i => i.slug === slug) : null;
  }
  function claim(studentId, slug, totalPts) {
    if (totalPts < ISLAND_POINTS || !ISLANDS.some(i => i.slug === slug)) return false;
    const cid = classOf(studentId), r = resolve(cid);
    if (r.owners[studentId] || r.takenSlugs.has(slug)) return false;
    let raw = {};
    try { raw = JSON.parse(localStorage.getItem(LS) || "{}"); } catch { raw = {}; }
    raw[studentId] = `${slug}@${Date.now()}`;
    localStorage.setItem(LS, JSON.stringify(raw));
    return resolve(cid).owners[studentId] === slug;
  }
  /* 0 builds at 900 (bare island), +1 build every STEP points, max 6. */
  function stageFor(totalPts) { return Math.max(0, Math.min(BUILDS.length, Math.floor((totalPts - ISLAND_POINTS) / STEP) + 1)); }
  function nextStageAt(totalPts) { const s = stageFor(totalPts); return s >= BUILDS.length ? null : ISLAND_POINTS + s * STEP; }

  /* Scene art. stage = how many builds are visible. */
  function svg(isl, stage, cls) {
    const id = "is-" + isl.slug, s = stage || 0;
    const stars = isl.sky[0].length && Array.from({ length: 14 }, (_, i) => `<circle cx="${(i * 53 + 17) % 300}" cy="${(i * 29 + 11) % 90}" r="${i % 3 ? 1 : 1.6}" fill="#fff" opacity=".85"><animate attributeName="opacity" values=".25;1;.25" dur="${2 + (i % 4) * .6}s" repeatCount="indefinite"/></circle>`).join("");
    return `<svg class="${cls || "island-svg"}" viewBox="0 0 300 220" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${isl.name}">
  <defs>
    <linearGradient id="${id}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${isl.sky[0]}"/><stop offset="1" stop-color="${isl.sky[1]}"/></linearGradient>
    <linearGradient id="${id}-land" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${isl.land}"/><stop offset="1" stop-color="${isl.land2}"/></linearGradient>
    <radialGradient id="${id}-glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="${isl.accent}" stop-opacity=".9"/><stop offset="1" stop-color="${isl.accent}" stop-opacity="0"/></radialGradient>
    <clipPath id="${id}-clip"><rect width="300" height="220" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#${id}-clip)">
    <rect width="300" height="220" fill="url(#${id}-sky)"/>${stars}
    ${s >= 6 ? `<g opacity=".85"><path d="M20 150 A130 130 0 0 1 280 150" fill="none" stroke="#ff4d6d" stroke-width="7"/><path d="M27 150 A123 123 0 0 1 273 150" fill="none" stroke="#ffd166" stroke-width="7"/><path d="M34 150 A116 116 0 0 1 266 150" fill="none" stroke="#4dff9a" stroke-width="7"/><path d="M41 150 A109 109 0 0 1 259 150" fill="none" stroke="#4dc9ff" stroke-width="7"/></g>` : ""}
    <g class="isl-clouds"><ellipse cx="60" cy="45" rx="30" ry="10" fill="#fff" opacity=".55"/><ellipse cx="82" cy="40" rx="20" ry="9" fill="#fff" opacity=".55"/><ellipse cx="235" cy="70" rx="28" ry="9" fill="#fff" opacity=".45"/></g>
    <ellipse cx="150" cy="150" rx="120" ry="60" fill="url(#${id}-glow)"/>
    <g class="isl-float">
      <path d="M52 140 Q150 128 248 140 Q236 168 214 186 Q196 206 150 214 Q104 206 86 186 Q64 168 52 140Z" fill="#5a3b25"/>
      <path d="M70 160 Q110 176 150 178 Q190 176 230 160 Q216 182 196 196 Q176 208 150 210 Q124 208 104 196 Q84 182 70 160Z" fill="#3e2616" opacity=".55"/>
      <ellipse cx="150" cy="138" rx="104" ry="30" fill="url(#${id}-land)"/>
      <ellipse cx="150" cy="132" rx="92" ry="22" fill="${isl.land}" opacity=".7"/>
      <path d="M118 150 Q112 176 120 196" stroke="${isl.accent}" stroke-width="3" fill="none" opacity=".7"><animate attributeName="opacity" values=".2;.9;.2" dur="2.4s" repeatCount="indefinite"/></path>
      <path d="M180 150 Q188 172 182 194" stroke="${isl.accent}" stroke-width="3" fill="none" opacity=".7"><animate attributeName="opacity" values=".9;.2;.9" dur="2.9s" repeatCount="indefinite"/></path>
      ${s >= 1 ? `<g><rect x="96" y="108" width="30" height="24" fill="#f6d9a8" stroke="#6b4423" stroke-width="2"/><path d="M90 110 L111 90 L132 110Z" fill="#e0552f" stroke="#6b4423" stroke-width="2"/><rect x="106" y="118" width="10" height="14" fill="#6b4423"/><rect x="118" y="114" width="6" height="6" fill="${isl.accent}"><animate attributeName="opacity" values=".4;1;.4" dur="1.8s" repeatCount="indefinite"/></rect></g>` : ""}
      ${s >= 2 ? `<g><circle cx="180" cy="124" r="6" fill="#ff5c8a"/><circle cx="192" cy="128" r="5" fill="#ffd166"/><circle cx="170" cy="130" r="5" fill="#b388ff"/><path d="M180 130 v8 M192 133 v6 M170 135 v5" stroke="#2f8f3a" stroke-width="2"/><g><rect x="200" y="112" width="5" height="20" fill="#6b4423"/><circle cx="202" cy="108" r="13" fill="#3fbf5a"/><circle cx="212" cy="114" r="9" fill="#2f9e44"/></g></g>` : ""}
      ${s >= 3 ? `<g><rect x="136" y="78" width="22" height="54" fill="#c9b6ff" stroke="#4a2f8a" stroke-width="2"/><path d="M130 80 L147 52 L164 80Z" fill="#7b4dff" stroke="#4a2f8a" stroke-width="2"/><circle cx="147" cy="96" r="5" fill="${isl.accent}"><animate attributeName="r" values="4;6;4" dur="1.6s" repeatCount="indefinite"/></circle><path d="M147 52 L147 40" stroke="#4a2f8a" stroke-width="2"/><path d="M147 40 l10 4 l-10 4z" fill="#ff4d6d"/></g>` : ""}
      ${s >= 4 ? `<g><path d="M222 136 Q252 96 282 136" fill="none" stroke="#fff" stroke-width="3" opacity=".9"/><path d="M222 136 Q252 100 282 136" fill="none" stroke="#ff4d6d" stroke-width="3"/><path d="M222 138 Q252 104 282 138" fill="none" stroke="#ffd166" stroke-width="3"/><path d="M222 140 Q252 108 282 140" fill="none" stroke="#4dc9ff" stroke-width="3"/></g>` : ""}
      ${s >= 5 ? `<g><rect x="62" y="84" width="46" height="46" fill="#ffe9a8" stroke="#8a5a00" stroke-width="2.5"/><rect x="58" y="76" width="12" height="18" fill="#ffd54a" stroke="#8a5a00" stroke-width="2"/><rect x="100" y="76" width="12" height="18" fill="#ffd54a" stroke="#8a5a00" stroke-width="2"/><rect x="78" y="68" width="14" height="22" fill="#ffd54a" stroke="#8a5a00" stroke-width="2"/><path d="M62 84 h46" stroke="#8a5a00" stroke-width="2"/><path d="M73 130 v-16 a10 10 0 0 1 20 0 v16z" fill="#8a5a00"/><path d="M85 68 v-14 l12 4 l-12 5" fill="#ff4d6d"/><circle cx="85" cy="100" r="5" fill="${isl.accent}"><animate attributeName="opacity" values=".4;1;.4" dur="1.4s" repeatCount="indefinite"/></circle></g>` : ""}
      ${s >= 6 ? `<g><circle cx="60" cy="40" r="3" fill="#ff4d6d"><animate attributeName="r" values="1;7;1" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="1.6s" repeatCount="indefinite"/></circle><circle cx="240" cy="34" r="3" fill="#ffd166"><animate attributeName="r" values="1;8;1" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="2s" repeatCount="indefinite"/></circle><circle cx="150" cy="24" r="3" fill="#4dff9a"><animate attributeName="r" values="1;9;1" dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="1.8s" repeatCount="indefinite"/></circle></g>` : ""}
    </g>
  </g>
</svg>`;
  }
  function badgeHtml(studentId) {
    const i = islandFor(studentId);
    return i ? `<span class="card-island" title="${i.name}" aria-label="Island: ${i.name}">🏝</span>` : "";
  }
  window.Islands = { ISLAND_POINTS, STEP, ISLANDS, SLOTS, BUILDS, classOf, resolve, islandFor, claim, stageFor, nextStageAt, svg, badgeHtml };
})();
