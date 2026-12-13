# Course pack format

`course/course.json`: `{ title, page_title, tagline, search, order: ["a.js", "b.js"] }`.
Each pack file calls `QUEST.world({...})` once.

## World

```js
QUEST.world({
  id: 'mpi',            // short, letters only; used in routes (#mpi-sys, #mpi-cmd)
  name: 'MPI', tag: 'WORLD 1',
  color: 'a',           // a cyan | b green | d pink (add .c-x in engine.css for more)
  lang: 'mpi',          // 'mpi' | 'cuda' | 'py'  -> which compiler + simulator
  file: 'prog.c',       // shown above the editor
  blurb: 'one line for the map',
  sim: 'one honest sentence on what the simulator does',
  sys:   [ { t: 'title', x: 'html, <b> allowed, <= 45 words', s: SCENE } ],
  cmds:  [ { g: 'group name',
             items:  [ { n: 'MPI_Send', ex: 'MPI_Send(&x, 1, MPI_INT, 3, 7, MPI_COMM_WORLD);',
                         a: [ ['&x', 'buffer'], ['1', 'count'], ... ],   // each text is found left-to-right in ex and coloured
                         x: 'one trap or note' } ],
             drills: [ { q: 'Send 1 int x to rank 3 with tag 7.',
                         a: ['MPI_Send(&x, 1, MPI_INT, 3, 7, MPI_COMM_WORLD);'],   // accepted answers (first is shown by SHOW ANSWER)
                         n: ['buf','count','type','dest','tag','comm'] } ] } ],     // argument names for feedback
  levels: [ LEVEL ],
});
```

Drill matching: whitespace-insensitive, a trailing `;` is optional, `+` and `*` operands may be in any order. List other valid forms in `a`.

## Level

```js
{ id: 'mpi-ring',                 // unique; routes #mpi-ring-watch / -fill / -code
  name: 'Ring token',
  goal: 'what the program must do, one or two sentences',
  analogy: 'everyday picture',
  pre:  '...',                    // optional GIVEN code, shown locked above the editor, prepended before compiling
  post: '...',                    // optional HIDDEN test harness appended after the learner code (e.g. a main() that calls their kernel)
  code: String.raw`...«gap»...`,  // the reference solution. «...» marks a gap. Use String.raw so \n in printf survives.
  steps: [ { l: ['substring of the line(s) to highlight', '$last occurrence', 12],
             t: 'step title', x: 'explanation html', v: ['var = value'], s: SCENE } ],
  contract: ['names / texts the tests rely on'],
  hints: ['shown after 1st failure', 'after 2nd', ...],
  uses: ['MPI_Scatter', 'a|b', '<<<', '__shared__', 'loop', '.h'],   // must appear (call names; '<<<' = kernel launch; '.name' = method)
  forbid: [['printf', 'reason']],
  tests: [ { np: 4, sync: true, label: 'optional', expect: [ EXPECT ] } ] }
```

`steps[].l`: a string highlights the line(s) spanned by its FIRST occurrence in the solution (may contain `\n` to disambiguate); prefix `$` for the LAST occurrence; a number is a line number. `[]` highlights nothing (for "what would go wrong" steps).

Tests options: `np` (MPI ranks), `sync: true` (MPI_Send blocks until received: use it whenever deadlock matters), `max` (step budget).

### EXPECT kinds

| form | passes when |
|---|---|
| `['out', 'regex', 'label']` | program output matches (multiline regex) |
| `['lines', n, 'label']` | exactly n non-empty output lines |
| `['sends', n, 'label']` | MPI: total Send/Isend/Sendrecv count |
| `['var', 'name', value|[values], rank, 'label']` | variable in main (or a global / Python top level) equals value; arrays compare element-wise |
| `['ret', 'fn', [args], expected, 'label']` | Python function returns expected (tuples as arrays, `None` as `null`) |
| `['dist', 'qc', {'00': .5, '11': .5}, 'label']` | circuit variable's measurement distribution (Qiskit bit order c1c0), tolerance 0.02 |
| `['dist', 'fn', [args], {...}, 'label']` | same, for the circuit returned by a function |
| `['stat', key, n, 'label']` | CUDA: `launches`, `threads`, `blocks`, `leaks`, `ms` |
| `['nowarn', 'label']` | CUDA: no simulator warnings (partial memcpy, unsynchronised timing) |
| `['fn', R => bool, 'label']` | escape hatch: `R.v(name, rank)` reads a variable, `R.out`, `R.S`, `R.sends` |

Prefer behaviour tests over `uses`. Use `uses` only when the level is about a specific instruction that behaviour cannot prove.

## SCENE (diagram) types

All are `{ k: type, ..., note: 'caption' }`. Colour letters: a cyan, b green, c yellow, d pink, e red, o orange, f lavender.

- `procs`: `{ n, lab: ['line1|line2', ...], hi: [i], bad: [i], dim: [i], msg: [from, to, 'text'] }` - boxes for ranks/processes, optional message arrow.
- `ring`: `{ n, at: i, val: 10 }` - ring of ranks with a token (`at: -1` for none).
- `cells`: `{ rows: [ { l: 'label', v: [...], c: 'a', hi: [i], dim: [i], cut: [i] } ] }` - arrays; `cut` inserts a gap before those indices (pieces per rank / per block).
- `mat`: `{ m: [ { l: 'A', n: 4, c: 'a', hr: [rows], hc: [cols], cell: [row, col], idx: 1 } ] }` - square matrices side by side; `idx` prints the 1D index.
- `hd`: `{ host: ['A','B'], dev: ['dA','dB'], arrow: 'h2d'|'d2h'|'run', on: [i] }` - host vs device memory.
- `circ`: `{ q: 2, ops: [['H',0], ['cx',0,1], ['cz',1,0], ['|'], ['M',0]] }` - quantum circuit.
- `bars`: `{ lab: [...], v: [0.5, -0.5, ...], hi: i }` - amplitudes / probabilities.
- `trace`: `{ head: [...], rows: [[...]], hi: i, win: i }` - a small table (hand traces, checklists).

## Language subsets the simulators accept

**C (mpi, cuda):** `#include` (ignored), `#define NAME expr`, functions, `int long float double char` (+ pointers, 1D/2D arrays, initialiser lists), `if/else`, `for`, `while`, `break/continue/return`, all usual operators incl. `?:`, `++ --`, compound assignment, casts, `sizeof`, `&x`, `*p`, `p[i]`, `malloc/free`, `printf`, `sqrt ceil floor abs pow`. Integer division truncates when both operands are integer-typed. Not supported: `struct`, `switch`, `do-while`, function-like macros, pointer-to-pointer arithmetic, `scanf`.

**MPI:** Init, Finalize, Comm_rank, Comm_size, Send, Recv, Sendrecv, Isend, Irecv, Wait, Bcast, Scatter, Gather, Scatterv, Gatherv, Reduce, Allreduce, Barrier, Wtime, Abort; datatypes INT LONG LONG_LONG FLOAT DOUBLE CHAR; ops SUM MAX MIN PROD. Checks: call order (Init first, Finalize last), argument count and kind by position, datatype vs C type, collective mismatch, root agreement, buffer overruns, deadlock (reports the line each rank is stuck on).

**CUDA:** `__global__` kernels, `<<<blocks, threads>>>` with ints or `dim3`, `blockIdx/threadIdx/blockDim/gridDim`, cudaMalloc/Free/Memcpy/Memset, cudaDeviceSynchronize, cudaEvent Create/Record/Synchronize/ElapsedTime, atomicAdd/CAS/Max/Min, `__shared__`, `__syncthreads`. Checks: host pointer passed to a kernel, host touching device memory, memcpy direction vs pointers, sizes in bytes, >1024 threads per block, out-of-bounds (missing guard), two threads plain-writing one cell (race), leaks (`stat leaks`), unsynchronised timing (warning). Launches are capped at 20000 threads: keep N small.

**Python (py):** `def`, `if/elif/else`, `while`, `for x in range()/list`, tuples and unpacking, lists, strings, `in`, chained comparisons, `// % **`, `and or not`, `True False None`, `;`-separated statements, keyword arguments; builtins `print range len int abs min max sum round pow(a,b,m) isqrt gcd sqrt floor ceil pi math.*`. Not supported: classes, comprehensions, slices, f-strings, `lambda`, `try`.

**Qiskit:** `QuantumCircuit(n, m)`, `QuantumRegister/ClassicalRegister`, `h x y z s t cx cz ccx mcx measure measure_all barrier` (qubit index, list, or range), `AerSimulator().run(qc, shots=).result().get_counts()`, `transpile`. Up to 10 qubits.
