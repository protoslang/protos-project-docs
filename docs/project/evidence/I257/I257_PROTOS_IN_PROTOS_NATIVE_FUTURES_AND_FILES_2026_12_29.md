# I257 — Futures, files and arguments compiled to native code in Protos in Protos

Historical, non-normative evidence for [I257 #1996](https://github.com/protoslang/protos/issues/1996), the ninth step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I256](../I256/I256_PROTOS_IN_PROTOS_NATIVE_PARSER_2026_12_29.md).

A program that receives two paths, reads the first file with `std:io/host_files` and writes the second one now compiles to an executable that runs without GraalVM. The files of the Standard Library do not change.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmarks, README and `make` targets | [`bbc57e8`](https://github.com/protoslang/protos-in-protos/commit/bbc57e84d54c7021be7f0fe9e61995a4e3d714e9) |
| Baseline | [`92865d2`](https://github.com/protoslang/protos-in-protos/commit/92865d2b8b0f1074fd4e77e3bd9ff5176aab991d) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc` 8.2.12, Linux x86-64 |

No Java was written, and the closure backend did not change.

## 2. Design

- **Tasks and Futures** are objects of the prelude, written in Protos, with one queue of the Tasks that can run. One Task runs until it waits. The runtime only creates a stack, switches to it, and shows the suspended ones to the collector.
- **Stacks.** Each Task that has started has 8 MB of `mmap` with a guard page, and uses again the stack of one that ended. They switch with `makecontext` and `swapcontext`, as the owner decided.
- **`^`.** The context of a function records the Task that runs it, so `^` from another Task signals `InvalidReturn`.
- **Files.** Each operation of the system blocks and ends before its Future is answered. `std:io/files`, `std:io/host_files` and `std:io/paths` are compiled as they are, over a small bridge.
- **Records.** Futures, Paths, Files and Filesystems keep their state in a hidden slot that no program can read or copy.
- **Memory.** The collector does not run before the program has asked for 1 MB more.

### Precedents

Consulted in their source.

| Decision | Precedent |
|---|---|
| The collector visits the suspended stacks through `GC_set_push_other_roots`, and is told the stack that runs | Crystal 1.14.0, `src/gc/boehm.cr` and `src/fiber.cr` |
| Stacks of 8 MB with a guard page, used again | Crystal 1.14.0, `src/crystal/system/unix/fiber.cr` and `src/fiber/stack_pool.cr` |
| `makecontext` and `swapcontext` | Julia 1.10.5, `src/task.c`; LDC 1.38.0, `core/thread/fiber.d` |
| One queue of the Tasks that can run, in order | Crystal 1.14.0, `src/crystal/scheduler.cr` |
| A return is only valid in the fiber that created its scope | Rubinius 2.5.8, `fiber_` in `vm/builtin/variable_scope.hpp` and `scope_still_valid` in `CallFrame` |
| A program whose Tasks all wait ends with a message | gofrontend, `libgo/go/runtime/proc.go` |
| Files are blocking, and open with `O_CLOEXEC` | Crystal 1.14.0, `src/file.cr` and `src/crystal/system/unix/file.cr` |
| A variable that cannot be compiled fails where it is used | Kotlin/Native, `PartiallyLinkedIrTreePatcher.kt` |
| A minimum of memory before a collection | gofrontend, `defaultHeapMinimum` (4 MB) in `libgo/go/runtime/mgcpacer.go`; LDC 1.38.0, `minPoolSize` (1 MB) in `core/gc/config.d` |

## 3. Results

| Check | Result |
|---|---|
| `make test` | 127 passed, 0 failed |
| Milestone | The same output, file and exit status directly in Protos and as an executable: a valid file, one that does not exist and one that is not UTF-8. The text of an Error that nothing handles is different, as before |
| `tests/NativeFutures.protos` | 70 lines, the same in both |
| `tests/NativeFiles.protos` | 87 lines, exit status 7 and the same files in both |
| `tests/NativeTasks.protos` | 500 Tasks that wait, 100 at once, while others create garbage, and 100,000 that end, with a heap limit of 16 MB |
| `tests/NativeErrors.txt` | 159 programs, 22 of them new, end with the expected message and a failure status |
| `make test-native`, `make test-native-library`, `make test-library` and `make test-files` | pass |

The tests found that a Closure lost its `this` in a Task, because reading it from a slot binds it to the object of the slot.

## 4. Speed

Medians of 7 runs of whole processes (31 for Parser), in seconds of user time, alternating both versions. The programs ran in groups at once, each fixed to its own processor.

| Program | This compiler | I256 | Difference |
|---|---:|---:|---:|
| Fibonacci | 0.367 | 0.378 | -2.9 % |
| Sends | 1.194 | 1.189 | +0.4 % |
| Objects | 0.458 | 0.542 | -15.5 % |
| Strings | 0.508 | 0.663 | -23.4 % |
| Arrays | 0.425 | 0.451 | -5.8 % |
| Ranges | 0.440 | 0.449 | -2.1 % |
| Returns | 1.086 | 1.121 | -3.1 % |
| Errors | 0.607 | 0.693 | -12.3 % |
| Cleanups | 0.469 | 0.568 | -17.4 % |
| Maps | 0.715 | 0.742 | -3.6 % |
| Construction | 1.563 | 1.675 | -6.7 % |
| Arguments | 1.082 | 1.273 | -15.0 % |
| Modules | 0.737 | 0.742 | -0.6 % |
| Library | 0.212 | 0.232 | -8.8 % |
| Parser | 0.290 to 0.292 | 0.281 to 0.285 | +2.4 % to +3.2 % |

- The gains come from the minimum of 1 MB before a collection, not from Futures. Without it this version lost up to 17 % (`Returns`), because the larger prelude makes each collection longer, and a program with few objects collected every few KB. I256 would gain with it too.
- `Parser` loses because `==` between objects also looks for Paths. Without that, it takes 2.7 % less. The owner accepted this loss, and the minimum of 1 MB, on 2026-12-29.
- A first version had one function with three parameters in the prelude, so every call of every program passed one more argument, and `Fibonacci` lost 8 %. `make test-native-limits` now checks that.

The new benchmarks, in seconds of whole processes, median of 3 runs. The times directly in Protos include its start and warm-up.

| Program | Executable | Directly in Protos |
|---|---:|---:|
| Futures: 1,000,000 Tasks, half of which wait | 1.50 | 108.2 |
| Files: 1 MB written and read as text 100 times | 2.07 | 1.16 |

`Files` is slower as an executable. The likely cause, which was not measured, is that the prelude checks and copies UTF-8 octet by octet.

## 5. Limits

- `open` of a Path with several components, `hostPaths.resolve`, and the operations of files that whole files do not need, such as `entries`, `remove`, `replace`, `seek` and `size`, end the program with a message that no handler receives. So does a wait for a Task that can never end.
- Other Tasks do not run during an operation of files.
- The constants of the system are those of Linux on x86-64.
- `src/NativeMain.protos` does not compile yet: it reaches a number that is not an Integer.

## 6. Specification and documentation

The work found no ambiguity in the specification, and the public API and the guides need no change. The README of `protos-in-protos` explains what works and what is missing.
