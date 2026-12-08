# Substrate ladders and Mode B scenario patterns

Starting points only. Before showing any rung as REAL, confirm it against the current spec or datasheet for the exact part, speed grade or protocol version in the lesson, and put the source in the reference card. Anything you cannot confirm is SIM.

Rule: every rung names (a) the physical or software operation, (b) the unit it works in, (c) the real identifier a student can look up (register, pin, signal, field, syscall).

## Mode A ladders (virtual ↔ physical)

**Ethernet 25G/100G electrical lane** (the example's PHY tab, extended)
header field `0x45` → byte in a frame buffer (SRAM cell: 6 transistors) → MAC hands 64-bit words to PCS → 64b/66b block + scrambler → RS-FEC encode → SerDes: parallel word loaded on a clock edge, serialized → driver: voltage level on a differential pair → NRZ symbol per 38.8 ps unit interval (25.78125 GBd) → cable or optic (VCSEL/laser driver → light) → receiver: CDR recovers clock from transitions, slicer samples at the eye center → deserializer → FEC decode → MAC checks FCS.

**DRAM bit (DDR4/DDR5)**
byte in a cache line → memory controller issues ACT (row) then RD/WR (column) → wordline raises access transistor gate → charge on a cell capacitor of tens of fF shares with the bitline → sense amplifier resolves a few tens of mV to a full level → data crosses the I/O gating on a strobe edge (DQS) → burst on the bus. Charge leaks; the row is refreshed within the 64 ms retention window (tREFW).

**CPU register / pipeline**
instruction bytes in L1I → fetch on clock edge → decode → register file read (SRAM) → ALU: CMOS gates, signal settles within one cycle → result captured by edge-triggered flip-flop (master and slave latch) with setup and hold times → forwarded or written back. Name the clock domain and its period.

**NAND flash (SSD)**
host LBA → FTL maps to (channel, die, block, page) → program: charge placed on floating gate or charge-trap layer by incremental pulses (ISPP) → threshold voltage Vt shifted → read: wordline stepped through reference voltages, sense amplifiers compare → LDPC corrects raw bit errors → erase works on a whole block. Name page size, block size, and measured tPROG/tR from the datasheet.

**NVMe write (hybrid A and B)**
`write(2)` → block layer → NVMe driver writes a 64-byte submission queue entry in host memory → rings the doorbell: a posted PCIe memory write (TLP) to the controller's BAR register → controller DMA-reads the SQE and data over PCIe → media program → completion queue entry written to host memory → MSI-X interrupt → driver reads CQE, phase bit toggles.

**Optical coherent link** (as in the example)
client bits → framing (OTN/400ZR) → oFEC → symbol mapper (DP-16QAM) → DAC → IQ modulators on a tunable laser at 1550.12 nm → fiber (attenuation, dispersion) → coherent receiver: local oscillator beat, ADC, DSP equalization → decode. Show OSNR and pre-FEC BER from the datasheet.

**Wi-Fi / radio**
frame bytes → scrambler, convolutional/LDPC encode → interleave → map to subcarriers (QAM) → IFFT → cyclic prefix → DAC → upconvert to carrier → antenna. Receiver reverses it with channel estimation from preamble training fields. Name the standard (802.11ax), MCS, bandwidth.

**CPU ↔ OS boundary (syscall)**
user code executes `syscall` → CPU switches to ring 0 using the address in the LSTAR MSR → kernel entry stub swaps stacks → dispatch by `rax` → handler runs → `sysret`. Show the register values and the privilege level at each rung. Mitigations (KPTI, retpoline) change the real cost: label SIM unless measured.

**Crypto primitive (AES)**
plaintext byte → 4×4 state matrix → SubBytes (S-box table or AES-NI hardware) → ShiftRows → MixColumns (GF(2^8) arithmetic) → AddRoundKey (XOR) → 10/12/14 rounds. Name the instruction (`AESENC`) and cycles from the vendor manual.

## Mode B scenario patterns (virtual-only)

Each hop lists: `caller → callee`, named API, exact payload, clock + timestamps, wait state with cause and duration. Typical lanes and waits:

**Database commit (PostgreSQL)**
client `COMMIT` message (`Q` frame, length-prefixed) → backend appends commit record to WAL buffer → `XLogFlush` → `fsync(2)`/`fdatasync` on the WAL segment (wait: device flush latency) → optional synchronous replica ack (wait: network RTT + replica fsync) → `CommandComplete` to client. Failure: replica unreachable; commit blocks until `synchronous_commit` timeout policy applies.

**HTTP request with TLS 1.3**
`ClientHello` record (`16 03 01 …`) → ServerHello and encrypted extensions → Finished → application data. Each hop: bytes on the wire, TCP segment boundaries, RTT wait, handshake secret derivation step named per RFC 8446 §7.1. Failure: lost segment, RTO per RFC 6298.

**Distributed consensus (Raft)**
leader `AppendEntries` RPC (term, prevLogIndex, entries) → follower persists to log (wait: fsync) → ack → leader advances commitIndex when a majority acked → applies to state machine. Clocks: election timeout randomized, heartbeat interval. Failure: leader partition, election, term bump.

**Kubernetes pod scheduling**
`POST /api/v1/namespaces/{ns}/pods` → apiserver admission → etcd write (Raft inside) → scheduler watch event → bind (`POST .../binding`) → kubelet watch → CRI `RunPodSandbox` / `CreateContainer` → status patch. Waits: watch propagation, image pull, readiness probe period.

## Time lane vocabulary

Block types: `compute` (solid), `wait` (hatched, empty, labeled with cause and duration), `propagation` (hatched, labeled with distance and speed), `queue` (hatched, labeled with depth), `timeout` (outlined, red edge), `fail` (red). Every block has start, end, unit, source. Axis unit changes per lesson (ps for a lane, µs for a link, ms for a commit). Never mix units on one axis without a break marker.
