# App screens: launchers, dashboards, settings, tool windows

A screen someone works in is judged on speed and trust, not on a hero. Everything in `floor.md` still holds. These rules differ from a marketing page.

## Structure
- **One shell, many screens.** A fixed navigation (left rail or top tabs, 5 to 7 destinations), a content area, and a status line. The same shell on every screen; only the content changes.
- **One primary action per screen,** in the same place each time. Dangerous actions (delete, reset, roll back) are secondary in style, named with a verb and the object, and ask for confirmation that says what will be lost and whether it can be undone.
- **Show state, not decoration.** Whatever the app is doing (checking, patched, out of date, running) is visible in words and a colour that is not the only carrier of meaning. Use the real number: "13 of 13 files match", not "all good".
- **Group by task,** not by data type. Related controls sit in one panel with a heading that names the task. Settings have a plain-language description and the current value beside the control.

## Density
- Pick the direction's density and hold it: dense tools 32 px rows and 13 to 14 px text; comfortable 40 to 44 px rows and 15 to 16 px text. Never mix.
- Tables for parallel facts; lists for items; cards only when each item has its own actions. No card inside a card.

## States every screen needs
Empty (what to do next, one action), loading (skeleton or progress with a real fraction), partial, error (what happened, what to try, where the log is), success, offline or unavailable, and "needs permission". Design them, do not leave them to defaults. A state you could not design is listed in the report as missing.

## Material and activity

For requested matte, translucent or playful desktop products, read [material and motion](material-motion.md). Keep data surfaces stable and use the expressive motion vocabulary at the stage where it adds feedback. An activity indicator is always accompanied by its status, progress if known, and a cancel, pause or retry affordance appropriate to the task. Keep hidden activity unanimated and retain a plain display option.

## Keyboard and input
- Every action reachable from the keyboard in a logical order, shortcuts shown next to the action, a visible focus ring, Escape closes any overlay and returns focus.
- Pointer targets at least 32 px; drag handles have a keyboard alternative.

## Feedback
- A click gets a response within 100 ms (pressed state), anything over 1 s shows progress, anything over 10 s shows what it is doing and offers cancel.
- Toasts for results of a completed action, never for errors that need a decision: those stay in place until handled.
- Logs and technical detail live one click away behind a labelled disclosure, never as the first thing a beginner sees.

## Game launchers specifically
- The game's own art leads (full-height backdrop or hero panel), one large Play control, the version and patch state beside it. Everything else is secondary.
- Mod and patch state is explicit: what is applied, what it changes on disk, how to undo it. Never imply the app owns the game.
- Show the player's own data (saves) as a thing that is protected: backed up, last backup time, restore.
