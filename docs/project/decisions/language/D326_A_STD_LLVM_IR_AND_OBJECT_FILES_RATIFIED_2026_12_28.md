# D326-A — Build LLVM IR with Protos objects and compile it from text

Owner-selected and ratified design, 2026-12-28. Durable non-normative decision record. Nothing is implemented yet: [LIB037 #1910](https://github.com/protoslang/protos/issues/1910) owns the normative text, the implementation, the tests and the documentation.

- Owning decision: [D326 #1914](https://github.com/protoslang/protos/issues/1914), whose description is the decision packet with the comparison and the scores.
- Evidence: [feasibility with LLVM 23.1.7](../../evidence/D326/D326_STD_LLVM_FEASIBILITY_2026_12_28.md).
- Product baseline of the decision: [`2cab0f18`](https://github.com/protoslang/protos/commit/2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d).

## Approval

The exact candidate and the results of both probes were presented in the active interaction of 2026-12-28. The owner was asked to approve the exact candidate of D326, option A, as written in the Issue, and answered "sí, apruebo D326". This is [agent-recorded approval provenance](https://github.com/protoslang/protos/issues/1914#issuecomment-8150538072), not an owner-authored comment.

The approval covers the module, the names, the results, the errors, the text boundary and the absence of public native handles.

## Selected contract

`std:llvm` is one module. Importing it loads nothing and grants nothing. The library is acquired on the first native operation, as `ffi:llvm`:

```sh
protos --allow-library llvm=/path/to/libLLVM.so.23.1 program.protos
```

```protos
LLVM: import("std:llvm")

module: LLVM.module("example")
add: module.function("add", LLVM.i32, Array(LLVM.i32, LLVM.i32))
entry: add.block("entry")
entry.ret(entry.add(add.parameter(0), add.parameter(1)))

print(module.text())
object: LLVM.compileObject(module)      // Bytes of a host object file
```

### Description, without native code

These operations work in any Actor and without LLVM installed.

| Operation | Result |
|---|---|
| `LLVM.void`, `i1`, `i8`, `i16`, `i32`, `i64`, `f32`, `f64`, `pointer` | Frozen types. `void` is only a function result |
| `LLVM.constant(type, value)` | A constant. Integers must fit the type, signed or unsigned; `i1` takes a Boolean; floats take a `Float`; `pointer` takes only `null` |
| `LLVM.module(name)` | A new empty module |
| `module.function(name, result, parameters)` | A function with external linkage. Without blocks it is a declaration. A repeated name is an Error |
| `module.text()` | The complete IR as a String. The same description always gives the same text |
| `function.parameter(index)` | The parameter, from zero |
| `function.block(name)` | A new block at the end of the function |

Each instruction is added at the end of its block. Those with a result answer the new value; the others answer `null`.

| Group | Block operations |
|---|---|
| Integer | `add`, `sub`, `mul`, `sdiv`, `udiv`, `srem`, `urem`, `and`, `or`, `xor`, `shl`, `lshr`, `ashr`, each with `(left, right)` |
| Float | `fadd`, `fsub`, `fmul`, `fdiv`, each with `(left, right)` |
| Compare | `icmp(predicate, left, right)`, `fcmp(predicate, left, right)`; the predicate is LLVM's name as a String |
| Convert | `convert(operation, value, type)`, with LLVM's name: `trunc`, `zext`, `sext`, `fptrunc`, `fpext`, `fptosi`, `fptoui`, `sitofp`, `uitofp`, `ptrtoint`, `inttoptr` |
| Memory | `alloca(type)`, `load(type, pointer)`, `store(value, pointer)`, `offset(pointer, bytes)`; `bytes` is an `i64` value |
| Call | `call(function, arguments)`; answers `null` for a `void` function |
| End of block | `ret()`, `ret(value)`, `br(block)`, `condBr(condition, whenTrue, whenFalse)`, `unreachable()` |

Before adding an instruction, the library rejects with an ordinary Error, and without changing the block:

- operands of the wrong type or number;
- values of another function, or blocks of another function;
- functions of another module; and
- anything after the end of the block.

LLVM checks the rest, such as a value used before it is defined.

### Native operations

They are synchronous and need the RootActor and the authorized library. `source` is a module of this library or a String with LLVM IR.

| Operation | Result |
|---|---|
| `LLVM.version()` | The version of the loaded library, such as `"23.1.8"` |
| `LLVM.verify(source)` | `null` when the IR is valid |
| `LLVM.compileObject(source)` | Verifies, then answers fresh Bytes with an object file for the host: generic CPU, position-independent code and LLVM's default code generation level |

`verify` and `compileObject` reject any library that is not 23.1.x. Failures reported by LLVM signal `LLVM.LLVMError`, an ordinary Error with two String slots:

- `operation`: `"version"`, `"parse"`, `"verify"`, `"target"` or `"emit"`;
- `diagnostic`: LLVM's text, or an empty String. Its wording is not a stable contract.

An unauthorized or missing library keeps the existing `ForeignError` of `std:ffi`.

**No native handle is public**, so there is nothing to close. Each operation creates and releases its own native resources, also when it fails.

## Why this option

- With one native call per instruction, a wrong call can corrupt memory and the program must manage handles. Here most mistakes are ordinary Errors, and LLVM reports the others with line and column.
- Describing IR needs neither LLVM nor native authority.
- The Native executable needs two new signatures instead of five: `void (ptr, ptr, ptr)` and `ptr (ptr, i64, ptr)`.

The accepted cost is that the library repeats part of LLVM: types, checks and the text format. LLVM does not promise compatibility of that format between versions, so each new series needs a review.

Rejected: wrappers over native handles, raw C declarations, and text without a builder.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| Owner, 2026-12-28: name `std:llvm`, LLVM 23.1, division into phases, ORCv2 in phase 2 | Preserved |
| D238, D259, D261 and D281: `std:ffi`, host authorization and native calls only from the RootActor | Preserved. `std:ffi` does not change |
| Protos first | Preserved. No Java specific to LLVM; the Native executable only registers two signatures |

No earlier decision is reopened. The candidate did not change after it was published.

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

- ORCv2 and calling generated code. Phase 2 needs its own decision, because `std:ffi` cannot call an address.
- `phi`, `select`, structures, globals, calls through a pointer, attributes and linkage.
- CPU, optimization level, other targets, optimization passes, debug information and bitcode.

Each can be added later without changing this contract. Meanwhile, a program can pass its own IR text.
