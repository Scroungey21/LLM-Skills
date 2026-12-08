---
name: irl-simulation-lab
description: Build a concrete, spec-faithful interactive simulation of a technical concept (networking, CPU/memory, storage, OS, databases, distributed systems, crypto) as one self-contained HTML lesson, so the learner sees how it works in real hardware and real APIs instead of in abstraction. Use for "simulate how X really works", "show me the physical layer", "walk one packet/request/write through the real system", or "IRON/MOTION".
---

# IRON/MOTION — Calm Reference Edition

Build one self-contained HTML lesson that follows **one concrete thing** (one packet, one write, one request, one byte) through the **real** system, with named ports, named APIs, real header bytes, real clocks and cited numbers. The learner should be able to point at the screen and say "the abstraction lives *there*."

`references/example-leaf-spine-fabric.html` is the quality bar: a 3D Leaf–Spine fabric plus metro optical core, following one TCP SYN through VXLAN EVPN to a 400ZR+ wavelength, with a failure path. Read `references/engine-map.md` before building; it maps the example's engine and lists its known defects. Do not copy those defects.

Never simplify the domain. Simplify the interface.

## When to use / not use

Use when the learner wants a faithful picture of how something works. Do not use for a quick definition, a cheat sheet, a quiz, or a decorative animation. If the person only wants an explanation, answer in prose.

## Choose the mode first

**Mode A — virtual ↔ physical.** The topic has a physical substrate (network, memory, storage, CPU, radio, optics). Show the physical substrate and the virtual abstraction side by side. No bit appears without the physical operation that produced it. Use the ladder for the domain in `references/substrate-ladders.md` (example: bit → voltage → transistor → clock edge → latch → byte → header field).

**Mode B — virtual-only.** The topic is software or protocol behavior (a distributed commit, an OAuth flow, a database transaction, a scheduler). Show real scenarios with named APIs, named components, exact payloads, callers, clocks, timestamps and wait states. **No arrow without a payload, a caller, a clock and a wait state.**

Mixed topics (a database commit that ends in an NVMe write) use Mode B for the software hops and switch to Mode A at the hardware boundary.

## Tone

Calm, precise, educational. Short declarative sentences. No jokes, banter, sass, emoji, exclamation marks, streaks, or confetti. Precision is the interesting part.

## Workflow

1. **Pin the scenario.** One concrete thing, one start, one end, one failure. Write it as a single sentence with real identifiers ("TCP SYN 10.10.1.23 → 10.10.1.47:443, Host-3 to a remote host over VXLAN"). Ask the person only if the scope would change what you build; otherwise pick the most standard realistic version and say which one.
2. **Build the facts ledger before any UI.** Research current specs (RFCs, IEEE, OIF, ITU-T, JEDEC, NVMe, vendor CLI/datasheets). Use web search/fetch when available. For each number record: value, REAL or SIM, source with section. Keep it as a table in a working file. If you cannot source a number, label it SIM or remove it.
3. **Derive, do not type.** Compute header bytes, lengths, offsets, checksums, hex, baud rates and delays in code from the ledger. Hand-typed hex is where the example went wrong (see engine-map.md). Add a build-time assertion for every derived value you display.
4. **Design the path.** 4–7 hops. Each hop is one data object with the fields in "Hop schema" below. Add one **failure path** of 3–4 hops that is shown, not described.
5. **Write the glossary.** Every technical term in any visible string gets an entry with the six reference sections. Write aliases and plural forms. Prefer fewer, accurate entries over many thin ones.
6. **Build the HTML** from the engine in `references/engine-map.md`: keep the engine sections, replace the domain data (faceplates or diagrams, hardware table, config, hex, path, geometry). Single file; CDN scripts only from `cdn.jsdelivr.net` or `cdnjs.cloudflare.com`; no build step.
7. **Audit.** Run `scripts/audit_lesson.py` (see Verification). Fix every FAIL. Decide on every WARN.
8. **Check the numbers by running code**, not by reading. Then deliver.

## Hop schema (Mode A and B)

Every hop carries: `title`, `short`, `device` (or component), `focusPort` (or API endpoint), `link`, `rxPort`/`rxMsg`, `txPort`/`txMsg`, `layer`, `summary` (what happens), `why` (why it matters), `refs`, `fidelity` (≥1 REAL line and ≥1 SIM line), `hex`/payload view, `phy`/substrate view, `check` (two options, one `explain`, one `review`).

Mode B adds, per hop, all of: `caller`, `callee`, `api` (named call with version, e.g. `POST /v1/charges`, `fsync(2)`, `NVMe Write 0x01`), `payload` (exact bytes or JSON), `clock` (monotonic, wall, Lamport, HLC; say which), `t_start`/`t_end`, and `wait` (what blocks, on what resource, how long, source of the number). A hop with an empty `wait` must say `none: runs to completion`.

## Visual rules

- No decorative particle systems. Show movement as explicit, inspectable states: active hop, ingress port, egress port, frame decode, payload, time, wait.
- Animate one meaningful state transition at a time (camera move to the device, ring on the active port). Nothing else moves.
- **Time lane (required, the example lacks it).** Add a timeline strip under the scene: one lane per component, a time axis in real units, and **explicit empty blocks** for propagation delay, queueing, timeouts, retries, convergence, fsync waits and stalls. A wait is a labeled hatched block with its duration and cause. Failures are red blocks on the same axis.
- **Substrate panel (required for Mode A).** The PHY/substrate tab draws the ladder for the current hop, not a single abstract wave. Every bit shown names the physical operation that produced it.
- Quiet mode on by default. It hides scenery and idle labels, never technical detail.

## Interface rules (ADHD / focus)

- State lives on screen: breadcrumb, current step, **exactly one** primary next action, progress.
- Re-entry is free and instant: jump 1–9, previous/next, replay, pause, overview, quiet. No penalty, no decaying streak, no timers on the learner.
- A student who zoned out must re-enter in under 3 seconds from the rail alone.
- Immediate neutral feedback within one interaction. A wrong answer says "Review: …" and points to the tab that shows the answer. Progress is never lost.
- Short summary blocks, on-demand depth (tabs), stable layout (the panel never moves).
- Highlight NEXT only after the current check is complete.

## Reference rule (hover and pin)

Every technical term is a dotted-underlined span. Hover opens a compact reference card. Click pins the full card. Esc closes. Cards contain, in this order: **Summary | What it is useful for | In this lab/scenario | Need to know | References | Related terms**, with a REAL / SIM / ANALOGY chip.

- REAL: traceable to a standard, datasheet, CLI or measured behavior.
- SIM: simplified or modeled for clarity; say what was simplified.
- ANALOGY: a comparison. An analogy never states a number or pretends to be a mechanism. Label it and keep it out of the main frame path.

Related terms in cards are themselves hoverable. 3D world labels and tooltips are hoverable too.

## Standards to honor

Cognitive Load Theory (cut extraneous load, keep accurate detail opt-in). Mayer: signaling, contiguity, coherence, segmenting, pre-training. UDL: many ways to inspect, pause, re-enter, search. Predict–Observe–Explain plus retrieval practice: one short two-option check per hop. Hick's law: one obvious next action. Fidelity Contract: cite RFC, IEEE, OIF, ITU-T, JEDEC, vendor CLI and datasheets; label simplifications.

## Verification

Run the script from the skill folder. It uses a headless Chromium via Playwright and checks the engine contract.

```
python3 -I scripts/audit_lesson.py LESSON.html [--three-dir DIR] [--shots DIR]
```

If the sandbox cannot reach `cdn.jsdelivr.net`, run `npm i three@0.128.0` in a scratch folder and pass that folder as `--three-dir`.

It checks: console errors; engine ids; glossary fields and dangling related terms; hop fields; a REAL and a SIM line on every hop; a failure path; a next action on every hop; technical-looking tokens that are not hoverable; hover card sections; click-to-pin; Esc; particle and confetti constructs. A clean run is necessary, not sufficient.

Then do these by hand, with code where numbers are involved:

[ ] Can a student who zoned out re-enter in under 3 seconds?
[ ] Is there exactly one obvious next action?
[ ] Can every mentioned technical term be hovered or opened as a reference block?
[ ] Is every number traceable to a spec, datasheet, CLI, or clearly labeled SIM?
[ ] Can the student physically point to where the abstraction lives?
[ ] Is the failure case shown, not merely described?
[ ] Is the tone calm and low-noise?
[ ] Are particles, confetti and sass absent unless explicitly requested?
[ ] Do derived values agree with each other (lengths, addresses, subnet peers, lane rates, wavelengths)?
[ ] Does every hop with a wait show it as an explicit empty block on the time lane?

## Delivery

Deliver one self-contained `.html`. In an environment with artifacts, publish it as an artifact so the person can keep and share it. Say in one or two sentences what scenario it follows, which parts are SIM, and any numbers you could not source.
