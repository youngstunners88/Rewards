/* sync.js — keeps localStorage in step with the cloud copy.
 *
 * Every sync is the same cycle: pull the cloud copy, repair it (migrations.js),
 * merge it with this device (merge.js), save the result here, then push it if
 * the cloud needs it. Nothing is ever pushed without pulling first, so a stale
 * or empty device cannot wipe the cloud. If the network fails, the app simply
 * carries on offline and tries again later.
 *
 * There are two places data can live, with the same cycle for both:
 *   - account:  a signed-in teacher's own row (auth.js). Writes carry a
 *               revision, so the server refuses one based on an old copy.
 *   - code:     the classroom-code service from config.js.
 *
 * After a merge changes something, a "rewards:data-changed" event tells
 * script.js to redraw. The page is not reloaded under the teacher.
 */
(function () {
  const M = window.RewardsMerge;
  const CFG = (window.REWARDS_CONFIG && window.REWARDS_CONFIG.sync) || {};
  const TEACHER = window.REWARDS_TEACHER || {};
  const BASE_KEY = "rewards.syncBase.v1";
  const POLL_MS = 4000, REFRESH_MS = 90000;

  let status = "off", lastError = "", lastSeen = null, running = null;

  function readJson(key) { try { return JSON.parse(localStorage.getItem(key) || "null"); } catch { return null; } }
  function collectLocal() {
    const out = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      if (M.isSyncable(k)) out[k] = localStorage.getItem(k);
    }
    return out;
  }
  const repair = snap => window.RewardsMigrations ? window.RewardsMigrations.applyToSnapshot(snap) : snap;

  /* ---------- Where the data lives ---------- */
  function codeStore() {
    const call = async body => {
      const resp = await fetch(CFG.endpoint, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(Object.assign({ groupId: CFG.groupId }, body)),
      });
      if (!resp.ok) throw new Error("sync service answered " + resp.status);
      return resp.json();
    };
    return {
      owner: "code:" + CFG.groupId, mode: "careful",
      async pull() {
        const body = await call({ action: "pull" });
        return { data: body && typeof body.snapshot === "string" ? JSON.parse(body.snapshot) : null };
      },
      async push(data) { await call({ action: "push", snapshot: JSON.stringify(data) }); return true; },
    };
  }
  /* A developer's copy or an automated browser must never write to a real
     classroom: that is exactly how 850 fake points once reached a student. */
  function isTestCopy() {
    return navigator.webdriver === true || /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
  }
  function chooseStore() {
    if (CFG.enabled === false) return null;
    if (TEACHER.mode === "account") return window.RewardsAuth ? window.RewardsAuth.store() : null;
    if (!CFG.endpoint || !CFG.groupId) return null;
    if (TEACHER.mode === "legacy" && isTestCopy() && !CFG.allowLocalhost) {
      console.info("[rewards-sync] local/test copy: the shared classroom is not synced from here.");
      return null;
    }
    return codeStore();
  }

  /* ---------- One sync cycle ---------- */
  async function cycle(store) {
    for (let attempt = 0; attempt < 4; attempt++) {
      const pulled = await store.pull();
      const raw = M.onlySyncable(pulled.data);
      const cloud = repair(raw);

      // Read local data AFTER the download, so points given meanwhile count.
      // From here to the end of the writes nothing awaits, so no tap can slip in.
      const saved = readJson(BASE_KEY);
      let base = saved && saved.owner === store.owner ? saved.data : null;
      // Our last push may have landed even though its reply got lost.
      if (saved && saved.owner === store.owner && saved.pending && M.sameSnapshot(saved.pending, raw)) base = saved.pending;
      const local = collectLocal();
      const merged = repair(M.mergeSnapshots(base, local, cloud, store.mode));

      const changed = [...new Set([...Object.keys(local), ...Object.keys(merged)])].filter(k => local[k] !== merged[k]);
      for (const k of changed) {
        if (merged[k] === undefined) localStorage.removeItem(k);
        else localStorage.setItem(k, merged[k]);
      }
      const needsPush = Object.keys(merged).length > 0 && !M.sameSnapshot(merged, raw);
      localStorage.setItem(BASE_KEY, JSON.stringify({ owner: store.owner, data: cloud, pending: needsPush ? merged : undefined }));
      if (changed.length) window.dispatchEvent(new CustomEvent("rewards:data-changed", { detail: { keys: changed } }));

      if (!needsPush) { lastSeen = merged; return; }
      if (await store.push(merged, pulled.revision)) {
        localStorage.setItem(BASE_KEY, JSON.stringify({ owner: store.owner, data: merged }));
        lastSeen = merged;
        return;
      }
      // Another device saved first: go round again with its copy.
    }
    throw new Error("another device kept saving at the same time");
  }

  const store = chooseStore();
  /* One cycle at a time, across tabs too (they share one localStorage). */
  function syncNow() {
    if (!store) return Promise.resolve(false);
    if (running) return running;
    const locked = navigator.locks
      ? () => navigator.locks.request("rewards-sync", () => cycle(store))
      : () => cycle(store);
    running = locked()
      .then(() => { status = "ok"; lastError = ""; return true; })
      .catch(err => {
        status = "error"; lastError = String((err && err.message) || err);
        console.warn("[rewards-sync] will retry:", lastError);
        return false;
      })
      .finally(() => { running = null; });
    return running;
  }
  /* Used before signing out: true only when the cloud really has everything. */
  async function flush() {
    if (!store) return true;
    if (running) await running;
    return syncNow();
  }

  window.RewardsSync = { syncNow, flush, collectLocal, status: () => ({ status, lastError }) };
  if (!store) return;
  status = "starting";

  const start = () => {
    syncNow();
    let nextTry = 0;
    setInterval(() => {
      if (M.sameSnapshot(collectLocal(), lastSeen)) return;
      if (status === "error" && Date.now() < nextTry) return;              // offline: don't hammer
      nextTry = Date.now() + 20000;
      syncNow();
    }, POLL_MS);
    setInterval(syncNow, REFRESH_MS);
    window.addEventListener("focus", syncNow);
    window.addEventListener("online", syncNow);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) syncNow(); });
  };
  // Wait until every script has booted, so the redraw event has a listener.
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
