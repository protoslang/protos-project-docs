# PLAT096 — Foreign libraries in the native backend of Protos in Protos, with libffi (RATIFIED, 2027-01-01)

Issue: [PLAT096 #2076](https://github.com/protoslang/protos/issues/2076). Status: RATIFIED — candidate A of the [decision packet](https://github.com/protoslang/protos/issues/2076#issuecomment-8275074645), including the new dependency `libffi`, explicitly approved by the owner on 2027-01-01 ([approval record](https://github.com/protoslang/protos/issues/2076#issuecomment-8275074924)). Not implemented.

## 1. Decision

This applies to the native backend of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos), which [PLAT093](PLAT093_NATIVE_BACKEND_AHEAD_OF_TIME_WITH_LLVM_RATIFIED_2026_12_29.md) ratified. [FFI.md](https://github.com/protoslang/protos/blob/6bde58650f83042752af7cef7f3894bf7e319b45/spec/semantics/FFI.md) defines `std:ffi`.

1. **Calls.** `libffi` makes them from a description that exists when the program runs. Only programs that can use a foreign library link it.
2. **Unions and structs by value.** libffi has no unions. Protos classifies each 8 bytes of a group of up to 16 bytes, and describes it with one integer or `double` element for each part. Larger groups go in memory. This is accepted only after tests against C.
3. **Loading.** When the program runs, with the exact target that the host gave, through `GC_dlopen` and `dlsym`. A failure is a `ForeignError` with `library-unavailable`.
4. **Authorization.** `protos-llvm --allow-library alias=target`, repeatable, before the program. The table is a constant of the executable. Without it, `import("ffi:<alias>")` fails with `ForeignError` and `unauthorized-library`.
5. **Memory and custody.** Native memory comes from `calloc` and returns with `free`, outside the collector. One list has what the program owns. What is left is released in reverse order when the program ends. There are no finalizers.
6. **Threads.** A call runs in the main carrier, inside `GC_do_blocking`. After the first library loads, that carrier takes no new Actors, and there can be one carrier more.
7. **Admission.** Native programs are a third execution profile that admits every valid signature, as the JVM does.
8. **Language.** Admission of values, capabilities, lifetimes, the borrow epoch and custody are in Protos, in an optional file of the prelude. IR only opens a library, finds a symbol, prepares and makes a call, allocates and frees, and loads and stores each width.

## 2. Reasons

- A signature is a value of the program, often behind a helper function, so the compiler cannot generate every call in advance.
- Crystal, with LLVM and the Boehm collector, uses `libffi` in its interpreter, and LLVM uses it in `lli`.
- Loading at run time is what lets a program handle a library that is missing.
- C keeps pointers where the collector cannot see them, and FFI.md keeps custody until release or the end of the session.
- `nextEvent` of the terminal blocks in `poll`, which would stop the other Actors of the same carrier.

The [research record](../../evidence/PLAT096/PLAT096_FOREIGN_LIBRARIES_RESEARCH_AND_DECISION_PACKET_2027_01_01.md) has the precedents, scores and sources.

## 3. Invariant check (GITHUB021)

| Invariant | Result |
|---|---|
| PLAT093: ahead of time with LLVM, without JIT; one allocation function for objects | Preserved. Native memory is not an object |
| PLAT093 and PLAT094: the linked libraries are `libc`, `libm`, `libgc` and `libgmp` | **Extended** with `libffi`. The question to the owner named it |
| PLAT095: bounded carriers, a Task never moves, no locks in ordinary code | Preserved. The reserved carrier adds one to the limit |
| The contract of FFI.md; only the RootActor has native authority | Preserved. The third profile needs wording in FFI.md, which the owner reviews in the implementation Issue |
| No Java; `spec/` is the only language authority | Preserved |

## 4. Alternatives

- **A call written in IR (B).** Viable without a dependency, but the rules of each ABI would be ours. No LLVM backend with it was found.
- **Code for each signature, linked with the program (C).** Cannot serve signatures that are values. It can be added later for those that are written in the program.
- **A fixed list of signatures (D).** Rejects valid programs.
- **Compiling signatures while the program runs (E).** Reopens PLAT093.
- **Defer (F).** Not selected.

## 5. Consequences and limits

- Building a program that uses foreign libraries needs the development files of libffi.
- The cost of a call has not been measured.
- A wrong signature or a fault in C can end the process.
- A fatal signal, or an internal failure that ends the program at once, does not release resources.
- An Actor whose Task is already suspended in the main carrier stays there.

Deferred: callbacks, other systems, other permission options, code for written signatures, and reuse of executables.

Implementation is tracked separately.
