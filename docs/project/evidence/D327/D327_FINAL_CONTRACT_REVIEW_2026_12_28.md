# D327 — Final review of the `LLVM.load` contract

Evidence for [D327 #1922](https://github.com/protoslang/protos/issues/1922). Recorded 2026-12-28. It approves nothing.

The agent looked for statements in the proposal that were false or missing. **No program was run for this review**: it reads sources, and lists the dynamic symbols of one C library. The results of programs are in the [first](D327_ORCV2_CALL_FEASIBILITY_2026_12_28.md) and [second](D327_LOAD_CONTRACT_PROBE_2026_12_28.md) probes.

## Revisions

- Protos: [`5e265f2f`](https://github.com/protoslang/protos/commit/5e265f2fff7ca2c41a0b1e2082117c2ca9f4f9cb), the integration of phase 1.
- LLVM: `llvmorg-23.1.7`. glibc: sources of 2.39, the version of the development container.

## Findings

### 1. Thread-local variables can link with a wrong address

- `compileObject` asks for position-independent code.
- [`ELF_x86_64.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/ExecutionEngine/JITLink/ELF_x86_64.cpp) accepts the relocation `R_X86_64_TLSGD` and builds an entry with two words: a module key, which starts at zero, and the address of the variable. Relocations that it does not list are rejected.
- [`ELFNixPlatform.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/ExecutionEngine/Orc/ELFNixPlatform.cpp) fills the key and redirects `__tls_get_addr` to the ORC runtime. The default [`LLJIT`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/ExecutionEngine/Orc/LLJIT.cpp) uses the generic IR platform instead.
- The C library exports `__tls_get_addr`, so the link succeeds. In [`dl-tls.c`](https://github.com/bminor/glibc/blob/glibc-2.39/elf/dl-tls.c), that function takes the module key as an index and adds the second word to what it finds.

**Inference:** the code would receive a wrong address without any error. This was not run. **Consequence:** `load` rejects these variables.

### 2. `close()` cannot protect calls that Protos does not make

`std:ffi` rejects the calls of Protos after the release. It cannot know about threads created by the loaded code, or about pointers that C keeps, for example after `signal`. **Consequence:** the contract gives that duty to the program.

### 3. `atexit` is accepted and never runs

The generic IR platform of `LLJIT` defines its own `atexit` and `__cxa_atexit`, which add the function to a list of the JIT. Only its deinitialization runs that list. The destructor of `LLJIT` does not, and neither does the C function `LLVMOrcDisposeLLJIT`. **Consequence:** stated next to the global constructors, which do not run either.

### 4. A link can fail without a missing symbol

JITLink rejects the relocations that it does not support. **Consequence:** `"link"` covers every failure to link.

### 5. Not every C function can be found by name

In the C library of the container, `labs`, `malloc`, `printf`, `stat`, `fstat` and `bsearch` are dynamic symbols; `atexit` and `at_quick_exit` are not. LLJIT provides `atexit` itself. **Consequence:** only the functions exported dynamically are promised.

### 6. Repeated names

The second probe used one fixed entry name for each function, so asking twice for the same function would define the name twice. **Consequence:** the contract allows the repetition, and the implementation needs unique names.

### 7. Scores

The packet still charged candidate B for a public operation that [D328](../../decisions/language/D328_CALL_C_FUNCTION_THROUGH_POINTER_RATIFIED_2026_12_28.md) had already approved. With two scores corrected, B adds up to 49 and A to 48. The difference does not decide by itself.

## Not verified

- Findings 1, 3 and 4 by running a program.
- `FFI.bindPointer`, which was not in `main` at that revision, and its cost.
- The union output of `LLVMOrcLLJITLookup`.
- `load`, the entry functions and `libm` on Native.

[I243 #1932](https://github.com/protoslang/protos/issues/1932) checks them first.
