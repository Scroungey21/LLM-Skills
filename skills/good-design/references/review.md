# The critique round

Run it after `lint.py` is clean and you have the three screenshots (1440, 768, 390).

1. **Look at each screenshot whole, then in parts.** Write findings as measurements or named things: "primary button 36 px tall, floor says 44", "hero headline is 11 words", "two different grey texts on the same panel", "the status line wraps at 390". "Feels cramped" is not a finding.
2. **Walk the checklist:**
   - First screen: headline, one sentence, one action, the real thing visible, no scroll needed at 1280x800.
   - One idea per screen; nothing competes with the primary action.
   - Hierarchy: you can say what to look at first, second, third.
   - Consistency: one button style, one radius per level, one spacing scale, one icon set.
   - States: empty, loading, error and disabled exist where the screen can reach them.
   - Contrast and focus: tab through; the ring is always visible.
   - Real material: nothing invented, every stand-in named.
   - Direction: it still looks like the chosen direction and avoids that direction's "avoid" line.
3. **Fix in one batch,** shoot again, look again. Two rounds at most. Report what stays open and why.
4. **Hand off what you cannot judge** to the owner skill (accessibility to `better-accessibility`, type to `better-typography`, colour maths to `better-colors`, layout to `better-layout`, motion to `better-motion`, copy to `better-writing`).
5. **Do not report a pass you did not see.** If screenshots could not be taken, say the visual check is unverified.
