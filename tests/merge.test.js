/* merge.test.js — how two copies of a classroom are combined (src/merge.js),
 * and the repair of the fake test points (src/migrations.js).
 * Run:  node tests/merge.test.js */
"use strict";
const assert = require("assert");
const M = require("../src/merge.js");
const Mig = require("../src/migrations.js");

let passed = 0, failed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log("  ✓ " + name); }
  catch (err) { failed++; console.error("  ✗ " + name + "\n    " + err.message); }
}
const DAYS = "rewards.c1.days";
const days = o => ({ [DAYS]: JSON.stringify({ "2026-12-1": o }) });
const merge = (b, l, c, mode) => {
  const out = M.mergeSnapshots(b && days(b), days(l), days(c), mode)[DAYS];
  return JSON.parse(out)["2026-12-1"];
};

for (const mode of ["exact", "careful"]) {
  test(mode + ": first sync keeps the higher total", () => assert.deepEqual(merge(null, { a: 3, b: 1 }, { a: 5 }, mode), { a: 5, b: 1 }));
  test(mode + ": points given on two devices are both kept", () => assert.deepEqual(merge({ a: 5 }, { a: 8 }, { a: 7 }, mode), { a: 10 }));
  test(mode + ": a correction made here is not undone by the cloud", () => assert.deepEqual(merge({ a: 90 }, { a: 9 }, { a: 90 }, mode), { a: 9 }));
  test(mode + ": a student removed here stays removed", () => assert.deepEqual(merge({ a: 5, b: 2 }, { b: 2 }, { a: 5, b: 2 }, mode), { b: 2 }));
  test(mode + ": new points from another device arrive", () => assert.deepEqual(merge({ a: 5 }, { a: 5 }, { a: 6, b: 1 }, mode), { a: 6, b: 1 }));
}
test("exact: a correction made elsewhere arrives here", () => assert.deepEqual(merge({ a: 90 }, { a: 90 }, { a: 9 }, "exact"), { a: 9 }));
test("careful: a cloud copy that shrank cannot take points away", () => assert.deepEqual(merge({ a: 9, b: 4 }, { a: 9, b: 4 }, { a: 2 }, "careful"), { a: 9, b: 4 }));
test("lists merge by id, and deletions stick", () => {
  const k = "rewards.c1.tests", s = l => ({ [k]: JSON.stringify({ a: l.map(id => ({ id })) }) });
  const out = JSON.parse(M.mergeSnapshots(s(["1", "2"]), s(["2", "3"]), s(["1", "2", "4"]), "exact")[k]).a.map(t => t.id);
  assert.deepEqual(out, ["2", "3", "4"]);
});
test("sign-in and device settings are never synced", () => {
  const snap = { "rewards.auth.v1": "x", "rewards.profile.v1": "x", "rewards.parked.v1": "x", "other": "x", [DAYS]: "{}" };
  assert.deepEqual(Object.keys(M.onlySyncable(snap)), [DAYS]);
});
test("key order is not a difference", () => assert.ok(M.sameSnapshot({ x: '{"a":1,"b":2}' }, { x: '{"b":2,"a":1}' })));

const JD = "rewards.top-stars-4b-a.days", CR = "rewards.crownClaims.v1", DAY = "2026-12-21";
const jay = (n, extra) => Mig.applyToSnapshot(Object.assign({ [JD]: JSON.stringify({ "2026-12-18": { jayden: 12 }, [DAY]: { jayden: n, sunny: 1 } }) }, extra));
const got = snap => JSON.parse(snap[JD])[DAY].jayden;
test("Jayden: the 850 fake points go, real ones on top stay", () => { assert.equal(got(jay(850)), 0); assert.equal(got(jay(857)), 7); });
test("Jayden: other days and classmates are untouched", () => assert.deepEqual(JSON.parse(jay(850)[JD]), { "2026-12-18": { jayden: 12 }, [DAY]: { jayden: 0, sunny: 1 } }));
test("Jayden: never below that day's check-in and tests", () => assert.equal(got(jay(850, {
  "rewards.top-stars-4b-a.entries": JSON.stringify({ [DAY]: { jayden: { points: 5 } } }),
  "rewards.top-stars-4b-a.tests": JSON.stringify({ jayden: [{ id: "t", date: DAY, points: 10 }] }),
})), 15));
test("Jayden: running the repair again changes nothing", () => { const once = jay(857); assert.deepEqual(Mig.applyToSnapshot(once), once); });
test("Jayden: only the fake crown is removed", () => {
  assert.deepEqual(JSON.parse(jay(850, { [CR]: '{"jayden":"royal-gold@1797832519632","sunny":"sunburst@5"}' })[CR]), { sunny: "sunburst@5" });
  assert.deepEqual(JSON.parse(jay(850, { [CR]: '{"jayden":"royal-gold@999"}' })[CR]), { jayden: "royal-gold@999" });
});
test("Jayden: an old device re-uploading the fake total cannot bring it back", () => {
  const good = jay(857), cloud = jay(861);           // old device added 4 more on top
  const out = M.mergeSnapshots(good, good, cloud, "careful");
  assert.equal(got(out), 11);
});

console.log(`\n${passed} passed, ${failed} failed\n`);
if (failed) process.exit(1);
