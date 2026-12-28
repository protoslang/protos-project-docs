# D328 — Review of the `FFI.bindPointer` proposal against the code and other systems

Evidence for [D328 #1924](https://github.com/protoslang/protos/issues/1924). Recorded 2026-12-28. It approves nothing.

The agent read the first proposal, the specification, the provider and external sources, and looked for statements that were false or missing. **Nothing was run for this review.** The probe results cited here are those of D327.

## Revisions

- Protos: [`3e25f01f`](https://github.com/protoslang/protos/commit/3e25f01f900e41232e8eb9780e83412b05ea770c) (`main`).
- LLVM: `llvmorg-23.1.7`. JDK: `jdk-25+36`.

## Findings

### 1. A program can already make a pointer without C

The first proposal said that the pointer could only come from C. That is false in two ways:

- **From an Integer.** A union can hold a `u64` and a `pointer(void)`. The program writes the number and reads the pointer. [The read](https://github.com/protoslang/protos/blob/3e25f01f900e41232e8eb9780e83412b05ea770c/providers/ffm/src/main/java/com/protoslang/protos/ffm/FfmValueOperations.java#L1013) answers a pointer without a known extent, exactly what `bindPointer` admits.
- **From Protos data.** The address of a region can be stored in a pointer field and read back. [A test](https://github.com/protoslang/protos/blob/3e25f01f900e41232e8eb9780e83412b05ea770c/protos/tests/foreign-provider/ffm-native-memory.protos#L575) already passes such a pointer to C.

The first case comes from reading the code. No test covers it. Both exist without D328, which does not change them.

**Consequence:** rejecting pointers with an extent, or from `addressOf`, catches mistakes. It does not prove origin.

### 2. Host authorization changes little in practice

An authorized library also gives access to the symbols of its dependencies. The [D327 probes](../D327/D327_ORCV2_CALL_FEASIBILITY_2026_12_28.md) bound `labs`, `strlen` and `bsearch`, which belong to the C library, through `ffi:llvm`. `bindPointer` adds a direct call to an address; it authorizes no library.

### 3. `LLVMOrcLLJITLookup` can be declared exactly today

It writes a 64-bit integer. An `FFI.out` of a union of `u64` and `nullable(pointer(void))` describes that output, and the program reads the pointer member. The physical signature is `P(P,P,P)`, already registered in the Native executable. The pointer stops being valid when the union is released, so the union must be kept as long as the function is used.

### 4. Signatures on Native

| Function | Physical signature | Registered |
|---|---|---|
| Entry function, `void (ptr)` | `V(P)` | Yes |
| `LLVMOrcLLJITLookup` | `P(P,P,P)` | Yes |
| `bsearch` | `P(P,P,L,L,P)` | No |

### 5. Implementation

- [`FfmBinding`](https://github.com/protoslang/protos/blob/3e25f01f900e41232e8eb9780e83412b05ea770c/providers/ffm/src/main/java/com/protoslang/protos/ffm/FfmBinding.java#L408) already links from an address, but requires a symbol name.
- [`FFI.md`](https://github.com/protoslang/protos/blob/3e25f01f900e41232e8eb9780e83412b05ea770c/spec/semantics/FFI.md?plain=1#L496) says that the only use of a pointer is to travel back as an argument. That sentence has to change.

### 6. LLVM

- `LLVMOrcDisposeLLJIT` deletes the JIT and always answers `LLVMErrorSuccess`.
- `LLJIT.h` states that disposing of the JIT frees its code. This is why the anchor is required.
- `Orc.h`, `LLJIT.h` and `LLJITUtils.h` declare no function that runs compiled code.

## Other systems

| System | How it binds a pointer | Lifetime |
|---|---|---|
| [Truffle NFI](https://github.com/oracle/graal/blob/e09276dc8a4ea87691809d1605a243f5aa9c2337/truffle/docs/NFI.md) | `signature.bind(symbol)` | Not stated in that document |
| [TruffleRuby](https://github.com/oracle/truffleruby/blob/13959e9156c88b0f806f067270b204ae24dfac9e/lib/truffle/truffle/ffi_backend/function.rb) | `FFI::Function` with a pointer, through NFI | Not tied to an owner by this class |
| [Deno](https://github.com/denoland/deno/blob/33ff918b6fe702cce4f759ed98f55a822ca06644/ext/ffi/00_ffi.js) | `UnsafeFnPointer` with a pointer and a definition | No owner |
| [Inkwell](https://github.com/TheDan64/inkwell/blob/61dcfaf4349098cdee6693fca45ae4c3be48ebdc/src/execution_engine.rs) | `get_function` with a Rust type | Cannot outlive the engine |
| [Java FFM](https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/java.base/share/classes/java/lang/foreign/Linker.java) | `downcallHandle(address, function)` | Trusted; the documentation says that a wrong declaration can crash the JVM |

All of them join a pointer and a signature. Only Inkwell ties the function to the resource that contains it, as the anchor does.

## Alternatives added

- **`pthread_once`, with the record as a global of the JIT.** It ran on the JVM and on Native in the first D327 probe, without changing `std:ffi` or the image. Its flag has to be reset before each call, a use that POSIX does not provide for.
- **Let `bind` accept a pointer.** It mixes two operations with different lifetimes.

## Not verified

- `bindPointer` and its cost. It is not implemented.
- The union as the output of `LLVMOrcLLJITLookup`.
- Making a pointer from a `u64` through a union.
