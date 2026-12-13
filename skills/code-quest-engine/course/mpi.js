/* WORLD 1 · MPI (C). Gaps are marked «like this» inside the reference code. */
QUEST.world({
  id: 'mpi', name: 'MPI', tag: 'WORLD 1', color: 'a', lang: 'mpi', file: 'prog.c',
  blurb: 'Many processes, private memory, messages.',
  sim: 'Your code is compiled by a mini C compiler, then run as P separate ranks. Blocked ranks are detected, so a deadlock is reported with the line each rank is stuck on.',
  sys: [
    { t: 'One program, P copies', x: '<b>mpirun -np 4 ./prog</b> starts the <b>same</b> program 4 times. Each copy is a <b>process</b> with a number, its <b>rank</b> (0 to size-1). Think of 4 cooks in 4 separate kitchens following one recipe.', s: { k: 'procs', n: 4, lab: ['rank 0|size 4', 'rank 1|size 4', 'rank 2|size 4', 'rank 3|size 4'], note: 'same code, only rank differs' } },
    { t: 'Memory is private', x: 'Each rank has its <b>own</b> copy of every variable. Setting <b>x = 5</b> in rank 0 changes nothing in rank 1. This is the number one trap.', s: { k: 'procs', n: 4, lab: ['rank 0|x = 5', 'rank 1|x = ?', 'rank 2|x = ?', 'rank 3|x = ?'], hi: [0], dim: [1, 2, 3], note: 'x = 5 stays inside rank 0' } },
    { t: 'Messages are the only bridge', x: 'To share data a rank must <b>send</b> it and another must <b>receive</b> it. A Send and a Recv are a matched pair: same partner, same <b>tag</b>, same communicator. If they do not match, the Recv waits forever.', s: { k: 'procs', n: 4, lab: ['rank 0|Send', 'rank 1|Recv', 'rank 2|', 'rank 3|'], hi: [0, 1], msg: [0, 1, 'x = 5, tag 7'], note: 'courier carries a copy' } },
    { t: 'Collectives: everybody calls', x: 'A <b>collective</b> (Bcast, Scatter, Gather, Reduce) is called by <b>every</b> rank on the same line. The root cuts, shares or combines. One call replaces many Send/Recv pairs.', s: { k: 'cells', rows: [{ l: 'root array', v: [0, 1, 2, 3, 4, 5, 6, 7], c: 'a', cut: [2, 4, 6] }, { l: 'after Scatter: rank 0 | 1 | 2 | 3', v: [0, 1, 2, 3, 4, 5, 6, 7], c: 'b', cut: [2, 4, 6] }], note: 'Scatter: one piece per rank' } },
    { t: 'The skeleton never changes', x: 'Every program: <b>MPI_Init</b> first, ask <b>size</b> and <b>rank</b>, branch on rank, <b>MPI_Finalize</b> last. Compile with <b>mpicc prog.c -o prog</b>, run with <b>mpirun -np 4 ./prog</b>.', s: { k: 'trace', head: ['order', 'call', 'job'], rows: [['1', 'MPI_Init', 'start MPI'], ['2', 'MPI_Comm_size', 'how many?'], ['3', 'MPI_Comm_rank', 'who am I?'], ['4', 'your work', 'if (rank == 0) ...'], ['5', 'MPI_Finalize', 'stop MPI']], note: 'learn this order by heart' } },
  ],
  cmds: [
    { g: 'Start, stop, who am I', items: [
      { n: 'MPI_Init', ex: 'MPI_Init(&argc, &argv);', a: [['&argc', 'address of main\'s argument count'], ['&argv', 'address of main\'s argument list']], x: 'Must be the FIRST MPI call.' },
      { n: 'MPI_Comm_size', ex: 'MPI_Comm_size(MPI_COMM_WORLD, &size);', a: [['MPI_COMM_WORLD', 'communicator: the group that can talk (everyone)'], ['&size', 'address where the number of processes is written']], x: 'Same value on every rank.' },
      { n: 'MPI_Comm_rank', ex: 'MPI_Comm_rank(MPI_COMM_WORLD, &rank);', a: [['MPI_COMM_WORLD', 'communicator'], ['&rank', 'address where MY id (0..size-1) is written']], x: 'The only value that differs between copies.' },
      { n: 'MPI_Finalize', ex: 'MPI_Finalize();', a: [], x: 'No argument. Nothing MPI may come after it.' },
    ], drills: [
      { q: 'Start MPI inside main(int argc, char *argv[]).', a: ['MPI_Init(&argc, &argv);'], n: ['&argc', '&argv'] },
      { q: 'Store this process\'s id in the int variable rank.', a: ['MPI_Comm_rank(MPI_COMM_WORLD, &rank);'], n: ['comm', '&rank'] },
      { q: 'Store the number of processes in the int variable size.', a: ['MPI_Comm_size(MPI_COMM_WORLD, &size);'], n: ['comm', '&size'] },
    ] },
    { g: 'Point to point', items: [
      { n: 'MPI_Send', ex: 'MPI_Send(&message, 1, MPI_INT, next, tag, MPI_COMM_WORLD);', a: [['&message', 'buffer: where the data is'], ['1', 'count: how many elements (not bytes)'], ['MPI_INT', 'datatype of each element'], ['next', 'destination rank'], ['tag', 'label to tell messages apart'], ['MPI_COMM_WORLD', 'communicator']], x: 'Blocking: for big messages it waits until the receiver takes it.' },
      { n: 'MPI_Recv', ex: 'MPI_Recv(&message, 1, MPI_INT, prev, tag, MPI_COMM_WORLD, MPI_STATUS_IGNORE);', a: [['&message', 'buffer to fill'], ['1', 'maximum count'], ['MPI_INT', 'datatype'], ['prev', 'source rank (or MPI_ANY_SOURCE)'], ['tag', 'must equal the Send tag'], ['MPI_COMM_WORLD', 'communicator'], ['MPI_STATUS_IGNORE', 'we do not need sender info']], x: 'Blocks until a matching message arrives.' },
      { n: 'MPI_Sendrecv', ex: 'MPI_Sendrecv(&out, 1, MPI_INT, next, 0, &in, 1, MPI_INT, prev, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);', a: [['&out, 1, MPI_INT, next, 0', 'send side: buffer, count, type, dest, tag'], ['&in, 1, MPI_INT, prev, 0', 'receive side: buffer, count, type, source, tag'], ['MPI_COMM_WORLD', 'communicator'], ['MPI_STATUS_IGNORE', 'status']], x: 'Send and receive in one call: cannot deadlock.' },
      { n: 'MPI_Isend / MPI_Irecv / MPI_Wait', ex: 'MPI_Irecv(&in, 1, MPI_INT, prev, 0, MPI_COMM_WORLD, &req);', a: [['&in, 1, MPI_INT, prev, 0, MPI_COMM_WORLD', 'same six as Recv'], ['&req', 'request handle, finish later with MPI_Wait(&req, MPI_STATUS_IGNORE)']], x: 'Non-blocking: returns at once. Post Irecv first, then Isend, then Wait.' },
    ], drills: [
      { q: 'Send 1 int stored in x to rank 3 with tag 7.', a: ['MPI_Send(&x, 1, MPI_INT, 3, 7, MPI_COMM_WORLD);'], n: ['buf', 'count', 'type', 'dest', 'tag', 'comm'] },
      { q: 'Receive 1 int into x from rank 0 with tag 7. Ignore the status.', a: ['MPI_Recv(&x, 1, MPI_INT, 0, 7, MPI_COMM_WORLD, MPI_STATUS_IGNORE);'], n: ['buf', 'count', 'type', 'source', 'tag', 'comm', 'status'] },
      { q: 'Send the 100 doubles of the array v to rank next with tag 0.', a: ['MPI_Send(v, 100, MPI_DOUBLE, next, 0, MPI_COMM_WORLD);', 'MPI_Send(&v[0], 100, MPI_DOUBLE, next, 0, MPI_COMM_WORLD);'], n: ['buf', 'count', 'type', 'dest', 'tag', 'comm'] },
      { q: 'Compute the right neighbour in a ring: store it in next.', a: ['next = (rank + 1) % size;'] },
    ] },
    { g: 'Collectives', items: [
      { n: 'MPI_Bcast', ex: 'MPI_Bcast(B, SIZE*SIZE, MPI_INT, 0, MPI_COMM_WORLD);', a: [['B', 'buffer: read on the root, overwritten on everyone else'], ['SIZE*SIZE', 'count of elements'], ['MPI_INT', 'datatype'], ['0', 'root: the rank that owns the data'], ['MPI_COMM_WORLD', 'communicator']], x: 'One to all. Every rank calls it.' },
      { n: 'MPI_Scatter', ex: 'MPI_Scatter(a, m, MPI_INT, ap, m, MPI_INT, 0, MPI_COMM_WORLD);', a: [['a, m, MPI_INT', 'send side on the root: big array, count PER RANK, type'], ['ap, m, MPI_INT', 'receive side on each rank: small array, count, type'], ['0', 'root'], ['MPI_COMM_WORLD', 'communicator']], x: 'Trap: the count is per rank, never the total.' },
      { n: 'MPI_Gather', ex: 'MPI_Gather(cp, m, MPI_INT, c, m, MPI_INT, 0, MPI_COMM_WORLD);', a: [['cp, m, MPI_INT', 'each rank\'s piece'], ['c, m, MPI_INT', 'root\'s big array, count per rank, type'], ['0', 'root'], ['MPI_COMM_WORLD', 'communicator']], x: 'Inverse of Scatter: pieces land in rank order.' },
      { n: 'MPI_Scatterv', ex: 'MPI_Scatterv(A, counts, displs, MPI_INT, loc, counts[rank], MPI_INT, 0, MPI_COMM_WORLD);', a: [['A', 'root array'], ['counts', 'counts[i] = elements for rank i'], ['displs', 'displs[i] = where rank i\'s piece starts'], ['MPI_INT', 'send type'], ['loc, counts[rank], MPI_INT', 'my buffer, MY count, type'], ['0', 'root'], ['MPI_COMM_WORLD', 'communicator']], x: 'For uneven splits (N % P != 0).' },
      { n: 'MPI_Reduce', ex: 'MPI_Reduce(&s, &total, 1, MPI_LONG, MPI_SUM, 0, MPI_COMM_WORLD);', a: [['&s', 'my partial result'], ['&total', 'where the combined result lands (root only)'], ['1', 'count'], ['MPI_LONG', 'datatype: must match the C type (long)'], ['MPI_SUM', 'operation: also MPI_MAX, MPI_MIN, MPI_PROD'], ['0', 'root'], ['MPI_COMM_WORLD', 'communicator']], x: 'Many values to one, on the root.' },
      { n: 'MPI_Allreduce', ex: 'MPI_Allreduce(&mine, &any, 1, MPI_LONG, MPI_MAX, MPI_COMM_WORLD);', a: [['&mine', 'my value'], ['&any', 'result, written on EVERY rank'], ['1', 'count'], ['MPI_LONG', 'datatype'], ['MPI_MAX', 'operation'], ['MPI_COMM_WORLD', 'communicator (no root!)']], x: 'Reduce + Bcast: everybody gets the answer.' },
    ], drills: [
      { q: 'Broadcast the int n from root 0 to everyone.', a: ['MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);'], n: ['buf', 'count', 'type', 'root', 'comm'] },
      { q: 'Sum the long s of every rank into total on root 0.', a: ['MPI_Reduce(&s, &total, 1, MPI_LONG, MPI_SUM, 0, MPI_COMM_WORLD);'], n: ['sendbuf', 'recvbuf', 'count', 'type', 'op', 'root', 'comm'] },
      { q: 'Scatter the int array a from root 0: m elements per rank, received into ap.', a: ['MPI_Scatter(a, m, MPI_INT, ap, m, MPI_INT, 0, MPI_COMM_WORLD);'], n: ['sendbuf', 'sendcount', 'sendtype', 'recvbuf', 'recvcount', 'recvtype', 'root', 'comm'] },
      { q: 'Give every rank the maximum of the long mine, stored in any.', a: ['MPI_Allreduce(&mine, &any, 1, MPI_LONG, MPI_MAX, MPI_COMM_WORLD);'], n: ['sendbuf', 'recvbuf', 'count', 'type', 'op', 'comm'] },
    ] },
  ],
  levels: [
    { id: 'mpi-hello', name: 'The skeleton', goal: 'Root prints "root of <size>". Every other rank prints "worker <rank> of <size>".',
      analogy: 'Roll call: everyone learns the head count and their own badge number.',
      code: String.raw`#include <stdio.h>
#include <mpi.h>
int main(int argc, char *argv[]) {
    int rank, size;
    «MPI_Init»(&argc, &argv);
    MPI_Comm_size(MPI_COMM_WORLD, «&size»);
    MPI_Comm_rank(«MPI_COMM_WORLD», &rank);
    if (rank == «0») {
        printf("root of %d\n", size);
    } else {
        printf("worker %d of %d\n", rank, size);
    }
    «MPI_Finalize»();
    return 0;
}`,
      steps: [
        { l: ['MPI_Init'], t: 'MPI_Init starts MPI', x: 'Four copies of this program are now running. Before this line, no MPI call is allowed.', v: ['processes = 4'], s: { k: 'procs', n: 4, lab: ['rank ?|Init', 'rank ?|Init', 'rank ?|Init', 'rank ?|Init'] } },
        { l: ['MPI_Comm_size'], t: 'How many of us?', x: 'Each copy asks the communicator for the head count. The answer is written into <b>size</b> through its address <b>&size</b>.', v: ['size = 4 everywhere'], s: { k: 'procs', n: 4, lab: ['rank ?|size 4', 'rank ?|size 4', 'rank ?|size 4', 'rank ?|size 4'] } },
        { l: ['MPI_Comm_rank'], t: 'Who am I?', x: 'Each copy gets a different id. From here on the copies can behave differently.', v: ['rank = 0, 1, 2, 3'], s: { k: 'procs', n: 4, lab: ['rank 0|size 4', 'rank 1|size 4', 'rank 2|size 4', 'rank 3|size 4'], hi: [0, 1, 2, 3] } },
        { l: ['rank == 0', 'root of'], t: 'Root branch', x: 'Only the copy whose rank is 0 takes this branch.', s: { k: 'procs', n: 4, lab: ['rank 0|prints root', 'rank 1|', 'rank 2|', 'rank 3|'], hi: [0], dim: [1, 2, 3] } },
        { l: ['else', 'worker %d'], t: 'Worker branch', x: 'All other ranks print their own line. The order of the lines on screen is random.', s: { k: 'procs', n: 4, lab: ['rank 0|done', 'rank 1|worker 1', 'rank 2|worker 2', 'rank 3|worker 3'], hi: [1, 2, 3], dim: [0] } },
        { l: ['MPI_Finalize'], t: 'MPI_Finalize stops MPI', x: 'Last MPI call of every rank. Forgetting it is an error.', s: { k: 'procs', n: 4, lab: ['rank 0|exit', 'rank 1|exit', 'rank 2|exit', 'rank 3|exit'], dim: [0, 1, 2, 3] } },
      ],
      contract: ['Use the names rank and size.', 'Exact texts: "root of %d\\n" and "worker %d of %d\\n".'],
      hints: ['Order: Init, size, rank, branch, Finalize.', 'Comm_size and Comm_rank take (MPI_COMM_WORLD, &variable).'],
      tests: [{ np: 4, expect: [['out', '^root of 4$', 'rank 0 prints "root of 4"'], ['out', '^worker 3 of 4$', 'rank 3 prints "worker 3 of 4"'], ['lines', 4, 'exactly one line per rank']] }, { np: 3, expect: [['out', '^root of 3$', 'works for any number of ranks'], ['lines', 3, 'one line per rank']] }] },

    { id: 'mpi-sendrecv', name: 'First message', goal: 'Rank 0 sends the int 42 to rank 1 with tag 7. Rank 1 receives it into msg and prints "got 42".',
      analogy: 'A courier with a labelled parcel: the label (tag) must match what the receiver expects.',
      code: String.raw`#include <stdio.h>
#include <mpi.h>
int main(int argc, char *argv[]) {
    int rank, msg = 0;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    if (rank == 0) {
        msg = 42;
        MPI_Send(«&msg», 1, «MPI_INT», «1», 7, MPI_COMM_WORLD);
    } else if (rank == 1) {
        MPI_Recv(&msg, 1, MPI_INT, «0», «7», MPI_COMM_WORLD, «MPI_STATUS_IGNORE»);
        printf("got %d\n", msg);
    }
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['msg = 42'], t: 'Only rank 0 has 42', x: 'msg is private. Rank 1 still holds 0.', v: ['rank 0: msg = 42', 'rank 1: msg = 0'], s: { k: 'procs', n: 2, lab: ['rank 0|msg = 42', 'rank 1|msg = 0'], hi: [0] } },
        { l: ['MPI_Send'], t: 'MPI_Send: six arguments', x: '<b>buffer, count, type, destination, tag, communicator</b>. Here: the address of msg, 1 element, an int, to rank 1, label 7.', v: ['dest = 1', 'tag = 7'], s: { k: 'procs', n: 2, lab: ['rank 0|Send', 'rank 1|waiting'], hi: [0], msg: [0, 1, '42 · tag 7'] } },
        { l: ['MPI_Recv', 'MPI_STATUS_IGNORE'], t: 'MPI_Recv: seven arguments', x: 'Same first three, then the <b>source</b> rank, the <b>same tag</b>, the communicator, and a status. It blocks until a matching message arrives.', v: ['source = 0', 'tag = 7'], s: { k: 'procs', n: 2, lab: ['rank 0|done', 'rank 1|msg = 42'], hi: [1], msg: [0, 1, 'delivered'] } },
        { l: ['got %d'], t: 'Rank 1 prints', x: 'If the tag were 8 on one side, the Recv would wait forever.', s: { k: 'procs', n: 2, lab: ['rank 0|done', 'rank 1|got 42'], hi: [1] } },
      ],
      contract: ['Use the names rank and msg.', 'Tag must be 7. Print "got %d\\n" on rank 1 only.'],
      hints: ['Send: (&msg, 1, MPI_INT, dest, tag, MPI_COMM_WORLD).', 'Recv adds a 7th argument: MPI_STATUS_IGNORE.'],
      uses: ['MPI_Send', 'MPI_Recv'],
      tests: [{ np: 2, sync: true, expect: [['out', '^got 42$', 'rank 1 prints "got 42"'], ['var', 'msg', 42, 1, 'msg is 42 on rank 1'], ['sends', 1, 'exactly one message is sent']] }, { np: 4, sync: true, expect: [['lines', 1, 'ranks 2 and 3 stay silent']] }] },

    { id: 'mpi-exchange', name: 'Deadlock dodge', goal: 'Every rank sends its rank to next and receives from prev into got. It must not hang, even with large (blocking) messages.',
      analogy: 'Two people each holding out a gift and refusing to take the other one first: nobody lets go.',
      code: String.raw`#include <stdio.h>
#include <mpi.h>
int main(int argc, char *argv[]) {
    int rank, size, next, prev, got;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    next = («rank + 1») % size;
    prev = (rank + size - 1) % «size»;
    if (rank % 2 == «0») {
        MPI_Send(&rank, 1, MPI_INT, next, 0, MPI_COMM_WORLD);
        MPI_Recv(&got, 1, MPI_INT, prev, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    } else {
        «MPI_Recv»(&got, 1, MPI_INT, prev, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        «MPI_Send»(&rank, 1, MPI_INT, next, 0, MPI_COMM_WORLD);
    }
    printf("rank %d got %d\n", rank, got);
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['next =', 'prev ='], t: 'Neighbours with modulo', x: '<b>(rank + 1) % size</b> wraps the last rank back to 0. <b>(rank + size - 1) % size</b> wraps rank 0 back to the last.', v: ['P = 4: rank 3 → next 0', 'rank 0 → prev 3'], s: { k: 'ring', n: 4, at: -1, note: 'next = (rank+1) % size' } },
        { l: [], t: 'The trap: everybody Sends first', x: 'If all ranks call Send first, each one waits for a receiver that is itself stuck in Send. That is a <b>deadlock</b>.', s: { k: 'procs', n: 4, lab: ['rank 0|Send...', 'rank 1|Send...', 'rank 2|Send...', 'rank 3|Send...'], bad: [0, 1, 2, 3], note: 'all blocked: nobody receives' } },
        { l: ['rank % 2 == 0', 'MPI_Send(&rank, 1, MPI_INT, next, 0, MPI_COMM_WORLD);\n        MPI_Recv'], t: 'Even ranks: Send then Recv', x: 'The fix is to break the symmetry with <b>rank % 2</b>.', s: { k: 'procs', n: 4, lab: ['rank 0|Send', 'rank 1|Recv', 'rank 2|Send', 'rank 3|Recv'], hi: [0, 2], msg: [0, 1, 'rank'] } },
        { l: ['} else {', 'MPI_Recv(&got, 1, MPI_INT, prev, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);\n        MPI_Send'], t: 'Odd ranks: Recv then Send', x: 'Odd ranks are already listening, so every Send finds a partner. Other valid fixes: <b>MPI_Sendrecv</b>, or <b>MPI_Irecv + MPI_Isend + MPI_Wait</b>.', s: { k: 'procs', n: 4, lab: ['rank 0|Recv', 'rank 1|Send', 'rank 2|Recv', 'rank 3|Send'], hi: [1, 3], msg: [1, 2, 'rank'] } },
        { l: ['rank %d got'], t: 'Everyone got its left neighbour', x: 'Rank 0 gets 3, rank 1 gets 0, and so on.', v: ['got = prev'], s: { k: 'cells', rows: [{ l: 'rank', v: [0, 1, 2, 3], c: 'a' }, { l: 'got', v: [3, 0, 1, 2], c: 'c' }] } },
      ],
      contract: ['Use the names rank, size, next, prev, got.', 'Any deadlock-free method is accepted: parity order, MPI_Sendrecv, or Irecv/Isend/Wait.'],
      hints: ['The simulator runs with blocking Sends. If you see DEADLOCK, two ranks are both in Send.', 'Even ranks Send first, odd ranks Recv first.'],
      tests: [{ np: 4, sync: true, expect: [['var', 'got', 3, 0, 'rank 0 received 3'], ['var', 'got', 1, 2, 'rank 2 received 1'], ['lines', 4, 'every rank prints']] }, { np: 2, sync: true, expect: [['var', 'got', 1, 0, 'works with 2 ranks']] }, { np: 3, sync: true, expect: [['var', 'got', 2, 0, 'works with an odd number of ranks']] }] },

    { id: 'mpi-ring', name: 'Ring token', goal: 'A token starting at 10 circles the ranks. Only rank 0 decrements it. When 0 has gone round, everyone exits.',
      analogy: 'Pass-the-parcel: only the host removes a layer each lap.',
      code: String.raw`#include <stdio.h>
#include <mpi.h>
int main(int argc, char *argv[]) {
    int rank, size, next, prev, message, tag = 201;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    next = (rank + 1) % size;
    prev = (rank + «size - 1») % size;
    if (0 == rank) {
        message = «10»;
        MPI_Send(&message, 1, MPI_INT, «next», tag, MPI_COMM_WORLD);
    }
    while (1) {
        MPI_Recv(&message, 1, MPI_INT, «prev», tag, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        if (0 == rank) «--message»;
        MPI_Send(&message, 1, MPI_INT, next, tag, MPI_COMM_WORLD);
        if (0 == message) «break»;
    }
    if (0 == rank)
        MPI_Recv(&message, 1, MPI_INT, prev, tag, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['next =', 'prev ='], t: 'Close the ring', x: 'Modulo makes the last rank point back to rank 0.', s: { k: 'ring', n: 4, at: -1, note: 'next / prev on every rank' } },
        { l: ['message = 10', 'MPI_Send(&message, 1, MPI_INT, next, tag, MPI_COMM_WORLD);\n    }'], t: 'Rank 0 injects the token', x: 'Only rank 0 starts. Everybody else goes straight into the loop and blocks in Recv.', v: ['message = 10'], s: { k: 'ring', n: 4, at: 0, val: 10 } },
        { l: ['while (1)', 'MPI_Recv(&message, 1, MPI_INT, prev, tag, MPI_COMM_WORLD, MPI_STATUS_IGNORE);\n        if'], t: 'Workers forward', x: 'Receive from prev, send to next, unchanged.', s: { k: 'ring', n: 4, at: 2, val: 10 } },
        { l: ['--message'], t: 'Rank 0 decrements', x: 'Back at rank 0 the value drops by one per lap: 10, 9, 8 ...', v: ['message: 10 → 9'], s: { k: 'ring', n: 4, at: 0, val: 9 } },
        { l: ['if (0 == message)'], t: 'A rank that just sent 0 leaves', x: 'The 0 travels once around; each rank forwards it and breaks out.', s: { k: 'ring', n: 4, at: 1, val: 0 } },
        { l: ['if (0 == rank)\n', 'MPI_Recv(&message, 1, MPI_INT, prev, tag, MPI_COMM_WORLD, MPI_STATUS_IGNORE);\n    MPI_Finalize'], t: 'Rank 0 absorbs the last 0', x: 'Values 10..0 = 11 values, each sent by P ranks: <b>11 × P</b> sends (44 for P = 4).', v: ['sends = 11 × P'], s: { k: 'ring', n: 4, at: 0, val: 0, note: '44 sends for P = 4' } },
      ],
      contract: ['Use the names rank, size, next, prev, message.', 'Start value 10. Only rank 0 decrements.'],
      hints: ['The checker counts sends: it must be 11 × P.', 'Rank 0 needs one extra Recv after the loop for the final 0.'],
      tests: [{ np: 4, sync: true, expect: [['sends', 44, '11 × 4 = 44 sends'], ['var', 'message', 0, 2, 'everyone ends with message = 0']] }, { np: 3, sync: true, expect: [['sends', 33, '11 × 3 = 33 sends']] }] },

    { id: 'mpi-vectadd', name: 'Scatter, add, Gather', goal: 'Root owns a[i] = i and b[i] = 2i (n = 8). Scatter both, add locally into cp, Gather into c on the root.',
      analogy: 'Deal the cards, everyone plays their own hand, collect the hands in seat order.',
      code: String.raw`#include <stdio.h>
#include <stdlib.h>
#include <mpi.h>
#define MASTER 0
int main(int argc, char *argv[]) {
    int rank, size, i, n = 8, m;
    int *a, *b, *c, *ap, *bp, *cp;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    m = «n / size»;
    if (rank == MASTER) {
        a = malloc(n * sizeof(int));
        b = malloc(n * sizeof(int));
        c = malloc(n * sizeof(int));
        for (i = 0; i < n; i++) { a[i] = i; b[i] = 2 * i; }
    }
    ap = malloc(m * sizeof(int));
    bp = malloc(m * sizeof(int));
    cp = malloc(m * sizeof(int));
    MPI_Scatter(a, «m», MPI_INT, ap, m, MPI_INT, MASTER, MPI_COMM_WORLD);
    MPI_Scatter(b, m, MPI_INT, «bp», m, MPI_INT, MASTER, MPI_COMM_WORLD);
    for (i = 0; i < m; i++)
        cp[i] = «ap[i] + bp[i]»;
    «MPI_Gather»(cp, m, MPI_INT, c, m, MPI_INT, «MASTER», MPI_COMM_WORLD);
    if (rank == MASTER) printf("c[7] = %d\n", c[7]);
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['m = n / size'], t: 'Count per rank', x: '<b>m = n / size</b> = 8 / 4 = 2. This is the count used in every collective below: per rank, not total.', v: ['n = 8', 'size = 4', 'm = 2'], s: { k: 'cells', rows: [{ l: 'a (root only)', v: [0, 1, 2, 3, 4, 5, 6, 7], c: 'a', cut: [2, 4, 6] }], note: '4 pieces of m = 2' } },
        { l: ['rank == MASTER) {', 'a = malloc', 'b = malloc', 'c = malloc', 'a[i] = i'], t: 'Only the root fills a and b', x: 'Other ranks have no big arrays at all.', s: { k: 'cells', rows: [{ l: 'a', v: [0, 1, 2, 3, 4, 5, 6, 7], c: 'a' }, { l: 'b', v: [0, 2, 4, 6, 8, 10, 12, 14], c: 'a' }] } },
        { l: ['MPI_Scatter(a', 'MPI_Scatter(b'], t: 'Scatter: pieces out', x: 'Send side <b>(a, m, MPI_INT)</b>, receive side <b>(ap, m, MPI_INT)</b>, then root and communicator. Rank r gets elements r·m to r·m + m - 1.', s: { k: 'cells', rows: [{ l: 'ap on rank 0 | 1 | 2 | 3', v: [0, 1, 2, 3, 4, 5, 6, 7], c: 'b', cut: [2, 4, 6] }, { l: 'bp on rank 0 | 1 | 2 | 3', v: [0, 2, 4, 6, 8, 10, 12, 14], c: 'b', cut: [2, 4, 6] }] } },
        { l: ['for (i = 0; i < m', 'cp[i] ='], t: 'Local work, zero messages', x: 'Each rank adds its own two elements.', s: { k: 'cells', rows: [{ l: 'cp on rank 0 | 1 | 2 | 3', v: [0, 3, 6, 9, 12, 15, 18, 21], c: 'c', cut: [2, 4, 6] }] } },
        { l: ['MPI_Gather'], t: 'Gather: pieces in', x: 'Mirror of Scatter: <b>(cp, m, MPI_INT)</b> then <b>(c, m, MPI_INT)</b>. Rank r\'s piece lands at offset r·m.', s: { k: 'cells', rows: [{ l: 'c on the root', v: [0, 3, 6, 9, 12, 15, 18, 21], c: 'c', hi: [7] }], note: 'c[7] = 21' } },
      ],
      contract: ['Use the names a, b, c (root arrays), ap, bp, cp (pieces), n = 8.', 'a[i] = i, b[i] = 2 * i.'],
      hints: ['If Scatter reads past the root buffer, your count is the total instead of n / size.', 'Scatter and Gather take 8 arguments: send triple, receive triple, root, comm.'],
      uses: ['MPI_Scatter', 'MPI_Gather'],
      tests: [{ np: 4, expect: [['var', 'c', [0, 3, 6, 9, 12, 15, 18, 21], 0, 'c = a + b on the root'], ['out', '^c\\[7\\] = 21$', 'prints c[7] = 21']] }, { np: 2, expect: [['var', 'c', [0, 3, 6, 9, 12, 15, 18, 21], 0, 'still correct with 2 ranks (m = 4)']] }] },

    { id: 'mpi-scatterv', name: 'Uneven split + Reduce', goal: 'A[0..13] = 0..13 on the root. Split 14 items over P ranks fairly, sum the squares locally, Reduce into total (819).',
      analogy: '14 sweets for 4 kids: everyone gets 3, the first two get one extra.',
      code: String.raw`#include <stdio.h>
#include <mpi.h>
int main(int argc, char *argv[]) {
    int rank, size, i, N = 14, pos = 0;
    int A[14], loc[14], counts[8], displs[8];
    long s = 0, total = 0;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    int q = N / size, r = «N % size»;
    for (i = 0; i < size; i++) {
        counts[i] = q + («i < r»);
        displs[i] = «pos»;
        pos += counts[i];
    }
    if (rank == 0)
        for (i = 0; i < N; i++) A[i] = i;
    MPI_Scatterv(A, «counts», displs, MPI_INT,
                 loc, «counts[rank]», MPI_INT, 0, MPI_COMM_WORLD);
    for (i = 0; i < counts[rank]; i++)
        s += (long)loc[i] * loc[i];
    MPI_Reduce(&s, &total, 1, «MPI_LONG», «MPI_SUM», 0, MPI_COMM_WORLD);
    if (rank == 0) printf("total = %ld\n", total);
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['int q = N / size'], t: 'Quotient and remainder', x: '<b>q = N / size</b> = 3 items each, <b>r = N % size</b> = 2 left over.', v: ['q = 3', 'r = 2'], s: { k: 'cells', rows: [{ l: 'A: 14 items, P = 4', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], c: 'a' }] } },
        { l: ['counts[i] =', 'displs[i] =', 'pos +='], t: 'counts and displs', x: '<b>counts[i] = q + (i &lt; r)</b>: the first r ranks get one extra. <b>displs[i]</b> is the running sum: where piece i starts.', v: ['counts = 4,4,3,3', 'displs = 0,4,8,11'], s: { k: 'cells', rows: [{ l: 'counts', v: [4, 4, 3, 3], c: 'c' }, { l: 'displs', v: [0, 4, 8, 11], c: 'd' }, { l: 'A cut at displs', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], c: 'a', cut: [4, 8, 11] }] } },
        { l: ['MPI_Scatterv', 'loc, counts[rank]'], t: 'Scatterv: nine arguments', x: 'Root side <b>(A, counts, displs, type)</b>. My side <b>(loc, counts[rank], type)</b>: my own count. Then root, comm.', s: { k: 'cells', rows: [{ l: 'loc on rank 0 | 1 | 2 | 3', v: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], c: 'b', cut: [4, 8, 11] }] } },
        { l: ['s += (long)'], t: 'Local sum of squares', x: 'Each rank loops over its own counts[rank] items.', v: ['rank 0: s = 0+1+4+9 = 14'], s: { k: 'cells', rows: [{ l: 's on rank 0 | 1 | 2 | 3', v: [14, 126, 245, 434], c: 'c' }] } },
        { l: ['MPI_Reduce'], t: 'Reduce: combine on the root', x: '<b>(&s, &total, 1, MPI_LONG, MPI_SUM, 0, comm)</b>. The MPI type must match the C type: s is long, so MPI_LONG.', v: ['total = 819'], s: { k: 'cells', rows: [{ l: 's', v: [14, 126, 245, 434], c: 'c' }, { l: 'total on root', v: [819], c: 'b' }] } },
      ],
      contract: ['Use the names A, loc, counts, displs, s, total, N = 14.', 's and total are long.'],
      hints: ['recvcount in Scatterv must be counts[rank], not N.', 'Type error? A long needs MPI_LONG.'],
      uses: ['MPI_Scatterv', 'MPI_Reduce'],
      tests: [{ np: 4, expect: [['var', 'counts', [4, 4, 3, 3], 0, 'counts = 4,4,3,3'], ['var', 'displs', [0, 4, 8, 11], 0, 'displs = 0,4,8,11'], ['var', 'total', 819, 0, 'total = 819 on the root']] }, { np: 3, expect: [['var', 'counts', [5, 5, 4], 0, 'P = 3: counts = 5,5,4'], ['var', 'total', 819, 0, 'total = 819']] }, { np: 5, expect: [['var', 'total', 819, 0, 'P = 5: total = 819']] }] },

    { id: 'mpi-matmult', name: 'Matrix multiply by row stripes', goal: 'C = A × B (4×4). Broadcast all of B, scatter rows of A, each rank computes its rows of C, gather C.',
      analogy: 'Each worker gets a few rows of the order book (A) but everyone needs the full price list (B).',
      code: String.raw`#include <stdio.h>
#include <mpi.h>
#define SIZE 4
int A[SIZE][SIZE], B[SIZE][SIZE], C[SIZE][SIZE];
int main(int argc, char *argv[]) {
    int rank, P, from, to, i, j, k;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &P);
    from = «rank * SIZE / P»;
    to = (rank + 1) * SIZE / P;
    if (rank == 0)
        for (i = 0; i < SIZE; i++)
            for (j = 0; j < SIZE; j++) { A[i][j] = i + j; B[i][j] = i - j; }
    «MPI_Bcast»(B, SIZE * SIZE, MPI_INT, 0, MPI_COMM_WORLD);
    MPI_Scatter(A, «SIZE * SIZE / P», MPI_INT,
                «A[from]», SIZE * SIZE / P, MPI_INT, 0, MPI_COMM_WORLD);
    for (i = from; i < to; i++)
        for (j = 0; j < SIZE; j++) {
            C[i][j] = 0;
            for (k = 0; k < SIZE; k++)
                C[i][j] += «A[i][k] * B[k][j]»;
        }
    MPI_Gather(«C[from]», SIZE * SIZE / P, MPI_INT,
               C, SIZE * SIZE / P, MPI_INT, 0, MPI_COMM_WORLD);
    if (rank == 0) printf("C[2][3] = %d\n", C[2][3]);
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['from =', 'to ='], t: 'Which rows are mine?', x: 'Rank r owns rows <b>from = r·SIZE/P</b> up to (not including) <b>to = (r+1)·SIZE/P</b>. With P = 2: rank 0 owns rows 0-1, rank 1 owns rows 2-3.', v: ['rank 1: from = 2, to = 4'], s: { k: 'mat', m: [{ l: 'A', n: 4, hr: [2, 3], c: 'a' }], note: 'rank 1 owns rows 2 and 3' } },
        { l: ['MPI_Bcast'], t: 'Bcast B: everyone needs all of it', x: 'Row i of C uses <b>every</b> row of B, so B cannot be cut. Count = SIZE × SIZE elements.', s: { k: 'mat', m: [{ l: 'B on rank 0', n: 4, c: 'b' }, { l: 'B on rank 1', n: 4, c: 'b' }], note: 'same B everywhere' } },
        { l: ['MPI_Scatter(A', 'A[from]'], t: 'Scatter rows of A', x: 'SIZE·SIZE/P ints per rank = SIZE/P whole rows. The receive buffer is <b>A[from]</b>: my rows land at their real position.', s: { k: 'mat', m: [{ l: 'A on rank 0', n: 4, hr: [0, 1], c: 'a' }, { l: 'A on rank 1', n: 4, hr: [2, 3], c: 'a' }] } },
        { l: ['for (i = from', 'for (j = 0', 'C[i][j] = 0', 'for (k = 0', 'C[i][j] +='], t: 'Navigate: row i of A, column j of B', x: '<b>C[i][j] = Σ A[i][k] · B[k][j]</b>. i is fixed in A (walk along the row), j is fixed in B (walk down the column), k moves.', v: ['i: my rows', 'j: all columns', 'k: 0..SIZE-1'], s: { k: 'mat', m: [{ l: 'A', n: 4, hr: [2], c: 'a' }, { l: 'B', n: 4, hc: [3], c: 'b' }, { l: 'C', n: 4, cell: [2, 3], c: 'c' }], note: 'C[2][3] = row 2 of A · column 3 of B' } },
        { l: ['MPI_Gather(C[from]', 'C, SIZE'], t: 'Gather the rows of C', x: 'Send <b>C[from]</b> (my rows), receive into <b>C</b> on the root. Stripes go back in rank order.', v: ['C[2][3] = -16'], s: { k: 'mat', m: [{ l: 'C on the root', n: 4, hr: [0, 1, 2, 3], c: 'c' }] } },
      ],
      contract: ['Use the global arrays A, B, C and SIZE = 4, and the names from, to.', 'A[i][j] = i + j, B[i][j] = i - j.'],
      hints: ['Scatter count is SIZE * SIZE / P ints (whole rows), not SIZE.', 'Inner product: A[i][k] * B[k][j]. The shared index k is the column of A and the row of B.'],
      uses: ['MPI_Bcast', 'MPI_Scatter', 'MPI_Gather'],
      tests: [{ np: 2, expect: [['var', 'C', [14, 8, 2, -4, 20, 10, 0, -10, 26, 12, -2, -16, 32, 14, -4, -22], 0, 'C = A × B on the root (P = 2)']] }, { np: 4, expect: [['var', 'C', [14, 8, 2, -4, 20, 10, 0, -10, 26, 12, -2, -16, 32, 14, -4, -22], 0, 'C = A × B on the root (P = 4)'], ['out', '^C\\[2\\]\\[3\\] = -16$', 'prints C[2][3] = -16']] }] },

    { id: 'mpi-fermat', name: 'Parallel Fermat', goal: 'Factor N = 2929. In round k, rank r tests x = x0 + k·size + r. Allreduce(MAX) tells everyone when an x is found.',
      analogy: 'Four people check lottery tickets from one stack, each taking every fourth ticket; whoever wins shouts.',
      code: String.raw`#include <stdio.h>
#include <math.h>
#include <mpi.h>
int main(int argc, char *argv[]) {
    int rank, size;
    long N = 2929, x0, x, y, y2, mine, any = 0, rounds = 0;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    x0 = (long)sqrt((double)N);
    if (x0 * x0 < N) «x0++»;
    while (any == 0) {
        x = x0 + rounds * «size» + «rank»;
        y2 = «x * x - N»;
        y = (long)(sqrt((double)y2) + 0.5);
        mine = (y * y == y2) ? «x» : 0;
        MPI_Allreduce(&mine, &any, 1, MPI_LONG, «MPI_MAX», MPI_COMM_WORLD);
        rounds++;
    }
    y = (long)(sqrt((double)(any * any - N)) + 0.5);
    if (rank == 0) printf("%ld = %ld x %ld\n", N, any - y, any + y);
    MPI_Finalize();
    return 0;
}`,
      steps: [
        { l: ['x0 = (long)sqrt', 'x0++'], t: 'Start at ceil(sqrt(N))', x: 'Fermat: N = x² - y² = (x - y)(x + y). The smallest possible x is ⌈√N⌉. √2929 = 54.1, so x0 = 55.', v: ['x0 = 55'], s: { k: 'trace', head: ['x', 'x² - N', 'square?'], rows: [['55', '96', 'no'], ['56', '207', 'no'], ['...', '', ''], ['65', '1296', '36²']], note: 'sequential: 11 tries' } },
        { l: ['x = x0 + rounds'], t: 'Cyclic split of the candidates', x: 'Round k: rank r tests <b>x0 + k·size + r</b>. No x is tested twice, none is skipped.', v: ['round 0: 55 56 57 58'], s: { k: 'cells', rows: [{ l: 'round 0: rank 0 1 2 3', v: [55, 56, 57, 58], c: 'a' }, { l: 'round 1', v: [59, 60, 61, 62], c: 'a' }, { l: 'round 2', v: [63, 64, 65, 66], c: 'a', hi: [2] }] } },
        { l: ['y2 =', 'y = (long)(sqrt((double)y2)', 'mine ='], t: 'Perfect square test', x: 'y² = x² - N. If y·y equals y², this rank found it and sets <b>mine = x</b>; otherwise mine = 0.', v: ['rank 2, round 2: 65² - 2929 = 1296 = 36²'], s: { k: 'cells', rows: [{ l: 'mine in round 2', v: [0, 0, 65, 0], c: 'c', hi: [2] }] } },
        { l: ['MPI_Allreduce'], t: 'Allreduce(MAX): everybody learns', x: 'Six arguments, <b>no root</b>: the maximum of all "mine" lands in <b>any</b> on every rank. Losers sent 0, so any = 65 everywhere and all loops stop together.', v: ['any = 65 on all ranks'], s: { k: 'cells', rows: [{ l: 'mine', v: [0, 0, 65, 0], c: 'c' }, { l: 'any (after Allreduce)', v: [65, 65, 65, 65], c: 'b' }] } },
        { l: ['y = (long)(sqrt((double)(any', 'printf'], t: 'Factors', x: 'y = 36, so p = 65 - 36 = 29 and q = 65 + 36 = 101.', v: ['2929 = 29 × 101'], s: { k: 'trace', head: ['x', 'y', 'x - y', 'x + y'], rows: [['65', '36', '29', '101']], win: 0 } },
      ],
      contract: ['Use the names N = 2929, x0, any (long).', 'Print "%ld = %ld x %ld\\n" on rank 0.'],
      hints: ['Every rank must reach the Allreduce in every round, or the collective never completes.', 'mine and any are long: the type is MPI_LONG.'],
      uses: ['MPI_Allreduce'],
      tests: [{ np: 4, expect: [['var', 'any', 65, 3, 'every rank knows x = 65'], ['out', '^2929 = 29 x 101$', 'prints 2929 = 29 x 101'], ['var', 'rounds', 3, 0, 'found in round 3 with 4 ranks']] }, { np: 3, expect: [['var', 'any', 65, 1, 'P = 3 also finds x = 65']] }] },
  ],
});
