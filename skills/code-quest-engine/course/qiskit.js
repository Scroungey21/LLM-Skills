/* WORLD 3 · Python: classical factoring (Fermat, Shor) + Qiskit circuits. */
QUEST.world({
  id: 'qk', name: 'QISKIT', tag: 'WORLD 3', color: 'd', lang: 'py', file: 'lab.py',
  blurb: 'Fermat and Shor in Python, then quantum circuits.',
  sim: 'Your Python runs in a mini interpreter. Functions are called with several inputs and their return values compared. Circuits run on a real statevector simulator, so any circuit with the right measurement statistics passes.',
  sys: [
    { t: 'Two halves of this world', x: 'The exam\'s third exercise has a <b>classical</b> part (Fermat and Shor\'s period finding, plain Python) and a <b>quantum</b> part (circuits in Qiskit). You must be able to write both factoring algorithms from memory.', s: { k: 'trace', head: ['part', 'tool', 'levels'], rows: [['classical', 'Python: isqrt, gcd, pow', 'Fermat, period, Shor'], ['quantum', 'Qiskit circuits', 'Bell, dense coding, DJ, Grover']], note: 'classical first' } },
    { t: 'A qubit is two amplitudes', x: 'A qubit is <b>a|0⟩ + b|1⟩</b>. Measuring gives 0 with probability a² and 1 with probability b². The <b>H</b> gate turns |0⟩ into an equal mix: 50 / 50.', s: { k: 'bars', lab: ['|0⟩', '|1⟩'], v: [0.71, 0.71], note: 'after H: both amplitudes 0.71 → 50% each' } },
    { t: 'A circuit is wires and boxes', x: 'Each qubit is a wire starting in |0⟩. Gates are boxes placed left to right. <b>qc.h(0)</b> puts an H box on wire 0. A two-qubit gate like <b>qc.cx(0, 1)</b> links a control (dot) to a target (⊕).', s: { k: 'circ', q: 2, ops: [['H', 0], ['cx', 0, 1]], note: 'H then CNOT = Bell pair' } },
    { t: 'Measure: wires to bits', x: '<b>qc.measure([0, 1], [0, 1])</b> copies qubit 0 into classical bit 0 and qubit 1 into bit 1. <b>Trap:</b> Qiskit prints the bits as <b>c1 c0</b>: qubit 0 is the RIGHT character.', s: { k: 'circ', q: 2, ops: [['X', 0], ['M', 0], ['M', 1]], note: 'q0 = 1, q1 = 0 prints "01"' } },
    { t: 'Python tools for factoring', x: '<b>isqrt(n)</b>: integer square root, rounded down. <b>gcd(a, b)</b>: greatest common divisor. <b>pow(a, e, N)</b>: a to the power e, modulo N. <b>//</b> is integer division, <b>%</b> is the remainder.', s: { k: 'trace', head: ['call', 'result'], rows: [['isqrt(527)', '22'], ['gcd(26, 91)', '13'], ['pow(3, 3, 91)', '27'], ['17 // 5', '3'], ['17 % 5', '2']] } },
  ],
  cmds: [
    { g: 'Python tools for factoring', items: [
      { n: 'isqrt', ex: 'x = isqrt(N)', a: [['x', 'result: largest integer with x*x <= N'], ['N', 'a non-negative integer']], x: 'from math import isqrt. To get the ceiling: if x*x < N: x += 1.' },
      { n: 'gcd', ex: 'p = gcd(x - 1, N)', a: [['x - 1', 'first number'], ['N', 'second number']], x: 'from math import gcd. gcd(15, 10) = 5.' },
      { n: 'pow (modular)', ex: 'x = pow(a, r // 2, N)', a: [['a', 'base'], ['r // 2', 'exponent (integer division)'], ['N', 'modulus: result is a^(r/2) mod N']], x: 'Three arguments = fast modular power.' },
      { n: 'def / return', ex: 'return x - y, x + y, iterations', a: [['x - y', 'first returned value'], ['x + y', 'second'], ['iterations', 'third']], x: 'Several values separated by commas come back as a tuple. Blocks are defined by indentation and a colon.' },
    ], drills: [
      { q: 'Store the integer square root of N in x.', a: ['x = isqrt(N)'] },
      { q: 'Store in p the greatest common divisor of x - 1 and N.', a: ['p = gcd(x - 1, N)', 'p = gcd(N, x - 1)'], n: ['a', 'b'] },
      { q: 'Store in x the value a^(r/2) mod N (r is even).', a: ['x = pow(a, r // 2, N)'], n: ['base', 'exponent', 'modulus'] },
    ] },
    { g: 'Circuit and one-qubit gates', items: [
      { n: 'QuantumCircuit', ex: 'qc = QuantumCircuit(2, 2)', a: [['qc', 'the circuit variable'], ['2', 'number of qubits (wires), all start in |0⟩'], ['2', 'number of classical bits for results']], x: 'from qiskit import QuantumCircuit' },
      { n: 'qc.h', ex: 'qc.h(0)', a: [['0', 'qubit index (or a list like [0, 1])']], x: 'Hadamard: |0⟩ → (|0⟩+|1⟩)/√2. Makes superposition. H·H = identity.' },
      { n: 'qc.x', ex: 'qc.x(0)', a: [['0', 'qubit index']], x: 'NOT: |0⟩ ↔ |1⟩.' },
      { n: 'qc.z', ex: 'qc.z(0)', a: [['0', 'qubit index']], x: 'Phase flip: |1⟩ → -|1⟩. Invisible alone, decisive in interference.' },
      { n: 'qc.s', ex: 'qc.s(0)', a: [['0', 'qubit index']], x: '|1⟩ → i|1⟩. S·S = Z.' },
    ], drills: [
      { q: 'Create a circuit named qc with 3 qubits and 2 classical bits.', a: ['qc = QuantumCircuit(3, 2)'], n: ['qubits', 'classical bits'] },
      { q: 'Apply a Hadamard to qubit 0 of qc.', a: ['qc.h(0)'], n: ['qubit'] },
      { q: 'Flip the phase of |1⟩ on qubit 1.', a: ['qc.z(1)'], n: ['qubit'] },
    ] },
    { g: 'Two-qubit gates, measure, run', items: [
      { n: 'qc.cx', ex: 'qc.cx(0, 1)', a: [['0', 'control: the qubit that is tested'], ['1', 'target: flipped when the control is 1']], x: 'CNOT. H on the control then CNOT = entanglement.' },
      { n: 'qc.cz', ex: 'qc.cz(1, 0)', a: [['1', 'control'], ['0', 'target']], x: 'Sign -1 on |11⟩ only. Symmetric.' },
      { n: 'qc.measure', ex: 'qc.measure([0, 1], [0, 1])', a: [['[0, 1]', 'qubits to read'], ['[0, 1]', 'classical bits that store them']], x: 'Result strings print c1 c0.' },
      { n: 'Run and count', ex: 'counts = AerSimulator().run(qc, shots=1024).result().get_counts()', a: [['AerSimulator()', 'the simulator'], ['qc', 'the circuit'], ['shots=1024', 'number of repetitions'], ['.result().get_counts()', 'dict like {"00": 512, "11": 512}']], x: 'from qiskit_aer import AerSimulator' },
    ], drills: [
      { q: 'CNOT with control qubit 0 and target qubit 1.', a: ['qc.cx(0, 1)'], n: ['control', 'target'] },
      { q: 'Measure qubits 0 and 1 into classical bits 0 and 1.', a: ['qc.measure([0, 1], [0, 1])'], n: ['qubits', 'classical bits'] },
    ] },
  ],
  levels: [
    { id: 'py-fermat', name: 'Fermat factorization', goal: 'Write fermat_factor(N): return (p, q, iterations) with N = p × q, by finding x such that x² - N is a perfect square.',
      analogy: 'Walk away from the middle of a square-ish field one step at a time until the leftover strip is itself a perfect square.',
      code: String.raw`from math import isqrt

def fermat_factor(N):
    if N % 2 == 0:
        return 2, N // 2, 0
    x = «isqrt(N)»
    if x * x < N:
        x += 1
    iterations = 0
    while True:
        iterations += 1
        y_squared = «x * x - N»
        y = isqrt(y_squared)
        if «y * y == y_squared»:
            return «x - y», «x + y», iterations
        «x += 1»`,
      steps: [
        { l: ['if N % 2 == 0', 'return 2, N // 2, 0'], t: 'Even numbers are trivial', x: 'Fermat needs N odd. If N is even, the answer is 2 and N // 2, with 0 iterations.', s: { k: 'trace', head: ['N', 'answer'], rows: [['10', '2 × 5']] } },
        { l: ['x = isqrt(N)', 'if x * x < N', 'x += 1\n    iterations'], t: 'Start at the ceiling of √N', x: 'N = x² - y² = (x - y)(x + y). The smallest possible x is ⌈√N⌉. isqrt rounds down, so add 1 unless N is a perfect square. N = 527: isqrt = 22, 22² = 484 &lt; 527, so x = 23.', v: ['N = 527', 'x = 23'], s: { k: 'trace', head: ['x', 'x² - N', 'perfect square?'], rows: [['23', '?', '']], hi: 0 } },
        { l: ['while True', 'iterations += 1', 'y_squared =', 'y = isqrt(y_squared)'], t: 'Compute y² = x² - N', x: 'x = 23: 529 - 527 = 2. Then y = isqrt(2) = 1.', v: ['iterations = 1', 'y_squared = 2', 'y = 1'], s: { k: 'trace', head: ['x', 'x² - N', 'perfect square?'], rows: [['23', '2', '?']], hi: 0 } },
        { l: ['if y * y == y_squared'], t: 'Perfect square test', x: 'If y·y gives back y_squared exactly, it is a perfect square. 1·1 = 1 ≠ 2: no.', s: { k: 'trace', head: ['x', 'x² - N', 'perfect square?'], rows: [['23', '2', 'no (1·1 ≠ 2)']], hi: 0 } },
        { l: ['x += 1\n'], t: 'Next candidate', x: 'x = 24: 576 - 527 = 49, y = 7, and 7·7 = 49: yes.', v: ['iterations = 2', 'x = 24', 'y = 7'], s: { k: 'trace', head: ['x', 'x² - N', 'perfect square?'], rows: [['23', '2', 'no'], ['24', '49', '7²']], win: 1 } },
        { l: ['return x - y, x + y, iterations'], t: 'Factors: x - y and x + y', x: 'p = 24 - 7 = 17, q = 24 + 7 = 31. Iterations = (p + q)/2 - ⌈√N⌉ + 1: close factors mean few steps.', v: ['527 = 17 × 31', '2 iterations'], s: { k: 'trace', head: ['x', 'y', 'x - y', 'x + y'], rows: [['24', '7', '17', '31']], win: 0 } },
      ],
      contract: ['Function name fermat_factor, one parameter N.', 'Return three values: smaller factor, larger factor, iterations (count the first test as 1). Even N returns (2, N // 2, 0).'],
      hints: ['After x = isqrt(N), bump x by one if x * x < N.', 'Count the iteration at the top of the loop, before testing.'],
      tests: [{ expect: [['ret', 'fermat_factor', [527], [17, 31, 2]], ['ret', 'fermat_factor', [35], [5, 7, 1]], ['ret', 'fermat_factor', [3233], [53, 61, 1]], ['ret', 'fermat_factor', [161], [7, 23, 3]], ['ret', 'fermat_factor', [1363], [29, 47, 2]], ['ret', 'fermat_factor', [10], [2, 5, 0], 'even N: fermat_factor(10) → (2, 5, 0)']] }] },

    { id: 'py-period', name: 'Period finding', goal: 'Write find_period(a, N): the smallest r > 0 with a^r mod N = 1.',
      analogy: 'A clock with N positions: keep multiplying by a and count the steps until the hand is back on 1.',
      code: String.raw`def find_period(a, N):
    r = «1»
    value = a % N
    while «value != 1»:
        value = («value * a») % N
        «r += 1»
    return r`,
      steps: [
        { l: ['r = 1', 'value = a % N'], t: 'Start with a¹', x: 'a = 7, N = 15: value = 7, r = 1.', v: ['r = 1', 'value = 7'], s: { k: 'trace', head: ['r', '7^r mod 15'], rows: [['1', '7']], hi: 0 } },
        { l: ['while value != 1', 'value = (value * a) % N', 'r += 1'], t: 'Multiply by a, mod N, count', x: 'Never compute the huge power: keep only the remainder. 7·7 = 49 → 4. 4·7 = 28 → 13. 13·7 = 91 → 1.', v: ['values: 7, 4, 13, 1'], s: { k: 'trace', head: ['r', '7^r mod 15'], rows: [['1', '7'], ['2', '4'], ['3', '13'], ['4', '1']], win: 3 } },
        { l: ['return r'], t: 'r is the period', x: 'The value came back to 1 after r = 4 steps. This loop is the part a quantum computer speeds up.', v: ['r = 4'], s: { k: 'cells', rows: [{ l: '7^r mod 15 repeats', v: [7, 4, 13, 1, 7, 4, 13, 1], c: 'a', cut: [4], hi: [3, 7] }], note: 'period 4' } },
      ],
      contract: ['Function name find_period, parameters (a, N).', 'Assume gcd(a, N) = 1.'],
      hints: ['Start with value = a % N and r = 1.', 'Loop while value != 1.'],
      tests: [{ expect: [['ret', 'find_period', [7, 15], 4], ['ret', 'find_period', [3, 91], 6], ['ret', 'find_period', [2, 33], 10], ['ret', 'find_period', [4, 21], 3], ['ret', 'find_period', [2, 10403], 5100]] }] },

    { id: 'py-shor', name: 'Shor: period to factors', goal: 'Write find_period(a, N) again and shor(N, a): return (p, q), or None when this a fails.',
      analogy: 'A combination lock: the period is the secret number; two gcds turn it into the two keys. Some choices of a give a useless number: try another.',
      code: String.raw`from math import gcd

def find_period(a, N):
    r = 1
    value = a % N
    while value != 1:
        value = (value * a) % N
        r += 1
    return r

def shor(N, a):
    d = «gcd(a, N)»
    if d > 1:
        return d, N // d
    r = find_period(a, N)
    if «r % 2 != 0»:
        return None
    x = pow(a, «r // 2», N)
    if x == «N - 1»:
        return None
    p = gcd(«x - 1», N)
    q = gcd(«x + 1», N)
    return p, q`,
      steps: [
        { l: ['d = gcd(a, N)', 'if d > 1', 'return d, N // d'], t: 'Lucky shortcut', x: 'If a already shares a factor with N, the gcd IS a factor: done. N = 15, a = 3 → 3 and 5.', s: { k: 'trace', head: ['check', 'result'], rows: [['gcd(a, N) > 1 ?', 'factor found, stop']], hi: 0 } },
        { l: ['r = find_period(a, N)'], t: 'Find the period', x: 'N = 91, a = 3: 3, 9, 27, 81, 61, 1 → r = 6.', v: ['r = 6'], s: { k: 'trace', head: ['r', '3^r mod 91'], rows: [['1', '3'], ['2', '9'], ['3', '27'], ['4', '81'], ['5', '61'], ['6', '1']], win: 5 } },
        { l: ['if r % 2 != 0', 'return None\n    x'], t: 'Failure 1: r odd', x: 'We need r/2 to be an integer. N = 21, a = 4 gives r = 3: return None, try another a.', s: { k: 'trace', head: ['check', 'if it fails'], rows: [['r even ?', 'None: new a']], hi: 0 } },
        { l: ['x = pow(a, r // 2, N)', 'if x == N - 1', 'return None\n    p'], t: 'Failure 2: x ≡ -1', x: 'x = a^(r/2) mod N. If x = N - 1 (that is -1 mod N) the gcds are trivial. N = 33, a = 2: x = 32. Here: x = 3³ = 27, fine.', v: ['x = 27'], s: { k: 'trace', head: ['check', 'if it fails'], rows: [['r even ?', 'ok'], ['x ≠ N - 1 ?', 'None: new a']], hi: 1 } },
        { l: ['p = gcd(x - 1, N)', 'q = gcd(x + 1, N)', 'return p, q'], t: 'Two gcds give the factors', x: '(x - 1)(x + 1) = a^r - 1 is a multiple of N, so each bracket grabs one prime. gcd(26, 91) = 13, gcd(28, 91) = 7.', v: ['91 = 13 × 7'], s: { k: 'trace', head: ['gcd', 'value'], rows: [['gcd(26, 91)', '13'], ['gcd(28, 91)', '7']], win: 0 } },
      ],
      contract: ['Function names find_period(a, N) and shor(N, a).', 'shor returns (gcd(x - 1, N), gcd(x + 1, N)) in that order, (d, N // d) for the lucky case, or None on failure.'],
      hints: ['Order of the checks: gcd, period, r even, x != N - 1, the two gcds.', 'x = pow(a, r // 2, N).'],
      tests: [{ expect: [['ret', 'shor', [15, 7], [3, 5]], ['ret', 'shor', [91, 3], [13, 7]], ['ret', 'shor', [33, 5], [11, 3]], ['ret', 'shor', [21, 4], null, 'r odd: shor(21, 4) → None'], ['ret', 'shor', [33, 2], null, 'x ≡ -1: shor(33, 2) → None'], ['ret', 'shor', [15, 3], [3, 5], 'lucky gcd: shor(15, 3) → (3, 5)'], ['ret', 'shor', [10403, 2], [103, 101]]] }] },

    { id: 'q-bell', name: 'Bell state', goal: 'Build the circuit qc: H on qubit 0, CNOT 0 → 1, measure both. Result: only 00 and 11, half each.',
      analogy: 'Two coins glued by magic: each lands randomly, but always the same as the other.',
      code: String.raw`from qiskit import QuantumCircuit

qc = QuantumCircuit(«2», 2)
qc.«h»(0)
qc.cx(«0», «1»)
qc.measure([0, 1], «[0, 1]»)`,
      steps: [
        { l: ['qc = QuantumCircuit'], t: 'Two wires, two bits', x: '<b>QuantumCircuit(qubits, classical bits)</b>. Both qubits start in |0⟩.', v: ['state |00⟩'], s: { k: 'circ', q: 2, ops: [], note: '|00⟩' } },
        { l: ['qc.h(0)'], t: 'H on qubit 0', x: 'Qubit 0 becomes half 0, half 1. State: (|00⟩ + |01⟩)/√2 in Qiskit order q1q0.', s: { k: 'circ', q: 2, ops: [['H', 0]], note: 'q0 in superposition' } },
        { l: ['qc.cx(0, 1)'], t: 'CNOT: control 0, target 1', x: 'When q0 is 1, q1 flips. The two branches become |00⟩ and |11⟩: the qubits are <b>entangled</b>.', s: { k: 'circ', q: 2, ops: [['H', 0], ['cx', 0, 1]], note: '(|00⟩ + |11⟩)/√2' } },
        { l: ['qc.measure'], t: 'Measure both', x: 'Qubit list, then classical bit list. Outcomes: 00 or 11, about 50% each. Never 01 or 10.', s: { k: 'bars', lab: ['00', '01', '10', '11'], v: [0.5, 0, 0, 0.5], note: 'probabilities' } },
      ],
      contract: ['The circuit variable must be named qc.'],
      hints: ['H goes on the control qubit, before the CNOT.'],
      tests: [{ expect: [['dist', 'qc', { '00': 0.5, '11': 0.5 }, 'measures 00 and 11, 50% each']] }] },

    { id: 'q-dense', name: 'Superdense coding', goal: 'Write dense(gate) with gate in "I", "X", "Z", "XZ": Bell pair, Alice applies Z and/or X on qubit 0, Bob decodes with CNOT then H, measure. Return the circuit.',
      analogy: 'Alice and Bob each hold half of a torn banknote. By folding her half one of four ways, Alice sends two bits with one object.',
      code: String.raw`from qiskit import QuantumCircuit

def dense(gate):
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    if 'Z' in gate:
        qc.«z»(0)
    if 'X' in gate:
        qc.«x»(0)
    qc.«cx»(0, 1)
    qc.«h»(0)
    qc.measure([0, 1], [0, 1])
    return «qc»`,
      steps: [
        { l: ['qc.h(0)\n    qc.cx(0, 1)\n    if'], t: 'Share a Bell pair', x: 'Alice keeps qubit 0, Bob keeps qubit 1.', s: { k: 'circ', q: 2, ops: [['H', 0], ['cx', 0, 1]], note: 'shared pair' } },
        { l: ["if 'Z' in gate", 'qc.z(0)', "if 'X' in gate", 'qc.x(0)'], t: 'Alice encodes two bits', x: 'On <b>her qubit only</b>: nothing (00), X (01), Z (10), Z then X (11). Each choice gives a different Bell state.', v: ['I→00', 'X→01', 'Z→10', 'XZ→11'], s: { k: 'circ', q: 2, ops: [['H', 0], ['cx', 0, 1], ['|'], ['Z', 0], ['X', 0]], note: 'example: message 11' } },
        { l: ['qc.cx(0, 1)\n    qc.h(0)\n    qc.measure'], t: 'Bob decodes: CNOT then H', x: 'The reverse of making the pair: it turns the four Bell states back into 00, 01, 10, 11.', s: { k: 'circ', q: 2, ops: [['H', 0], ['cx', 0, 1], ['|'], ['Z', 0], ['X', 0], ['|'], ['cx', 0, 1], ['H', 0], ['M', 0], ['M', 1]] } },
        { l: ['qc.measure', 'return qc'], t: 'Read the two bits', x: 'Message bits are (q0, q1) but Qiskit prints <b>c1 c0</b>. So Z (message 10) prints "01" and X (message 01) prints "10".', s: { k: 'trace', head: ['Alice', 'message q0q1', 'Qiskit prints'], rows: [['I', '00', '00'], ['X', '01', '10'], ['Z', '10', '01'], ['Z, X', '11', '11']] } },
      ],
      contract: ['Function name dense, one parameter gate (a string).', 'Apply Z before X. Return the circuit.'],
      hints: ['Bob\'s decoding is CNOT(0, 1) first, then H(0).'],
      tests: [{ expect: [['dist', 'dense', ['I'], { '00': 1 }, 'dense("I") prints 00'], ['dist', 'dense', ['X'], { '10': 1 }, 'dense("X") prints 10'], ['dist', 'dense', ['Z'], { '01': 1 }, 'dense("Z") prints 01'], ['dist', 'dense', ['XZ'], { '11': 1 }, 'dense("XZ") prints 11']] }] },

    { id: 'q-dj', name: 'Deutsch-Jozsa', goal: 'Write dj(kind) for n = 2 inputs: kind "constant" (f = 0) or "balanced" (f = x0 XOR x1). One oracle call: all-zero result means constant.',
      analogy: 'One question to a sealed box tells you whether every coin inside shows the same face.',
      code: String.raw`from qiskit import QuantumCircuit

def dj(kind):
    n = 2
    qc = QuantumCircuit(«n + 1», n)
    qc.«x»(n)
    qc.h(n)
    for q in range(n):
        qc.h(q)
    if kind == 'balanced':
        qc.cx(0, «n»)
        qc.cx(1, n)
    for q in «range(n)»:
        qc.«h»(q)
    for q in range(n):
        qc.measure(q, q)
    return qc`,
      steps: [
        { l: ['qc = QuantumCircuit(n + 1, n)', 'qc.x(n)', 'qc.h(n)'], t: 'Ancilla in |−⟩', x: 'n input qubits plus one extra (the ancilla, qubit n). X then H puts it in (|0⟩ - |1⟩)/√2. That minus sign is what lets the oracle write its answer as a phase.', s: { k: 'circ', q: 3, ops: [['X', 2], ['H', 2]], note: 'q2 = ancilla' } },
        { l: ['for q in range(n):\n        qc.h(q)\n    if'], t: 'H on every input', x: 'All 4 inputs 00, 01, 10, 11 at once.', s: { k: 'circ', q: 3, ops: [['X', 2], ['H', 2], ['H', 0], ['H', 1]] } },
        { l: ["if kind == 'balanced'", 'qc.cx(0, n)', 'qc.cx(1, n)'], t: 'The oracle, called once', x: 'Constant f = 0: no gate. Balanced f = x0 XOR x1: a CNOT from each input to the ancilla.', s: { k: 'circ', q: 3, ops: [['X', 2], ['H', 2], ['H', 0], ['H', 1], ['|'], ['cx', 0, 2], ['cx', 1, 2], ['|']], note: 'balanced oracle' } },
        { l: ['for q in range(n):\n        qc.h(q)\n    for'], t: 'H again: interference', x: 'For a constant f everything adds up on |00⟩. For a balanced f it cancels there.', s: { k: 'circ', q: 3, ops: [['X', 2], ['H', 2], ['H', 0], ['H', 1], ['|'], ['cx', 0, 2], ['cx', 1, 2], ['|'], ['H', 0], ['H', 1]] } },
        { l: ['qc.measure(q, q)', 'return qc'], t: 'Measure the inputs', x: '"00" → constant. Anything else → balanced. Classical worst case: 2^(n-1) + 1 = 3 queries; quantum: 1.', s: { k: 'trace', head: ['kind', 'measured', 'queries'], rows: [['constant', '00', '1'], ['balanced', '11', '1']] } },
      ],
      contract: ['Function name dj, one parameter kind ("constant" or "balanced").', 'n = 2 inputs, ancilla = qubit 2, measure inputs q into bit q. Return the circuit.'],
      hints: ['The ancilla needs X then H.', 'Do not measure the ancilla.'],
      tests: [{ expect: [['dist', 'dj', ['constant'], { '00': 1 }, 'dj("constant") measures 00'], ['dist', 'dj', ['balanced'], { '11': 1 }, 'dj("balanced") measures 11 (not 00)']] }] },

    { id: 'q-grover', name: 'Grover search (2 qubits)', goal: 'Find the marked state |10⟩ among 4 with one Grover round: superposition, oracle (flip the sign of |10⟩), diffuser, measure.',
      analogy: 'Four identical boxes. The oracle secretly turns one box upside down; the diffuser makes the upside-down one stand tall.',
      code: String.raw`from qiskit import QuantumCircuit

qc = QuantumCircuit(2, 2)
qc.h([0, 1])
qc.x(0)
qc.«cz»(1, 0)
qc.x(«0»)
qc.h([0, 1])
qc.«x»([0, 1])
qc.cz(1, 0)
qc.x([0, 1])
qc.«h»([0, 1])
qc.measure([0, 1], [0, 1])`,
      steps: [
        { l: ['qc.h([0, 1])\nqc.x(0)'], t: 'Uniform superposition', x: 'H on both qubits: the 4 states each have amplitude 0.5.', s: { k: 'bars', lab: ['00', '01', '10', '11'], v: [0.5, 0.5, 0.5, 0.5], note: 'all equal' } },
        { l: ['qc.x(0)\nqc.cz(1, 0)\nqc.x(0)'], t: 'Oracle: flip the sign of |10⟩', x: 'CZ flips the sign of |11⟩ only. To target |10⟩ (q1 = 1, q0 = 0), wrap it: <b>X on qubit 0</b>, CZ, <b>X on qubit 0</b>.', s: { k: 'bars', lab: ['00', '01', '10', '11'], v: [0.5, 0.5, -0.5, 0.5], hi: 2, note: 'marked amplitude is negative' } },
        { l: ['qc.h([0, 1])\nqc.x([0, 1])\nqc.cz(1, 0)\nqc.x([0, 1])\nqc.h([0, 1])'], t: 'Diffuser: reflect about the mean', x: 'Always the same five lines: H, X, CZ, X, H on all qubits. The mean is 0.25; reflecting sends 0.5 to 0 and -0.5 to 1.', s: { k: 'bars', lab: ['00', '01', '10', '11'], v: [0, 0, 1, 0], hi: 2, note: 'marked amplitude = 1' } },
        { l: ['qc.measure'], t: 'Measure', x: 'N = 4, M = 1: R = ⌊π/4 · √4⌋ = 1 round and P = 100%. More rounds would make it worse.', v: ['R = 1', 'P = 100%'], s: { k: 'circ', q: 2, ops: [['H', 0], ['H', 1], ['|'], ['X', 0], ['cz', 1, 0], ['X', 0], ['|'], ['H', 0], ['H', 1], ['X', 0], ['X', 1], ['cz', 1, 0], ['X', 0], ['X', 1], ['H', 0], ['H', 1], ['M', 0], ['M', 1]] } },
      ],
      contract: ['The circuit variable must be named qc (2 qubits, 2 bits).', 'Marked state: |10⟩, printed "10".'],
      hints: ['Oracle for |10⟩: x(0), cz(1, 0), x(0).', 'Diffuser: h, x, cz, x, h.'],
      tests: [{ expect: [['dist', 'qc', { '10': 1 }, 'measures 10 with probability 100%']] }] },

    { id: 'q-fermat', name: 'Quantum Fermat', goal: 'N = 527, candidates x = 23 + index (index on 2 qubits). Grover marks index 1 (x = 24, since 24² - 527 = 49 = 7²). Then finish classically: x, y, p, q.',
      analogy: 'Grover finds the right drawer in one go; opening it and reading the label is ordinary arithmetic.',
      code: String.raw`from math import isqrt
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

N = 527
x0 = 23
qc = QuantumCircuit(2, 2)
qc.h([0, 1])
qc.x(«1»)
qc.cz(1, 0)
qc.x(1)
qc.h([0, 1])
qc.x([0, 1])
qc.cz(1, 0)
qc.x([0, 1])
qc.h([0, 1])
qc.measure([0, 1], [0, 1])
counts = AerSimulator().run(qc, shots=1024).result().get_counts()
best = max(counts, key=counts.get)
x = x0 + int(best, «2»)
y = isqrt(«x * x - N»)
p = «x - y»
q = «x + y»`,
      steps: [
        { l: ['N = 527', 'x0 = 23'], t: 'Four candidates on two qubits', x: 'Index 00, 01, 10, 11 stands for x = 23, 24, 25, 26. Their x² - N: 2, 49, 98, 149.', s: { k: 'trace', head: ['index', 'x', 'x² - N'], rows: [['00', '23', '2'], ['01', '24', '49 = 7²'], ['10', '25', '98'], ['11', '26', '149']], win: 1 } },
        { l: ['qc.x(1)\nqc.cz(1, 0)\nqc.x(1)'], t: 'Oracle marks index 01', x: 'Target |01⟩ (q1 = 0, q0 = 1): this time the X wrap goes on <b>qubit 1</b>.', s: { k: 'bars', lab: ['23', '24', '25', '26'], v: [0.5, -0.5, 0.5, 0.5], hi: 1, note: 'x = 24 is marked' } },
        { l: ['qc.h([0, 1])\nqc.x([0, 1])'], t: 'Diffuser', x: 'Same five lines as before. One round is enough for 4 candidates.', s: { k: 'bars', lab: ['23', '24', '25', '26'], v: [0, 1, 0, 0], hi: 1, note: 'x = 24 with certainty' } },
        { l: ['counts =', 'best =', 'x = x0 + int(best, 2)'], t: 'Run and read the index', x: 'get_counts gives {"01": 1024}. <b>max(counts, key=counts.get)</b> picks the most frequent string; <b>int(best, 2)</b> reads it as binary: 1. So x = 24.', v: ['best = "01"', 'x = 24'], s: { k: 'trace', head: ['bitstring', 'count'], rows: [['01', '1024']], win: 0 } },
        { l: ['y = isqrt', 'p = x - y', 'q = x + y'], t: 'Classical finish', x: 'y = √(576 - 527) = 7, p = 17, q = 31.', v: ['527 = 17 × 31'], s: { k: 'trace', head: ['x', 'y', 'p', 'q'], rows: [['24', '7', '17', '31']], win: 0 } },
      ],
      contract: ['Use the names qc, x, y, p, q, with N = 527 and x0 = 23.', 'The circuit must put index 01 at 100%.'],
      hints: ['Which qubit is 0 in |01⟩? q1. That is the one to wrap with X.', 'p = x - y, q = x + y.'],
      tests: [{ expect: [['dist', 'qc', { '01': 1 }, 'the circuit measures index 01'], ['var', 'x', 24, 0, 'x = 24'], ['var', 'p', 17, 0, 'p = 17'], ['var', 'q', 31, 0, 'q = 31']] }] },
  ],
});
