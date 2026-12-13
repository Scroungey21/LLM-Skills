/* WORLD 2 · CUDA (C). `pre` is given code shown locked above the editor; `post` is a hidden host harness. */
(function () {
const VEC_HOST = String.raw`
int main() {
    int N = 10, T = 4, i, ok = 1;
    float A[10], B[10], C[10];
    float *dA, *dB, *dC;
    for (i = 0; i < N; i++) { A[i] = i; B[i] = 2 * i; C[i] = -1; }
    cudaMalloc((void**)&dA, N * sizeof(float));
    cudaMalloc((void**)&dB, N * sizeof(float));
    cudaMalloc((void**)&dC, N * sizeof(float));
    cudaMemcpy(dA, A, N * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dB, B, N * sizeof(float), cudaMemcpyHostToDevice);
    vecAdd<<<(N + T - 1) / T, T>>>(dA, dB, dC, N);
    cudaMemcpy(C, dC, N * sizeof(float), cudaMemcpyDeviceToHost);
    for (i = 0; i < N; i++) if (C[i] != 3 * i) ok = 0;
    printf("vecAdd ok=%d (N=10, 3 blocks of 4 threads)\n", ok);
    return 0;
}`;
const VEC_KERNEL = String.raw`__global__ void vecAdd(float *A, float *B, float *C, int N) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < N) C[i] = A[i] + B[i];
}
`;
const MM_KERNEL = String.raw`__global__ void mmult(float *a, float *b, float *c, int N) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    int j = blockIdx.y;
    float s = 0;
    for (int k = 0; k < N; k++)
        s += b[k + N * j] * c[i + N * k];
    a[i + N * j] = s;
}
`;
const MM_HOST = String.raw`
int main() {
    int N = 4, T = 2, i, j, k, ok = 1;
    float a[16], b[16], c[16];
    float *da, *db, *dc;
    for (i = 0; i < N * N; i++) { b[i] = i % 5; c[i] = i % 3; }
    cudaMalloc((void**)&da, N * N * sizeof(float));
    cudaMalloc((void**)&db, N * N * sizeof(float));
    cudaMalloc((void**)&dc, N * N * sizeof(float));
    cudaMemcpy(db, b, N * N * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dc, c, N * N * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemset(da, 0, N * N * sizeof(float));
    dim3 threads(T);
    dim3 grid(N / T, N);
    mmult<<<grid, threads>>>(da, db, dc, N);
    cudaMemcpy(a, da, N * N * sizeof(float), cudaMemcpyDeviceToHost);
    for (j = 0; j < N; j++) for (i = 0; i < N; i++) {
        float s = 0;
        for (k = 0; k < N; k++) s += b[k + N * j] * c[i + N * k];
        if (a[i + N * j] != s) ok = 0;
    }
    printf("mmult ok=%d (4x4, grid 2 x 4, 2 threads per block)\n", ok);
    return 0;
}`;
const SUM_HOST = name => String.raw`
int main() {
    int N = 10, T = 4, i, total = -1;
    int a[10];
    int *da, *ds;
    for (i = 0; i < N; i++) a[i] = i + 1;
    cudaMalloc((void**)&da, N * sizeof(int));
    cudaMalloc((void**)&ds, sizeof(int));
    cudaMemcpy(da, a, N * sizeof(int), cudaMemcpyHostToDevice);
    cudaMemset(ds, 0, sizeof(int));
    ${name}<<<(N + T - 1) / T, T>>>(da, ds, N);
    cudaMemcpy(&total, ds, sizeof(int), cudaMemcpyDeviceToHost);
    printf("sum = %d\n", total);
    return 0;
}`.replace('${name}', name);
const mmExpected = () => { const N = 4, b = [], c = [], a = []; for (let i = 0; i < 16; i++) { b.push(i % 5); c.push(i % 3); } for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let s = 0; for (let k = 0; k < N; k++) s += b[k + N * j] * c[i + N * k]; a[i + N * j] = s; } return a; };

QUEST.world({
  id: 'cuda', name: 'CUDA', tag: 'WORLD 2', color: 'b', lang: 'cuda', file: 'prog.cu',
  blurb: 'One kernel, thousands of GPU threads.',
  sim: 'Your code runs on a simulated GPU: host and device memory are separate, every thread of every block really runs your kernel, out-of-bounds writes and data races are caught.',
  sys: [
    { t: 'Two worlds: host and device', x: 'The <b>host</b> is the CPU and its memory. The <b>device</b> is the GPU and its own memory. They cannot read each other: data must be <b>copied</b> across. Like a restaurant kitchen: ingredients in your home fridge are useless until you carry them over.', s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['?', '?', '?'], note: 'separate memories' } },
    { t: 'The kernel: one function, many threads', x: 'A <b>kernel</b> is a function marked <b>__global__</b>. You launch it with <b>name&lt;&lt;&lt;blocks, threads&gt;&gt;&gt;(args)</b> and the GPU runs one copy per thread, all at once.', s: { k: 'hd', host: ['main()'], dev: ['thread', 'thread', 'thread', 'thread'], arrow: 'run', on: [0, 1, 2, 3], note: 'launch: <<<1 block, 4 threads>>>' } },
    { t: 'Grid, blocks, threads', x: 'A launch is a <b>grid</b> of <b>blocks</b>; each block holds <b>threads</b> (at most 1024). Each thread knows its seat: <b>blockIdx.x</b> (which block) and <b>threadIdx.x</b> (which seat in the block). <b>blockDim.x</b> is the block size.', s: { k: 'cells', rows: [{ l: 'blockIdx.x', v: [0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2], c: 'a', cut: [4, 8] }, { l: 'threadIdx.x', v: [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3], c: 'd', cut: [4, 8] }], note: '3 blocks of 4 threads' } },
    { t: 'The global index', x: '<b>i = blockIdx.x * blockDim.x + threadIdx.x</b> gives every thread a unique element number. With N = 10 and T = 4 you need ⌈10/4⌉ = 3 blocks = 12 threads: the last two must do nothing, hence the guard <b>if (i &lt; N)</b>.', s: { k: 'cells', rows: [{ l: 'i = blockIdx.x * 4 + threadIdx.x', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], c: 'b', cut: [4, 8], dim: [10, 11] }], note: 'i = 10, 11 are idle (guard)' } },
    { t: 'Six host steps, always', x: '<b>1</b> cudaMalloc · <b>2</b> cudaMemcpy host→device · <b>3</b> launch · <b>4</b> synchronize · <b>5</b> cudaMemcpy device→host · <b>6</b> cudaFree. Compile with <b>nvcc prog.cu -o prog</b>.', s: { k: 'trace', head: ['#', 'call', 'where'], rows: [['1', 'cudaMalloc', 'host'], ['2', 'cudaMemcpy H→D', 'host'], ['3', 'kernel<<<B,T>>>', 'GPU'], ['4', 'synchronize', 'host waits'], ['5', 'cudaMemcpy D→H', 'host'], ['6', 'cudaFree', 'host']], hi: 2 } },
  ],
  cmds: [
    { g: 'Kernel and launch', items: [
      { n: '__global__', ex: '__global__ void vecAdd(float *A, float *B, float *C, int N)', a: [['__global__', 'this function is a kernel: runs on the GPU, launched from the CPU'], ['void', 'a kernel always returns void'], ['vecAdd', 'any name'], ['float *A, float *B, float *C, int N', 'arguments: device pointers and plain values']], x: 'Also: __device__ = GPU helper called from the GPU.' },
      { n: '<<< >>> launch', ex: 'vecAdd<<<B, T>>>(dA, dB, dC, N);', a: [['B', 'number of blocks: (N + T - 1) / T'], ['T', 'threads per block (max 1024)'], ['dA, dB, dC, N', 'kernel arguments: DEVICE pointers only']], x: 'Asynchronous: the CPU continues at once.' },
      { n: 'Built-in indices', ex: 'int i = blockIdx.x * blockDim.x + threadIdx.x;', a: [['blockIdx.x', 'which block am I in'], ['blockDim.x', 'threads per block'], ['threadIdx.x', 'my seat inside the block']], x: 'Read-only, set by CUDA. Also .y and .z, and gridDim.' },
      { n: 'dim3', ex: 'dim3 grid(N / T, N);', a: [['grid', 'variable name'], ['N / T', 'x size'], ['N', 'y size (z defaults to 1)']], x: 'Shape for 2D launches: mmult<<<grid, threads>>>(...).' },
    ], drills: [
      { q: 'Declare the global index i of a thread (1D).', a: ['int i = blockIdx.x * blockDim.x + threadIdx.x;'] },
      { q: 'Launch the kernel add with B blocks of T threads and arguments dA, dB.', a: ['add<<<B, T>>>(dA, dB);'], n: ['dA', 'dB'] },
      { q: 'Compute the number of blocks B (int) for N elements and T threads per block: ceil(N/T).', a: ['int B = (N + T - 1) / T;'] },
      { q: 'Write the guarded statement: C[i] = A[i] + B[i] only when i is a valid index (N elements).', a: ['if (i < N) C[i] = A[i] + B[i];', 'if (i < N) { C[i] = A[i] + B[i]; }', 'if (N > i) C[i] = A[i] + B[i];'] },
    ] },
    { g: 'Device memory', items: [
      { n: 'cudaMalloc', ex: 'cudaMalloc((void**)&dA, N * sizeof(float));', a: [['(void**)&dA', 'ADDRESS of the pointer that will receive the GPU address'], ['N * sizeof(float)', 'size in BYTES, not elements']], x: 'Pair every cudaMalloc with a cudaFree.' },
      { n: 'cudaMemcpy', ex: 'cudaMemcpy(dA, A, N * sizeof(float), cudaMemcpyHostToDevice);', a: [['dA', 'destination (comes FIRST)'], ['A', 'source'], ['N * sizeof(float)', 'bytes to copy'], ['cudaMemcpyHostToDevice', 'direction; cudaMemcpyDeviceToHost to read back']], x: 'The direction must agree with (dst, src).' },
      { n: 'cudaMemset', ex: 'cudaMemset(dA, 0, N * sizeof(float));', a: [['dA', 'device pointer'], ['0', 'byte value'], ['N * sizeof(float)', 'bytes']], x: 'Zero an output or an accumulator on the GPU.' },
      { n: 'cudaFree', ex: 'cudaFree(dA);', a: [['dA', 'the device pointer from cudaMalloc']], x: 'free() is for malloc, cudaFree() for cudaMalloc.' },
    ], drills: [
      { q: 'Allocate N floats on the GPU; the device pointer is dA.', a: ['cudaMalloc((void**)&dA, N * sizeof(float));', 'cudaMalloc(&dA, N * sizeof(float));'], n: ['&devPtr', 'bytes'] },
      { q: 'Copy the N floats of host array A to device array dA.', a: ['cudaMemcpy(dA, A, N * sizeof(float), cudaMemcpyHostToDevice);'], n: ['dst', 'src', 'bytes', 'kind'] },
      { q: 'Copy the N floats of device array dC back into host array C.', a: ['cudaMemcpy(C, dC, N * sizeof(float), cudaMemcpyDeviceToHost);'], n: ['dst', 'src', 'bytes', 'kind'] },
    ] },
    { g: 'Races, atomics, shared memory', items: [
      { n: 'atomicAdd', ex: 'atomicAdd(s, a[i]);', a: [['s', 'ADDRESS of the shared cell (a pointer)'], ['a[i]', 'value to add']], x: 'Indivisible read-add-write. A plain *s += a[i] loses updates.' },
      { n: 'atomicCAS', ex: 'atomicCAS(found, 0, 1)', a: [['found', 'address of the flag'], ['0', 'compare: only act if the flag is 0'], ['1', 'value to write']], x: 'Returns the OLD value: == 0 means "I was first".' },
      { n: '__shared__', ex: '__shared__ int sh[4];', a: [['__shared__', 'one copy per BLOCK, fast on-chip memory'], ['int sh[4]', 'array visible to the threads of this block only']], x: 'Other blocks cannot see it.' },
      { n: '__syncthreads', ex: '__syncthreads();', a: [], x: 'Barrier: all threads of the block wait here. Never inside an if that some threads skip.' },
      { n: 'cudaDeviceSynchronize', ex: 'cudaDeviceSynchronize();', a: [], x: 'Host waits until the GPU has finished.' },
    ], drills: [
      { q: 'Inside a kernel: add a[i] to the shared total that the pointer s points to, safely.', a: ['atomicAdd(s, a[i]);'], n: ['address', 'val'] },
      { q: 'Declare a block-shared int array named sh with 256 slots.', a: ['__shared__ int sh[256];'] },
    ] },
    { g: 'Timing and GFLOPS', items: [
      { n: 'cudaEventCreate', ex: 'cudaEventCreate(&start);', a: [['&start', 'address of a cudaEvent_t variable']], x: 'Makes a GPU timestamp object.' },
      { n: 'cudaEventRecord', ex: 'cudaEventRecord(start, 0);', a: [['start', 'the event'], ['0', 'stream (0 = default)']], x: 'Put one before and one after the launch.' },
      { n: 'cudaEventSynchronize', ex: 'cudaEventSynchronize(stop);', a: [['stop', 'event to wait for']], x: 'Blocks the host until the GPU reaches the event. Required before reading the time.' },
      { n: 'cudaEventElapsedTime', ex: 'cudaEventElapsedTime(&ms, start, stop);', a: [['&ms', 'address of a float: receives MILLISECONDS'], ['start', 'earlier event'], ['stop', 'later event']], x: 'GFLOPS = 2·N³ / seconds / 1e9 for an N×N product.' },
    ], drills: [
      { q: 'Store in the float ms the time between events start and stop.', a: ['cudaEventElapsedTime(&ms, start, stop);'], n: ['&ms', 'start', 'stop'] },
      { q: 'Record the event stop on the default stream.', a: ['cudaEventRecord(stop, 0);'], n: ['event', 'stream'] },
    ] },
  ],
  levels: [
    { id: 'cuda-hello', name: 'Hello, GPU', goal: 'Declare an empty kernel named kernel, launch it with 1 block of 1 thread, then print "Hello World!".',
      analogy: 'Ringing the bell of the GPU kitchen once, just to check somebody answers.',
      code: String.raw`#include <stdio.h>
«__global__» void kernel(void) { }
int main() {
    kernel<<<«1», «1»>>>();
    printf("Hello World!\n");
    return 0;
}`,
      steps: [
        { l: ['__global__'], t: '__global__ makes a kernel', x: 'This function will run on the GPU. It must return void. An empty body is legal.', s: { k: 'hd', host: ['main()'], dev: ['kernel'], note: 'kernel lives on the device' } },
        { l: ['kernel<<<'], t: 'Launch: <<<blocks, threads>>>', x: '1 block of 1 thread = exactly one GPU thread runs the kernel. A plain call kernel() is an error.', v: ['blocks = 1', 'threads = 1'], s: { k: 'hd', host: ['main()'], dev: ['thread 0'], arrow: 'run', on: [0], note: '<<<1, 1>>>' } },
        { l: ['printf'], t: 'The host carries on', x: 'The launch is asynchronous: the CPU does not wait unless you synchronize.', s: { k: 'hd', host: ['Hello World!'], dev: ['done'], note: 'host prints' } },
      ],
      contract: ['The kernel must be named kernel.', 'Print exactly "Hello World!\\n".'],
      hints: ['Launch syntax: name<<<blocks, threads>>>(arguments);'],
      uses: ['__global__', '<<<'],
      tests: [{ expect: [['out', '^Hello World!$', 'prints Hello World!'], ['stat', 'launches', 1, 'one kernel launch'], ['stat', 'threads', 1, 'exactly 1 GPU thread ran']] }] },

    { id: 'cuda-index', name: 'Global index and guard', goal: 'Write the kernel vecAdd: each thread computes its global index i and does C[i] = A[i] + B[i], only if i < N.',
      analogy: 'A hall of clerks: room number × desks per room + desk number = the page you stamp.',
      post: VEC_HOST,
      code: String.raw`__global__ void vecAdd(float *A, float *B, float *C, int N) {
    int i = «blockIdx.x» * «blockDim.x» + «threadIdx.x»;
    if («i < N») C[i] = A[i] + B[i];
}`,
      steps: [
        { l: ['__global__'], t: 'One thread = one element', x: 'The hidden host launches this with N = 10 and T = 4: 3 blocks, 12 threads.', v: ['N = 10', 'T = 4', 'blocks = 3'], s: { k: 'cells', rows: [{ l: 'A (device)', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], c: 'a' }, { l: 'B (device)', v: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18], c: 'a' }] } },
        { l: ['int i ='], t: 'Global index', x: '<b>blockIdx.x * blockDim.x</b> skips the threads of the blocks before mine; <b>+ threadIdx.x</b> adds my seat. Thread 2 of block 1: 1·4 + 2 = 6.', v: ['block 1, thread 2 → i = 6'], s: { k: 'cells', rows: [{ l: 'blockIdx.x', v: [0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2], c: 'a', cut: [4, 8], hi: [6] }, { l: 'threadIdx.x', v: [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3], c: 'd', cut: [4, 8], hi: [6] }, { l: 'i', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], c: 'b', cut: [4, 8], hi: [6] }] } },
        { l: ['if (i < N)'], t: 'The guard', x: 'Threads with i = 10 and 11 exist but have no element. Without <b>if (i &lt; N)</b> they write past the arrays.', v: ['i = 10, 11: do nothing'], s: { k: 'cells', rows: [{ l: 'i', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], c: 'b', cut: [4, 8], dim: [10, 11] }, { l: 'C[i] = A[i] + B[i]', v: [0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 'x', 'x'], c: 'c', cut: [4, 8], dim: [10, 11] }] } },
      ],
      contract: ['Kernel name vecAdd, parameters (float *A, float *B, float *C, int N).', 'A hidden host program launches it with N = 10, T = 4 and checks C.'],
      hints: ['i = blockIdx.x * blockDim.x + threadIdx.x', 'Index out of the array? You forgot if (i < N).'],
      uses: ['__global__'],
      tests: [{ expect: [['out', 'vecAdd ok=1', 'C[i] = A[i] + B[i] for all 10 elements'], ['stat', 'threads', 12, '12 threads ran, 2 of them idle']] }] },

    { id: 'cuda-host', name: 'The six host steps', goal: 'The kernel is given. Write main: allocate on the GPU, copy A and B in, launch with ceil(N/T) blocks, synchronize, copy C back, free.',
      analogy: 'Carry the ingredients to the restaurant, cook, carry the dishes home, clean the kitchen.',
      pre: VEC_KERNEL,
      code: String.raw`int main() {
    int N = 10, T = 4, i;
    float A[10], B[10], C[10];
    float *dA, *dB, *dC;
    for (i = 0; i < N; i++) { A[i] = i; B[i] = 2 * i; }
    cudaMalloc((void**)«&dA», N * sizeof(float));
    cudaMalloc((void**)&dB, N * sizeof(float));
    cudaMalloc((void**)&dC, «N * sizeof(float)»);
    cudaMemcpy(«dA, A», N * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dB, B, N * sizeof(float), «cudaMemcpyHostToDevice»);
    vecAdd<<<«(N + T - 1) / T», T>>>(dA, dB, dC, N);
    cudaDeviceSynchronize();
    cudaMemcpy(C, dC, N * sizeof(float), «cudaMemcpyDeviceToHost»);
    cudaFree(dA); cudaFree(dB); cudaFree(dC);
    printf("C[9] = %.0f\n", C[9]);
    return 0;
}`,
      steps: [
        { l: ['float A[10]', 'float *dA', 'for (i = 0'], t: 'Host data and device pointers', x: 'A, B, C live on the host. dA, dB, dC are just empty pointers for now.', s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['-', '-', '-'] } },
        { l: ['cudaMalloc((void**)&dA', 'cudaMalloc((void**)&dB', 'cudaMalloc((void**)&dC'], t: '1 · cudaMalloc', x: '<b>(void**)&dA</b>: the address of the pointer, so CUDA can fill it. Size in <b>bytes</b>: N * sizeof(float).', s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['dA', 'dB', 'dC'], note: 'empty GPU memory' } },
        { l: ['cudaMemcpy(dA', 'cudaMemcpy(dB'], t: '2 · copy in', x: '<b>(dst, src, bytes, kind)</b>. Destination first: dA, then A. Kind: cudaMemcpyHostToDevice.', s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['dA', 'dB', 'dC'], arrow: 'h2d', on: [0, 1] } },
        { l: ['vecAdd<<<'], t: '3 · launch', x: 'Blocks = <b>(N + T - 1) / T</b> = ceil(N/T) = 3. Pass the <b>device</b> pointers. Passing A instead of dA is an error.', v: ['blocks = 3', 'threads = 12'], s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['dA', 'dB', 'dC'], arrow: 'run', on: [0, 1, 2] } },
        { l: ['cudaDeviceSynchronize', 'cudaMemcpy(C'], t: '4, 5 · wait, copy out', x: 'Now destination is the host array C and the kind is cudaMemcpyDeviceToHost.', s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['dA', 'dB', 'dC'], arrow: 'd2h', on: [2] } },
        { l: ['cudaFree'], t: '6 · free', x: 'One cudaFree per cudaMalloc.', v: ['C[9] = 27'], s: { k: 'hd', host: ['A', 'B', 'C'], dev: ['-', '-', '-'], note: 'GPU memory released' } },
      ],
      contract: ['Use the names A, B, C (host arrays of 10 floats), N = 10, T = 4.', 'A[i] = i, B[i] = 2 * i. Free everything you cudaMalloc.'],
      hints: ['cudaMemcpy order is (destination, source, bytes, direction).', 'Sizes are bytes: N * sizeof(float).'],
      uses: ['cudaMalloc', 'cudaMemcpy', '<<<', 'cudaFree'],
      tests: [{ expect: [['var', 'C', [0, 3, 6, 9, 12, 15, 18, 21, 24, 27], 0, 'C = A + B back on the host'], ['stat', 'blocks', 3, 'launched ceil(10/4) = 3 blocks'], ['stat', 'leaks', 0, 'every cudaMalloc has its cudaFree'], ['nowarn', 'no partial copies']] }] },

    { id: 'cuda-mmult', name: 'Matrix kernel: navigating a 1D matrix', goal: 'a = b × c for N×N matrices stored as 1D arrays: element (column i, row j) is x[i + N*j]. One thread computes one element.',
      analogy: 'A cinema with numbered seats in one long line: seat = column + seats-per-row × row.',
      post: MM_HOST,
      code: String.raw`__global__ void mmult(float *a, float *b, float *c, int N) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    int j = «blockIdx.y»;
    float s = 0;
    for (int k = 0; k < N; k++)
        s += b[«k + N * j»] * c[«i + N * k»];
    a[«i + N * j»] = s;
}`,
      steps: [
        { l: ['__global__'], t: '1D storage of a 2D matrix', x: 'Row j starts at index <b>N·j</b>. Inside the row, column i is <b>i</b> further: <b>x[i + N*j]</b>.', v: ['N = 4: (i=3, j=2) → 3 + 4·2 = 11'], s: { k: 'mat', m: [{ l: 'index = i + N*j', n: 4, idx: 1, cell: [2, 3], c: 'a' }], note: 'row j = 2, column i = 3 → 11' } },
        { l: ['int i =', 'int j ='], t: 'Which element is mine?', x: 'The host launches <b>grid(N/T, N)</b>: N block rows, so <b>j = blockIdx.y</b> is my row. Along x the usual formula gives my column i.', v: ['i: column', 'j: row'], s: { k: 'mat', m: [{ l: 'a', n: 4, cell: [2, 3], c: 'c' }], note: 'this thread owns a[3 + 4*2]' } },
        { l: ['for (int k', 's +='], t: 'Walk row j of b, column i of c', x: '<b>b[k + N*j]</b>: row j fixed, k moves along the row. <b>c[i + N*k]</b>: column i fixed, k moves down the rows.', v: ['k = 0..N-1'], s: { k: 'mat', m: [{ l: 'b', n: 4, hr: [2], c: 'a' }, { l: 'c', n: 4, hc: [3], c: 'b' }, { l: 'a', n: 4, cell: [2, 3], c: 'c' }], note: 'row of b · column of c' } },
        { l: ['a[i + N * j] = s'], t: 'Write my element', x: 'Each thread writes a different cell: no race.', s: { k: 'mat', m: [{ l: 'a', n: 4, hr: [0, 1, 2, 3], c: 'c' }], note: '16 threads, 16 cells' } },
      ],
      contract: ['Kernel name mmult, parameters (float *a, float *b, float *c, int N).', 'Element (column i, row j) of any matrix x is x[i + N*j]. A hidden host checks the product.'],
      hints: ['b needs row j: b[k + N*j]. c needs column i: c[i + N*k].', 'j comes from blockIdx.y.'],
      uses: ['__global__', 'loop'],
      tests: [{ expect: [['out', 'mmult ok=1', 'a = b × c for all 16 elements'], ['stat', 'threads', 16, 'one thread per element']] }] },

    { id: 'cuda-grid', name: '2D launch and stopwatch', goal: 'The mmult kernel is given. Write main: copy b and c in, launch on grid(N/T, N) with threads(T), time it with events, copy a back, compute gflops.',
      analogy: 'A referee with a stopwatch: click before the race, click after, and only read it once the runners have finished.',
      pre: MM_KERNEL,
      code: String.raw`int main() {
    int N = 4, T = 2, i;
    float a[16], b[16], c[16], ms, gflops;
    float *da, *db, *dc;
    cudaEvent_t start, stop;
    for (i = 0; i < N * N; i++) { b[i] = i % 5; c[i] = i % 3; }
    cudaMalloc((void**)&da, N * N * sizeof(float));
    cudaMalloc((void**)&db, N * N * sizeof(float));
    cudaMalloc((void**)&dc, N * N * sizeof(float));
    cudaMemcpy(db, b, N * N * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dc, c, N * N * sizeof(float), cudaMemcpyHostToDevice);
    dim3 threads(«T»);
    dim3 grid(«N / T», «N»);
    cudaEventCreate(&start);
    cudaEventCreate(&stop);
    cudaEventRecord(«start», 0);
    mmult<<<«grid, threads»>>>(da, db, dc, N);
    cudaEventRecord(stop, 0);
    «cudaEventSynchronize»(stop);
    cudaEventElapsedTime(«&ms», start, stop);
    cudaMemcpy(a, da, N * N * sizeof(float), cudaMemcpyDeviceToHost);
    gflops = 2.0f * N * N * N / (ms / «1000.0f») / 1E9;
    cudaFree(da); cudaFree(db); cudaFree(dc);
    printf("a[5] = %.0f\n", a[5]);
    return 0;
}`,
      steps: [
        { l: ['cudaMalloc((void**)&da', 'cudaMemcpy(db', 'cudaMemcpy(dc'], t: 'Steps 1 and 2, as always', x: 'Three N·N matrices on the device; b and c copied in.', s: { k: 'hd', host: ['a', 'b', 'c'], dev: ['da', 'db', 'dc'], arrow: 'h2d', on: [1, 2] } },
        { l: ['dim3 threads', 'dim3 grid'], t: 'dim3: the shape of the launch', x: '<b>threads(T)</b>: T threads along x. <b>grid(N/T, N)</b>: N/T blocks across (they cover the N columns) and N block rows (one per matrix row).', v: ['N = 4, T = 2', 'grid = 2 × 4 blocks', '16 threads'], s: { k: 'cells', rows: [{ l: 'row j=0: blockIdx.x 0 | 1', v: ['t0', 't1', 't0', 't1'], c: 'a', cut: [2] }, { l: 'row j=1', v: ['t0', 't1', 't0', 't1'], c: 'a', cut: [2] }, { l: 'row j=2', v: ['t0', 't1', 't0', 't1'], c: 'a', cut: [2] }, { l: 'row j=3', v: ['t0', 't1', 't0', 't1'], c: 'a', cut: [2] }] } },
        { l: ['cudaEventCreate(&start)', 'cudaEventCreate(&stop)', 'cudaEventRecord(start'], t: 'Stopwatch: start', x: 'Create both events, then record <b>start</b> just before the launch.', s: { k: 'trace', head: ['time', 'event'], rows: [['t0', 'Record(start)'], ['', 'kernel runs'], ['', 'Record(stop)'], ['', 'Synchronize(stop)']], hi: 0 } },
        { l: ['mmult<<<', 'cudaEventRecord(stop', 'cudaEventSynchronize'], t: 'Launch, stop, and WAIT', x: 'The launch returns at once. <b>cudaEventSynchronize(stop)</b> makes the host wait until the GPU really got there. Without it the time is meaningless.', s: { k: 'trace', head: ['time', 'event'], rows: [['t0', 'Record(start)'], ['...', 'kernel runs'], ['t1', 'Record(stop)'], ['wait', 'Synchronize(stop)']], hi: 3 } },
        { l: ['cudaEventElapsedTime', 'gflops ='], t: 'Milliseconds to GFLOPS', x: 'ElapsedTime gives <b>milliseconds</b>: divide by 1000. An N×N product costs 2·N³ operations. <b>GFLOPS = 2·N³ / seconds / 1e9</b>.', v: ['ms → s: / 1000', 'flops = 2·N³'], s: { k: 'trace', head: ['quantity', 'formula'], rows: [['seconds', 'ms / 1000'], ['operations', '2 · N · N · N'], ['GFLOPS', 'ops / seconds / 1e9']], win: 2 } },
      ],
      contract: ['Use the names a, b, c (host, 16 floats), N = 4, T = 2, ms, gflops.', 'b[i] = i % 5, c[i] = i % 3.'],
      hints: ['grid(N / T, N) and threads(T), then mmult<<<grid, threads>>>(...).', 'Warning about the time? cudaEventSynchronize(stop) is missing.'],
      uses: ['dim3', '<<<', 'cudaEventRecord', 'cudaEventElapsedTime'],
      tests: [{ expect: [['fn', R => { const a = R.v('a'), w = mmExpected(); return w.every((x, i) => a[i] === x); }, 'a = b × c back on the host'], ['stat', 'blocks', 8, 'grid of 2 × 4 = 8 blocks'], ['nowarn', 'the time is read after cudaEventSynchronize(stop)'], ['fn', R => { const g = R.v('gflops'), w = 2 * 64 / (R.S.ms / 1000) / 1e9; return Math.abs(g - w) <= 1e-6 * w; }, 'gflops = 2·N³ / (ms / 1000) / 1e9']] }] },

    { id: 'cuda-sum', name: 'Sum without a race', goal: 'Write the kernel sum: every thread adds its element a[i] into the single total *s. A plain += is a race: use the atomic.',
      analogy: 'Ten people editing the same number on one whiteboard at the same moment: some edits vanish.',
      post: SUM_HOST('sum'),
      code: String.raw`__global__ void sum(int *a, int *s, int N) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < N) «atomicAdd»(«s», «a[i]»);
}`,
      steps: [
        { l: ['__global__'], t: 'Many threads, ONE cell', x: 'Unlike vector add, every thread writes the same place: *s.', s: { k: 'cells', rows: [{ l: 'a', v: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], c: 'a' }, { l: '*s', v: [0], c: 'c' }] } },
        { l: [], t: 'The naive version loses updates', x: '<b>*s += a[i]</b> is three steps: read, add, write. Two threads read 0 at the same time, both write: one addition disappears.', v: ['T1 reads 0', 'T2 reads 0', 'T1 writes 1', 'T2 writes 2 → 1 is lost'], s: { k: 'trace', head: ['thread', 'reads', 'writes'], rows: [['T1', '0', '1'], ['T2', '0', '2'], ['*s', '', '2, not 3']], hi: 2 } },
        { l: ['atomicAdd'], t: 'atomicAdd(address, value)', x: 'The read-add-write becomes one indivisible step. First argument is the <b>address</b>: s is already a pointer, so pass <b>s</b>, not *s.', v: ['sum = 55'], s: { k: 'cells', rows: [{ l: 'a', v: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], c: 'a' }, { l: '*s', v: [55], c: 'b' }], note: 'correct, but threads queue up' } },
      ],
      contract: ['Kernel name sum, parameters (int *a, int *s, int N).', 'Hidden host: a = 1..10, expects sum = 55.'],
      hints: ['RACE CONDITION means two threads did a plain write to *s.', 'atomicAdd(s, a[i]);'],
      tests: [{ expect: [['out', '^sum = 55$', 'total = 55']] }] },

    { id: 'cuda-tree', name: 'Shared-memory reduction tree', goal: 'Each block sums its 4 elements in __shared__ memory by halving the active threads, then thread 0 does one atomicAdd per block.',
      analogy: 'A knockout tournament: 4 players, 2 matches, 1 final. log2(4) = 2 rounds.',
      post: SUM_HOST('sumTree'),
      code: String.raw`__global__ void sumTree(int *a, int *s, int N) {
    «__shared__» int sh[4];
    int t = threadIdx.x;
    int i = blockIdx.x * blockDim.x + t;
    sh[t] = (i < N) ? a[i] : 0;
    «__syncthreads»();
    for (int step = blockDim.x / 2; step > 0; step /= 2) {
        if (t < step) sh[t] += sh[«t + step»];
        __syncthreads();
    }
    if («t == 0») atomicAdd(s, «sh[0]»);
}`,
      steps: [
        { l: ['__shared__', 'sh[t] ='], t: 'Each thread loads its slot', x: '<b>__shared__ int sh[4]</b>: one array per block. Thread t stores its element in sh[t] (0 if past N).', s: { k: 'cells', rows: [{ l: 'sh in block 0', v: [1, 2, 3, 4], c: 'a' }] } },
        { l: ['__syncthreads();\n    for'], t: 'Barrier', x: 'Nobody may read sh before everyone has written it.', s: { k: 'cells', rows: [{ l: 'sh (all written)', v: [1, 2, 3, 4], c: 'a', hi: [0, 1, 2, 3] }], note: '__syncthreads()' } },
        { l: ['for (int step', 'if (t < step)'], t: 'Round 1: step = 2', x: 'Threads 0 and 1 are active: <b>sh[t] += sh[t + step]</b>. sh[0] = 1+3, sh[1] = 2+4.', v: ['step = 2'], s: { k: 'cells', rows: [{ l: 'before', v: [1, 2, 3, 4], c: 'a' }, { l: 'after step 2', v: [4, 6, 3, 4], c: 'c', hi: [0, 1], dim: [2, 3] }] } },
        { l: ['__syncthreads();\n    }'], t: 'Round 2: step = 1', x: 'Barrier, then only thread 0: sh[0] = 4 + 6 = 10. The barrier is <b>outside</b> the if: every thread must reach it.', v: ['step = 1'], s: { k: 'cells', rows: [{ l: 'after step 1', v: [10, 6, 3, 4], c: 'c', hi: [0], dim: [1, 2, 3] }] } },
        { l: ['if (t == 0)'], t: 'One atomicAdd per block', x: 'Thread 0 adds the block total to *s. 3 atomic adds instead of 10.', v: ['10 + 26 + 19 = 55'], s: { k: 'cells', rows: [{ l: 'block totals', v: [10, 26, 19], c: 'c' }, { l: '*s', v: [55], c: 'b' }] } },
      ],
      contract: ['Kernel name sumTree, parameters (int *a, int *s, int N), shared array sh of 4 ints.', 'Hidden host: 3 blocks of 4 threads, a = 1..10, expects 55.'],
      hints: ['The thread index inside the block is threadIdx.x.', 'Put __syncthreads() after the if, not inside it.'],
      uses: ['__shared__', '__syncthreads', 'atomicAdd'],
      tests: [{ expect: [['out', '^sum = 55$', 'total = 55']] }] },

    { id: 'cuda-fermat', name: 'GPU Fermat with atomicCAS', goal: 'Each thread tests x = x0 + its global id, then jumps by stride (the total thread count). The first to find a perfect square claims the flag with atomicCAS and writes *fx.',
      analogy: 'Eight people open every eighth box in a row; the first to find the prize hits the buzzer and the rest stop.',
      post: String.raw`
int main() {
    int N = 2929, x0 = 55, B = 2, T = 4, found = 0, fx = 0, y;
    int *dfound, *dfx;
    cudaMalloc((void**)&dfound, sizeof(int));
    cudaMalloc((void**)&dfx, sizeof(int));
    cudaMemset(dfound, 0, sizeof(int));
    cudaMemset(dfx, 0, sizeof(int));
    fermat<<<B, T>>>(N, x0, B * T, dfound, dfx);
    cudaMemcpy(&fx, dfx, sizeof(int), cudaMemcpyDeviceToHost);
    y = (int)(sqrt((float)(fx * fx - N)) + 0.5);
    printf("x = %d: %d x %d\n", fx, fx - y, fx + y);
    return 0;
}`,
      code: String.raw`__global__ void fermat(int N, int x0, int stride, int *found, int *fx) {
    int x = x0 + «blockIdx.x * blockDim.x + threadIdx.x»;
    while («*found == 0») {
        int y2 = x * x - N;
        int y = (int)(sqrt((float)y2) + 0.5);
        if (y * y == y2 && «atomicCAS»(found, 0, 1) == 0)
            *fx = «x»;
        x += «stride»;
    }
}`,
      steps: [
        { l: ['int x = x0'], t: 'Each thread starts on its own x', x: 'x0 = 55, 8 threads: thread with global id g starts at 55 + g.', s: { k: 'cells', rows: [{ l: 'first x of threads 0..7', v: [55, 56, 57, 58, 59, 60, 61, 62], c: 'a', cut: [4] }] } },
        { l: ['while (*found == 0)', 'x += stride'], t: 'Stride loop', x: 'After each test, <b>x += stride</b> (8): the threads interleave, no x is tested twice. Everyone stops when the shared flag *found becomes 1.', v: ['stride = B·T = 8'], s: { k: 'cells', rows: [{ l: 'iteration 1', v: [55, 56, 57, 58, 59, 60, 61, 62], c: 'a', cut: [4] }, { l: 'iteration 2', v: [63, 64, 65, 66, 67, 68, 69, 70], c: 'a', cut: [4], hi: [2] }] } },
        { l: ['int y2', 'int y ='], t: 'Perfect square test', x: 'Thread 2, second iteration: 65² - 2929 = 1296 = 36².', v: ['x = 65, y = 36'], s: { k: 'trace', head: ['x', 'x² - N', 'square?'], rows: [['57', '320', 'no'], ['65', '1296', '36²']], win: 1 } },
        { l: ['atomicCAS', '*fx = x'], t: 'atomicCAS: first finder wins', x: '<b>atomicCAS(found, 0, 1)</b>: if *found is 0, set it to 1. It returns the old value, so <b>== 0</b> means "I was first": only that thread writes *fx.', v: ['*found: 0 → 1', '*fx = 65'], s: { k: 'cells', rows: [{ l: '*found', v: [1], c: 'c' }, { l: '*fx', v: [65], c: 'b' }], note: '29 × 101 = 2929' } },
      ],
      contract: ['Kernel name fermat, parameters (int N, int x0, int stride, int *found, int *fx).', 'Hidden host: N = 2929, x0 = 55, 2 blocks of 4 threads.'],
      hints: ['The loop condition reads the shared flag: while (*found == 0).', 'Put the square test first: y * y == y2 && atomicCAS(...) == 0.'],
      uses: ['atomicCAS', 'loop'],
      tests: [{ expect: [['out', '^x = 65: 29 x 101$', 'finds x = 65, factors 29 × 101']] }] },
  ],
});
})();
