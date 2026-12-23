# Setting up teacher accounts

You do this once per site. Until it is done, no sign-in buttons appear and teachers
use classroom codes.

## 1. Database
1. Create a project at [supabase.com](https://supabase.com). Use a separate project,
   not one shared with another app.
2. **SQL Editor** → paste `supabase/migrations/20261223000000_teacher_accounts.sql` → Run.
3. **Authentication → URL Configuration**: set *Site URL* to your site
   (for example `https://youngstunners88.github.io/Rewards/`) and add the same
   address under *Redirect URLs*.

## 2. Sign-in providers
Each company gives you a **client ID** and **secret**. Paste those into Supabase
(**Authentication → Sign In / Providers**), never into this repository. Give every
company the callback address `https://<your-project>.supabase.co/auth/v1/callback`.

| Button | Register the app at | In Supabase |
|---|---|---|
| Google / Gmail | Google Cloud Console → Google Auth Platform (type: Web application) | Google |
| Microsoft / Outlook | Microsoft Entra → App registrations. Allow "any organizational directory **and personal Microsoft accounts**", or Outlook.com teachers can't sign in | Azure |
| GitHub | GitHub → Settings → Developer settings → OAuth Apps | GitHub |
| Yahoo | Yahoo Developer Network → Create an App, with OpenID Connect email and profile | **New provider** → Auto-discovery (OIDC), identifier `custom:yahoo`, issuer `https://api.login.yahoo.com`, scopes `openid profile email` |

Not ready for all four? List only the ones you set up in `providers` below.

## 3. Switch it on
In `src/config.js`, using the values from **Project Settings → API Keys**:

```js
accounts: {
  supabaseUrl: "https://<your-project>.supabase.co",
  publishableKey: "sb_publishable_...",
  providers: ["google", "azure", "yahoo", "github"],
},
```

The publishable key is meant to be public. Never put a *secret* or *service_role* key here.

## 4. Check it
Sign in with each provider, add a student, and open the site on a second device with
the same account. Then sign in as someone else and confirm the class is empty.

## Before inviting other teachers
You will be storing children's names and points for them. Check what your school and
country require, publish a short privacy notice, and suggest first names or nicknames
only. Teachers can erase everything with **Settings → Delete my account**.
