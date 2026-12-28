# D327-B — Run compiled code in the process with `LLVM.load`

Owner-selected and ratified design, 2026-12-28. Durable non-normative decision record. Nothing is implemented yet: [I243 #1932](https://github.com/protoslang/protos/issues/1932) owns the normative text, the implementation, the tests, the documentation, the tutorial and the examples.

- Owning decision: [D327 #1922](https://github.com/protoslang/protos/issues/1922), whose description is the decision packet with the comparison and the scores.
- Evidence: [calls to ORCv2 functions](../../evidence/D327/D327_ORCV2_CALL_FEASIBILITY_2026_12_28.md), [check of the `load` contract](../../evidence/D327/D327_LOAD_CONTRACT_PROBE_2026_12_28.md) and [final review](../../evidence/D327/D327_FINAL_CONTRACT_REVIEW_2026_12_28.md).
- Product baseline of the decision: [`905773c2`](https://github.com/protoslang/protos/commit/905773c2344d1353996dfd428e63101c33fbe21b), which includes phase 1 of `std:llvm`.

## Approval

The corrections of the final review were presented in the active interaction of 2026-12-28 and published in the Issue. The owner was asked to approve the exact contract in its description, including option B and the declaration of `LLVMOrcDisposeLLJIT` as `void`, and answered "sí, apruebo D327, publica el registro de ratificación". This is [agent-recorded approval provenance](https://github.com/protoslang/protos/issues/1922#issuecomment-8158005002), not an owner-authored comment.

## Selected contract

This section is the approved text, unchanged.

One operation is added to `std:llvm`:

```protos
code: LLVM.load(module)          // compile and keep in the process
add: code.function(f)            // f: a function described with std:llvm
print(add(40, 2))                // 42
code.close()
```

| Operation | Result |
|---|---|
| `LLVM.load(source)` | Verifies, compiles and links `source`, a module or a String with IR. Compilation is that of `compileObject`. Answers a frozen object that keeps the code in the process. Later changes to the module do not affect it |
| `code.function(function)` | An ordinary Closure that calls the compiled function with the name and types of `function` |
| `code.close()` | Frees the code and answers `null`. Closing again does nothing |

**Which function.** If `source` is a module, `function` must be one of its functions and have blocks. If it is a String, `function` can come from any module and only states the name and types, normally as a declaration. As in `FFI.bind`, wrong types there can corrupt memory.

The name is looked up only in the loaded code. A C function of the process, such as `labs`, is never answered in its place. Asking again for the same function is allowed and answers another Closure. The names that the library adds never collide with names in the source.

**Calling convention.** The function must use LLVM's default C convention, without `signext` or `zeroext` on its parameters. `std:llvm` never writes those attributes, but Clang does for `bool`, `char` and `short`. A description cannot state them, and LLVM leaves a call that omits them undefined: in the second probe, a function that should answer -3 answered 253. For such a function, the program adds to its IR another function that calls it.

**Types.** Arguments and results have no implicit conversion:

| LLVM type | Argument | Result |
|---|---|---|
| `i1` | Boolean | Boolean |
| `i8`, `i16`, `i32`, `i64` | Integer that fits, signed or unsigned, as in `LLVM.constant` | Signed Integer |
| `f32`, `f64` | Float; rounded once for `f32` | Float |
| `void` | — | `null` |

`code.function` rejects functions with `pointer` arguments or results. Compiled functions can still use pointers among themselves.

**Lifetime.** The object owns the JIT and all its memory. The code lives until `close()` or the end of the Process. After `close()`, `function` and every Closure obtained from it signal an ordinary Error before native code runs. Global variables keep their values between calls. Each `load` is independent of the others.

**Limit of `close()`.** Protos can reject only its own calls. Before `close()`, the program must make sure that no thread runs the loaded code and that C keeps no pointer to its functions or data, for example through `signal`. Otherwise the process can fail later.

**Thread-local variables.** `load` rejects a source that defines or declares a `thread_local` variable. LLVM can link one without an error and then give it a wrong address; see [Thread-local variables](#thread-local-variables).

**External symbols.** A name that the loaded code uses but does not define is looked up in the symbols of the process. Only the functions that the C library and `libm` export dynamically are promised; any other symbol can differ between the JVM and Native. Other authorized libraries are not searched on purpose. The grant for `llvm` is enough: IR can already run any native code, for example with inline assembly, so a narrower list would not protect anything.

**Errors.**

- A wrong argument type or number is an ordinary Error, before native code runs.
- `LLVMError` gets two new values of `operation`: `"load"`, when LLVM cannot create the JIT or accept the code, or the source has a `thread_local` variable; and `"link"`, for any failure to link, such as a missing symbol or an unsupported relocation.
- A missing external function is reported by `load`, for the whole source, and nothing stays loaded. LLVM writes its name to standard error, and `diagnostic` may not contain it.
- A name that the loaded code does not define is reported by `code.function`. The other functions stay usable.
- Global constructors (`llvm.global_ctors`) are not run, and `load` does not report them. Functions registered with `atexit` are not run either: LLJIT replaces `atexit` with its own version, and nothing here runs its list.
- A fault in the generated code can end the process. There is no recovery and no cancellation, and a call blocks the RootActor.

**JVM and Native.** The behavior is the same. Both need Linux x86-64, the RootActor and the authorized library.

### How it is called

This is the implementation, not a public contract:

1. The library rejects `thread_local` variables, adds one symbol of its own to the IR, compiles it to an object and gives it to an ORCv2 `LLJIT`. Looking up that symbol links the whole object, so `load` finds every missing symbol.
2. `code.function` first looks up the target in the loaded code. Then it describes, with `std:llvm` itself, an entry function that reads the arguments from a record, calls the target and stores the result. It is compiled into the same JIT.
3. `FFI.bindPointer` binds the entry as `void (ptr)`, with the JIT as its anchor. Each call fills a record and passes its pointer. After `close()`, `std:ffi` itself rejects the call.

`LLVMOrcLLJITLookup` writes a 64-bit address. The library declares that output exactly, as a union of `u64` and a nullable pointer, and reads the pointer member. The pointer depends on the union, so the library keeps it until `close()`. This has not been run.

One C declaration is not exact and needs explicit approval. `LLVMOrcDisposeLLJIT` answers an error pointer, and the library declares it `void`. This is harmless in 23.1.7, because it always answers success. D328 deferred the change that would make it exact.

### Thread-local variables

`compileObject` produces position-independent code. For at least one form of access to a `thread_local` variable, JITLink accepts the relocation and builds an entry whose module key is zero. Only `ELFNixPlatform` fills that key and redirects `__tls_get_addr`; the default LLJIT uses its generic IR platform. The `__tls_get_addr` of glibc would then compute a wrong address, without an error. This comes from reading LLVM 23.1.7 and glibc 2.39; it was not run. Support can be added later without changing the API.

## Why this option

- The program states no types twice and receives no native pointer. Calls after `close()` are ordinary Errors.
- `FFI.bindPointer` says directly what happens. The alternative hides the call inside `bsearch`.
- One entry signature, `void (ptr)`, serves every function, and Native already registers it.

The accepted cost is one small entry function for each function requested, and a record filled on each call.

Rejected: calling through `bsearch`, giving the program a pointer, and compiling again for each call. If `FFI.bindPointer` cannot serve, `bsearch` can replace it without changing the public API of `std:llvm`. That needs owner approval.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| Owner: ORCv2, LLVM 23.1, as little Java as possible | Preserved. No Java specific to LLVM |
| [D326-A](D326_A_STD_LLVM_IR_AND_OBJECT_FILES_RATIFIED_2026_12_28.md): no public native handle | Preserved. Its "nothing to close" covered phase 1; `load` adds an object to close |
| [`LLVM.md`](https://github.com/protoslang/protos/blob/905773c2344d1353996dfd428e63101c33fbe21b/spec/semantics/LLVM.md) §1, §6 and §7 | Changed with explicit approval: one public slot, resources kept until `close()`, and two values of `operation` |
| D238, D259 and D261: host authorization, RootActor only, no conversion of an Integer to a pointer | Preserved. The union reads an address that C wrote |
| D261-R2-P3-S2-C: no callbacks from C to Protos | Preserved |
| [D328](D328_CALL_C_FUNCTION_THROUGH_POINTER_RATIFIED_2026_12_28.md): `FFI.bindPointer` with an anchor; destructors answer `void` or `i32` | Preserved. The JIT is the anchor |

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

`pointer` arguments and results, `thread_local` variables, symbols of other libraries, adding code to a loaded object, optimization, CPU selection, and callbacks to Protos. Each can be added later without changing this contract.
