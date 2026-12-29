# I252 — Non-local returns, Errors and `ensure` compiled to native code in Protos in Protos

Historical, non-normative evidence for [I252 #1980](https://github.com/protoslang/protos/issues/1980), the fourth step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I251](../I251/I251_PROTOS_IN_PROTOS_NATIVE_STRINGS_ARRAYS_2026_12_29.md).

Programs that leave a `for` with `^`, signal and handle Errors, and run cleanups with `ensure` now compile to executables that run without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmarks, README and `make` targets | [`e9df54e`](https://github.com/protoslang/protos-in-protos/commit/e9df54ee0f8a2565597ddfb3ecfea81363afedef) |
| Baseline | [`cdd1526`](https://github.com/protoslang/protos-in-protos/commit/cdd1526cab1ea7d00c6651ce5f30cc5b141ff350) |
| Host | Protos 0.5.48-SNAPSHOT, reported by the owner as `7d76e283`; LLVM 23.1.7, `libgc`, Linux x86-64, 16 logical processors |

No Java was written, and the closure backend did not change.

## 2. Design

- **`^`** is a normal return in the function that it returns from. Only a function with a `^` in a Closure inside it does more: its context has a mark, 0 after the function ends, and the function checks whether a pending transfer is for it. A `^` that finds that mark signals `InvalidReturn`.
- **Method or function.** A Closure called as a method returns from itself, and called as a function, from the one that created it. The word with the number of arguments has a bit that says which.
- **`signal`, `handle` and `ensure`** are written in Protos, in `src/native/Prelude.protos`. `signal` chooses the handler, which then is not chosen again, before anything is left. `ensure` keeps the pending transfer, runs the cleanup, and continues the transfer unless the cleanup was left.
- **Failures.** The runtime has one constant for each, with the prototype of its Error and its message. The Error is new each time.
- **What is missing** in the compiler has no prototype. It ends the program at once, without handlers or cleanups.

### Precedents

Every decision follows an existing implementation with an LLVM backend, read in its source.

| Decision | Precedent |
|---|---|
| A call that is left answers null, the caller checks it, and a record of the thread keeps the destination and the value | Rubinius 2.5.8, `check_for_return` and the block `bail_out` in `vm/llvm/jit_visit.hpp`, and `rbx_return_to_here` in `vm/llvm/jit_util.cpp` |
| `^` directly in its function is a normal return | Rubinius 2.5.8, `visit_raise_return` |
| An Error when the function has ended | Rubinius 2.5.8, `rbx_raise_return`, which looks for the scope in the stack. The mark in the destination is that of Clasp 2.7.0, `DestDynEnv_O::valid`, in its strict mode |
| Each call says how the block was called, and that decides where it returns to | Rubinius 2.5.8, `CallFrame::cIsLambda` and `BlockInvocation` |
| That bit shares the word of the number of arguments | CPython 3.13, `PY_VECTORCALL_ARGUMENTS_OFFSET`, also in the code that its JIT compiles with LLVM. JavaScriptCore, `callPreflight` in `FTLLowerDFGToLLVM.cpp`, `safari-601-branch`, also keeps data of the call there |
| Handlers in a list, in the language itself, searched when the Error is signaled. Handling is that and a non-local exit | Clasp 2.7.0, `%signal`, `handler-bind` and `handler-case` in `clos/conditions.lisp` |
| A cleanup keeps the pending destination and value, and continues to it | Clasp 2.7.0, `funwind_protect` in `core/unwind.h` |
| Failures as constant data and calls in cold functions, and others that end the program without unwinding | Rust 1.83, `panic` and `panic_nounwind` in `core/src/panicking.rs` |

## 3. Results

| Check | Result |
|---|---|
| `Native`, `NativeObjects`, `NativeCollections`, `NativeShadowing` and `NativeControl` in `tests` | the same output directly in Protos and as executables. `NativeControl` has the program of the milestone and the prototype of 93 failures and correct cases |
| `tests/NativeErrors.txt` | 79 programs end with the expected message and a failure status |
| `make test-native-rejected` and `test-native-limits` | pass |
| `make test` | 122 passed, 0 failed: the 111 of the closure backend and 11 about what native code rejects |
| `make -j4 test-native` | passes |
| The three new benchmarks | finish with a heap limit of 16 MB |

## 4. Speed

Medians of 9 runs of whole processes, in user time, fixed to one processor. The column of I251 was compiled and measured in the same session. Other processes of the machine kept its load between 3 and 5, for 16 processors.

| | This compiler | I251 |
|---|---:|---:|
| `fib(18)` | 18.6 µs | 18.9 µs |
| 10,000 sends | 61 µs | 62 µs |
| Creating an object with a parent and two slots | 32 ns | 33 ns |
| Joining one scalar to a String of up to 100 | 31 ns | 35 ns |
| `for` over an Array, each element | 4.7 ns | 4.8 ns |
| `for` over a range, each Integer | 4.5 ns | 4.6 ns |
| Leaving a `for` with `^` at its fourth Integer, with the call and the range | 160 ns | — |
| Signaling an Error and handling it | 153 ns | — |
| A Closure with `ensure` | 62 ns | — |

There is no loss. The first version took 6 % more in `fib`: it compared the called value again after a slow call, which used one more register in each function. Now the runtime answers that. The gain in Strings was not studied.

## 5. Limits

- `^` directly in the module, or in a block of it that runs in place, is rejected.
- In a Closure of the module, outside any function, `^` returns from that Closure, as `CALLABLES.md` §13 says. Protos signals `InvalidReturn` when it is written in place as a callback, such as the body of a `for`: [BUG085 #1983](https://github.com/protoslang/protos/issues/1983).
- `Error()`, `fail()` and the other prototypes of Errors are missing.
- An Error of the program that nothing handles ends it with a fixed message, without its slots.

## 6. Documentation

The README of `protos-in-protos` explains what works and what is missing. The specification, public API, guides, tutorials and examples of Protos have no change.
