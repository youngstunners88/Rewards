# 2026-12-23 — Teacher accounts and corrected points

## Fake points removed
A developer test on 21 December ran against the live cloud copy and wrote 850 fake
points and a crown for one student in Top Stars 4B A. Sync copied them to other devices. The update removes
exactly those 850 points and that crown, and keeps everything really earned. It also
repairs the cloud copy, so an old device can't bring them back.

Test and local copies no longer sync the shared classroom.

## New
- Optional teacher accounts: Google, Microsoft/Outlook, Yahoo, GitHub.
- **✏ Fix points** in a student's details: see and correct each day.

## Fixed
- Corrections, removals and resets were undone by sync (it kept the higher number).
- Points given on two devices at once: only the larger award survived.
- Points given while a sync was downloading could be lost.
- A brand-new classroom wasn't saved to the cloud until the page was reloaded.
- Two tabs of the app could overwrite each other.
- Test-score points on most dates never showed in "today" or the calendar.
- Sad faces stayed on after the day they were given.
- A removed student kept their crown and pet locked.
- History opened on the wrong month when crossing from September to October or later.
- Names containing `<` or `&` broke the page.
- Restoring a backup could switch the device to another classroom.
- `lessonSummaryEndpoint: null` still sent lessons to the default service.
