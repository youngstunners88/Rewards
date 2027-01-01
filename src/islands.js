/* islands.js — magical islands for students at 900+ points.
   A student with ISLAND_POINTS all-time points picks ONE island in their class.
   Each class has one of every kind; once taken, nobody else in that class can
   have it. The island then GROWS: the first build arrives with the island and
   another one every 100 points, six in all. Every island has its own builds.
   Art: src/assets/islands/ (rendered by tools/render_islands.py):
     <slug>-sky.webp, <slug>-0.webp (bare) ... <slug>-6.webp, <slug>-thumb.webp
   Claims: rewards.islandClaims.v1 = { studentId: "<slug>@<timestamp>" } (synced).
   Earliest timestamp wins a race, so every device derives the same owner. */
(function () {
  const ISLAND_POINTS = Number(window.REWARDS_CONFIG && window.REWARDS_CONFIG.islandPoints) || 900;
  const STEP = 100;
  const LS = "rewards.islandClaims.v1";
  const ART = "./assets/islands/";
  /* fx = what drifts through the air: [style, colours...] (see .isl-fx in style.css).
     Keep slugs stable: they are saved with each claim. */
  const ISLANDS = [
    { slug: "crystal-cove", name: "Crystal Cove", blurb: "Giant glowing crystals above a hidden lagoon",
      fx: ["spark", "#8ffff0", "#ff9fe8"], builds: ["Gem-glow hut", "Crystal garden", "Star-ring spire", "Ice bridge", "Crystal palace"] },
    { slug: "candy-cliffs", name: "Candy Cliffs", blurb: "A cherry-topped cake, lollipops and a chocolate waterfall",
      fx: ["spark", "#ffffff", "#ffe14a"], builds: ["Gingerbread house", "Lollipop garden", "Strawberry lighthouse", "Rainbow bridge", "Ice-cream castle"] },
    { slug: "dragon-peak", name: "Dragon Peak", blurb: "A lava volcano where a baby dragon sleeps",
      fx: ["ember", "#ffb02e", "#ff5a1f"], builds: ["Dragon keeper's cottage", "Fire-flower garden", "Fire wizard's tower", "Lantern bridge", "Dragonstone castle"] },
    { slug: "cloud-garden", name: "Cloud Garden", blurb: "Bunnies and blossom trees on a bed of clouds",
      fx: ["petal", "#ffffff", "#ffc1e3"], builds: ["Sky cottage", "Tulip garden", "Cloud windmill", "Lantern bridge", "Castle in the clouds"] },
    { slug: "starlight-atoll", name: "Starlight Atoll", blurb: "A lagoon where a shooting star landed",
      fx: ["spark", "#fff3a0", "#9fd8ff"], builds: ["Stargazer tent", "Starflower garden", "Midnight lighthouse", "Lantern bridge", "Moonlight palace"] },
    { slug: "jungle-jewel", name: "Jungle Jewel", blurb: "Waterfalls, giant leaves and parrots",
      fx: ["spark", "#fff6a0", "#b8ff8a"], builds: ["Explorer's hut", "Jungle garden", "Treehouse tower", "Rope bridge", "Lost temple"] },
    { slug: "frost-fortress", name: "Frost Fortress", blurb: "Penguins, snowy pines and dancing northern lights",
      fx: ["snow", "#ffffff", "#dff4ff"], builds: ["Cozy igloo", "Ice garden", "Frozen spire", "Ice bridge", "Ice castle"] },
    { slug: "sunset-sands", name: "Sunset Sands", blurb: "Palm oasis, cactus and a great stone arch",
      fx: ["spark", "#ffe2a0", "#ffffff"], builds: ["Desert tent", "Cactus garden", "Sunset lighthouse", "Lantern bridge", "Desert palace"] },
    { slug: "mushroom-moor", name: "Mushroom Moor", blurb: "Giant mushrooms and glowing fireflies",
      fx: ["spark", "#eaff7a", "#7affd8"], builds: ["Toadstool house", "Glow-shroom garden", "Fairy treehouse", "Firefly bridge", "Mushroom castle"] },
    { slug: "coral-kingdom", name: "Coral Kingdom", blurb: "An undersea reef with a pearl in a giant clam",
      fx: ["bubble", "#dffcff"], builds: ["Seashell house", "Coral garden", "Reef lighthouse", "Shell bridge", "Mermaid palace"] },
    { slug: "thunder-tor", name: "Thunder Tor", blurb: "Stone columns under a crackling storm cloud",
      fx: ["spark", "#ffe94a", "#a9ccff"], builds: ["Storm cottage", "Lightning garden", "Storm wizard's tower", "Lantern bridge", "Thunder castle"] },
    { slug: "rainbow-reef", name: "Rainbow Reef", blurb: "Rainbow trees, rainbow rocks and a rainbow waterfall",
      fx: ["petal", "#ff5364", "#ffdf3f", "#3fb6ff"], builds: ["Circus tent", "Rainbow tulips", "Rainbow windmill", "Rainbow bridge", "Rainbow castle"] },
    { slug: "blossom-bay", name: "Blossom Bay", blurb: "Cherry blossoms, a koi pond and a red gate",
      fx: ["petal", "#ffb7d8", "#ff94c2"], builds: ["Tea house", "Blossom garden", "Pagoda tower", "Red moon bridge", "Grand pagoda"] },
    { slug: "dino-valley", name: "Dino Valley", blurb: "A friendly long-neck dinosaur and her baby",
      fx: ["spark", "#fff6a0"], builds: ["Cave-kid hut", "Prehistoric garden", "Dino lookout tree", "Bone bridge", "Dino temple"] },
    { slug: "treasure-lagoon", name: "Treasure Lagoon", blurb: "A pirate shipwreck and a chest full of gold",
      fx: ["spark", "#ffe27a", "#ffffff"], builds: ["Pirate cabin", "Island garden", "Harbour lighthouse", "Rope bridge", "Captain's castle"] },
    { slug: "clockwork-cay", name: "Clockwork Cay", blurb: "Giant turning gears and steam pipes",
      fx: ["spark", "#ffcf6a"], builds: ["Inventor's pod", "Gear garden", "Clock tower", "Copper bridge", "Clockwork castle"] },
    { slug: "autumn-hollow", name: "Autumn Hollow", blurb: "Golden trees and smiling pumpkins",
      fx: ["leaf", "#f29a2e", "#d63a2a", "#f7c43a"], builds: ["Pumpkin house", "Harvest garden", "Harvest windmill", "Lantern bridge", "Autumn castle"] },
    { slug: "moonbeam-base", name: "Moonbeam Base", blurb: "Moon craters, glowing plants and a ringed planet",
      fx: ["spark", "#9ff6ff", "#d9a8ff"], builds: ["Space pod", "Glow-plant garden", "Rocket ship", "Light bridge", "Moon base"] },
    { slug: "honey-meadow", name: "Honey Meadow", blurb: "Lavender fields and a giant beehive",
      fx: ["petal", "#cbb0ff", "#ffe08a"], builds: ["Honey hut", "Bee garden", "Meadow windmill", "Lantern bridge", "Lavender castle"] },
    { slug: "toybox-isle", name: "Toybox Isle", blurb: "A giant teddy bear, toy bricks and a train",
      fx: ["spark", "#ffffff", "#ffe14a"], builds: ["Doll's house", "Toy garden", "Toy rocket", "Rainbow bridge", "Toy castle"] },
  ];
  ISLANDS.forEach(i => i.builds.push("Rainbow, balloons & fireworks"));
  const MAX_STAGE = 6;
  const SLOTS = ISLANDS.length;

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
  /* First build at 900, +1 build every STEP points, max 6. Stage 0 is the bare
     island, only shown in the picker and for the moment before the first build. */
  function stageFor(totalPts) { return Math.max(0, Math.min(MAX_STAGE, Math.floor((totalPts - ISLAND_POINTS) / STEP) + 1)); }
  function nextStageAt(totalPts) { const s = stageFor(totalPts); return s >= MAX_STAGE ? null : ISLAND_POINTS + s * STEP; }

  function art(slug, part) { return `${ART}${slug}-${part}.webp`; }

  /* The living scene: sky behind, island floating in front, sparkles on top.
     Pass `from` (an earlier stage) to make the newest build fade into place. */
  function sceneHtml(isl, stage, from) {
    const s = Math.max(0, Math.min(MAX_STAGE, stage || 0));
    const grow = Number.isInteger(from) && from >= 0 && from < s;
    const alt = s ? `${isl.name} with: ${isl.builds.slice(0, s).join(", ")}` : isl.name;
    const [kind, ...colors] = isl.fx;
    const bits = Array.from({ length: 16 }, (_, i) =>
      `<i style="left:${(i * 37 + 5) % 100}%;top:${(i * 53 + 9) % 92}%;--c:${colors[i % colors.length]};--d:${(i * 7 % 10) / -1.3}s;--t:${5 + i % 5}s;--s:${.6 + (i % 4) * .22}"></i>`).join("");
    return `<div class="isl-scene"><img class="isl-sky" src="${art(isl.slug, "sky")}" alt="" draggable="false" />
      <div class="isl-float">${grow ? `<img class="isl-land isl-before" src="${art(isl.slug, from)}" alt="" draggable="false" />` : ""}<img class="isl-land${grow ? " isl-grow" : ""}" src="${art(isl.slug, s)}" alt="${alt}" draggable="false" /></div>
      <div class="isl-fx isl-fx-${kind}" aria-hidden="true">${bits}</div></div>`;
  }
  function thumb(isl) { return art(isl.slug, "thumb"); }

  /* On the roster card: a picture of the island, or a reminder to choose one. */
  function badgeHtml(studentId, totalPts) {
    const i = islandFor(studentId);
    if (i) return `<span class="card-island" data-role="island-btn" title="${i.name}"><img src="${thumb(i)}" alt="Island: ${i.name}" loading="lazy" /></span>`;
    if (totalPts >= ISLAND_POINTS && resolve(classOf(studentId)).left > 0)
      return `<span class="card-island card-island-pick" data-role="island-btn" title="Choose an island">🏝<b>Choose!</b></span>`;
    return "";
  }
  window.Islands = { ISLAND_POINTS, STEP, ISLANDS, SLOTS, MAX_STAGE, classOf, resolve, islandFor, claim, stageFor, nextStageAt, sceneHtml, thumb, badgeHtml };
})();
