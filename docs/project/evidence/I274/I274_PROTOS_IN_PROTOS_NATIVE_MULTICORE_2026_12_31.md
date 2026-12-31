# I274 — Domains in several threads in native code

Historical, non-normative evidence for [I274 #2049](https://github.com/protoslang/protos/issues/2049), the last milestone of [PLAT095-C](../../decisions/platform/PLAT095_NATIVE_BACKEND_CONCURRENCY_M_N_RATIFIED_2026_12_30.md) in the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967). `parallel` and Actors now use several processors.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I273) | [`09f0b7833d76b0fbc0e41bfa699ae25e98e9ab57`](https://github.com/protoslang/protos-in-protos/commit/09f0b7833d76b0fbc0e41bfa699ae25e98e9ab57) |
| Implementation, tests and README | [`b595cbfeaf1c90900ddf55575f08014789c9a0b3`](https://github.com/protoslang/protos-in-protos/commit/b595cbfeaf1c90900ddf55575f08014789c9a0b3) |

LLVM 23.1.7, GCC 16.2.1, bdwgc 8.2.12, glibc 2.44, Linux x86-64, AMD Ryzen 7 3700X (8 cores, 16 hardware threads). The Standard Library and the conformance tests are those of the local copy of `protoslang/protos` at `6bde58650f83042752af7cef7f3894bf7e319b45`.

## 2. Design

**Carriers.** A carrier is a thread that runs Tasks. A program starts with one. Others start when there is a job for a domain that no carrier has, up to one for each processor in the affinity of the process. They stay until the process ends.

**Domains.** A domain runs in one carrier at a time. A Task that has started never changes its carrier, so a stack never moves to another thread. An Actor without Tasks and without pending jobs leaves its carrier, and can continue in another.

**Jobs.** What one domain asks of another is a Closure that runs in the domain of the receiver: starting a computation, ending it, a message, a reply, a cancellation. The state of a Future only changes in the domain of its owner.

**Coordination.** One lock protects the inboxes, the mailboxes, the Groups and the table of names. No code of the program runs with it. A carrier looks 16 times for work, yielding the processor, and then rests until an `eventfd` wakes it.

**Collector.** A change of fiber and the start of a collection exclude each other. The collector reads the stacks of all the fibers that do not run, of every carrier.

**Standard streams.** Only the first carrier uses them, as the owner decided. The others send it their operations.

Most of this is in `prelude/Carriers.protos`, in Protos.

## 3. Precedents

| Choice | Precedent |
|---|---|
| A lock of readers and a writer between changes of fiber and collections | Crystal, `src/crystal/rw_lock.cr`, and its use in `src/gc/boehm.cr` and `src/fiber.cr` |
| The base of each running stack is given to the collector before it reads them, and in each change of fiber when there is one thread | Crystal, `src/gc/boehm.cr:230-250` and `:451-472` |
| One searching thread is enough, so no other is woken; search, yielding between attempts, before resting | Crystal, `src/fiber/execution_context/parallel.cr:338` and `parallel/scheduler.cr`, `spinning` (4 attempts there) |
| The shared queue is read first once every 61 turns | Crystal, `parallel/scheduler.cr`, `quick_dequeue?` |
| A thread is woken through an `eventfd` | Crystal, `src/crystal/event_loop/epoll.cr:13` and `:92` |
| The lock spins up to about 100 times before the thread sleeps | Rust, `library/std/src/sys/sync/mutex/futex.rs:68` |
| A collection starts after several MB, also with a small heap: 4 MB here, 5.7 MB there | Julia, `src/gc-stock.c:33` and `:4050` |

Crystal is read at `7a40eafa00b49eba4e3da3e827b41974c705c5a4`, Rust at `912048e9f49dab55314e8243ee1f35b92730e3fd` and Julia at `5682f9173e4e71c512c7d9555b795180c4066395`. All of them use LLVM. The count of 16 attempts was chosen by measuring 4, 8, 16, 32 and 64.

## 4. Results

An agent ran these checks with the authorization of the owner.

| Check | Result |
|---|---|
| `make test` | 135 passed, 0 failed |
| `make -j8 test-native`, `make test-native-library`, `make test-native-self`, `make test-native-launcher` | Pass |
| `make -j8 test-conformance-native` | 1476 pass, 10 without support, 3 with another result, 2 files that do not load |

- Compared test by test with the baseline, no conformance test changes its result. With each process on one processor, the 1489 tests that load give the same results too.
- **Not run:** the tests of `number/math-sqrt` and `actor/lifecycle-and-transfer`, whose files do not load, as before.
- `tests/native/Carriers.protos` is new. It covers nested computations deeper than the number of processors, values that only a suspended stack has during collections, the exclusion inside an Actor, the order of messages with full mailboxes, stops while an Actor starts or computes, Groups that lose members, and cancellation across threads.
- `Futures`, `Isolation` and `Actors` ran 3200 times each, and `Carriers` 240 times, with 1, 2, 4 and 16 processors and two settings of the collector. No run differed.

### Errors found on the way

- An Actor could leave its carrier with a job still pending there, so two threads could have run in its domain. No test showed it; it was found by reading, and pending jobs are now counted.
- For a while, a change of fiber did not tell the collector the base of the stack. With one thread it then stopped collecting, and `Futures` used 1.4 GB. `tests/native/Collected.protos` fails without the correction.
- Two cases of `Isolation` expected a cancellation to win a race that the specification lets either side win. They now wait without end.

## 5. Several processors

Seconds of wall time, best of 5 runs, or of 3 for the baseline. "Compute" is 64 times `fib(35)` with `parallel`, "Actors" is 16 Actors that compute `fib(37)`, and "Objects" is 64 computations that only create objects.

| Processors | Compute | Actors | Objects |
|---:|---:|---:|---:|
| Baseline, one thread | 5.37 | 3.57 | 2.23 |
| 1 | 5.01 | 3.36 | 2.10 |
| 2 | 2.59 | 1.70 | 1.28 |
| 4 | 1.34 | 0.90 | 0.75 |
| 8 cores | 0.68 | 0.46 | 1.62 |
| 8 cores, 16 threads | 0.67 | 0.43 | 1.74 |

- What computes is 7.4 times faster with 8 cores than with one, with about the same processor time (5.0 to 5.3 s). The second thread of each core adds nothing.
- **What only creates objects gets worse after 4 processors.** The threads wait for the lock of the allocator of bdwgc, which they take for each 4 KB. Samples of the stacks show it. PLAT095-C chose one heap, so this was not changed.
- 200,000 requests to an Actor, one after the other, take 0.58 s in the baseline, 0.64 s with one processor and 0.82 s with 16: about 4 microseconds each.
- 100,000 very small `parallel` take 0.86 s in the baseline, 0.65 s with one processor and 1.01 s with 16, with more processor time (3.0 s against 0.8 s).

Pauses of the collector with 16 processors: `Carriers`, 0.84 ms on average and 2.2 ms at most; `IdleActors`, with about 95 MB in use, 3.1 ms and 4.9 ms.

## 6. Sequential benchmarks

User time in seconds, median of 11 runs for each version, alternating both on one processor.

| Benchmark | Before | After | Change |
|---|---:|---:|---:|
| `Arguments` | 0.850 | 0.779 | -8.4 % |
| `Arrays` | 0.426 | 0.406 | -4.6 % |
| `Cleanups` | 0.393 | 0.351 | -10.6 % |
| `Construction` | 0.967 | 0.927 | -4.1 % |
| `Equality` | 0.150 | 0.146 | -3.1 % |
| `Errors` | 0.495 | 0.467 | -5.6 % |
| `Fibonacci` | 0.447 | 0.447 | +0.0 % |
| `Files` | 0.833 | 0.784 | -5.9 % |
| `Futures` | 1.087 | 1.147 | +5.5 % |
| `Library` | 0.122 | 0.118 | -3.0 % |
| `Maps` | 0.621 | 0.581 | -6.5 % |
| `Matching` | 1.445 | 1.312 | -9.2 % |
| `Modules` | 0.811 | 0.808 | -0.4 % |
| `Objects` | 0.415 | 0.387 | -6.7 % |
| `Parallel` | 0.854 | 0.645 | -24.5 % |
| `Parser` | 0.243 | 0.223 | -8.2 % |
| `Ranges` | 0.603 | 0.601 | -0.3 % |
| `Returns` | 0.911 | 0.910 | -0.2 % |
| `Sends` | 1.533 | 1.537 | +0.3 % |
| `Strings` | 0.341 | 0.308 | -9.9 % |

- **Losses:** `Futures` +5.5 %. The scheduler now reads its queues from the record of the carrier; removing the atomic operations did not change the time.
- **Self-compilation:** about +10 % of user time, 3.76 to 4.14 s, median of 5 runs, both compiling the same source. The old compiler built with the new runtime takes 3.5 % more than before for the same work. The rest is a larger prelude, which each compilation reads. The larger minimum between collections explains a part of the gains in the table; how much was not measured for each one.
- **Size:** `Fibonacci` 565,800 to 616,896 bytes (+9.0 %), `Parser` 2,098,368 to 2,153,576 (+2.6 %).
- **Memory:** small programs use about 4.5 MB more. An idle Actor uses about 93 KB, and 85 KB before. The new benchmark with 16 carriers uses 86 MB and 917 MB of addresses, with 31 threads, 15 of them of the collector.

## 7. Limits

- Linux on x86-64 only.
- Tasks are cooperative: one that never waits keeps its carrier, and the other Tasks of its domain wait.
- Carriers do not end before the process.
- An operation of a file stops its whole carrier while it runs.
- `print` of an Array is still without support, so the public example `concurrency/parallel-execution` does not finish as native code, as before. Neither does the tutorial `09-futures/05-cooperative-parallel-work`.

## 8. Specification and maintained documentation

- The specification needs no change: `PARALLEL_EXECUTION.md`, `ACTORS.md` and `FUTURES_AND_TASKS.md` already leave carriers and their order to the implementation.
- Updated: the README of `protos-in-protos`.
- Reviewed by searching for what they say of threads, carriers and speed, without changes: guides 08, 09 and 10. They promise no number of threads and no order.
- Run as native code, 20 times each, with the same output as Protos 0.5.56: the examples `actor-group-request`, `actor-send-fifo`, `actor-current`, `actor-request-reply`, `future-chain`, `resolved-actor` and `root-message-service`.
- Tutorials `09-futures`, `10-actors` and `11-actor-groups`: they say nothing of threads or speed, so they do not change. Run in the same way, 9 of their 11 programs give the same output. Of the other two, `05-cooperative-parallel-work` needs `print` of an Array, and `04-deadline-observation` does not compile as native code.
