# I271 — Execution domains and the stacks of Tasks in native code

Historical, non-normative evidence for [I271 #2046](https://github.com/protoslang/protos/issues/2046), the first milestone of [PLAT095-C](../../decisions/platform/PLAT095_NATIVE_BACKEND_CONCURRENCY_M_N_RATIFIED_2026_12_30.md) in the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967). It adds no Actors, `parallel` or worker threads.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I270) | [`97b0ef098e0ee7e9e5a653be5a4ec861b6a42965`](https://github.com/protoslang/protos-in-protos/commit/97b0ef098e0ee7e9e5a653be5a4ec861b6a42965) |
| Implementation, tests and README | [`e05e42d5c9886fd11d5eb28fca5bf70387a1865b`](https://github.com/protoslang/protos-in-protos/commit/e05e42d5c9886fd11d5eb28fca5bf70387a1865b) |

Protos v0.5.56, LLVM 23.1.7, libgc 8.2.12, Linux x86-64, AMD Ryzen 7 3700X.

## 2. Who owns what

| Owner | State |
|---|---|
| Process | Code, constants, the frozen objects of the prelude, the scheduler and the stacks without a Task |
| Domain | Module objects and their variables, the places where code remembers slots, the epoch, and the maps made from those of the prelude |
| Task, in its fiber | Handler, destination and value of an Error or a `^`, and the arguments in transit |

- The state of a module in a domain is allocated when the module is imported there.
- `@active`, `@domain` and `@epoch` are variables of the thread. There are no locks.
- A stack is reserved when its Task starts to run: 8 MB of addresses, with a guard page. When the Task ends, another stack removes it from the roots of the collector and clears its saved registers. Up to 16 stacks are kept for other Tasks, and the rest are unmapped.
- Failures of `mmap`, `mprotect`, `munmap`, `getcontext` and `swapcontext` end the process with a message.
- The representation of objects and the public protocols do not change.

## 3. Precedents

Each choice was checked in the source of a language with an LLVM backend.

| Choice | Precedent |
|---|---|
| A list of the fibers with a Task, from which an ended one is removed | Crystal 1.14.0, `src/fiber.cr:70`, `:137` and `:162` |
| The collector receives the stacks of the fibers that do not run | Crystal 1.14.0, `src/gc/boehm.cr:443-454` |
| Stacks are used again, and those left over are freed | Crystal 1.14.0, `src/fiber/stack_pool.cr:20-50`; Julia 1.11.0, `src/gc-stacks.c:23` and `:216-219`, which keeps a minimum for each pool |
| The handlers belong to the Task | Julia 1.11.0, `_jl_task_t`, `src/julia.h` |
| A function loads the current state once, at its start, from a variable of the thread | Julia 1.11.0, `src/llvm-ptls.cpp` |
| The epoch is a variable of the thread, saved and restored when the running code changes | Julia 1.5.0, `world_age`, `src/julia_threads.h:167` and `src/task.c:324-326` |
| Each domain has its own data for shared code, created on use | Mono 6.12.0.122, `mono/metadata/object.c:1930-1970` and `:1998` |

Julia saves `world_age` in the Task. Here the epoch is saved in the domain, because all its Tasks share it. The limit of 16 stacks was chosen here; the precedents give the policy, not the number.

## 4. Results

| Check | Result |
|---|---|
| `make test` | 132 passed, 0 failed |
| `make test-native`, `make test-native-library`, `make test-native-self` | Pass |
| `make test-conformance-native` | 1326 pass, 141 without support, 2 with another result and 2 files that do not load |

The result of each of the 1471 conformance entries is the same as in the baseline. The two different results need `Vector` and `Matrix`. The two files that do not load need `_mathSqrtFacility` and `IpAddress`.

The new `make test-native-domains`, part of `test-native`, runs one program in two domains of a process, one after the other. It checks that:

- both print what Protos prints, with modules, maps and remembered slots starting again;
- each domain has its own module object and its own maps, and the first keeps its module;
- values that only the stack of a waiting Task has survive, and Errors reach the handler of their Task;
- after several rounds of 300 Tasks that wait, only the main fiber is a root, and the process has 34552 pages of addresses (135 MB).

## 5. Benchmarks

User time in seconds, median of 15 runs for each version, alternating both on one processor.

| Benchmark | Before | After | Change |
|---|---:|---:|---:|
| `Arguments` | 0.795 | 0.831 | +4.4 % |
| `Arrays` | 0.384 | 0.417 | +8.7 % |
| `Cleanups` | 0.356 | 0.379 | +6.5 % |
| `Construction` | 0.906 | 0.959 | +5.8 % |
| `Equality` | 0.137 | 0.145 | +6.0 % |
| `Errors` | 0.499 | 0.492 | -1.3 % |
| `Fibonacci` | 0.438 | 0.452 | +3.3 % |
| `Files` | 0.874 | 0.894 | +2.2 % |
| `Futures` | 1.018 | 1.006 | -1.2 % |
| `Library` | 0.118 | 0.118 | +0.5 % |
| `Maps` | 0.552 | 0.572 | +3.6 % |
| `Matching` | 1.328 | 1.352 | +1.8 % |
| `Modules` | 0.766 | 0.788 | +2.8 % |
| `Objects` | 0.383 | 0.406 | +6.1 % |
| `Parser` | 0.218 | 0.217 | -0.2 % |
| `Ranges` | 0.508 | 0.589 | +15.9 % |
| `Returns` | 0.825 | 0.882 | +6.9 % |
| `Sends` | 1.387 | 1.494 | +7.7 % |
| `Strings` | 0.307 | 0.310 | +1.0 % |
| Self-compilation | 2.950 | 3.029 | +2.7 % |

The mean of the 20 changes is +4.2 %.

| Code, in bytes | Before | After | Change |
|---|---:|---:|---:|
| `Fibonacci` | 410716 | 450797 | +9.8 % |
| `Sends` | 410376 | 450297 | +9.7 % |
| `Objects` | 410620 | 450637 | +9.7 % |
| `Maps` | 414704 | 454981 | +9.7 % |
| `Parser` | 1649480 | 1748869 | +6.0 % |
| `Futures` | 410584 | 450525 | +9.7 % |
| `NativeMain` | 3486993 | 3718294 | +6.6 % |

| Stacks | Addresses before | Addresses after | RSS before | RSS after |
|---|---:|---:|---:|---:|
| `Tasks` | 814 MB | 814 MB | 207 MB | 207 MB |
| `Futures` | 22 MB | 21 MB | 9 MB | 9 MB |

The peak of `Tasks` does not change, because all its Tasks wait at once. What changes is that stacks left over are returned.

### The loss that stays

The owner accepted it on 2026-12-31.

- A variable of a module had a fixed address. Now each domain has its own, so a Closure loads its context first and keeps it in a register. `Ranges` shows the most, because its loop only does `total = total + value`: its fast path has one more load that depends on another, and saves six registers instead of five.
- The functions that remember slots load the state of their module when they start.
- Executables are larger because of the prelude and the code that loads the state in unusual paths.
- Self-compilation uses 351 MB of RSS instead of 297 MB. The cause was not found.

Two earlier versions were slower. The first loaded the state in every function, and called `getcontext` for each Task. The second had the epoch in the domain, which needed another register: self-compilation lost 7.0 %, and now 2.7 %.

## 6. Limits

Only one domain and one thread run in a program. The tests make the second domain with LLVM IR of their own, because nothing in the language creates one yet. Domains on several threads are not tested.

## 7. Maintained documentation

- Updated: the README of `protos-in-protos`, with the domains, the stacks and the new test.
- Reviewed without changes: `FUTURES_AND_TASKS.md` and `PARALLEL_EXECUTION.md` of the specification, which leave stacks and carriers to the implementation; `MODULES.md`, which already gives each Actor its own modules and lets immutable code be shared; and the guides and examples of Futures and `parallel`. The behavior of programs does not change, so the public API and tutorials need no change either.
