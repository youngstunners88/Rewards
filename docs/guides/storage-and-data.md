# Storage & data

The app always works from your browser's `localStorage`, so it keeps going
offline. What happens beyond that depends on how you use it:

| You use | Where a copy is kept | Who can open it |
|---|---|---|
| A teacher account | Your own row in the site's database | Only you, signed in |
| A classroom code | The site's sync service | Anyone who has the code |
| Sync switched off in `config.js` | Nowhere else | This device only |

Clearing browser data removes the copy on the device. **Settings → Backup all
data** saves a file you can restore later.

## Keys used

| Key                              | Scope         | What it stores                                   |
|-----------------------------------|---------------|---------------------------------------------------|
| `rewards.activeClass.v1`          | global        | Which class tab is currently selected             |
| `rewards.leaderboardScope.v1`     | global        | "today" or "all" leaderboard view                 |
| `rewards.avatarClaims.v1`         | **global**    | `{ studentId: avatarSlug }` — see note below      |
| `rewards.<classId>.days`          | per class     | Per-day point scores                              |
| `rewards.<classId>.sad`           | per class     | Current sad-face flags (reset daily)              |
| `rewards.<classId>.currentDate`   | per class     | Last-seen date key for that class                 |

### Why avatar claims are global, not per-class

`rewards.avatarClaims.v1` is deliberately **not** prefixed with a class id.
Every class in this app is viewed in the same browser/device, so one
shared claim registry is all that's needed for "once a student in any
class picks an avatar, it's unavailable everywhere" to just work —
no server, no sync, no extra code.

## Resetting the class

The **Settings → Reset all points** button clears points/history but
keeps avatar claims and sad faces logic intact for the next day.
The **Settings → Reset to default class** button wipes points, history,
and sad faces (avatar claims are untouched — free an avatar from the
picker itself if you need to release it).

## Moving to another device

Sign in to the same account, or enter the same classroom code. Without either,
use **Backup all data** on the old device and **Restore from backup** on the new one.

## Deleting data

**Settings → Delete my account** erases a teacher's account and everything saved in it.
