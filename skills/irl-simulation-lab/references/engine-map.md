# Engine map of `example-leaf-spine-fabric.html`

Read this before building. It says what to keep, what to replace, what the example gets wrong, and what the brief requires that the example lacks. Line numbers are approximate (file is 2261 lines).

## 1. What to keep and what to replace

| Section | Lines | Keep / replace |
|---|---|---|
| 0 Scene (three.js r128, OrbitControls, CSS2DRenderer) | 180–214 | Keep. Drop 3D entirely if the topic has no spatial layout; a 2D SVG/canvas scene is fine. Keep the DOM panels either way. |
| 1 Glossary + reference-card system (`g()`, `decorate`, `refBlock`, hover/pin) | 216–561 | **Keep the code, replace the data** (lines 228–430). |
| 2 Textured faceplates | 563–677 | Replace. Draw the real front panel / board / wire diagram of the new domain on canvas. Real port names and labels. |
| 3 `CFG`, `HW`, `CITE`, `HEX`, `PATHS` | 679–926 | Replace. This is the lesson content. |
| 4 Geometry (devices, wireframe boundaries, links, active ring) | 928–1093 | Replace positions and devices; keep `addDevice`, `link`, `wire`, `label`, active ring + anchored caption. |
| 4b Coverage extension (aliases, rebuilt regex, tagged `refBlock`) | 1095–1358 | Keep the mechanism. Rebuild `TERM_KEYS`/regex after all glossary entries exist. |
| 5–6 State and helpers | 1360–1482 | Keep. |
| 7 Focus / active hop | 1484–1538 | Keep. |
| 8 Render tabs (summary, ports, frame, hex, phy, config, glossary) | 1540–1756 | Keep structure. Rename tabs to the domain (`payload`, `wire`, `substrate`) if needed; keep Summary first. |
| 9–10e UI state, rail, mission strip, checks, per-path progress, replay, overview, quiet, next-action highlight | 1764–2071 | Keep. |
| 11 Raycast hover tooltip and click selection | 2073–2125 | Keep. |
| 12–14 Events, loop, init | 2127–2259 | Keep. Keyboard map: 1–9 jump, ←/→, Space, R, Q, G, ?, Esc. |

## 2. Engine contract (the audit script depends on this)

- DOM ids: `#guide #guideText #rail #crumb #next #progressLine #tools #path #ins #ins-t #ins-s #tabs #body #mission #dock #play #prev #nextHop #replay #quiet #quietTop #tip #refcard`.
- Classes: `.term` (with `data-g` = glossary key), `.tab` (with `data-t`), `.node`, `.chip r|s|a`.
- Globals: `GLOSSARY` (object), `PATHS` (object of arrays; keys `normal` and a key starting `failure`), `currentPath()`.
- Functions replaced by later definitions (`decorate`, `refBlock`, `decorateAll`, `rail`) must be reassigned **after** the originals exist and before first `refresh()`.

## 3. Data shapes

Glossary entry, built with `g(title, kind, summary, useful, lab, refs, see, detail)`:

```
"VNI": g("VNI","VXLAN Network Identifier",
  "A VNI is a 24-bit identifier that selects the VXLAN segment.",          // Summary
  "It plays the overlay role similar to a VLAN ID, at larger scale.",      // What it is useful for
  "VNI 10200 represents tenant VLAN 120.",                                 // In this lab
  "RFC 7348",                                                              // References (string or array)
  ["VNI 10200","VLAN","VXLAN header"],                                     // Related terms (must exist)
  "optional extra Need-to-know text")
```

Rules: add aliases for every spelling that appears in UI strings (case-insensitive match; longest key wins). Every `see` key must exist. The tag chip is REAL unless the entry is lab-specific (`Lab value`, `Lab simplification`).

Hop (`PATHS.normal[i]`): `title, short, device, focusPort, link, [linkColor], rxPort, rxMsg, txPort, txMsg, layer, summary, why, refs[], fidelity[[REAL|SIM|ANALOGY, text]...], hex, phy, check{q, options[2], answer, explain, review}`.

`HEX[name]`: `{title, note, lines[]}` with alternating byte row and annotation row. `CITE[name]`: one-line citation string reused across hops. `HW[type]`: `{sku, note, ports[[name, optic, neighbor, state]]}`. `CFG[type]`: HTML string of real CLI/config lines with comments.

## 4. Behaviors worth preserving

- Selection mismatch: if the selected device or port is not the active hop, FRAME/HEX/PHY/check show a "Selection notice" with a **Go to active hop** button. The check is only answerable on the active hop.
- Per-path progress sets, so switching normal ↔ failure never loses completed checks.
- Wrong answer gives "Review: …" plus a pointer to a tab; the learner can answer again. Never a score.
- NEXT is highlighted only after the check is complete.
- Quiet mode (default on) hides scenery and idle labels; wireframe boundaries and all technical tabs stay.
- Hover tooltip on 3D ports is itself hoverable (its terms open reference cards).
- Glossary tab: searchable, first 50 matches, same cards as hover.

## 5. Known defects in the example (fix, do not inherit)

Checked by arithmetic on the file. Each is a Fidelity Contract violation or an internal inconsistency.

1. **Outer IPv4 total length is wrong.** HEX `outer` shows `05 fe` (1534). With inner IP total `05 dc` (1500), outer = 1500 + 14 (inner Ethernet) + 8 (VXLAN) + 8 (UDP) + 20 (outer IP) = **1550 = 0x060E**.
2. **Inner TTL changes in the outer view.** The access frame has inner TTL `40`; the outer view shows inner TTL `3f` while its own note says the inner frame is unchanged and TTL is decremented on the outer header only. Inner stays `40`.
3. **A SYN with total length 1500.** A bare SYN is 40–60 bytes of IP (20 + 20 to 40 with options). The 1500 is labeled only as a placeholder; label it SIM explicitly or use a real SYN length and recompute everything downstream.
4. **BGP addressing does not match the links.** Leaf Eth1/49 is `10.255.0.1/31`, so its peer is `10.255.0.0` (Spine Et1/3). The Leaf config peers with `10.255.0.11` and `10.255.0.13`, which are not on any configured /31. The Spine peers with the Leaf loopback `10.255.1.3`.
5. **Mixed iBGP/eBGP semantics.** Leaf is AS 65001 and Spine is AS 65000 (eBGP), yet the Spine config uses `route-reflector-client` and the glossary says the Spines are route reflectors. Route reflection is iBGP. Pick one design: iBGP with one AS and Spines as route reflectors, or eBGP with per-leaf ASNs and no route reflector. Then make config, glossary, HEX and fidelity lines agree.
6. **The substrate ladder stops at the NRZ voltage rail.** The brief says no bit appears without the physical operation that produced it (voltage, transistor, clock edge, latch). The glossary admits the lab does not draw transistor level. Add the ladder panel (see `substrate-ladders.md`).
7. **No time axis.** 12 km of fiber (~5 µs/km, about 60 µs one way) and the 180 ms convergence value appear only as text. The brief requires waits, propagation delay and failures as explicit empty blocks. Add the time lane.
8. **Audit warnings on the shipped file** (run `scripts/audit_lesson.py`): about 30 UI tokens are not hoverable (for example `SID`, `RJ45`, `MSA`, `IHL`, `OTU/ODU`, `Host-3`, `ITU-T`). Add them or avoid them.

Values that do check out: VNI 10200 = 0x27D8, UDP 4789 = 0x12B5, TCP 443 = 0x01BB, 25.78125 GBd = 25 × 66/64, one UI = 38.8 ps, 1550.12 nm = 193.4 THz, 400ZR ≈ 59.84 GBd, DP-16QAM = 8 bits/symbol.

## 6. Extensions the brief requires that the example lacks

- **Time lane**: strip under the scene; lanes per component; real units; hatched empty blocks for waits, queues, propagation, timeouts; red blocks for failures. Highlights the active hop's interval. One animated transition at a time.
- **Substrate panel**: per-hop ladder from `substrate-ladders.md`, with the physical operation named at each rung and a REAL/SIM chip.
- **Mode B schema**: `caller, callee, api, payload, clock, t_start, t_end, wait` on every hop; an arrow is not drawn without all of them.
- **Derived values**: compute hex and lengths in code from a facts ledger and `console.assert` them at load.
- **Coverage lint**: run the audit script after every glossary change.
