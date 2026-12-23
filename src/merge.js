/* merge.js — pure rules for combining this device's data with the cloud copy.
 *
 * No DOM, no network, no localStorage: tested in tests/merge.test.js.
 *
 * The old sync kept the HIGHER of two numbers. That never loses points, but it
 * also means a wrong total can never be corrected: any device still holding the
 * bigger number puts it back. We now remember the last cloud copy this device
 * has seen (the "base") and compare both sides with it, so a correction, a
 * removal and points given on two devices at once all come out right.
 *
 * mode "exact"   (teacher accounts) the server rejects stale writes, so every
 *                difference from the base is a real change, including removals.
 * mode "careful" (classroom codes) that service cannot detect two devices
 *                writing at once, so a value that shrank or vanished in the
 *                cloud is NOT trusted; this device's own corrections still are.
 */
(function (root) {
  "use strict";

  const PREFIX = "rewards.";
  /* Never leaves this device: sign-in, sync bookkeeping, and which tab this
     particular screen is looking at. */
  const DEVICE_ONLY = new Set([
    "rewards.profile.v1", "rewards.auth.v1", "rewards.pkce.v1",
    "rewards.syncBase.v1", "rewards.parked.v1",
    "rewards.activeClass.v1", "rewards.leaderboardScope.v1",
  ]);
  function isSyncable(key) {
    return typeof key === "string" && key.startsWith(PREFIX) && !DEVICE_ONLY.has(key);
  }
  function onlySyncable(snapshot) {
    const out = {};
    for (const [k, v] of Object.entries(snapshot || {})) {
      if (isSyncable(k) && typeof v === "string") out[k] = v;
    }
    return out;
  }

  const isObj = v => v !== null && typeof v === "object" && !Array.isArray(v);
  /* Stable text form, so key order never counts as a difference. */
  function canonical(v) {
    if (v === undefined) return "undefined";
    if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
    if (isObj(v)) return "{" + Object.keys(v).sort().map(k => JSON.stringify(k) + ":" + canonical(v[k])).join(",") + "}";
    return JSON.stringify(v);
  }
  const same = (a, b) => a === b || canonical(a) === canonical(b);

  function itemId(item) {
    if (isObj(item)) {
      if (item.id !== undefined) return "id:" + item.id;
      if (item.createdAt !== undefined) return "createdAt:" + item.createdAt;
      if (item.ts !== undefined) return "ts:" + item.ts;
    }
    return "raw:" + canonical(item);
  }
  const indexItems = list => new Map((list || []).map(i => [itemId(i), i]));

  function mergeValue(base, local, cloud, ctx) {
    if (same(local, cloud)) return local;
    if (ctx.hasBase && same(cloud, base)) return local;                    // only we changed it
    if (ctx.hasBase && ctx.exact && same(local, base)) return cloud;       // only they changed it

    const container = local !== undefined ? local : cloud;
    if (isObj(container) && [base, local, cloud].every(v => v === undefined || isObj(v))) {
      const b = base || {}, l = local || {}, c = cloud || {}, out = {};
      for (const k of new Set([...Object.keys(l), ...Object.keys(c)])) {
        const v = mergeValue(b[k], l[k], c[k], ctx);
        if (v !== undefined) out[k] = v;
      }
      return out;
    }
    if (Array.isArray(container) && [base, local, cloud].every(v => v === undefined || Array.isArray(v))) {
      const b = indexItems(base), l = indexItems(local), c = indexItems(cloud), out = [];
      for (const k of new Set([...l.keys(), ...c.keys()])) {
        const v = mergeValue(b.get(k), l.get(k), c.get(k), ctx);
        if (v !== undefined) out.push(v);
      }
      return out;
    }
    if (local === undefined || local === null) return cloud;
    if (cloud === undefined || cloud === null) return local;
    if (typeof local === "number" && typeof cloud === "number") {
      if (!ctx.hasBase || !ctx.additive) return Math.max(local, cloud);
      const from = typeof base === "number" ? base : 0;
      const theirs = ctx.exact ? cloud - from : Math.max(0, cloud - from);
      return Math.max(0, local + theirs);                                   // both gave points: keep both
    }
    return local === "" ? cloud : local;
  }

  function parse(raw) {
    if (raw === undefined) return undefined;
    try { return JSON.parse(raw); } catch { return raw; }                   // plain text such as a date
  }
  /* base === null means "this device has never synced": keep everything. */
  function mergeSnapshots(base, local, cloud, mode) {
    const out = {};
    for (const k of new Set([...Object.keys(local), ...Object.keys(cloud)])) {
      const ctx = { hasBase: !!base, exact: mode === "exact", additive: k.endsWith(".days") };
      const l = parse(local[k]), c = parse(cloud[k]);
      const merged = mergeValue(base ? parse(base[k]) : undefined, l, c, ctx);
      if (merged === undefined) continue;
      if (local[k] !== undefined && same(merged, l)) out[k] = local[k];
      else if (cloud[k] !== undefined && same(merged, c)) out[k] = cloud[k];
      else out[k] = typeof merged === "string" ? merged : JSON.stringify(merged);
    }
    return out;
  }
  /* Same data, ignoring key order inside each stored JSON value. */
  function sameSnapshot(a, b) {
    if (!a || !b) return false;
    const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
    return [...keys].every(k => a[k] === b[k] || same(parse(a[k]), parse(b[k])));
  }

  const api = { isSyncable, onlySyncable, mergeSnapshots, sameSnapshot };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.RewardsMerge = api;
})(typeof window !== "undefined" ? window : globalThis);
