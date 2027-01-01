/* browser-smoke.js — end-to-end smoke test, zero npm dependencies.
 *
 * Run:  node tests/browser-smoke.js
 * Needs: `chromium` (or `google-chrome`) on PATH, and Node 22+ (built-in
 * WebSocket). It starts its own static server, drives the real page through
 * the Chrome DevTools Protocol, and asserts the app actually boots, renders,
 * awards points, jiggles, advances the dance-break ladder and claims an orb.
 *
 * This intentionally does NOT need Playwright/Puppeteer so a teacher can run
 * it on a stock laptop with nothing installed but the browser.
 */
"use strict";

const { spawn } = require("child_process");
const http = require("http");
const fs = require("fs");
const os = require("os");
const path = require("path");

const SRC = path.join(__dirname, "..", "src");
const HTTP_PORT = 8799;
const CDP_PORT = 9333;
const BROWSER = process.env.CHROME_BIN || "chromium";
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".webm": "video/webm", ".mp4": "video/mp4",
  ".mp3": "audio/mpeg", ".json": "application/json", ".svg": "image/svg+xml" };

let passed = 0, failed = 0;
function ok(name, cond, detail) {
  if (cond) { passed++; console.log("  ✓ " + name); }
  else { failed++; console.error("  ✗ " + name + (detail ? " — " + JSON.stringify(detail) : "")); }
}

const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split("?")[0]).replace(/^\/+/, "") || "index.html";
  const file = path.join(SRC, rel);
  if (!file.startsWith(SRC)) { res.writeHead(403); res.end(); return; }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); res.end("not found"); return; }
    let body = data;
    // Never let a test browser push fake points / orb claims to a school's
    // real sync endpoint. config.js is plain JS, so we just append an override.
    if (rel === "config.js") {
      body = Buffer.concat([data, Buffer.from(
        "\n/* injected by tests/browser-smoke.js */\nwindow.REWARDS_CONFIG.sync.enabled = false;\ntry{if(!localStorage.getItem('rewards.profile.v1'))localStorage.setItem('rewards.profile.v1',JSON.stringify({mode:'legacy'}));}catch(e){}\n")]);
    }
    res.writeHead(200, { "Content-Type": TYPES[path.extname(file)] || "application/octet-stream" });
    res.end(body);
  });
});

async function waitFor(fn, ms = 15000) {
  const start = Date.now();
  while (Date.now() - start < ms) {
    try { const v = await fn(); if (v) return v; } catch { /* not ready yet */ }
    await new Promise(r => setTimeout(r, 250));
  }
  throw new Error("timed out waiting for condition");
}

async function main() {
  await new Promise(r => server.listen(HTTP_PORT, "127.0.0.1", r));
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "rewards-smoke-"));
  const chrome = spawn(BROWSER, [
    "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
    "--no-first-run", "--no-default-browser-check", "--mute-audio",
    `--remote-debugging-port=${CDP_PORT}`, `--user-data-dir=${profile}`,
    `http://127.0.0.1:${HTTP_PORT}/index.html`,
  ], { stdio: "ignore" });

  let ws;
  try {
    const targets = await waitFor(async () => {
      const r = await fetch(`http://127.0.0.1:${CDP_PORT}/json/list`);
      const list = await r.json();
      return list.find(t => t.type === "page" && t.url.includes("index.html"));
    });
    ws = new WebSocket(targets.webSocketDebuggerUrl);
    await new Promise((resolve, reject) => {
      ws.onopen = resolve;
      ws.onerror = reject;
    });

    let seq = 0;
    const pending = new Map();
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
    };
    const send = (method, params = {}) => new Promise(resolve => {
      const id = ++seq;
      pending.set(id, resolve);
      ws.send(JSON.stringify({ id, method, params }));
    });
    const evaluate = async (expression) => {
      const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
      if (r.result && r.result.exceptionDetails) {
        throw new Error(r.result.exceptionDetails.text + " " +
          (r.result.exceptionDetails.exception || {}).description || "");
      }
      return r.result && r.result.result ? r.result.result.value : undefined;
    };

    await send("Runtime.enable");
    await waitFor(async () => evaluate(
      "document.readyState === 'complete' && !!window.RewardsCore && !!window.OrbVault && !!window.RewardsLogic"));

    console.log("\nBoot / render");
    ok("all modules loaded", await evaluate("!!window.RewardsCore && !!window.OrbVault && !!window.RewardsLogic"));
    ok("cloud sync is disabled during tests", await evaluate("window.REWARDS_CONFIG.sync.enabled === false"));
    ok("first goal is 50 points", (await evaluate("document.querySelector('.goal-text').textContent.trim()")) === "0 / 50");
    ok("ladder note explains 50 then 65", /First dance break at 50 points.*65 points/.test(
      await evaluate("document.querySelector('.goal-ladder-note').textContent")));
    ok("orb strip rendered", await evaluate("!!document.querySelector('.orb-race .orb-view-btn')"));
    ok("student cards rendered", (await evaluate("document.querySelectorAll('.student-card').length")) > 0);
    ok("migration runner is loaded", await evaluate("!!window.RewardsMigrations"));
    ok("Leo now shares Rio's class", await evaluate(`(() => {
      const leo = allStudentsRaw().find(s => s.id === 'leo');
      const rio = allStudentsRaw().find(s => s.id === 'rio');
      return !!leo && !!rio && leo.classId === rio.classId && leo.classId === 'top-stars-4b-a';
    })()`));

    console.log("\nAward + jiggle");
    const jiggle = await evaluate(`(() => {
      const card = document.querySelector('.student-card');
      card.click();
      document.querySelector('[data-action="+5"]').click();
      const a = document.querySelector('.student-card.selected .avatar, .student-card.selected .avatar-placeholder');
      return { text: document.querySelector('.goal-text').textContent.trim(), cls: a ? a.className : '' };
    })()`);
    ok("+5 moved the goal bar to 5 / 50", jiggle.text === "5 / 50", jiggle);
    ok("avatar got a signature jiggle class", /jiggle/.test(jiggle.cls), jiggle);

    console.log("\nDance-break ladder (50 -> reset -> 65)");
    const ladder = await evaluate(`(() => {
      state.selectedId = 'leah';
      rewardPoints(45);                       // takes the class to exactly 50
      const before = Object.assign({}, goalProgress(loadGoal()), { target: loadGoal().target });
      appendGoalRound(loadGoal());            // teacher clicks "Done — start next goal"
      renderGoalMeter();                      // completeGoal() re-renders the meter
      const g = loadGoal();
      const after = Object.assign({}, goalProgress(g), { target: g.target, baseline: g.baseline });
      return { before, after, label: document.querySelector('.goal-ladder-note').textContent };
    })()`);
    ok("50 points completes round 1", ladder.before.done === true && ladder.before.target === 50, ladder.before);
    ok("bar resets to 0 / 65", ladder.after.earned === 0 && ladder.after.target === 65 && ladder.after.baseline === 50, ladder.after);
    ok("meter shows the next target", /next target 65 points/.test(ladder.label), ladder.label);

    const second = await evaluate(`(() => {
      rewardPoints(65);                       // fill the 65-point bar
      const done = goalProgress(loadGoal()).done;
      appendGoalRound(loadGoal());
      const g = loadGoal();
      return { done, target: g.target, baseline: g.baseline, roundsWon: g.roundsWon };
    })()`);
    ok("65 points completes round 2", second.done === true, second);
    ok("round 3 is another fresh 65", second.target === 65 && second.baseline === 115 && second.roundsWon === 2, second);

    console.log("\nNoise control (one warning, then +15 per click)");
    const noise = await evaluate(`(() => {
      document.querySelectorAll('.modal-backdrop, .noise-flash').forEach(n => n.remove());
      const btn = document.getElementById('noise-btn');
      const enabledWithoutSelection = !btn.disabled;
      btn.click();                            // click 1: the one warning
      const warn = { target: loadGoal().target, flash: (document.querySelector('.noise-flash') || {}).textContent || '' };
      btn.click();                            // click 2: gloves off, +15
      btn.click();                            // click 3: +15 more
      const struck = { target: loadGoal().target, penalty: loadGoal().penalty,
        note: document.querySelector('.goal-noise-note').textContent };
      rewardPoints(95);                       // earn the tougher 95-point break
      const done = goalProgress(loadGoal()).done;
      appendGoalRound(loadGoal());            // penalty is paid off by winning
      const paid = { target: loadGoal().target, penalty: loadGoal().penalty };
      btn.click();                            // a NEW strike after the break
      const again = { target: loadGoal().target, warned: loadGoal().noise.warned };
      const fresh = loadGoal();               // teacher clears today's strikes
      fresh.noiseLog = fresh.noiseLog.filter(n => n.day !== todayKey());
      saveGoal(fresh);
      renderGoalMeter();
      const cleared = { target: loadGoal().target, warned: loadGoal().noise.warned };
      document.querySelectorAll('.modal-backdrop, .noise-flash').forEach(n => n.remove());
      return { enabledWithoutSelection, warn, struck, done, paid, again, cleared };
    })()`);
    ok("noise button works with no student selected", noise.enabledWithoutSelection === true, noise);
    ok("first click is only a warning (goal stays 65)", noise.warn.target === 65 && /warning/i.test(noise.warn.flash), noise.warn);
    ok("two more clicks add +30 (goal 95)", noise.struck.target === 95 && noise.struck.penalty === 30, noise.struck);
    ok("meter shows the noise strikes", /2 noise strikes/.test(noise.struck.note), noise.struck);
    ok("winning the 95-point break pays the penalty off (next goal 65)", noise.done === true && noise.paid.target === 65 && noise.paid.penalty === 0, noise);
    ok("a later strike raises the new goal to 80, no second warning", noise.again.target === 80 && noise.again.warned === true, noise.again);
    ok("clearing strikes restores the goal and the warning", noise.cleared.target === 65 && noise.cleared.warned === false, noise.cleared);

    console.log("\nMagical islands");
    const isle = await evaluate(`(async () => {
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const shut = () => document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      const btn = t => [...document.querySelectorAll('.modal button')].find(b => b.textContent.includes(t));
      const loaded = async () => { const im = [...document.querySelectorAll('.isl-scene img')]; await Promise.all(im.map(i => i.decode())); return im.length; };
      const keep = JSON.stringify(state.dayScores), sel = state.selectedId;
      const bag = state.dayScores[state.currentDateKey] = state.dayScores[state.currentDateKey] || {};
      shut(); bag.leah = 0; render();
      openIslandPicker('leah'); const cards = document.querySelectorAll('.island-card').length;
      document.querySelector('.island-card[data-slug="dino-valley"]').click();
      const lockedPick = !!btn('Choose this island'); shut();
      bag.leah = 905; render();
      const nudge = document.querySelector('[data-student-id="leah"] .card-island-pick'); const hadNudge = !!nudge; nudge.click();
      document.querySelector('.island-card[data-slug="dino-valley"]').click();
      const previewImgs = await loaded(); btn('Fully built').click(); await loaded();
      const full = document.querySelector('.isl-land').src;
      btn('Choose this island').click(); await loaded();
      const claimed = window.Islands.islandFor('leah').slug, celebrated = /Dino Valley/.test(document.querySelector('.modal h2').textContent);
      shut(); render();
      const badge = !!document.querySelector('[data-student-id="leah"] .card-island img');
      bag.leah = 1205; document.querySelector('[data-student-id="leah"] .card-island').click(); await loaded();
      const done = document.querySelectorAll('.island-build.done').length;
      shut(); openIslandPreview('lily', window.Islands.ISLANDS.find(i => i.slug === 'dino-valley'));
      const taken = /Taken by/.test(document.querySelector('.modal').textContent) && !btn('Choose this island');
      shut(); localStorage.removeItem('rewards.islandClaims.v1');
      state.dayScores = JSON.parse(keep); state.selectedId = sel; render();
      return { cards, lockedPick, hadNudge, previewImgs, full, claimed, celebrated, badge, done, taken };
    })()`);
    ok("picker shows 20 islands, and looking is free before 900 points", isle.cards === 20 && !isle.lockedPick, isle);
    ok("a 900-point student without an island sees Choose!", isle.hadNudge, isle);
    ok("preview art loads and shows the fully built island", isle.previewImgs === 2 && /dino-valley-6\.webp/.test(isle.full), isle);
    ok("choosing claims, celebrates and shows the island on the card", isle.claimed === "dino-valley" && isle.celebrated && isle.badge, isle);
    ok("1,205 points = four builds", isle.done === 4, isle);
    ok("a classmate cannot take the same island", isle.taken, isle);

    console.log("\nRare orb unlock");
    const orb = await evaluate(`(() => {
      document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      rewardPoints(700);                     // leah crosses the 700-point gate
      const ready = window.OrbVault.eligibleWithoutOrb().some(s => s.id === 'leah');
      window.OrbVault.revealOrb('leah');     // claim + 7s reveal
      document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      const ops = JSON.parse(localStorage.getItem('rewards.top-stars-2.orbs') || '{}');
      return {
        ready,
        claimed: !!window.OrbVault.orbFor('leah'),
        opCount: (ops.ops || []).length,
        unclaimedLeft: window.OrbVault.resolved().unclaimed.length,
      };
    })()`);
    ok("700 points makes the student eligible", orb.ready === true, orb);
    ok("orb claimed and persisted as one op", orb.claimed === true && orb.opCount === 1, orb);
    ok("the other 11 kinds stay unclaimed (rarity)", orb.unclaimedLeft === 11, orb);

    const reRender = await evaluate(`(() => { render(); return !!document.querySelector('.card-orb'); })()`);
    ok("orb badge appears on the student card after render", reRender === true);

    const orbCase = await evaluate(`(() => {
      document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      window.OrbVault.openOrbCase();
      const out = {
        cards: document.querySelectorAll('.orb-case .orb-card').length,
        owned: document.querySelectorAll('.orb-case .orb-card.owned').length,
        hidden: document.querySelectorAll('.orb-case .orb-card.hidden-orb').length,
        hasTrade: !!document.querySelector('.orb-case-actions'),
      };
      document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      return out;
    })()`);
    ok("orb case shows all 12 kinds", orbCase.cards === 12, orbCase);
    ok("1 discovered, 11 still mysterious", orbCase.owned === 1 && orbCase.hidden === 11, orbCase);
    ok("exchange / hand-over controls present", orbCase.hasTrade === true, orbCase);

    const unlockUi = await evaluate(`(() => {
      document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      window.OrbVault.revealOrb('leah', window.OrbVault.ORBS[0]);   // replay, no new claim
      const v = document.querySelector('.orb-unlock-video');
      const out = v ? {
        sources: Array.from(v.querySelectorAll('source')).map(s => s.getAttribute('src')),
        poster: v.getAttribute('poster'),
        muted: v.muted,
      } : null;
      document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
      return out;
    })()`);
    ok("unlock reveal plays a video with WebM + MP4 sources", !!unlockUi &&
      unlockUi.sources.includes("./assets/orbs/orb-unlock.webm") &&
      unlockUi.sources.includes("./assets/orbs/orb-unlock.mp4"), unlockUi);
    ok("unlock reveal has a poster fallback and is muted for autoplay", !!unlockUi &&
      !!unlockUi.poster && unlockUi.muted === true, unlockUi);

    // Regression: Math.random() once belonged inside an Array.find() callback,
    // so ~35% of reveals silently found no orb at all. Reveal many times.
    const pickStability = await evaluate(`(() => {
      let good = 0;
      for (let i = 0; i < 12; i++) {
        document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
        window.OrbVault.revealOrb('leah');
        if (window.OrbVault.orbFor('leah')) good++;
        document.querySelectorAll('.modal-backdrop').forEach(n => n.remove());
        window.OrbVault.releaseOrbForStudent('leah');
      }
      return good;
    })()`);
    ok("random orb pick succeeds on 12 consecutive reveals", pickStability === 12, pickStability);

    console.log("\nHelp + guided tour");
    const click = (label) => `Array.from(document.querySelectorAll('.tour .btn')).find(b => b.textContent === '${label}' && !b.hidden).click()`;
    const help = await evaluate(`(() => {
      const autoOpened = !!document.querySelector('.tour');
      document.getElementById('help-btn').click();
      const sections = document.querySelectorAll('.help-section').length;
      document.querySelector('.help-modal .btn-primary').click();
      return { autoOpened, sections, touring: !!document.querySelector('.tour'), modal: !!document.querySelector('.help-modal') };
    })()`);
    ok("tour does not open by itself for an existing teacher", help.autoOpened === false, help);
    ok("Help lists the buttons and starts the tour", help.sections >= 8 && help.touring && !help.modal, help);
    await evaluate(click("Skip"));

    // A brand-new teacher: own classroom, no students.
    const reload = async () => {
      await evaluate("window.__old = true; location.reload()");
      await waitFor(() => evaluate("!window.__old && document.readyState === 'complete' && !!window.RewardsTour"));
    };
    await evaluate(`localStorage.clear(); localStorage.setItem('rewards.profile.v1',
      JSON.stringify({ mode: 'own', code: 'class-test-test-test' }))`);
    await reload();
    ok("tour opens by itself for a new teacher", await evaluate("!!document.querySelector('.tour')"));
    const walk = await evaluate(`(() => {
      const total = Number(document.querySelector('.tour-count').textContent.split(' of ')[1]);
      const lost = [];
      ${click("Show me")};
      for (let i = 2; i < total; i++) {
        const b = document.querySelector('.tour-box').getBoundingClientRect();
        if (document.querySelector('.tour-centered') || b.top < 0 || b.bottom > innerHeight || b.left < 0 || b.right > innerWidth)
          lost.push(document.getElementById('tour-title').textContent);
        ${click("Next")};
      }
      ${click("Add a student")};
      return { total, lost, open: !!document.querySelector('.tour'), adding: /Add a student/.test((document.querySelector('.modal h2') || {}).textContent),
        sample: !!document.querySelector('.tour-sample'), roster: localStorage.getItem('rewards.roster.custom.v1') };
    })()`);
    ok("every tour step finds its button and stays on screen", walk.lost.length === 0, walk);
    ok("tour ends at Add a student, sample card gone and never saved", !walk.open && walk.adding && !walk.sample && !walk.roster, walk);
    await reload();
    ok("tour does not come back after it is finished", await evaluate("!document.querySelector('.tour')"));
    await evaluate("localStorage.removeItem('rewards.tourSeen.v1')");
    await reload();
    await evaluate(click("Skip"));
    await reload();
    ok("tour does not come back after Skip", await evaluate("!document.querySelector('.tour')"));

    console.log(`\n${passed} passed, ${failed} failed\n`);
  } finally {
    if (ws) { try { ws.close(); } catch {} }
    chrome.kill("SIGKILL");
    server.close();
    try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
  }
  if (failed) process.exit(1);
}

main().catch(err => { console.error(err); server.close(); process.exit(1); });
