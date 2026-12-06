# Subject natures

A subject's nature decides what "practice" and "verification" mean. Find the nature (or natures) in research step R1 (`research-workflow.md`), then apply its profile on top of `design-rules.md`. The rule ids in brackets point to that file.

Each profile has the same fields:
- **Loop**: the practice loop.
- **Verify**: the verification instruments.
- **Figures**: the typical figures.
- **Debug**: the typical debugging moments.
- **Anti-copy**: the devices that fit.
- **Safety**: safety and isolation needs.
- **Env**: the environment.
- **Pitfalls**: problems specific to this nature.
- **A TP is**: what one TP means for this nature.
- **Look**: the page's look (PAGE-7): the theme preset of `md2html.py`, where the palette and type come from, the tone, and what the hero and the concept strip show.

---

## 1. Programming languages (C, Java, C#, Python ...)
- **Loop:** predict → code → compile → run → compare with the expected output → read the error → fix.
- **Verify:**
  - compiler and warnings as errors;
  - the exact expected console output;
  - unit tests with exit codes;
  - scripted input (pipe `abc` in to check robustness);
  - static greps for banned patterns.
- **Figures:** memory or box-and-arrow states (before and after each operation); the trace table (numbered lines, one column per variable); an IDE screenshot only for setup and the debugger.
- **Debug:**
  - a broken file with its real compiler message ("which line, why");
  - a planted runtime fault: null dereference, off-by-one, uninitialised variable, integer overflow, integer division;
  - a debugger session on a seeded bug;
  - the language-version trap (feature unavailable for the target version).
- **Anti-copy:** constants derived from the learner seed; output that includes the seed; near-pair prediction questions; variants that change a constraint (in place, one pass, no library).
- **Safety:** none physical; do not run code downloaded from unknown sources.
- **Env:**
  - pin the compiler/SDK and the language version;
  - SDK ≠ runtime;
  - a setup gate with the version command and its expected output;
  - one project layout for the whole series (library + app + tests).
- **Pitfalls:**
  - expected output dropped after TP 1;
  - errors never shown as material;
  - an annex whose types reveal the answer;
  - thresholds that differ between methods;
  - consoles that break accented text;
  - tutorials for older language versions.
- **A TP is:** one new concept in a fixed frame (entities + container + test), with a solved old task re-posed in the new notation, ending in a free task and a key that has been run.
- **Look:** technical, preset `lab` with the editor's code colours; calm and exact. Hero: the finished program's real output. Concept strip: memory or box-and-arrow states. Each step ends on its exact "you should see" line.

## 2. Frameworks and app development (web back-end, enterprise Java, mobile, front-end)
- **Loop:** configure the build → reach "empty but running" → add one layer → test that layer alone → connect it → observe the runtime evidence (log, status code, network panel).
- **Verify:** HTTP status codes and bodies (scripted `curl`, integration tests); log lines; browser DevTools; an imposed contract compiled against a test; a database check after each write; the target page plus 3–5 measurable constraints (VERIFY-10).
- **Figures:**
  - tool-state screenshots (server panel running, run configuration);
  - drawings of hidden state (two objects where one was expected, an object as a copy of rows);
  - the expected page with the URL bar showing;
  - before/after pairs.
- **Debug:**
  - one-fault-at-a-time breakages with an *apply / observe / explain / undo* table, diagnosed from the log, not the browser;
  - a bug that is in no single class but in how the objects connect;
  - "it works, then the data vanishes";
  - the framework version trap (namespace or package renames).
- **Anti-copy:** per-learner seed data and domain; identity in page titles or log prefixes; explain-back on the learner's own code; imposed signatures (they defeat a copied design).
- **Safety:** local, seeded back-ends only; no real credentials; hash passwords and discuss clear-text ones; secrets kept out of Git (SAFE-7).
- **Env:** a pinned build file ("do not upgrade"); a failure table next to each setup step; reuse setup by its delta; a published baseline when labs chain.
- **Pitfalls:**
  - lectures that describe a lab that does not exist;
  - version pins that differ between labs;
  - obsolete techniques taught as skills;
  - deliverables defined only in an LMS page;
  - traps announced instead of met.
- **A TP is:** one layer or feature added to a running app that grows across the series, verified by status codes, logs and data state.
- **Look:** technical, preset `lab` tinted with the framework's brand colour; calm. Hero: the running page or a status-code exchange. Concept strip: a layer and request-flow map.

## 3. Game engines (Unity, Godot ...)
- **Loop:** script → run a scene → observe (in play and in logs) → assert with scripted input → tune.
- **Verify:**
  - headless or batch runs (`--headless`, `-batchmode -runTests`) with exit codes;
  - scripted input plus frame-exact asserts;
  - checks on scene and asset text files (node types, settings);
  - frame captures by script where the engine supports them;
  - a check script printing PASS/FAIL.
- **Figures:** editor states that no script can query (Inspector values, Animator graph, signal dialog), named precisely; rendered frames for visual results.
- **Debug:**
  - a seeded-bug project (unassigned reference, wrong layer mask, update loop vs physics loop, missing scene in build, legacy input API);
  - an "old-engine trap" box per TP with the wrong snippet and its fix (DEBUG-9);
  - frame-rate dependence (same position at 30 and 120 fps).
- **Anti-copy:** seed-derived level layouts or tuning values; the learner's name in the HUD and the build; explain-back on one script.
- **Safety:** scripts in third-party projects and add-ons run in the editor (SAFE-8); eye and wrist breaks.
- **Env:**
  - pin the exact engine build and the packages it ships;
  - prefer the engine's text formats for version control;
  - run the first import before any scripted check;
  - pin the renderer, so screenshots match across machines.
- **Pitfalls:**
  - most video tutorials target a previous major version;
  - defaults change between minor versions;
  - headless runs cannot judge visuals or "feel": mark those steps as eye-only and give them a rubric.
- **A TP is:** one mechanic in a small playable scene, with an automated behaviour test and one human-judged item.
- **Look:** creative tool, preset `studio` in the editor's own greys and accent, its UI font through the system stack; encouraging, like a game-dev tutorial. Hero: the playable scene. Concept strip: node or signal sketches. Real annotated editor screenshots.

## 4. Algorithmics and data structures (complexity made measurable)
- **Loop:** trace on paper → predict cost → implement → measure → plot over the theory → explain the gap.
- **Verify:**
  - operation counters;
  - timing with a protocol (MEASURE-2);
  - the ratio t(2n)/t(n);
  - a fixed reference graph or input whose expected result is printed step by step;
  - tests per operation (input, expected structure, output).
- **Figures:** box-and-arrow states after each operation; tree/heap as tree plus array; step panels of a traversal; time-vs-n plots on log axes with the theory curve laid over them.
- **Debug:** a missing null check, an unfreed allocation, an off-by-one past the array, an uninitialised pointer, each given with its symptom; latent defects in the given skeletons, labelled (DEBUG-8).
- **Anti-copy:** a per-learner graph, weights or sizes; machine-specific curves with a "machine" line; variants by constraint (in place, one pass).
- **Safety:** none.
- **Env:** pinned compiler and build flags; a timer and its resolution stated.
- **Pitfalls:**
  - a theory curve that contradicts the taught complexity;
  - test sizes too small to time;
  - a jump from operation counting to recurrences with no bridge (STEP-5);
  - a structure TP with no I/O example.
- **A TP is:** a paper TD item implemented, measured and compared with its prediction.
- **Look:** technical, preset `lab`; exact. Hero: the structure drawn after the last operation. Concept strip: box-and-arrow states and a cost curve.

## 5. Parallel and high-performance programming
- **Loop:** sequential baseline → parallelise one part → check correctness against the baseline → measure speedup and efficiency → explain the overhead.
- **Verify:** results that are a known constant by construction; a launch error check enabled by default; a T/S/E table; a speedup plot.
- **Figures:** decomposition and mapping diagrams; communication timelines; a speedup-vs-P plot with the ideal line.
- **Debug:** a real deadlock (both sides send first), a real race (a total that changes every run), a launch over a hardware limit (predicted first), then the fix (DEBUG-10).
- **Anti-copy:** a machine line plus the learner's own measurements; per-learner problem sizes.
- **Safety:** shared servers need quotas; oversubscribing a laptop distorts the results.
- **Env:** state the hardware needed and give a fallback (CPU-only variant, hosted runtime); give one timer and one unit; decide whether GPU time counts memory copies.
- **Pitfalls:** speedup defined first inside an assessment; inputs that do not make the time grow; a report template from another course.
- **A TP is:** one parallel pattern applied to a known kernel, with correctness checked against the baseline and scaling measured.
- **Look:** technical, preset `lab`; exact. Hero: the speedup plot. Concept strip: decomposition and communication diagrams.

## 6. Databases and query languages (relational and NoSQL)
- **Loop:** model on paper → load known data → query → compare with the expected rows and counts → explain (plan, trace) → contrast with the other model.
- **Verify:**
  - an expected-outcome column next to every query (counts, ids, affected-row counts);
  - count checks after each load;
  - query plans (`EXPLAIN`, execution stats) before and after an index;
  - before/after reads around triggers;
  - two-session experiments for isolation.
- **Figures:** ER or data-model diagrams (half-built first, with a numbered rule table); graph drawings for graph databases; expected plan output as text.
- **Debug:** an assigned rejected query ("copy the error, state the rule"); silent wrong answers ("matched 0, no error"; type filters matching arrays); a foreign-key violation on delete; an engine dialect trap.
- **Anti-copy:** a per-learner generated dataset (seeded generator), personal documents, own counts quoted in the answers.
- **Safety:** local or containerised servers; no production data; credentials not printed.
- **Env:**
  - name the engine, version and client on page 1;
  - per-OS install branches, with containers as the fallback;
  - one container or network name reused across TPs;
  - data shipped as a deterministic generator or a versioned bundle, with its encoding.
- **Pitfalls:**
  - data too small to tell answers apart;
  - leftover state from an earlier TP;
  - two dialects in one course;
  - truncated `COPY`/import lines;
  - concurrency only on paper;
  - indexing never measured.
- **A TP is:** one construct (or one data-model family) on one shared domain, with exact expected results and one measured performance step.
- **Look:** technical, preset `lab` with the shell's colours for query output; exact. Hero: the data model with its result rows. Concept strip: entity and dependency map.

## 7. Mathematics: proof and computation
- **Loop:** compute small cases → observe → conjecture → prove → check the proof's claim numerically → write the result in exam form.
- **Verify:** the target is stated in the question; two methods agree; numeric evidence against a proved bound; a symbolic or numeric tool as referee; a counterexample checked by substitution.
- **Figures:** only where the object is a picture (domain, relation, cobweb, level set, a transformed grid); one idea per plot.
- **Debug:** true/false items, each settled by a counterexample; traps that flip at a special value; path-dependent limits found from a plot; automatic counterexample search before the proof (DEBUG-6).
- **Anti-copy:** per-learner constants (matrix entries, starting values, numbers for Euclid); proofs that must use the learner's own values.
- **Safety:** none.
- **Env:** pencil and paper first; one numeric or CAS tool, pinned, used to check the work, not to do it.
- **Pitfalls:**
  - the machine replacing the proof;
  - topics taught with no exercise;
  - corrections that skip steps ("see the lesson");
  - no common errors listed;
  - exams that test untrained items.
- **A TP is:** a "show that ... hence ..." ladder with one numerical rung added, and a final paper-only transfer item (ALIGN-4).
- **Look:** technical, preset `atelier` (paper); patient. Hero: the key figure or the statement to prove. Concept strip: small worked pictures (domain, cobweb, level set).

## 8. Applied optimisation and numerical methods
- **Loop:** model (variables, objective, constraints) → solve by hand on a small case → encode → solve with the tool → match the optimum → perturb → interpret.
- **Verify:**
  - the hand optimum equals the tool optimum;
  - a library function as referee for the learner's own algorithm;
  - iteration counts at two tolerances against an analytic prediction;
  - a fixed indicator table whose first rows were done by hand.
- **Figures:** feasible region and iso-lines; convergence plots (gradient norm vs iteration, log scale); solver dialogs (one decision per screenshot, with the reference value).
- **Debug:** a step size that diverges or oscillates, predicted from eigenvalues (DEBUG-7); an infeasible or unbounded model; an inconsistent data instance to detect; "could the sensitivity report have predicted this?".
- **Anti-copy:** a per-learner instance or starting point; a screenshot of the learner's own solver report after a perturbation.
- **Safety:** none.
- **Env:** pin the solver, spreadsheet or library versions (GUI menus differ across versions); ship the instance files.
- **Pitfalls:** missing expected optima; a solution bundled with the statement; tool work never assessed; divergence plotted but never questioned.
- **A TP is:** one method on a fixed benchmark family, compared with the previous method on the same table.
- **Look:** technical, preset `lab`; exact. Hero: the feasible region with the optimum marked. Concept strip: model parts (variables, objective, constraints) as one map.

## 9. Statistics
- **Loop:** state the question → check the conditions → compute or simulate → read the graph → conclude in context → state what the result does not mean.
- **Verify:** simulation against the analytic value; the conditions checklist before computing; reproducing a published figure from raw rows; coverage counted across many seeds.
- **Figures:** histograms with counts on the bars, boxplots with reference lines, sampling distributions, residual plots.
- **Debug:** a misread interval or p-value as a planted misconception; a fixed seed against "run it several times"; an outlier that flips the conclusion.
- **Anti-copy:** each learner draws their own sample (seeded by the learner); conclusions quote their own interval.
- **Safety:** privacy of any real data; anonymise.
- **Env:** one language for the labs and the assessed code; data shipped with its expected first rows.
- **Pitfalls:** labs in one tool and exams in another; no interpretation rubric; wrong published solutions; seed traps left unexplained.
- **A TP is:** one inference or description method applied to a real dataset, with a context sentence graded by its key.
- **Look:** technical, preset `lab`; careful. Hero: the dataset's key plot. Concept strip: sampling distribution and conditions as drawn cards.

## 10. Physics and signals
- **Loop:** predict (model) → measure or simulate → compare with uncertainty → explain the gap → refine the model (MEASURE-5).
- **Verify:**
  - a tolerance and a sanity bound on every number (v < c, α > 0, plausible ranges);
  - the same quantity by several methods;
  - a tool (circuit or ray simulator, MATLAB/Python) as a check of the hand model;
  - time and frequency views agreeing.
- **Figures:** the diagram is the data (circuit, free-body, ray, field geometry) with the conventions printed on it; result plots (step response, Bode, |V(x)|); linearisation plots whose slope gives the constant.
- **Debug:** a test parameter far from where the effect shows (the plot shows nothing); a sampling period too long (aliasing); a reversed polarity; a wrong power of ten caught by a bound.
- **Anti-copy:** per-learner component values or angles; the learner's own measured data.
- **Safety:** bench rules if hardware is used (see section 11); lasers and mains never without supervision.
- **Env:** name the tool and its functions, with one worked example plot each; check that the toolbox is present before relying on it.
- **Pitfalls:**
  - model-only material with no measurement;
  - one-word "discuss" prompts;
  - test values on the wrong scale;
  - no estimate before computing;
  - unverified AI-made keys.
- **A TP is:** one measurable claim, predicted, measured (real or simulated) and compared within a stated tolerance.
- **Look:** technical, preset `lab`; exact. Hero: the setup diagram with conventions printed on it. Concept strip: model → measure → compare loop.

## 11. Electronics, embedded and IoT
- **Loop:** schematic → part identification → wiring → wiring gate → power → verify each link with a known-good tool → code against it → observe the physical behaviour.
- **Verify:**
  - exact replies from a known-good tool (terminal, network view, debug pane);
  - the serial transcript;
  - LED or timing behaviour described in time;
  - multimeter readings with tolerances;
  - waveform screenshots;
  - truth tables and chronograms from a simulator.
- **Figures:**
  - a schematic plus a photo of the real part with pins labelled;
  - a blank breadboard connectivity drawing;
  - a pinout;
  - a photo of the finished assembly (add one: the material never had it);
  - the datasheet page attached.
- **Debug:** a staircase where each requirement breaks the previous code; contact bounce; an integer too small for a timestamp; a print inside an interrupt; an input-only pin; level mismatches; a simulator run that hides a wiring fault.
- **Anti-copy:** a per-learner device name, topic prefix or GUID; measured values of their own parts; a photo with the name card in frame.
- **Safety:** a safety box on page 1; no mains; power off while wiring; SAFE-2 wiring gate (photo + checklist + multimeter); series resistors; level shifting; flyback diodes; never drive motors from a pin.
- **Env:**
  - pinned toolchain and board package;
  - simulator vs real chosen on purpose (ENV-7) with time scaling stated;
  - an at-home substitute list;
  - a "known-good bring-up" step per peripheral.
- **Pitfalls:** statements never run on the target; no pass condition or tolerance; credentials printed; integration labs dropped.
- **A TP is:** one new peripheral or link brought up, verified physically, and added to a system that grows across the series.
- **Look:** technical with a bench feel, preset `lab`; careful. Hero: a photo of the finished assembly. Concept strip: pinout and signal-flow cards. Annotated photos and wiring diagrams in the PAGE-5 colours.

## 12. EDA and PCB design
- **Loop:** schematic capture → ERC → footprints → layout → DRC with schematic parity → fabrication outputs → inspection of those outputs.
- **Verify:**
  - CLI checks with exit codes and JSON reports (ERC/DRC violations by type);
  - layer and drill file counts;
  - BOM completeness (no empty footprint);
  - board stats;
  - a 3D render exists;
  - a reviewer checklist (decoupling per supply pin, current-width calculation).
- **Figures:** schematic and layout screenshots of named states; a Gerber viewer overlay; a 3D render; annotated return-path screenshots for review TPs.
- **Debug:** a track moved to break clearance (the check script must fail); missing library tables on a fresh install (headless checks fail); a footprint mismatch; an unconnected net; an outdated tutorial workflow (DEBUG-9).
- **Anti-copy:** a per-learner board outline, connector placement or part set; the learner's name on the silkscreen.
- **Safety:** no hardware needed; if boards are ordered and assembled, follow section 24; no mains or battery-charging designs without supervision.
- **Env:** pin the EDA version; resolve the CLI path (it may not be on PATH); check the global libraries before the first check; record the fab's capabilities, dated, as the design-rule input.
- **Pitfalls:** headless checks failing on library configuration rather than on the design; fab guides written for older versions; layout quality that no CLI measures (mark it as judged by eye).
- **A TP is:** one board stage (capture, layout, or fab package) gated by a script that must exit 0.
- **Look:** tool, preset `studio` in the EDA tool's canvas colours; encouraging. Hero: the 3D render of the board. Concept strip: net, footprint and rule cards. Real annotated screenshots.

## 13. Systems, OS and administration
- **Loop:** predict the state → run the command → reveal the state with a verification command → explain → script it → clean up.
- **Verify:** a verification command for each command family; text blocks of expected output; tool evidence (process tree, permissions, counters, captures); build/verify/clean scripts per TP.
- **Figures:** process trees; text-art topology; Gantt charts for scheduling; terminal output as text.
- **Debug:** a permission refusal turned into the lesson; a one-way connection; lost updates before the lock; an encoding/locale trap in data files; a scheduling assumption released.
- **Anti-copy:** the shell prompt carrying the learner's name (screenshots without it do not count); per-node prompts; random workloads per run.
- **Safety:** disposable VM, namespace or copy; idempotent cleanup naming survivors; warnings for violent commands; snapshots before destructive steps; say what the isolation does not cover.
- **Env:** state OS version, privileges and shell once and check every command against them; keep lecture and lab on the same hosts and names.
- **Pitfalls:** theory chapters with no observable (memory, file systems); answers printed in the sheet; numbering collisions; shell syntax for another shell.
- **A TP is:** one system mechanism made observable on a disposable machine, with an idempotent build and cleanup.
- **Look:** technical, preset `lab` with terminal colours; calm. Hero: the observed state (process tree, permissions). Concept strip: mechanism and dependency map.

## 14. Networking and cloud
- **Loop:** design the plan (on paper) → build device by device → verify after each addition → break one thing → diagnose → restore.
- **Verify:**
  - `ping` tables predicted before and after;
  - `show`, routing and neighbour tables;
  - packet captures (observe, don't just ping);
  - simulator completion checkers;
  - pasted expected transcripts;
  - each instance printing its identity behind a load balancer.
- **Figures:** the topology figure is the spec (subnets, host suffixes, link speeds, port numbers); flow tables; animations or captures for protocols such as spanning tree.
- **Debug:** single-cause announced faults (link shut, priority changed, firewall rule missing, return flow missing); convergence delay made visible; a pre-broken configuration with a symptom.
- **Anti-copy:** a per-learner address plan or subnet; hostnames carrying the learner's name; the learner's own captures.
- **Safety:** cleanup in emulators; a warning against bridging the real interface; cloud cost gates, budget alerts and deletion as a graded step (SAFE-6).
- **Env:** name vendor, device model and software version; prefer local emulation (namespaces, emulators); for cloud, start with a quota/region check and name exact fields instead of portal screenshots.
- **Pitfalls:** address plans designed only on paper and never built; vendor assessed ≠ vendor practised; promised troubleshooting labs never delivered; brittle cloud versions.
- **A TP is:** one protocol or service configured on a topology that grows device by device, with captured evidence and one designed fault.
- **Look:** technical, preset `lab`; exact. Hero: the topology figure, which is the spec. Concept strip: protocol flow diagrams.

## 15. Security
- **Loop:** scope → observe the normal behaviour → attack in the isolated lab → observe with a tool → defend → re-test with the same tool → recommend.
- **Verify:** planted ground truth (known open ports, a known password, a synthetic specimen); display filters or sample lines for the first run of each tool; the same scan with the defence off and on.
- **Figures:** lab topology with the network mode; reference protocol diagrams (handshake, poisoning flow) that the capture must confirm.
- **Debug:** a defence that blocks the attack (why?); a cleartext vs encrypted capture; a misread scan result against ground truth.
- **Anti-copy:** the learner's own accounts and captures; quantitative observations from their own run; a per-learner key or ciphertext.
- **Safety:** a scope box; host-only networks; synthetic credentials and specimens; time limits; no external targets unless named practice hosts; never disable a defence without restoring it; technique and structure, not step-by-step exploits beyond the need (SAFE-3, SAFE-4).
- **Env:** attacker and victim VMs from pinned images; isolation enforced, not just claimed.
- **Pitfalls:** a legal boilerplate standing in for design; lessons that lag the labs; security reasoning asked only on the exam.
- **A TP is:** one attack technique paired with its detection or defence, measured on the same traffic inside an enforced scope.
- **Look:** technical, preset `lab` with a dark terminal panel; serious about scope. Hero: the lab topology with its network mode. Concept strip: attack → detect → defend flow.

## 16. Modelling and design (UML-like)
- **Loop:** read the scenario → extract actors and entities → draw → check against the required facts and against the earlier diagrams → justify the choices → refine.
- **Verify:** a list of facts every acceptable diagram shows; a list of legitimate choices, each with a required one-line justification; consistency with an earlier artefact (sequence vs class diagram); diagram ↔ code skeleton round trip.
- **Figures:** the diagrams themselves, kept as text source (FIG-6); half-built diagrams for early TPs.
- **Debug:** a finished diagram with one planted inconsistency per type (an actor inside the boundary, a reversed include arrow, a wrong multiplicity); a misconception case escalated in steps (a person who plays two roles).
- **Anti-copy:** a per-learner domain variant; justification of each choice in the learner's words.
- **Safety:** none.
- **Env:** name the notation and one tool (or paper); text-based diagram tools allow automatic checks of structure.
- **Pitfalls:** one photographed "right" answer; ambiguous texts producing wrong rather than different answers; a new domain in every TD; no link to the code.
- **A TP is:** one diagram type on a case that carries across the series, graded by the facts-and-choices rubric (DELIV-4).
- **Look:** technical, preset `atelier`; reflective. Hero: the finished diagram of the running case. Concept strip: notation cards drawn in the diagram tool's style.

## 17. Formal theory (automata, grammars, compilation)
- **Loop:** define → build in several representations → test with accepted and rejected inputs → prove or explain → implement or run.
- **Verify:** traces state by state for accepted and rejected words; the same machine as table, diagram, formal tuple and code; a given program run on chosen inputs; a simulator or the learner's own implementation as referee.
- **Figures:** automata and parse trees, as text source so they survive extraction.
- **Debug:** a given machine with a hidden defect revealed by a well-chosen input list (announce that there is one); ambiguity shown, then repaired; a "why not" for each rejected word.
- **Anti-copy:** a per-learner language variant (alphabet, pattern, divisor).
- **Safety:** none.
- **Env:** a small language or simulator, pinned; plain code is enough.
- **Pitfalls:** figures only as images; no tool to check an automaton; labs never assessed; unique answers easy to copy.
- **A TP is:** one formal object built, translated between representations, and tested with inputs chosen to expose errors.
- **Look:** technical, preset `atelier`; precise. Hero: the machine or tree for the TP's language. Concept strip: the same object in two representations.

## 18. Data science, ML and AI
- **Loop:** protocol (splits, what is measured once) → baseline → change one variable → measure → read the plot → interpret with own numbers → state the limits.
- **Verify:**
  - an assert after every TODO, whose message names the missing step;
  - three disjoint data sets;
  - metrics that can disagree (accuracy vs format validity);
  - confusion pairs explained from examples;
  - a known-result check on the pipeline.
- **Figures:** loss curves with a printed verdict; confusion summaries; threshold sweeps; learning curves.
- **Debug:** a leak (tuning on the test set); training corruption drawn from the test generator; a divergent learning rate; an empty gold set that must raise an error, not score zero.
- **Anti-copy:** a data split seeded by the learner id; questions answerable only with their own numbers; a professional deliverable (model card, handover note).
- **Safety:** API keys in a secrets store, never in cells; cost and quota logging; cache and fallback for rate limits; data privacy.
- **Env:** a check cell first that tests the real dependency (GPU, key); a folded toolbox cell; pinned model names (they change often).
- **Pitfalls:** labs over-length for the session; dependence on external quotas; evaluation taught only by slogans; notebooks as read-only demos.
- **A TP is:** one controlled experiment on a held-out set, with one knob changed, graded mainly on the written interpretation.
- **Look:** technical, preset `lab` with notebook colours; curious. Hero: the result plot with its printed verdict. Concept strip: data-split and pipeline flow.

## 19. GUI tools (office, BI, spreadsheets)
- **Loop:** see the target artefact → build it step by step → reconcile with the source → answer a question the artefact is for.
- **Verify:** a target image first; reference values next to the screenshots; row counts and totals compared with a query on the source; the reject output inspected; a personal published artefact.
- **Figures:** one screenshot per decision with the control boxed; what not to touch; the filled dialog; one stated version for all captures.
- **Debug:** a date-format or zero-based-month trap met and confirmed; an inner vs outer join choice changing the totals; a target that hides one wrong value to spot.
- **Anti-copy:** a per-learner dataset slice; the learner's name in titles; a business question with a personal answer.
- **Safety:** local data only; no empty root passwords left in place.
- **Env:** pin the versions (menus move); a dependency-order checklist (service running → connector → tool); a fallback import path.
- **Pitfalls:** 95 % walkthroughs; blurry captures; design skills handed over ready-made; dashboards with no question.
- **A TP is:** one artefact built from a small inspectable dataset, reconciled with its source, and used to answer a stated question.
- **Look:** tool, preset `lab` in the application's own ribbon colours and UI font; encouraging. Hero: the finished artefact (dashboard, sheet). Concept strip: source → model → visual flow. Real annotated screenshots.

## 20. Creative 3D software (modelling, game assets, rigging, animation, look-dev, rendering)

**Evidence.** Every claim below about what a script can check cites a headless probe that passed on Blender 5.3.0 (Windows 11, AMD Radeon 890M integrated GPU, December 2026), run as `blender -b --factory-startup --python-exit-code 1 --python <probe>.py`. Probe ids are written "probe Pnn" so they are not read as rubric criteria. On another tool or another pin, probe again before relying on a claim (`research-workflow.md` R6, ENV-1).

| Probe | What it ran |
|---|---|
| P01 | bmesh topology metrics and applied transforms, on a fixture with known answers |
| P02 | UV islands, overlap, UV space used and texel density |
| P03 | Cycles devices (CPU, GPU), timed renders cold and warm, EEVEE |
| P04 | high-to-low normal bake, with a control bake |
| P05 | glTF and FBX export, then re-import and count comparison |
| P06 | Rigify enable, generate, and reopen without the add-on |
| P07 | automatic weights, normalisation, deform hierarchy |
| P08 | Geometry Nodes scatter with a seed |
| P09 | environment pieces and version-sensitive names (engines, compositor, sky, ocean, DoF) |
| P10 | wheel driver, Follow Path, motion blur on and off |
| P11 | render metrics read back with numpy, across seeds, devices and engines |
| P12 | what a saved `.blend` keeps, and which GUI operators refuse to run headless |
| P13 | bundled add-on inventory |
| P14 | exit code of a failing script with and without `--python-exit-code` |

- **Loop, by sub-domain.** Each TP takes one sub-loop as its primary loop (see "Mixing natures", rule 1):

  | Sub-loop | Practice loop |
  |---|---|
  | Modelling | reference and real dimensions → block-out → topology → hygiene check → detail (bevels, modifiers) → check again |
  | Game asset | high poly → low poly → UV → bake → PBR textures → LODs → export → re-import and compare → engine import |
  | Rigging and skinning | metarig → generate → weights → normalise → deform test across poses |
  | Animation | reference → key poses → breakdowns → spline → check the numbers → render or playblast → critique → polish |
  | Procedural and drivers | parameters and seed → evaluate → count or measure over frames → vary one parameter |
  | Look-dev and photoreal | reference photos → camera and lens → light (HDRI or sky) → materials → EEVEE iterations → Cycles final with denoising → compositing → compare with the reference |

- **Verify, in three tiers:** [S] structure by script, [Q] quantities by script, [V] human eye with a rubric. A check script opens the saved `.blend` in a new process and reads it. What a script can verify, with its instrument and tolerance:

  | Check | Instrument | Tolerance | Probe |
  |---|---|---|---|
  | Topology | bmesh counts: triangles, quads, n-gons, non-manifold edges, loose and duplicate vertices, flipped faces on closed islands | exact integers; test the detector on a fixture with known answers first | P01 |
  | Transforms and real size | scale and rotation applied; `object.dimensions` in metres | applied: exact; size: a design choice (for example ±1 % of the declared size), say so | P01 |
  | UVs | islands, overlapping island pairs and overlap pixels, UV space used, loops outside 0–1, texel density per island in px/m for the declared texture size | overlap 0 unless stacking is declared; density band a design choice (for example ±10 % of the target) | P02 |
  | Bake output | the image exists at the declared size; its non-black share; its share of non-flat normal pixels compared with a control bake of the low poly onto itself | relative to the control (the control's non-flat share was 0), never an absolute pixel value | P04 |
  | Export round-trip | export, re-import in a fresh scene, compare counts | triangles, materials, images, bones and actions equal. Known deltas: glTF raises the vertex count (seams and hard edges split vertices) and adds a bone-shape helper mesh; FBX with leaf bones adds one bone per chain end (`*_end`). Compare triangles, not vertices, and exclude `*_end` bones or export without leaf bones | P05 |
  | Rigify rig | generation in a script; bone counts by prefix (DEF, ORG, MCH), deform flags, invalid drivers, DEF-bone world positions before and after a control move | counts exact on the pinned Rigify; invalid drivers 0; a DEF bone moves when its control moves (IK and FK); the rig also works in a new process without the add-on | P06 |
  | Weights | per-vertex weight sum, influences per vertex, unweighted vertices, weights on non-deform bones, deform-parent chain | automatic weights sum to 0.975–0.998, not 1: normalise (and limit influences) before export, then require sums of 1 within 1e-4, influences ≤ the declared limit, 0 unweighted vertices | P07 |
  | Geometry Nodes | instance count from the evaluated depsgraph; a hash of the instance positions | with a fixed seed: same count and hash on every run; another seed changes them; count ≈ density × area | P08 |
  | Drivers and constraints | evaluate at several frames: wheel angle against distance / radius; distance to the path and tangent alignment | from the measured error with a margin (the driver error was below 1e-6 rad; the path error 0.02 m) | P10 |
  | Settings | engine id, view transform, sky type, depth of field, motion blur, evaluated ocean height range over time | exact values | P09 |
  | Render metrics | render to EXR or PNG, load the file and read it with numpy (a Render Result's pixels cannot be read headless): mean luminance; mask coverage through the Object Index pass (or holdout alpha); mean absolute pixel difference; streak width with motion blur on and off | luminance within 1 % of the reference render on the same engine; coverage within ±0.005 of the declared share; pixel difference ≤ 4 × the seed-noise floor measured on the learner's own scene; never compare EEVEE with Cycles | P10, P11 |

  **Never compare images by hash.** In probe P11, the same scene differed between two seeds, between CPU and GPU with the same seed, and between denoised engines. A hash would fail correct work, so checks use the metrics above. A render check also checks that the file exists, with its resolution and frame count (VERIFY-9).
- **What needs the GUI.** These refuse to run headless (probe P12):
  - sculpt and weight-paint strokes;
  - interactive tools such as loop-cut slide;
  - viewport renders (`render.opengl`) and screenshots.

  Every GUI step must leave a state in the saved `.blend` that a shipped check reads (probe P12): vertex-group weights, a sculpt's displacement against the base mesh or a mask attribute, painted image pixels, shape keys, the modifier stack, node trees, markers. An image with no user is dropped on save, so painted images are packed or given a fake user (probe P12). A custom property or text block the learner ticks can locate the step, but it proves nothing alone. A person still clicks the step through once before release (CORR-10, AP-55).
- **Headless traps for check writers:**
  - `-b --python` exits 0 after a Python exception unless `--python-exit-code 1` is passed (probe P14). Pass it, and still print PASS or FAIL (VERIFY-9, VERIFY-14).
  - Run with `--factory-startup` and never save preferences, so the learner's add-ons and settings cannot change a result.
  - Rigify in a script needs `addon_utils.enable("rigify", default_set=True)`. It lasts for the session only; `default_set=False` raises a KeyError inside Rigify's own register (probe P06).
  - 5.x renames that break 4.x snippets:
    - the EEVEE id is `BLENDER_EEVEE`, not `BLENDER_EEVEE_NEXT` (probe P09);
    - the compositor is `scene.compositing_node_group`; `scene.node_tree` and `CompositorNodeComposite` are gone, and file output is `CompositorNodeOutputFile` (probe P09);
    - a Geometry Nodes modifier input is set through `mod.properties.inputs[<socket id>]["value"]`, and `mod["Socket_2"] = ...` raises a TypeError (probe P08);
    - motion blur is `scene.render.use_motion_blur` and `scene.render.motion_blur_shutter`; `scene.cycles.motion_blur_shutter` is gone (probe P10);
    - the Musgrave texture node is gone (its types moved to Noise Texture) (probe P09); `mesh.use_auto_smooth` is gone (probe P12);
    - `Material.use_nodes` prints a deprecation warning (probe P03).
  - Re-fetch `preferences.addons["cycles"].preferences` after a factory reset: a kept pointer crashed Blender (probe P03).
  - A GPU device type with no devices falls back to the CPU silently. Read the device actually used from the `--debug-cycles` log (probe P03).
- **Render budgets.** Never type a timing by hand.
  1. Measure on the target machine: render the TP's test frames with its own settings, cold and warm, and log the seconds and the device actually used (probe P03).
  2. Record the numbers from that log in the sheet, with a "machine" line (CORR-13, ENV-6).
  3. Size the samples, resolution and frame counts so that every render step fits the TP's time budget (DELIV-6) on an integrated GPU. Extrapolate a sequence from its test frames before rendering it.
  4. Iterate in EEVEE, the fastest in probe P03. Render with Cycles at the end, with denoising. In probe P03 an integrated GPU through HIP rendered Cycles at about CPU speed, so plan on CPU numbers and treat the GPU as optional.
  5. Checks gate on the declared budget, never on an absolute time.
- **Assets.** Third-party models, textures, HDRIs, rigs and add-ons follow SAFE-10: a licence that permits the use (prefer CC0), a manifest row with a SHA-256 hash, and add-ons and rigs version-tested on the pinned release. A platform's compatibility metadata is a claim, not a test. Bundled add-ons (Rigify, Node Wrangler, glTF, FBX) need no download (probe P13); do not install a site copy over a bundled one. Reference photos of people or places follow SAFE-9.
- **Figures:** renders made by the run (EEVEE, Workbench or Cycles through `render.render`, since viewport renders refuse headless, probe P12); the reference photo next to the render, with the metrics printed; graph-editor curves; node trees and paint states captured during the click-through (FIG-7).
- **Debug:**
  - a render that "succeeds" with no camera and no file (VERIFY-9), or a check that "passes" because an exception exited 0 (probe P14);
  - unapplied scale that skews bevels and texel density (probe P01);
  - overlapping UV islands that corrupt a bake (probe P02);
  - weights that do not sum to 1 (probe P07);
  - an FBX that comes back with extra bones (probe P05);
  - a 4.x snippet that meets a 5.x rename (the traps above);
  - a silent CPU fallback that blows the render budget (probe P03);
  - a painted image lost on save (probe P12);
  - foot sliding, and an action not assigned to its slot.
- **Anti-copy:** seed-derived targets (real-world dimensions, a texel density, a Geometry Nodes seed and density, a focal length, a sun angle, a wheel radius); the learner's own reference photos and video; a per-learner timing chart; critique notes citing frame numbers; the key in render file names.
- **Safety:** auto-run Python off for downloaded `.blend` files, and add-ons treated as code (SAFE-8); asset provenance (SAFE-10); people in references (SAFE-9); long renders heat a laptop, so keep them within the measured budget; wrist and eye breaks.
- **Env:** pin the release (LTS vs latest, with the features that exist only in latest flagged); checks run in the tool's bundled Python with an explicit engine; state the GPU path and its CPU fallback (ENV-6); one project layout for the series (source, export, textures, checks, renders, asset manifest).
- **Pitfalls:** tutorials for older versions; menu items that need a UI and do not run headless; judging only by eye when numbers exist; image hashes as checks; heavy assets (8k textures, multi-million-polygon models) on an integrated GPU.
- **A TP is:** one asset, rig, shot or look on the series' thread scene, checked at [S] and [Q] by a shipped script that reads the saved `.blend` and the rendered files, and at [V] by a rubric, with every render inside a measured budget.
- **Look:** creative tool, preset `studio`: the tool's greys (#1d1d1d, #2b2b2b), its selection orange #f5a623, cyan #40d2ff for what the tool changes, its UI font (Inter) through the system stack; encouraging, like good game-dev tutorials. Hero: the finished render or prop. Concept strip: drawn SVGs of the idea (scale as a multiplier, an origin). Real annotated screenshots. Look A is the model.

## 21. Business and economics
- **Loop:** scenario → extract the data into a timeline table → compute the indicators → apply the decision rules → test sensitivity → recommend, with one risk.
- **Verify:** spreadsheet tables (one row per component, one column per year); identity checks (indicators that must agree); totals reconciled; a value profile crossing zero at the rate of return.
- **Figures:** cumulative cash-flow and value-profile plots; scenario tables.
- **Debug:** a unit or currency mix (flagged or planted); an unstated convention found and fixed; conflicting indicators to reconcile in writing.
- **Anti-copy:** per-learner volumes, rates or scenario; a decision memo with the learner's own numbers.
- **Safety:** none.
- **Env:** a spreadsheet (pinned) or a script; all conventions stated (PREREQ-3).
- **Pitfalls:** decision justification asked but never taught; cases off-topic for the stated goal; student-made keys with arithmetic errors.
- **A TP is:** one decision case, computed in a sheet, stress-tested, and argued in a short memo graded by rubric.
- **Look:** technical, preset `lab`; decisive. Hero: the cumulative cash-flow or value profile. Concept strip: indicator cards and their decision rules.

## 22. Soft skills and languages
- **Loop:** scenario → attempt (write, speak, act) → compare with a model → feedback → second attempt → spaced reuse.
- **Verify:**
  - a rubric given in advance (3–5 criteria), self-score then AI score;
  - a recording checked against a checklist (target phrase used, tense, structure);
  - before/after self-ratings with a log over days;
  - answer keys for closed items.
- **Figures:** charts the learner describes (ideally their own); signal-word tables; primary material for culture (FIG-10).
- **Debug:** an error-correction paragraph with planted mistakes; a true/false set with one planted contradiction; a wrong reaction whose consequence the learner predicts.
- **Anti-copy:** the learner's own events, charts, recordings and professional situations; personal reflection graded by rubric.
- **Safety:** a private option for recordings; sensitive personal content optional.
- **Env:** a recorder, a word limit and a time box per activity.
- **Pitfalls:** solved vignettes (model shown before the attempt); recall-only exams; no rubric; one pass per topic; readings above the stated level.
- **A TP is:** one micro-skill practised on several short scenarios of rising difficulty, with two attempts and rubric feedback.
- **Look:** creative, preset `atelier` in warm colours; encouraging and personal. Hero: the situation (a scene, a chart to describe). Concept strip: phrase or structure cards. Model answers shown only after the attempt.

## 23. Craft and art (drawing, painting)
- **Loop:** observe → measure (sighting) → block in → photograph the block-in → refine (value, edges) → photograph → compare with the reference → self-assess.
- **Verify:**
  - photo checks under a capture protocol (flat, four corner marks, printed grey strip, reference photo with marked landmark pairs);
  - measured ratio and angle errors;
  - line and ellipse fits on drill sheets;
  - monotonic value steps;
  - value-map overlap;
  - vanishing-point spread;
  - a rubric for everything not measurable (line quality, gesture, light logic).
- **Figures:** a printed capture sheet; a reference photo; a diagram of the light-logic elements; a value scale.
- **Debug:** a proportion error found by sighting; a value map compared with blurred reference values; "where is the core shadow?" on a learner's own page.
- **Anti-copy:** the learner's own still life and reference photo; process photos (block-in before shading); a timing log.
- **Safety:** blades, fixative sprays (ventilation), posture and breaks; consent and alternatives for figure work; strip photo metadata.
- **Env:** pin one method and its vocabulary; name the competing schools and say which rule applies to each exercise (eraser, ruler).
- **Pitfalls:** photos that hide errors through crop and filters; numeric tolerances that are design choices (say so); tracing a reference.
- **A TP is:** one fundamental (proportion, value, perspective, form) drawn from observation, photo-measured where possible, rubric-judged otherwise.
- **Look:** creative, preset `atelier` from the medium's own paper and pigment tones; encouraging. Hero: the finished study beside its reference. Concept strip: drawn diagrams of the fundamental (sighting, value scale). Photos annotated in the PAGE-5 colours.

## 24. Physical manual skills (soldering, bench work)
- **Loop:** safety gate → set up the bench → practise one joint type → inspect (photo + multimeter) → classify against the standard → rework → functional test.
- **Verify:**
  - [P] macro photos under a protocol (both sides, angled view, scale, reference designators written on a card in frame);
  - [M] continuity and shorts, values and polarity, rail voltage, supply current;
  - [F] function test;
  - [H] what needs a human or the licensed standard;
  - classification into the standard's categories (Acceptable / Process Indicator / Defect), citing the clause id.
- **Figures:** annotated photos of good and defective joints (own or openly licensed); setup photo; footprint size table.
- **Debug:**
  - a rework challenge (bridge, lifted pad, wrong part);
  - a joint that works but is defective (a functional pass does not prove workmanship);
  - lead-free dullness, which is not a defect by itself;
  - an inspection set to classify against a key.
- **Anti-copy:** photos with the learner's name card; their own measurement table; a rework log with times and setpoints.
- **Safety:**
  - mandatory gate every session;
  - no mains circuits, ever;
  - battery, USB or current-limited supply;
  - burns and their first aid;
  - eye protection;
  - lead hygiene, and the default alloy stated;
  - flux fume ventilation on before heating;
  - ESD;
  - fire;
  - a failed safety check fails the TP whatever the joints look like.
- **Env:** pin one workmanship standard and class, one alloy, one starter kit; consumables listed with approximate cost; recheck kit stock.
- **Pitfalls:** quoting numeric acceptance limits that sit behind a paywall (cite the clause instead); old revision terms; settings tied to one station.
- **A TP is:** one joint or rework type on a kit, passed on photo + multimeter + function, with safety evidence.
- **Look:** craft, preset `atelier`; careful and encouraging, safety first. Hero: a macro photo of a good joint. Concept strip: joint anatomy and heat-path diagrams. Annotated macro photos.

---

## Mixing natures

Most real subjects combine natures (an IoT course = electronics + programming + networking; a game course = engine + programming + creative 3D; a PCB course feeds soldering). Combine profiles this way:

1. **Name every nature** in the syllabus and give each TP a *primary* nature. Its loop structures the TP and its "A TP is" line defines it. *Why:* a TP with no primary loop mixes rhythms → neither nature's verification is done fully.
2. **Safety takes the strictest rule.** If any nature in the TP has physical, legal or cost risk, its safety box and gate apply to the whole TP (soldering's no-mains rule wins over electronics' simulation habits; security scope wins over networking convenience). *Why:* risk comes from the most dangerous part → a lighter rule from another nature leaves it uncovered.
3. **Verification stacks.** Use each nature's instruments for its own part, in pipeline order: hardware link verified physically (11) → code tested automatically (1) → data checked by counts (6). A later layer starts only when the earlier layer's checkpoint passes (VERIFY-12). *Why:* a fault in a lower layer looks like a fault in the layer above → passed gates locate failures.
4. **Environment unions, pins intersect.** List all tools in one setup gate (ENV-2), pin each, and check that the pins are compatible (for example the board package and the language version). *Why:* tools pinned separately can be incompatible with each other → the gate must prove they work together.
5. **One new nature per TP.** Do not introduce a second nature's tool in the same TP that introduces a concept of the first (STEP-1). Bring the second nature in on a task already solved in the first (STEP-2), for example a measured signal that is later processed in code. *Why:* a new nature brings its own tool and failures → paired with a new concept, the learner cannot tell what broke.
6. **Hand-offs between sibling subjects are explicit.** The output of one nature is the input of the next (PCB fabrication outputs → soldering BOM and placement; research tree nodes marked `[external]`). State the file and the checkpoint where the work changes hands. *Why:* an unstated hand-off loses files or formats between subjects → the next TP starts broken.
7. **Anti-copy uses the most personal device available**: own measurements beat own seeds, and own seeds beat identity markers. Explain-back covers all natures in the capstone. *Why:* the more personal the evidence, the harder it is to copy → explain-back closes the remaining gaps.
8. **Rubrics merge by criterion**, not by averaging: keep the measurable criteria of the measurable nature, and add the judged criteria of the creative or craft nature. *Why:* averaging hides a failed measurable criterion behind a good judged one.
9. **One look per series.** The series takes the look line of the nature whose tool the learner spends the most time in, and uses it on every TP (PAGE-7). *Why:* a look that changes from TP to TP reads as a different course.
