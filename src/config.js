/* config.js — one file to adapt Rewards to your own school.
 *
 * This is the ONLY file most schools need to edit. Everything here is
 * OPTIONAL: leave a value out (or set it to null) and the app falls back to
 * the built-in defaults in script.js / sync.js.
 *
 * No build step, no environment variables — just edit this file and refresh.
 */
window.REWARDS_CONFIG = {
  /* Teacher accounts: sign in with Google, Microsoft/Outlook, Yahoo or GitHub.
     Empty = switched off and no sign-in buttons are shown. Create a free
     Supabase project and paste its URL and PUBLISHABLE key here (that key is
     made to be public; never put a secret key in this file).
     Step by step: docs/guides/teacher-accounts.md */
  accounts: {
    supabaseUrl: "",
    publishableKey: "",
    providers: ["google", "azure", "yahoo", "github"],
  },

  /* Cloud sync for classroom codes runs on one shared helper by default (it ships pointed at the original
     author's helper). For a self-hosted / offline fork either set enabled to
     false, or point endpoint + groupId at your own sync service. */
  sync: {
    enabled: true,
    endpoint: "https://lyra-70fe0d09.base44.app/functions/rewardsCloudSync",
    groupId: "chris-rewards-9f2a1c7e-sync-v1",
  },

  /* Optional AI lesson-summary endpoint (Lesson Log button). Set to null to
     switch the summary off; nothing is then sent anywhere. */
  lessonSummaryEndpoint: "https://lyra-70fe0d09.base44.app/functions/generateLessonSummary",

  /* Your classes: [{ id, label, tier, startTime }, ...].
     null = use the demo classes baked into script.js (see CLASSES there).
     Keep ids stable: they are part of every localStorage key. */
  classes: null,

  /* Optional weekly timetable used by the Lesson Log session picker:
     { "<classId>": { mon: [["14:30","15:00"]], ... }, ... }.
     null = use the demo timetable in script.js. */
  weeklySchedule: null,

  /* Class dance-break ladder: first goal, then every goal after a reset.
     The bar resets to 0 after each celebration and starts at 50 again the
     next day. */
  goal: {
    firstTarget: 50,
    nextTarget: 65,
    reward: "💃 Dance break",
  },

  /* Noise control (class discipline): the first "Too loud!" click each day
     is the class's one warning; every click after that adds penaltyPoints
     to the current dance-break goal. Winning the break pays the penalty
     off; a new day starts with a fresh warning. */
  noise: {
    penaltyPoints: 15,
  },

  /* All-time points needed to unlock a rare orb (per student, per class). */
  orbPoints: 700,

  /* All-time points needed to unlock a magical pet. */
  petPoints: 600,
};
