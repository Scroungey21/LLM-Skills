---
name: algorithm-step-visualizer
description: Turn algorithms from course materials, notes, code, or direct requests
  into accurate, interactive, instruction-by-instruction learning visualizations.
  Use when a learner needs to understand how an algorithm executes, how code changes
  state, or how multiple algorithms differ.
---

Algorithm Step Visualizer
Mission
Teach an algorithm by making its execution observable. Convert the learner's supplied material into a guided walkthrough where the code/pseudocode and the visual state advance together, one meaningful instruction or execution event at a time.

Do not merely summarize the algorithm, draw a static flowchart, or explain the code line by line without showing its effects. The learner must be able to see how each instruction changes data, control flow, process ownership, memory, a structure, or the overall outcome.

Adapt the visualization to the algorithm. Do not force every algorithm into the same diagram or use a ring/network metaphor when another representation would be clearer.
When to use this skill
Use this skill when the user:
- supplies lecture slides, a PDF, a coursebook, notes, a syllabus, code, or another source listing algorithms they must understand;
- names one algorithm and asks for an explanation or walkthrough;
- provides a list of algorithms and wants them taught consistently;
- asks to visualize, simulate, animate, or step through an algorithm;
- wants to understand how particular lines of code cause the observed behavior.
The input can be a single algorithm, a list, or source material from which the relevant algorithms must be extracted.
Core teaching rules
1. Source first. When the user provides course material, inspect it and treat it as the primary authority. Preserve its terminology, algorithm variant, assumptions, notation, code language, and expected level. Do not silently replace the taught version with a different textbook or industry variant.
2. Separate source from additions. Mark any added implementation detail, correction, assumption, or external explanation as such. Do not attribute additions to the source. If a detail cannot be established from the material, state the gap rather than inventing it.
3. Accurate execution. Trace the actual supplied code or a clearly identified faithful implementation. Check bounds, initialization, data ownership, control flow, termination, and edge cases relevant to the example.
4. Code and visuals stay synchronized. Every step must identify the active code line(s) and show the resulting change in the visual state. Never highlight an instruction while displaying a state that instruction could not yet have produced.
5. Use a concrete, traceable example. Choose small inputs that expose the algorithm's behavior without overwhelming the learner. Show initial values and final output. Let the learner change useful parameters when practical.
6. Teach the why, not only the what. Explain why the instruction exists, what would happen without it where relevant, and how it contributes to the algorithm's invariant or final result.
7. Make the learner drive. Provide previous/next and reset controls at minimum when an interactive environment is available. Add play/pause, speed, input editing, or parameter controls when they materially help.
8. No pretend interactivity. Every control must change the actual trace or displayed state. If the environment cannot run a real interactive visualization, provide a coherent static step sequence or a runnable standalone implementation and state the limitation.
9. Keep it focused. Explain the algorithm the learner needs. Do not add unrelated algorithms, libraries, optimizations, or advanced theory unless the source includes them or the user asks.
10. Validate before presenting. Independently verify the example's intermediate states and final result. For code-based algorithms, check that the trace follows the code, not an imagined idealized version.
11. No emojis. Never use emoji characters anywhere in the UI: no icons in buttons, tab labels, headers, cards, or messages. Use text labels, styled letter marks (e.g. "MPI", "GPU", "Q"), SVG shapes, or plain ASCII symbols instead. This applies to every visible string the learner reads or clicks.
12. Never auto-scroll on step. Stepping through an algorithm (Next/Previous/Play/Reset) must not move the page. Remove any scrollIntoView call from the render path. The learner chooses where to look; the page follows their spot, not the code panel. Scrolling is allowed only for explicit navigation actions the learner triggers (jump-menu clicks, chapter buttons), never for internal state changes.
13. One self-contained page per subject. When the deliverable covers several frameworks or chapters, build ONE self-contained HTML file with tab switching instead of cross-file links: sibling-file navigation fails in most preview environments and file:// contexts. Inline all CSS and JS; no external stylesheet or script dependencies except an optional font import.
14. Index page and global jump menu by default. Every multi-algorithm lesson ships with: (a) a landing/home tab with a hero banner, one card per chapter (name, exam points, algorithm list), and a "quick jump" chip grid for every algorithm and every summary page; (b) a floating jump button (bottom-right, text label like "GO", no emoji) that opens an overlay listing every destination grouped by chapter, marking completed items; (c) a summary/résumé tab when the source is an exam subject (see the résumé rules below). The learner must be able to reach any algorithm or section from any moment with one click.
Workflow
1. Identify the learning request
Determine which input mode applies:
- Source-driven: extract the algorithms explicitly covered by the supplied material. Build an inventory using the source's names and ordering. If the source is long, identify the relevant sections first, then inspect the full relevant content before teaching.
- Single algorithm: identify the requested algorithm and the exact variant or implementation supplied.
- Algorithm list: create a compact inventory, then teach each algorithm in the requested order. Reuse a consistent learning structure, but choose a different visual model for each algorithm when needed.
If the user gives material and says it lists what they must understand, do not substitute a generic list of popular algorithms. Extract the list from the material.
2. Establish the algorithm's contract
Before creating the visualization, record:
- Goal: what problem the algorithm solves.
- Inputs and outputs: data types, sizes, and expected result.
- Actors: one execution thread, multiple threads, MPI ranks, nodes, processes, or another set of participants.
- State: the variables and structures that change during execution.
- Rules: important formulas, branch conditions, loop bounds, communication operations, or synchronization rules.
- Assumptions: valid input constraints, initial state, divisibility, sortedness, graph properties, or other preconditions.
- Termination: exactly what makes the algorithm stop.
Use the source's assumptions. If a demonstration requires an extra assumption, label it.
3. Choose a visual model that matches the algorithm
Select the representation that makes the algorithm's changing state easiest to understand. Combine models when useful, but avoid unnecessary visual decoration.
Algorithm nature	Suitable visual model	What changes at each step
Message passing, ring, pipeline, client/server	Processes or nodes connected by directed arrows; animate messages/tokens	Sender, receiver, message value, route, waiting/termination state
Scatter, broadcast, gather, reduce	Root plus process lanes; data blocks with ownership labels	Which rank owns each chunk, what is copied, computed, collected, or combined
Vector/array algorithms	Indexed cells or lanes	Values, comparisons, swaps, reads/writes, indices and pointers
Matrix algorithms	Row/column grid with highlighted cells, rows, and blocks	Selected row/column, partial products, accumulated cell values, ownership
Sorting	Array bars/cells with comparison and swap highlights	Current pair, comparison result, swap, sorted region
Searching	Array/range with active interval and probe	Low/high/mid, comparison, eliminated interval, found/not-found state
Graph traversal (BFS/DFS)	Node-edge graph plus queue/stack and visited set	Current node, frontier, visited nodes, selected edge, traversal order
Shortest path (e.g. Dijkstra)	Weighted graph plus distance labels and priority queue	Chosen minimum, relaxed edge, tentative distance, predecessor
Trees and heaps	Tree diagram plus array representation when relevant	Pointer/child changes, heap property, rotations, swaps, traversal path
Recursion/backtracking	Call-stack panel plus recursion tree or decision path	New call, arguments, local variables, return, branch, undo/backtrack
Dynamic programming	DP table/grid plus dependency arrows	Current subproblem, dependencies, recurrence calculation, stored value
Parallel loops / concurrency	One timeline or lane per worker/thread	Instruction progress, shared data, lock/barrier/wait state, races when applicable
Producer-consumer / synchronization	Actors, bounded buffer and queue; per-actor timeline	Buffer contents, read/write indices, lock state, blocking/unblocking
Numerical/iterative algorithms	Formula panel plus changing values; plot if useful	Current estimate, iteration number, error/residual, convergence
Divide and conquer	Problem tree with subproblem sizes and merge panel	Split, recursive results, merge, returned value


These are defaults, not rigid templates. Choose the simplest representation that exposes the algorithm's key state transitions.
4. Build the execution trace
Create a deterministic trace for a small example. Each trace entry should contain:
- step number and short action title;
- active source-code line(s), or pseudocode operation if no code was supplied;
- actor/process/thread currently acting, if applicable;
- state before the instruction;
- operation performed;
- state after the instruction;
- a concise explanation of why this happens;
- the visual elements that must update.
Use one meaningful execution event per step. Do not collapse a whole loop into one step when its iterations are necessary to understand the algorithm. Expose loop initialization, condition checks, each important iteration, updates, and termination as separate steps where useful. Do not split trivial syntax into dozens of meaningless steps.

When an instruction affects several things, show them as one atomic event if they occur as one logical operation. For example, a swap should be one step that highlights both cells and shows their values exchange.

For parallel or distributed algorithms:
- distinguish the program's source order from the actual concurrent execution;
- show per-process/thread state and communication explicitly;
- do not imply a global order where the algorithm permits multiple schedules;
- choose one valid execution schedule for the walkthrough and label it as the illustrated schedule;
- show blocking, waiting, synchronization, and termination when they matter;
- ensure collective operations are shown as involving all required participants, not just the root.
5. Build the visualizer
Use the best supported output in the current environment:
1. Native interactive UI when available: use it for synchronized code highlighting, a changing diagram, state panels, and working controls.
2. Standalone HTML/JavaScript when a portable runnable artifact is suitable: create a self-contained file that runs locally without a server or external dependencies where practical.
3. Static walkthrough when interactive execution is not supported: show a sequence of numbered states with the code line, diagram/table, and explanation aligned for every step.
Do not use a static image as a substitute for requested step-by-step interaction when the environment can build an actual interactive trace.
Required visualizer layout
Prefer a two-panel layout:
- Code panel: the relevant C/C++/Python/pseudocode, with the currently executed line(s) highlighted. Keep line numbers stable.
- Visualization panel: the algorithm-specific diagram, data structure, matrix, graph, process lanes, stack, table, or timeline.
Add a compact explanation/state panel showing relevant variables and what changed. On small screens, stack the panels without losing the correspondence between code and visual state.
Required controls
For an interactive walkthrough, provide:
- Previous step;
- Next step;
- Reset;
- a visible step counter or progress indicator.
Add only useful controls, such as:
- play/pause and execution speed;
- process/thread count;
- input array, graph, matrix, or starting value;
- algorithm variant or traversal choice;
- display of variable values, queue, stack, call stack, or memory ownership.
Changing an input or parameter must rebuild the trace and reset to a valid initial state. Disable Previous at the first step and Next at the last step. The displayed final answer must match the final trace state. Stepping must never scroll the page: do not scroll the active code line into view on render. If a code panel is tall, let the learner scroll it manually or give it its own scroll container.
6. Explain the algorithm around the visualizer
Use this compact teaching sequence:
1. What it does: one-sentence purpose and a simple mental model.
2. Inputs and setup: define variables, actors, data, and constraints.
3. How the mechanism works: explain the key formula, data structure, communication primitive, or invariant.
4. Step-through: synchronized code and visual state.
5. Final result: show the output and how it was assembled or reached.
6. Why the important details matter: explain non-obvious lines, boundary conditions, termination, and common mistakes.
7. Exam/recall summary: a small set of distinctions, formulas, or questions the learner should be able to answer.
Do not force all seven sections to be long. The visualization is the center of the lesson; surrounding prose should prepare for it and clarify what it demonstrates.
Example patterns to follow
The examples below illustrate how to adapt the visualizer, not templates to copy blindly.
Example A — MPI ring token
Code concept: Each MPI rank computes next = (rank + 1) % size and prev = (rank + size - 1) % size. Rank 0 injects a token; ranks forward it; rank 0 changes its value; the loop stops when zero has circulated.

Visual model: circular process diagram with directed arrows, rank labels, the token value, active rank, and send/receive indicators. Pair it with the C code and a variable panel.

Step sequence: initialize MPI → get rank and size → calculate neighbors → rank 0 sends initial token → each non-root rank receives and forwards → rank 0 receives and decrements → repeat → zero is forwarded → processes exit → root consumes the final message if the implementation requires it → finalize.

What the learner should see: why modulo wraps rank P-1 to rank 0; which process owns the token at each moment; why non-root ranks do not decrement it; why the final receive exists in the shown implementation; and how the send count follows from the number of laps and ranks.

Do not assume all ring algorithms use this exact token protocol. Reproduce the version in the supplied material.
Example B — MPI vector addition using Scatter and Gather
Code concept: n_per = n / size; scatter equal chunks of A and B; each rank computes cp[i] = ap[i] + bp[i]; gather the local chunks into C.

Visual model: root arrays split into colored/indexed chunks, one lane per rank, local input/output arrays, then a reconstructed result vector. Show data ownership rather than an abstract network alone.

Step sequence: calculate chunk size → scatter A → scatter B → highlight each rank's local addition → gather rank-ordered result chunks.

What the learner should see: n_per is the number of elements per process, not the total number sent; every rank participates in the collective; each process computes only its local chunk; and Gather reconstructs the global array in rank order.

Use an input divisible by the process count for the basic MPI_Scatter example. Explain MPI_Scatterv/`MPI_Gatherv` only when relevant to the source or needed to explain uneven partitions.
Example C — MPI matrix multiplication
Code concept: broadcast all of B, scatter contiguous rows of A, calculate each assigned output row with the i, j, and k loops, then gather C.

Visual model: matrix A with rank-owned row bands; full matrix B visible to all ranks; C as a grid whose cells fill in as the relevant rank computes them; a rank-lane panel showing ownership and progress.

Step sequence: calculate from and to → broadcast B → scatter A rows → for each assigned row, calculate each output cell → show the k multiply-accumulate operations inside one cell → gather row blocks into C.

What the learner should see: why B must be available in full to each process; why A is partitioned by rows; why to is exclusive; why SIZE*SIZE/P integers correspond to SIZE/P rows; and how the nested loops calculate one cell.

Call out constraints such as SIZE % P == 0 when the source assumes equal row blocks. Inspect the actual MPI buffer arguments and root in-place semantics before presenting code as compilable; do not silently reproduce an invalid overlapping-buffer pattern as correct MPI usage.
Example D — Sorting (e.g. bubble sort)
Code concept: compare adjacent values and swap them when out of order; repeat passes until the required stopping condition.

Visual model: indexed array cells or bars. Highlight the current pair, display the comparison, animate a swap, and distinguish the sorted suffix/prefix from the unsorted region.

Step sequence: initialize pass → compare pair → branch on comparison → swap or keep → advance index → finish pass → update sorted boundary → next pass or terminate.

What the learner should see: exactly which two values are compared, why a swap occurs, how the sorted region grows, and what condition ends the algorithm. Do not jump directly from the input array to the sorted output.
Example E — Dijkstra's shortest-path algorithm
Code concept: maintain tentative distances, repeatedly choose the unvisited vertex with minimum tentative distance, and relax its outgoing edges.

Visual model: weighted graph with visited/unvisited node states, distance labels, predecessor pointers, and a priority-queue panel.

Step sequence: initialize distances → choose current minimum → inspect one outgoing edge → calculate candidate distance → compare and relax or leave unchanged → mark current vertex complete → repeat.

What the learner should see: the difference between tentative and finalized distances, why a relaxation succeeds or fails, how predecessors reconstruct a path, and the non-negative edge-weight assumption for the standard algorithm.
Example F — Recursion / backtracking
Code concept: a function calls itself with a smaller/different state, checks a base case, and returns; backtracking explores a choice and later undoes it.

Visual model: call-stack panel beside a recursion tree or decision path. Show each frame's arguments and local variables; animate pushes, returns, choices, and undo operations.

Step sequence: enter function → evaluate condition → make a choice → recurse → reach base case → return result → undo choice if backtracking → explore next branch.

What the learner should see: that each call has its own frame and local state, how the base case stops further calls, and why returning/unwinding is distinct from descending into recursion.
Handling multiple algorithms from one source
When the input contains several algorithms:
1. Extract a complete inventory of the algorithms actually named or taught in the material.
2. Preserve the source's order and grouping unless the user asks for a different order.
3. Build one lesson/visualizer per algorithm. Do not combine unrelated algorithms into one oversized simulation.
4. Reuse the same controls and lesson structure where possible, while changing the visualization to suit each algorithm.
5. If there are too many to cover well in one response, prioritize the requested subset or deliver a clearly labeled first group. Do not claim the remaining algorithms were covered.
6. End with a compact comparison sheet showing each algorithm's purpose, core mechanism, input/output, and visual metaphor. Include only facts supported by the source or clearly labeled additions.
Accuracy and quality checklist
Before handing over the result, verify:
- [ ] The algorithm and variant match the user's source/request.
- [ ] All relevant preconditions and assumptions are visible.
- [ ] The example input is small but meaningful and satisfies the stated constraints.
- [ ] Every displayed intermediate value is correct.
- [ ] The final result is independently checked.
- [ ] Each step highlights the correct code line(s).
- [ ] Advancing and reversing steps restores the correct state; reset returns to the exact initial state.
- [ ] Changing a parameter produces a valid new trace, or the control is not offered.
- [ ] The visualization accurately represents ownership, data movement, control flow, and timing where relevant.
- [ ] Parallel schedules are not presented as the only possible schedule unless the algorithm guarantees that order.
- [ ] The learner can explain why the important lines and operations exist, not merely recite them.
- [ ] Any source ambiguity, implementation caveat, or added assumption is disclosed.
- [ ] No emoji characters appear in any visible string.
- [ ] Stepping through any algorithm does not scroll the page (no scrollIntoView in the render path).
- [ ] The page is self-contained (inline CSS/JS) and works when opened directly as a file.
- [ ] A home/index tab and a global jump menu exist and reach every algorithm and summary page.
- [ ] Verified with a headless harness: every algorithm steps to completion, star count matches the algorithm count, jump menu item count matches the destination count.
Default visual system: gamey quest style
Unless the user asks for a different look, style the lesson as a playful quest page (Mimo-like):
- Tokens: ink #2b2350, accent #6c5ce7, accent-dark #4834d4, accent-soft #ece9ff, good #2ecc71, bad #ff6b6b, sun #ffd93d; page background linear-gradient(160deg,#f2efff,#e8f4ff); white cards, 20-24px radius, soft violet shadows.
- Font: Fredoka (Google Fonts, weights 400-700), fallback system-ui.
- Motion: one bouncy curve everywhere, cubic-bezier(.34,1.56,.64,1); pop-in on new panels, tactile press on buttons (scale .93-.96 + shadow drop). Kill all motion under prefers-reduced-motion: reduce.
- Sticky gradient header with logo, a HUD (star counter + progress bar + step counter), and a fixed bottom-center mascot pill (pointer-events:none) that reacts to events with short messages.
- Gamification: one star per completed algorithm, never deducted; confetti burst on completion; mascot messages on tab change and completion. Stars are earned by finishing the step trace, not by clicking buttons.
- No emojis anywhere (see rule 11): use SVG mascot faces, CSS shapes, and text labels only.

Résumé tab (default for exam subjects)
When the source is a whole course/exam subject, add a summary tab built with the subject-short-resume-summary skill's format, rendered as HTML pages inside the same file:
- One banner-headed page per lesson-topic, in course order, general-to-granular within each lesson.
- Every page: chapter overview paragraph, "words you must know" glossary, and color-coded callout boxes with fixed labels: IN ONE SENTENCE (yellow), ANALOGY (blue), REMEMBER / WORKED EXAMPLE (green), TRAP (red).
- Syntax breakdowns as tables (each argument position explained), numbered step lists, comparison tables, and a collapsible "Check yourself" quiz per page (details/summary).
- End with a memory card table: every key formula on one screen.
- Content comes from the course files, not memory; mark any added assumption.

Accuracy and quality checklist of what the algorithm does and identify the example inputs/assumptions. Then provide the visualizer prominently, followed by the explanation needed to interpret it and a compact exam-oriented recap.

For a list or source containing multiple algorithms, first show the extracted algorithm inventory, then teach them in the source's order. Keep each explanation focused and make the visualizer the primary teaching instrument.
