/* auth.js — optional teacher accounts (Google, Microsoft/Outlook, Yahoo, GitHub).
 *
 * Off until config.js → accounts has a Supabase URL and publishable key; see
 * docs/guides/teacher-accounts.md. Talks to Supabase with plain fetch(), so
 * there is no library to download and no build step.
 *
 * Teachers never give this app a password: they sign in on Google's / GitHub's
 * own page and come back with a one-time code (OAuth "PKCE" flow). The database
 * only lets each account read and write its own row (supabase/migrations/).
 */
(function () {
  const CFG = (window.REWARDS_CONFIG && window.REWARDS_CONFIG.accounts) || {};
  const URL_BASE = String(CFG.supabaseUrl || "").replace(/\/+$/, "");
  const KEY = String(CFG.publishableKey || "");
  const AUTH = "rewards.auth.v1", PKCE = "rewards.pkce.v1";
  const PROVIDERS = {
    google: { id: "google",       label: "Google / Gmail",      icon: "G",  color: "#4285f4" },
    azure:  { id: "azure",        label: "Microsoft / Outlook", icon: "⊞",  color: "#0067b8", scopes: "email" },
    yahoo:  { id: "custom:yahoo", label: "Yahoo",               icon: "Y!", color: "#6001d2" },
    github: { id: "github",       label: "GitHub",              icon: "GH", color: "#24292f" },
  };
  // Sign-in needs a web address to come back to, which a desktop file:// page has not got.
  const enabled = !!(URL_BASE && KEY) && /^https?:$/.test(location.protocol);

  function read(key) { try { return JSON.parse(localStorage.getItem(key) || "null"); } catch { return null; } }
  const session = () => read(AUTH);
  const headers = token => Object.assign({ apikey: KEY, "Content-Type": "application/json" },
    token ? { Authorization: "Bearer " + token } : {});

  async function request(path, options, token) {
    const resp = await fetch(URL_BASE + path, Object.assign({ headers: headers(token) }, options));
    const text = await resp.text();
    let body = null;
    try { body = text ? JSON.parse(text) : null; } catch { /* not JSON */ }
    if (!resp.ok) {
      const err = new Error((body && (body.msg || body.message || body.error_description)) || "server answered " + resp.status);
      err.status = resp.status;
      throw err;
    }
    return body;
  }
  function toSession(r) {
    const meta = (r.user && r.user.user_metadata) || {};
    return {
      accessToken: r.access_token, refreshToken: r.refresh_token,
      expiresAt: Date.now() + (Number(r.expires_in) || 3600) * 1000,
      user: { id: r.user.id, email: r.user.email || "", name: meta.full_name || meta.name || "" },
    };
  }

  /* ---------- Signing in ---------- */
  const base64url = bytes => btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  async function signIn(name) {
    const p = PROVIDERS[name];
    if (!enabled || !p) return;
    const verifier = base64url(crypto.getRandomValues(new Uint8Array(48)));
    const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier)));
    localStorage.setItem(PKCE, JSON.stringify({ verifier, at: Date.now() }));
    const q = new URLSearchParams({
      provider: p.id, redirect_to: location.origin + location.pathname,
      code_challenge: base64url(digest), code_challenge_method: "s256",
    });
    if (p.scopes) q.set("scopes", p.scopes);
    location.assign(URL_BASE + "/auth/v1/authorize?" + q);
  }

  /* A usable access token, renewed when it is about to run out. Renewal tokens
     work once, so tabs take turns and re-read what another tab just saved. */
  async function accessToken() {
    const fresh = s => s && s.expiresAt - Date.now() > 60000;
    if (fresh(session())) return session().accessToken;
    const renew = async () => {
      const s = session();
      if (!s) throw new Error("please sign in again");
      if (fresh(s)) return s.accessToken;
      try {
        const next = toSession(await request("/auth/v1/token?grant_type=refresh_token",
          { method: "POST", body: JSON.stringify({ refresh_token: s.refreshToken }) }));
        localStorage.setItem(AUTH, JSON.stringify(next));
        return next.accessToken;
      } catch (err) {
        if (err.status >= 400 && err.status < 500 && err.status !== 429) {
          localStorage.removeItem(AUTH);          // expired or revoked; class data stays on the device
          throw new Error("please sign in again");
        }
        throw err;
      }
    };
    return navigator.locks ? navigator.locks.request("rewards-auth", renew) : renew();
  }

  /* ---------- The teacher's own row ---------- */
  async function pullRow() {
    const rows = await request("/rest/v1/classrooms?select=data,revision", {}, await accessToken());
    return rows && rows[0] ? { data: rows[0].data, revision: rows[0].revision } : { data: null, revision: 0 };
  }
  function store() {
    const profile = read("rewards.profile.v1") || {};
    const checkOwner = () => {
      const s = session();
      if (!s) throw new Error("please sign in again");
      if (s.user.id !== profile.userId) throw new Error("signed in to a different account");
    };
    return {
      owner: "account:" + profile.userId, mode: "exact",
      async pull() { checkOwner(); return pullRow(); },
      async push(data, revision) {
        checkOwner();
        const saved = await request("/rest/v1/rpc/save_classroom",
          { method: "POST", body: JSON.stringify({ p_data: data, p_revision: revision || 0 }) }, await accessToken());
        return saved !== null;                    // null: someone else saved first
      },
    };
  }
  async function signOut() {
    const s = session();
    localStorage.removeItem(AUTH);
    if (!s) return;
    try { await request("/auth/v1/logout?scope=local", { method: "POST" }, s.accessToken); }
    catch { /* offline: the token is gone from this device either way */ }
  }
  async function deleteAccount() {
    await request("/rest/v1/rpc/delete_my_account", { method: "POST", body: "{}" }, await accessToken());
    localStorage.removeItem(AUTH);
  }

  /* ---------- Coming back from the sign-in page ---------- */
  const params = new URLSearchParams(location.search);
  const pending = read(PKCE);
  const returning = enabled && !!pending && (params.has("code") || params.has("error"));
  // Don't sync the old classroom while we are deciding where this device belongs.
  if (returning) window.REWARDS_CONFIG.sync = Object.assign({}, window.REWARDS_CONFIG.sync, { enabled: false });

  async function finishSignIn() {
    history.replaceState(null, "", location.pathname);
    localStorage.removeItem(PKCE);
    const T = window.RewardsTeacher;
    try {
      if (params.has("error")) throw new Error(params.get("error_description") || params.get("error"));
      const next = toSession(await request("/auth/v1/token?grant_type=pkce",
        { method: "POST", body: JSON.stringify({ auth_code: params.get("code"), code_verifier: pending.verifier }) }));
      const profile = T.profile();
      if (profile && profile.mode === "account" && profile.userId !== next.user.id) {
        throw new Error("This device holds the classroom of " + (profile.email || "another teacher") + ". Sign out of that account first.");
      }
      localStorage.setItem(AUTH, JSON.stringify(next));
      if (profile && profile.mode === "account") { location.reload(); return; }
      await T.linkAccount(next.user, (await pullRow()).data);
    } catch (err) {
      // Never leave a half-finished sign-in behind.
      const profile = T.profile();
      if (!profile || profile.mode !== "account") localStorage.removeItem(AUTH);
      T.message("Sign-in didn't work", String(err.message || err));
    }
  }
  if (returning) document.addEventListener("DOMContentLoaded", finishSignIn);

  window.RewardsAuth = {
    enabled, returning, session, signIn, signOut, deleteAccount, store,
    providers: () => (CFG.providers || Object.keys(PROVIDERS)).filter(n => PROVIDERS[n]).map(n => Object.assign({ name: n }, PROVIDERS[n])),
  };
})();
