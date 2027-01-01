# PLAT096 — Research and decision packet for foreign libraries in native programs (2027-01-01)

Historical, non-normative evidence for [PLAT096 #2076](https://github.com/protoslang/protos/issues/2076). The owner approved its proposals on 2027-01-01; the [ratification](../../decisions/platform/PLAT096_NATIVE_BACKEND_FOREIGN_LIBRARIES_WITH_LIBFFI_RATIFIED_2027_01_01.md) has the decision. What follows is the packet as it was [presented](https://github.com/protoslang/protos/issues/2076#issuecomment-8275074645), without its title and status.

Read at: Protos `6bde58650f83042752af7cef7f3894bf7e319b45`, protos-in-protos `9fa930bf461999e25d8a50a3fcc33a991731cfa4`, Linux x86-64, LLVM 23.1.7, libgc 8.2.12, libffi 3.8.3.

## 1. Recommendation

| Decision | Proposal |
|---|---|
| 1. Calls | `libffi`, a new dependency, linked only in programs that can use a foreign library |
| 2. Loading | When the program runs, with the exact target, through `GC_dlopen` and `dlsym` |
| 3. Authorization | `protos-llvm --allow-library alias=target`, repeatable, written into the executable as a constant table. Without it, `ForeignError` with `unauthorized-library` |
| 4. Memory and custody | `calloc` and `free`, outside the collector. One list of what the program owns, released in reverse order when the program ends. No finalizers |
| 5. Threads | Directly in the main carrier, inside `GC_do_blocking`. After the first library loads, that carrier takes no new Actors |

Everything else is Protos in an optional file of the prelude: admission of values, capabilities, lifetimes, borrow epoch, layouts of calls and custody. `std:ffi` is already Protos and does not change. The new IR is only: open a library, find a symbol, prepare and make a call, allocate and free, and load and store each width.

## 2. What limits the decision

- **A signature is a value.** `std:terminal/screen` binds through `c: (symbol, returns, parameters) => FFI.bind(...)`, and `std:llvm` builds structs from the signature of the code it loads. The compiler cannot see them in general.
- **Loading is lazy and can fail.** FFI.md passes the exact name to the system loader, and a failure is a `ForeignError` with `library-unavailable` that a program can handle.
- **Only the RootActor enters native code.** ACTORS.md 24J lets a call block its carrier, and forbids running other Tasks of that Actor meanwhile. There are no callbacks.
- **Custody lasts until release or the end of the session.** So a finalizer that frees what is unreachable would be wrong.
- **PLAT093** limits linked libraries to `libc`, `libm` and `libgc`, and PLAT094 added `libgmp`. `libffi` extends that list and needs explicit approval. PLAT095 is preserved.

Today an unauthorized `import("ffi:libc")` ends with an ordinary Error, "there is no module ffi:libc", which does not have the category that FFI.md requires.

## 3. Findings

1. **The two files with another Error are explained by their source.** `examples/ui/file-chooser.protos` and `tutorials/19-terminal-and-ui/13-file-chooser.protos` signal an Error when there is no `filesystem` slot, before they use a terminal. They need [I278](https://github.com/protoslang/protos/issues/2073) first. The source and the log agree, but this was not run again.
2. **Unions by value need care with libffi.** It has no unions. Its manual suggests a struct with the largest member, and warns that this can differ from C. On x86-64 it does: `union { double; int }` goes in an integer register, and the suggestion uses a floating one. CPython has the same open problem.
   The fix is to classify each 8 bytes in Protos, as LuaJIT does, and describe a group of up to 16 bytes with one integer or `double` element for each part. Larger groups go in memory. libffi keeps a size that is already set. This needs a test against C before it is accepted.
3. **Variadic calls** use `ffi_prep_cif_var`, which rejects types that C promotes. FFI.md already promotes them, so Protos does it first. libffi also sets the count of vector registers.
4. **Small results are widened.** An integer result narrower than a register is written as a full `ffi_arg`, so the space for it must have 8 bytes.
5. **`bindPreserving` is not part of the ABI.** It only leaves the borrow epoch unchanged.
6. **The collector interrupts blocked calls.** With several carriers it stops threads with a signal, and `poll` then fails with `EINTR`. `std:terminal/screen` tolerates it, but other libraries may not. Boehm does not signal a thread inside `GC_do_blocking`.
7. **An address can be any 64 bits.** `uselocale` can answer `(locale_t) -1`. Addresses must be stored with the function that makes an Integer of any size, never by shifting a word.
8. **The main carrier is a stable thread.** The program never leaves it. Locale and other thread-local state in C therefore work, which a pool of threads for calls would break.

## 4. Precedents

| System | What it does | What it gives |
|---|---|---|
| Crystal (LLVM, Boehm) | Compiled code declares C functions statically. Its interpreter calls them with `libffi` | Both models in one language: `libffi` is for signatures known only at run time |
| LLVM | The interpreter `lli` calls external functions with `libffi` | The dependency is already common next to LLVM; `opt` on this machine loads it |
| GHC | `libffi` in the runtime, for its bytecode interpreter | The same split in another compiler with an LLVM backend |
| Julia (LLVM) | Code for each `ccall`, with lazy `dlopen` and `dlsym` | Lazy loading. Its signatures are in the source |
| CPython, Deno | `libffi` for calls described at run time | Mature use, and the problem of unions |
| LuaJIT, purego | Fill the registers themselves | The credible way without a dependency, with rules for each ABI |
| GraalVM Native Image | Only signatures registered when the image is built | What `protos` does today: each new signature needs a new build |
| Deno `compile` | Permissions are given when compiling and stay in the executable | Direct precedent for decision 3 |
| Crystal `ExecutionContext::Isolated` | A thread for one fiber, so blocking calls do not stop the others | Precedent for reserving the main carrier |
| Crystal `GC.syscall` | Wraps a blocking call in `GC_do_blocking` | Precedent for decision 5 |

## 5. Candidates for the calls

- **A. libffi.** Recommended.
- **B. Own call in IR.** One function fills 6 integer registers, 8 vector registers and the stack. No dependency, but the ABI is ours to maintain, every other system needs another one, and no LLVM backend with it was found.
- **C. Code for each signature, linked with the program.** The fastest call. Rejected alone: it cannot serve signatures that are values, nor lazy loading.
- **D. A fixed list of signatures.** No dependency. Rejected: valid declarations fail until the compiler is changed.
- **E. Compile each signature with LLVM while the program runs.** Rejected: it adds all of LLVM to the program and reopens "there is no JIT" of PLAT093.
- **F. Defer.** The 20 terminal files, the clipboard, SQLite and `std:llvm` stay unavailable.

Using A with C for written signatures is possible later. Nothing measured justifies two mechanisms now.

| Criterion (1-5) | A | B | C | D | E | F | Why |
|---|--:|--:|--:|--:|--:|--:|---|
| Correctness | 5 | 4 | 1 | 2 | 5 | 2 | C and D reject valid programs; B carries the ABI risk |
| Protos alignment | 4 | 4 | 2 | 2 | 1 | 3 | A and B keep the policy in Protos |
| Proportionality | 5 | 3 | 2 | 3 | 1 | 5 | Only programs with foreign libraries pay for A |
| Incremental growth | 5 | 3 | 2 | 2 | 3 | 3 | C can be added to A |
| Future options | 5 | 3 | 2 | 2 | 3 | 4 | libffi also has closures, if callbacks are ever accepted |
| Scalability | 4 | 4 | 4 | 2 | 3 | 1 | D grows with each signature |
| Simplicity | 5 | 3 | 2 | 3 | 1 | 5 | A has the least code of ours |
| Portability | 5 | 2 | 4 | 2 | 3 | 3 | B needs work for each ABI |
| Runtime cost (MEDIUM) | 3 | 4 | 5 | 5 | 2 | 5 | libffi classifies arguments in each call; not measured |
| Failure | 4 | 3 | 3 | 3 | 2 | 2 | libffi rejects bad descriptions before the call |
| Reversibility | 5 | 4 | 3 | 3 | 2 | 4 | Two IR functions hide it |
| Evidence (HIGH) | 5 | 3 | 4 | 4 | 3 | 5 | See section 4 |

## 6. The other alternatives

- **Linking the library with the program.** The system would load it before the program starts, and its absence could not be handled.
- **Authorization from the environment.** PROCESS_IO.md lets only the command line select the default policy, and a variable would widen what an executable may do without its author.
- **Authorization as an argument of the executable.** It would mix with `process.args()`.
- **Memory of the collector for C.** The collector does not see pointers that C keeps in its own memory, so it could free memory in use.
- **A thread for each call.** It breaks libraries with thread-local state.
- **No reserved carrier.** Simpler, and allowed by 24J. But `nextEvent` blocks in `poll`, so other Actors in that carrier would stop until the user presses a key.

Reserving the carrier needs one more carrier than today's limit. With one processor there would otherwise be none for the other Actors. An Actor with a Task already suspended in the main carrier stays there.

## 7. Costs and failures

- **Programs without foreign libraries:** no new file of the prelude, no new library and no slower calls. The link command adds `-lffi` only when needed.
- **Building:** machines that compile such programs need the development files of libffi.
- **Each call:** `GC_do_blocking` takes the lock of the collector twice. Not measured.
- **Wrong signature or a fault in C:** can end the process, as FFI.md says.
- **A call that never returns:** stops the program.
- **Sudden end:** the internal failures that call `@stop`, and a fatal signal, do not release resources. A terminal can stay in curses mode.
- **Stack:** C runs on the 8 MiB stack of the Task, with one guard page. A very large C frame could jump over it.

**Smallest solution:** A with direct calls. `GC_do_blocking` is added for finding 6, and the reserved carrier for the Actors stopped by `nextEvent`. Both can be added later without changing the model.

**What would make us regret it:** a program with millions of small calls. The way out is C for written signatures, or the prepared call plans of libffi 3.8, without changing `std:ffi`.

**The strongest argument against:** it is a second external library for something LuaJIT does in one file, and libffi does not solve unions, so part of the ABI is ours anyway.

## 8. Checks for the implementation

- **ABI:** compare with a C library compiled by `cc`: every scalar, more than 6 and 8 arguments, groups of 1 to 40 bytes, mixed unions, and variadic calls. Protos already has such programs in `protos/tests/foreign-provider`.
- **Terminal:** run both commands inside `script`, which gives a controlling terminal, with fixed `TERM`, size, locale and keys, and the same `--allow-library libc=libc.so.6 --allow-library ncursesw=libncursesw.so.6`. Compare the status, the final screen and the restored mode, not only the bytes.
- **Concurrency:** an Actor that works while the program is blocked in `poll`, with one and several processors, and collections meanwhile.
- **Unused cost:** the IR of programs without foreign libraries does not change.
- **Compile time:** one large terminal program alone. I277 recorded about 77 s with 5 at once.

## 9. Questions for the owner

1. Is `libffi` approved as a new dependency?
2. Are the other four proposals approved, including the reserved carrier?
3. FFI.md names two execution profiles, the JVM and Native Image, and only Native Image may refuse unregistered signatures. Should native programs be a third profile that admits every valid signature, as the JVM does? The proposal assumes yes. The wording would go in the implementation Issue.

Deferred: callbacks, other systems, other permission options, code for written signatures, and reuse of executables.

## Invariants

| Invariant | Result |
|---|---|
| PLAT093: ahead of time, no JIT, one allocation function for objects | Preserved. Native memory is not an object |
| PLAT093 and PLAT094: the linked libraries | **Extended** with `libffi`, only if question 1 is approved |
| PLAT095: bounded carriers, Tasks do not move, no locks in ordinary code | Preserved. The reserved carrier adds one to the limit |
| FFI.md contract, no Java | Preserved |

## Sources

- Crystal `02b45c8c`: `src/compiler/crystal/ffi/lib_ffi.cr`, `src/fiber/execution_context/isolated.cr`, `src/gc/boehm.cr`
- libffi v3.8.3: `doc/libffi.texi` (Arrays, Unions, and Enumerations), `src/prep_cif.c`, `src/x86/ffi64.c`
- bdwgc v8.2.12: `gc_dlopen.c`, `pthread_support.c`, `pthread_stop_world.c`
- LLVM 23.1.0: `llvm/lib/ExecutionEngine/Interpreter/ExternalFunctions.cpp`
- LuaJIT `b82d612f`: `src/lj_ccall.c`; purego `3285936b`: `func.go`
- CPython `d3ff4fd9`: `Modules/_ctypes/_ctypes.c`; Deno `c47fc1c0`: `ext/ffi/call.rs`
- Julia `06a61527`: `src/ccall.cpp`; GHC `601cc5c8`: `rts/Interpreter.c`, found by search only
- Deno compile: https://docs.deno.com/runtime/reference/cli/compile/
- Protos: `providers/ffm`, `protos/lib/ffi`, `protos/lib/terminal/screen/internal`

AI assistance: substantial.
