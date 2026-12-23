/* accounts-browser.js — teacher accounts end to end, in a real browser,
 * against a stand-in for Supabase (no real account or network needed).
 *
 * Run:  npm run test:accounts      Needs the `playwright` package + Chromium.
 */
"use strict";
const http = require("http"), fs = require("fs"), path = require("path"), crypto = require("crypto");
const { chromium } = require("playwright");
const SRC = path.join(__dirname, "..", "src");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".svg": "image/svg+xml", ".mp3": "audio/mpeg", ".json": "application/json" };

let passed = 0, failed = 0;
const ok = (name, cond, detail) => { cond ? passed++ : failed++; console.log((cond ? "  ✓ " : "  ✗ ") + name + (cond ? "" : " — " + JSON.stringify(detail))); };

/* ---------- Stand-in Supabase: provider "google" is Ann, "custom:yahoo" is Bob ---------- */
const USERS = { google: { id: "u-ann", email: "ann@example.com" }, "custom:yahoo": { id: "u-bob", email: "bob@example.com" } };
const rows = {}, codes = {}, seen = [];
let n = 0, shortTokens = false, refreshes = 0;
const body = req => new Promise(r => { let s = ""; req.on("data", d => s += d); req.on("end", () => r(s ? JSON.parse(s) : {})); });
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://x"), p = url.pathname;
  const json = (code, v) => { res.writeHead(code, { "Content-Type": "application/json" }); res.end(JSON.stringify(v)); };
  if (p === "/auth/v1/authorize") {
    const code = "c" + ++n;
    seen.push(url.searchParams.get("provider"));
    codes[code] = { user: USERS[url.searchParams.get("provider")], challenge: url.searchParams.get("code_challenge") };
    res.writeHead(302, { Location: url.searchParams.get("redirect_to") + "?code=" + code }); return res.end();
  }
  if (p === "/auth/v1/token") {
    const b = await body(req);
    let user;
    if (url.searchParams.get("grant_type") === "pkce") {
      const c = codes[b.auth_code]; delete codes[b.auth_code];
      if (!c || crypto.createHash("sha256").update(b.code_verifier).digest("base64url") !== c.challenge) return json(400, { msg: "bad code" });
      user = c.user;
    } else { refreshes++; user = Object.values(USERS).find(u => b.refresh_token === "r-" + u.id); if (!user) return json(400, { msg: "bad refresh" }); }
    return json(200, { access_token: "t-" + user.id, refresh_token: "r-" + user.id, expires_in: shortTokens ? 1 : 3600, user });
  }
  if (p.startsWith("/rest/") || p === "/auth/v1/logout") {
    const uid = String(req.headers.authorization || "").replace("Bearer t-", "");
    if (!Object.values(USERS).some(u => u.id === uid)) return json(401, { message: "no" });
    if (p === "/auth/v1/logout") return json(200, {});
    if (p === "/rest/v1/classrooms") return json(200, rows[uid] ? [rows[uid]] : []);
    if (p.endsWith("delete_my_account")) { delete rows[uid]; return json(200, null); }
    const b = await body(req);
    if ((rows[uid] ? rows[uid].revision : 0) !== b.p_revision) return json(200, null);
    rows[uid] = { data: b.p_data, revision: b.p_revision + 1 };
    return json(200, rows[uid].revision);
  }
  const file = path.join(SRC, p === "/" ? "index.html" : decodeURIComponent(p));
  if (!file.startsWith(SRC) || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  let data = fs.readFileSync(file);
  if (p === "/config.js") data += `\nwindow.REWARDS_CONFIG.accounts={supabaseUrl:location.origin,publishableKey:"pk"};window.REWARDS_CONFIG.sync.endpoint=location.origin+"/none";`;
  res.writeHead(200, { "Content-Type": TYPES[path.extname(file)] || "application/octet-stream" }); res.end(data);
});

(async () => {
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch();
  const errors = [];
  const device = async seed => {
    const ctx = await browser.newContext();
    await ctx.route(u => !u.href.startsWith(base) && !u.href.startsWith("data:"), r => { errors.push("outside request: " + r.request().url()); r.abort(); });
    const page = await ctx.newPage();
    page.on("pageerror", e => errors.push(String(e)));
    page.on("dialog", d => d.accept(d.message().startsWith("Class name") ? "Period 3" : d.defaultValue()));
    await page.goto(base);
    if (seed) { await page.evaluate(s => { localStorage.clear(); Object.entries(s).forEach(([k, v]) => localStorage.setItem(k, v)); }, seed); await page.reload(); }
    return page;
  };
  const signedIn = page => page.waitForFunction(() => window.RewardsTeacher && RewardsTeacher.mode() === "account" && window.RewardsCore && RewardsSync.status().status === "ok");
  const provider = (page, name) => page.click(`[data-provider="${name}"]`);
  const flush = page => page.evaluate(() => RewardsSync.flush());
  const total = (page, id) => page.evaluate(i => RewardsCore.totalScoreFor(i), id);
  const give = async (page, id, pts) => { await page.evaluate(([i, p]) => { state.selectedId = i; rewardPoints(p); }, [id, pts]); };

  console.log("\nNew teacher");
  const a1 = await device();
  ok("welcome shows the four sign-in choices", (await a1.$$eval(".tw-provider", l => l.map(b => b.dataset.provider).join())) === "google,azure,yahoo,github");
  if (process.env.SHOT) await a1.screenshot({ path: process.env.SHOT });
  await provider(a1, "google"); await signedIn(a1);
  ok("signed in, address bar is clean", a1.url() === base, a1.url());
  ok("a new account starts empty", (await a1.evaluate(() => RewardsCore.allStudentsRaw().length)) === 0);
  await a1.evaluate(() => { addStudent("Zoë <img src=x onerror=boom()>"); });
  ok("a name with HTML in it is shown as text", (await a1.textContent(".student-card .name")).includes("<img") && !(await a1.$(".student-card .name img")));
  const sid = await a1.evaluate(() => RewardsCore.allStudentsRaw()[0].id);
  await give(a1, sid, 5); ok("saved to the account", await flush(a1));
  ok("no token or profile in the cloud copy", !/auth\.v1|profile\.v1|t-u-ann/.test(JSON.stringify(rows["u-ann"].data)));

  console.log("\nSecond device, same teacher");
  const a2 = await device();
  await provider(a2, "google"); await signedIn(a2);
  ok("student and points arrive", (await total(a2, sid)) === 5, await total(a2, sid));
  await give(a1, sid, 3); await give(a2, sid, 2);
  await flush(a1); await flush(a2); await flush(a1);
  ok("points given on both devices add up", (await total(a1, sid)) === 10 && (await total(a2, sid)) === 10, [await total(a1, sid), await total(a2, sid)]);
  await a1.evaluate(i => openFixPoints(i), sid);
  await a1.fill(".fix-points-row input", "4"); await a1.click(".modal .btn-primary");
  await flush(a1); await flush(a2); await flush(a1);
  ok("a corrected total reaches both devices and stays", (await total(a1, sid)) === 4 && (await total(a2, sid)) === 4, [await total(a1, sid), await total(a2, sid)]);
  await a1.click("#settings-btn"); await a1.click("text=Add class"); await a1.waitForLoadState(); await signedIn(a1); await flush(a1);
  await flush(a2); await a2.waitForFunction(() => document.querySelectorAll(".class-tab").length === 2);
  ok("a new class appears on the other device", true);

  console.log("\nTwo teachers, one computer");
  await a2.evaluate(() => { RewardsTeacher.signOutAccount(); });
  await a2.waitForSelector(".tw-provider");
  ok("signing out clears the class from the device", !(await a2.evaluate(i => JSON.stringify(localStorage).includes(i), sid)));
  await provider(a2, "yahoo"); await signedIn(a2);
  ok("Yahoo uses the custom provider", seen[seen.length - 1] === "custom:yahoo", seen);
  ok("the second teacher sees none of the first one's students", (await a2.evaluate(() => RewardsCore.allStudentsRaw().length)) === 0);

  console.log("\nExisting classroom moves into an account");
  delete rows["u-ann"];
  const old = await device({ "rewards.top-stars-4b-a.days": '{"2026-12-18":{"jayden":12},"2026-12-21":{"jayden":857}}', "rewards.activeClass.v1": "top-stars-4b-a" });
  ok("Jayden's fake points are gone on load", (await total(old, "jayden")) === 19, await total(old, "jayden"));
  const before = await old.evaluate(() => ({ s: RewardsCore.allStudentsRaw().length, c: CLASSES.length }));
  await old.click("#settings-btn"); await provider(old, "google");
  await old.click("#tw-import"); await signedIn(old);
  const after = await old.evaluate(() => ({ s: RewardsCore.allStudentsRaw().length, c: CLASSES.length }));
  ok("whole roster and every class came along", before.s > 30 && JSON.stringify(before) === JSON.stringify(after), { before, after });
  await old.evaluate(() => { state.activeClassId = "top-stars-4b-a"; loadClassData(); render(); });
  ok("points came along", (await total(old, "jayden")) === 19);

  console.log("\nKeeping a device's old classroom aside");
  const keep = await device({ "rewards.my-class.days": '{"2026-12-1":{"x":1}}', "rewards.profile.v1": '{"mode":"own","code":"class-aaaa-bbbb-cccc"}' });
  await keep.click("#settings-btn"); await provider(keep, "google"); await signedIn(keep);
  ok("the account's own classroom opens, not a mix", !(await keep.evaluate(() => localStorage.getItem("rewards.my-class.days") || "").then(s => s.includes('"x"'))));
  await keep.evaluate(() => { RewardsTeacher.signOutAccount(); }); await keep.click("text=kept on this device");
  await keep.waitForFunction(() => window.RewardsTeacher && RewardsTeacher.mode() === "own");
  ok("the old classroom can be opened again", (await keep.evaluate(() => localStorage.getItem("rewards.my-class.days"))).includes('"x"'));

  console.log("\nSessions");
  await old.evaluate(() => { const s = JSON.parse(localStorage["rewards.auth.v1"]); s.expiresAt = 0; localStorage["rewards.auth.v1"] = JSON.stringify(s); });
  ok("an expired sign-in renews itself", (await flush(old)) && refreshes === 1, refreshes);
  await old.evaluate(() => { const s = JSON.parse(localStorage["rewards.auth.v1"]); s.expiresAt = 0; s.refreshToken = "revoked"; localStorage["rewards.auth.v1"] = JSON.stringify(s); });
  await flush(old);
  ok("a revoked sign-in keeps the class on the device", (await total(old, "jayden")) === 19 && (await old.evaluate(() => RewardsSync.status().status)) === "error");
  await old.click("#settings-btn"); await provider(old, "yahoo"); await old.waitForSelector("text=Sign-in didn't work");
  ok("another teacher can't take over that device's classroom", (await old.textContent(".tw-sub")).includes("Sign out of that account first"));

  ok("no page errors or outside requests", errors.length === 0, errors);
  console.log(`\n${passed} passed, ${failed} failed\n`);
  await browser.close(); server.close();
  if (failed) process.exit(1);
})().catch(e => { console.error(e); process.exit(1); });
