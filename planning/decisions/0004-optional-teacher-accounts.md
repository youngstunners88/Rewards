# ADR 0004: optional teacher accounts on Supabase

**Status:** Accepted
**Date:** 2026-12-23

## Context
Other teachers want to use the app with their own classes on several devices, and
sign in with an account they already have (Google, Microsoft, Yahoo, GitHub).

## Decision
- Supabase handles sign-in and stores one row per teacher. Row level security limits
  each account to its own row. We call it with `fetch()`: no library, no build step.
- The whole classroom is stored as one document, the same snapshot sync already used.
- Writes carry a revision number. A stale write is refused, merged and retried.
- Accounts are off unless configured; codes and offline use still work.

## Consequences
- Whoever runs a site with accounts holds children's names and points for other
  teachers, and is responsible for the privacy rules that apply to them.
- The desktop app opens from a file, so it cannot complete a web sign-in yet. It
  keeps using classroom codes.
