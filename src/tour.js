/* tour.js — the ❓ Help button: a short guided tour + a list of every button.

   New teachers are offered the tour once, on their first empty classroom.
   They can skip it at any step, and replay it any time from ❓ Help.
   To change the wording, edit steps() and guide() below. Keep it short, plain
   and true: numbers are read from the live settings, never typed in.
   Loads last, so it can use the helpers in script.js. */
(function () {
  // "rewards." prefix = syncs with the classroom, so a second device won't ask again.
  const LS_SEEN = "rewards.tourSeen.v1";
  const CORE = window.RewardsCore;
  const el = CORE.el, button = CORE.button;

  function numbers() {
    const g = loadGoal();
    return {
      first: g.config.firstTarget, next: g.config.nextTarget, reward: g.reward,
      noise: g.noise.penaltyPoints, pet: PET_POINTS,
      orb: window.OrbVault.ORB_POINTS, crown: window.Crowns.CROWN_POINTS, island: window.Islands.ISLAND_POINTS,
    };
  }
  const hasOwnClassroom = () => window.RewardsTeacher.mode() === "own";

  /* ---------- Tour wording ----------
     `at` = what to highlight (CSS selector). No `at` = message in the middle. */
  function steps() {
    const n = numbers();
    const noStudents = !CORE.studentsForActiveClass().length;
    const card = ".student-card";
    return [
      { icon: "👋", title: "Welcome!", text: "Want a quick look around? It is short, and you can skip it at any time." },
      { icon: "🏫", title: "Your classes", at: "#class-picker", text: "Tap a tab to open that class. Each class has its own students and points." },
      { icon: "🧒", title: "Pick a student", at: card, text: "Tap a student's name to pick them. Tap again to unpick." },
      { icon: "🎭", title: "Picture and records", at: card, text: "Tap the picture to choose an avatar. Tap the 👁 to see that student's records." },
      { icon: "🕘", title: "Check in", at: card + ' [data-role="checkin-row"]', text: "Tap this when a student arrives. Coming early earns more points." },
      { icon: "⭐", title: "Give points", at: '[data-action^="+"]', text: "Pick a student first, then tap +1, +2, +3 or +5. There is no undo, so check the name." },
      { icon: "☹", title: "Sad face", at: '[data-action="sad"]', text: "A gentle warning for the student you picked. It takes no points away and clears the next day." },
      { icon: "🔊", title: "Too loud!", at: "#noise-btn", text: `For the whole class. The first tap each day is a warning. Each tap after that adds ${n.noise} points to the class goal.` },
      { icon: "🎯", title: "Class goal", at: ".goal-top, .goal-track, .goal-sub", text: `Everyone's points fill this bar. When it is full, the class wins: ${n.reward}. Tap ⚙ to change the goal or the prize.` },
      { icon: "🎁", title: "Big prizes", at: ".pet-race, .orb-race", text: `Students win a pet at ${n.pet} points, a rare orb at ${n.orb}, a crown at ${n.crown} and an island at ${n.island}. These use all-time points.` },
      { icon: "🏆", title: "Leaderboard", at: ".leaderboard-wrap", text: "See the top 5 students. Tap the button to switch between today and all-time." },
      { icon: "🧪", title: "Test scores", at: ".test-scores-wrap", text: "Tap + Add score and type a mark out of 20. The app works out the points." },
      { icon: "📝", title: "Lesson Log", at: "#lesson-log-btn", text: "Type what you taught or paste screenshots. The app writes a short summary you can save. Needs internet." },
      { icon: "📅", title: "History", at: "#calendar-btn", text: "Open the calendar and tap a day to see who earned points." },
      { icon: "⚙", title: "Settings", at: "#settings-btn", text: hasOwnClassroom()
        ? "Add students and classes, change the colours, save a backup, and find your classroom code."
        : "Add students, change the colours and save a backup." },
      { icon: "🎉", title: "You're ready!", at: "#help-btn", text: noStudents
        ? "Now add your first student. Tap ❓ Help any time to see this again."
        : "Tap ❓ Help any time to see this again or look up a button.", last: noStudents ? "Add a student" : "Done", addStudent: noStudents },
    ];
  }

  /* ---------- "What does each button do?" wording ---------- */
  function guide() {
    const n = numbers();
    const sections = [
      ["🚀 Start here", [
        ["1. Add students", "Tap ⚙ Settings, then Add student."],
        ["2. Choose avatars", "Tap the picture on a student's card."],
        ["3. Check in", "Tap 🕘 Check in as each student arrives."],
        ["4. Give points", "Tap a student, then tap +1, +2, +3 or +5."],
      ]],
      ["🧒 Student card", [
        ["Tap the name", "Picks the student. Tap again to unpick."],
        ["Tap the picture", "Choose or change the avatar. Each avatar can only be used by one student."],
        ["👁", "Opens the student's records, pet, crown, orb and island. You can also clear a sad face or remove the student here."],
        ["🕘 Check in", "Marks the student as here. 5 or more minutes early: 5 points. 4 minutes early: 3. On time: 2. More than 5 minutes late: 1."],
        ["Lv", "The student's level. It goes up every 100 points."],
      ]],
      ["⭐ Points and behaviour", [
        ["+1 +2 +3 +5", "Gives points to the student you picked. There is no undo."],
        ["☹ Sad face", "A gentle warning. No points are lost. It clears the next day."],
        ["🔊 Too loud!", `First tap each day: a warning. Each tap after that: the class goal goes up by ${n.noise}.`],
      ]],
      ["🎯 Class goal", [
        ["The bar", `Fills with everyone's points. The first goal each day is ${n.first}. After that, each goal is ${n.next}.`],
        ["🎉 Goal reached!", "Shows when the bar is full. Tap it to celebrate, then tap Done to start the next goal."],
        ["⚙ on the bar", "Change the goal or the prize, restart today's goals, or clear today's noise strikes."],
      ]],
      ["🎁 Pets, orbs, crowns and islands", [
        ["🐾 Pets", `At ${n.pet} all-time points, a student picks one pet. They cannot change it later.`],
        ["🔮 Orbs", `At ${n.orb} all-time points, a student reveals a surprise orb. In the orb case, students can swap orbs or hand one over.`],
        ["👑 Crowns", `At ${n.crown} all-time points, a student picks one crown. Tap 👁 on their card to find it.`],
        ["🏝 Islands", `At ${n.island} all-time points, a student chooses one island. Tap an island to look around first. A new build appears every 100 points. Tap the island on a student's card to visit it.`],
      ]],
      ["🏆 Scores", [
        ["Show all-time / Show today", "Switches the leaderboard."],
        ["+ Add score", "Pick a student and type a mark out of 20. Points are added for you."],
        ["Tap a name in Test Scores", "Shows that student's marks in big text. Tap ✕ to delete a mark."],
      ]],
      ["📝 Top buttons", [
        ["📝 Lesson Log", "Type notes or paste up to 3 screenshots, then tap Generate Summary. Tap Save to keep it. Needs internet."],
        ["📅 History", "A calendar of points. Tap a day to see who earned what."],
        ["⚙ Settings", "Students, backup and colours."],
        ["❓ Help", "Opens this page."],
      ]],
      ["⚙ Inside Settings", [
        ["Add student", "Adds a student to the class you have open."],
        ["⬇ Backup all data", "Saves a copy of everything to a file. Do this often."],
        ["⬆ Restore from backup", "Loads a saved file. It replaces what is on this device."],
        ["🎨 Look", "Changes the colours."],
        ["Reset all points", "Sets every student in the open class to 0 and clears their points history. You cannot undo this."],
        ["Reset to default class", "Does the same as Reset all points. Your students stay."],
      ]],
    ];
    if (hasOwnClassroom()) sections.push(["🔑 My classroom (in Settings)", [
      ["Classroom code", "Opens your classroom on another device. Write it down and keep it private."],
      ["📋 Copy code", "Copies your code so you can save it somewhere safe."],
      ["➕ Add class", "Makes a new class tab. The start time is used for check-in points."],
      ["✏ Rename class", "Changes the name or start time of the open class."],
      ["🗑 Remove class", "Removes the open class's tab. Its points stay saved."],
      ["Switch classroom", "Shows a different classroom on this device. Save your own code first."],
    ]]);
    return sections;
  }

  function openHelp() {
    CORE.closeModal();
    const back = el("div", "modal-backdrop");
    const modal = el("div", "modal modal-wide help-modal");
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-label", "Help");
    modal.appendChild(el("h2", null, "❓ Help"));
    const start = button("▶ Take the tour", "btn btn-primary", () => { CORE.closeModal(); startTour(); });
    modal.appendChild(start);
    modal.appendChild(el("p", "help", "Or tap a heading to see what each button does."));
    guide().forEach(([title, items], i) => {
      const box = el("details", "help-section");
      box.open = i === 0;
      box.appendChild(el("summary", null, title));
      const list = el("dl");
      items.forEach(([name, what]) => { list.appendChild(el("dt", null, name)); list.appendChild(el("dd", null, what)); });
      box.appendChild(list);
      modal.appendChild(box);
    });
    const row = el("div", "row");
    row.appendChild(button("Close", "btn btn-settings", CORE.closeModal));
    modal.appendChild(row);
    back.appendChild(modal);
    back.addEventListener("click", (e) => { if (e.target === back) CORE.closeModal(); });
    document.body.appendChild(back);
    start.focus();
  }

  /* ---------- Sample card ----------
     A new class is empty, so there is no card to point at. Show a pretend one
     during the tour. It only exists on screen and is never saved. */
  function showSampleCard() {
    const grid = document.getElementById("student-grid");
    if (grid.querySelector(".student-card")) return;
    grid.innerHTML = `
      <div class="student-card tour-sample">
        <span class="card-view-btn">👁</span>
        <div class="avatar-frame avatar-frame-empty"><span class="avatar avatar-placeholder">🎭<br><small>Pick avatar</small></span></div>
        <span class="name">Sample student</span>
        <span class="points"><span class="day-points">0</span> <span class="day-points-label">today</span></span>
        <span class="checkin-row" data-role="checkin-row"><span class="btn-checkin">🕘 Check in</span></span>
      </div>`;
  }

  /* ---------- Tour ---------- */
  let endCurrent = null;

  function startTour() {
    if (endCurrent) return;
    const list = steps();
    const returnFocus = document.activeElement;
    let at = 0;

    const root = el("div", "tour");
    const hole = el("div", "tour-hole");
    const box = el("div", "tour-box");
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-labelledby", "tour-title");
    box.setAttribute("aria-describedby", "tour-text");
    const count = el("div", "tour-count");
    const title = el("h2"); title.id = "tour-title";
    const text = el("p"); text.id = "tour-text";
    const row = el("div", "tour-buttons");
    const skip = button("Skip", "btn btn-ghost btn-sm", end);
    const prev = button("Back", "btn btn-settings btn-sm", () => go(at - 1));
    const next = button("Next", "btn btn-primary btn-sm", () => {
      if (at < list.length - 1) { go(at + 1); return; }
      const addStudent = list[at].addStudent;
      end();
      if (addStudent) openAddStudent();
    });
    row.append(skip, prev, next);
    box.append(count, title, text, row);
    root.append(hole, box);

    function targetRect(sel) {
      const rects = Array.from(document.querySelectorAll(sel))
        .filter(n => !root.contains(n)).map(n => n.getBoundingClientRect());
      if (!rects.length) return null;
      // A student card selector matches the whole class: point at the first one.
      const use = sel.startsWith(".student-card") ? rects.slice(0, 1) : rects;
      const left = Math.min(...use.map(r => r.left)), top = Math.min(...use.map(r => r.top));
      return { left, top, right: Math.max(...use.map(r => r.right)), bottom: Math.max(...use.map(r => r.bottom)) };
    }

    function place() {
      const sel = list[at].at;
      const r = sel ? targetRect(sel) : null;
      const vw = document.documentElement.clientWidth, vh = window.innerHeight;
      const w = box.offsetWidth, h = box.offsetHeight, gap = 14, edge = 10;
      root.classList.toggle("tour-centered", !r);
      if (!r) {
        box.style.left = `${(vw - w) / 2}px`;
        box.style.top = `${Math.max(edge, (vh - h) / 2)}px`;
        return;
      }
      const pad = 6;
      hole.style.left = `${r.left - pad}px`;
      hole.style.top = `${r.top - pad}px`;
      hole.style.width = `${r.right - r.left + pad * 2}px`;
      hole.style.height = `${r.bottom - r.top + pad * 2}px`;
      const clamp = (v, max) => Math.max(edge, Math.min(v, max - edge));
      box.style.left = `${clamp((r.left + r.right) / 2 - w / 2, vw - w)}px`;
      // Below the target if it fits, else above, else pinned to the bottom.
      const below = r.bottom + gap, above = r.top - gap - h;
      box.style.top = `${below + h <= vh - edge ? below : above >= edge ? above : vh - h - edge}px`;
    }

    function go(i) {
      at = Math.max(0, Math.min(i, list.length - 1));
      const s = list[at];
      count.textContent = `${at + 1} of ${list.length}`;
      title.textContent = `${s.icon} ${s.title}`;
      text.textContent = s.text;
      prev.hidden = at === 0;
      skip.hidden = at === list.length - 1;
      next.textContent = s.last || (at === 0 ? "Show me" : "Next");
      showSampleCard();
      const first = s.at && document.querySelector(s.at);
      if (first) first.scrollIntoView({ block: "center" });
      place();
      next.focus({ preventScroll: true });
    }

    function onKey(e) {
      if (e.key === "Escape") { e.preventDefault(); end(); }
      else if (e.key === "ArrowRight" && at < list.length - 1) go(at + 1);
      else if (e.key === "ArrowLeft") go(at - 1);
      else if (e.key === "Tab") {        // keep keyboard focus inside the tour
        const stops = [skip, prev, next].filter(b => !b.hidden);
        const here = stops.indexOf(document.activeElement);
        e.preventDefault();
        stops[(here + (e.shiftKey ? -1 : 1) + stops.length) % stops.length].focus();
      }
    }

    function end() {
      localStorage.setItem(LS_SEEN, "1");
      document.removeEventListener("keydown", onKey);
      window.removeEventListener("resize", place);
      window.removeEventListener("scroll", place);
      root.remove();
      endCurrent = null;
      CORE.render();                     // clears the sample card
      window.scrollTo(0, 0);
      if (returnFocus && returnFocus.isConnected) returnFocus.focus();
    }
    endCurrent = end;

    document.addEventListener("keydown", onKey);
    window.addEventListener("resize", place);
    window.addEventListener("scroll", place, { passive: true });
    document.body.appendChild(root);
    go(0);
  }

  /* Only a brand-new classroom gets the tour by itself: not existing teachers,
     and not someone opening their classroom on a second device with a code. */
  function isNewTeacher() {
    if (!hasOwnClassroom() || localStorage.getItem(LS_SEEN)) return false;
    let profile = null;
    try { profile = JSON.parse(localStorage.getItem(window.RewardsTeacher.profileKey)); } catch { /* treat as new */ }
    return !(profile && profile.joined) && !allStudentsRaw().length;
  }

  document.getElementById("help-btn").addEventListener("click", openHelp);
  window.RewardsTour = { start: startTour, openHelp };
  if (isNewTeacher()) startTour();
})();
