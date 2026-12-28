# PERF103 — Calling functions of imported modules

Historical, non-normative evidence for [PERF103 #1896](https://github.com/protoslang/protos/issues/1896), which this record closes. Section 6 lists the limits.

Calling a function of an imported SOURCE module went from about 284 to 92 ns on Native and from about 192 to 100 ns on the JVM. It now costs about the same as calling the function in an ordinary object. Every figure includes about 80 ns of the measuring loop.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1899](https://github.com/protoslang/protos/pull/1899), merged 2026-12-28 09:38:58 UTC |
| Integrated revision | [`9f484710f57d970ffa1f4e5735bed31639aeb565`](https://github.com/protoslang/protos/commit/9f484710f57d970ffa1f4e5735bed31639aeb565), 0.5.28-SNAPSHOT |
| Substantive head | `13c7767ffd751d7573bc58284fcc574231ac6cc9` |
| FULL validation of that head | [CI 52265104750](https://github.com/protoslang/protos/actions/runs/52265104750): 34 of 34 jobs |
| Finalized head | `d3eaf700c2693c050abaa30a1cc7df42ace230df` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52267851544](https://github.com/protoslang/protos/actions/runs/52267851544) |
| Tree, equal in the finalized and integrated revisions | `c6de8815ffe5518640d40619b2294c11173220d1` |
| Baseline | `cca7de7b463c6e7783c8e7ea29ba7838c174e8ed` |

## 2. Cause

The result of importing a SOURCE is its execution context. The bindings of that context live in separate storage, not in the properties of the object. No cached entry of `GetMethod`, the operation that selects the method of a send, admitted such a receiver. Every send took the complete selection, which stays outside compiled code.

This was found by reading the code, and the measurements agree with it:

- Extracting the function first avoided the cost.
- Reading a member was already fast, because `GetAttribute` had an entry for these contexts.
- A standard MODULE did not have the cost, because its public object is an ordinary object.

## 3. Change

One new specialization, `doContextOwn`, in `ProtosExperimentalGetMethodNode`. It reads the receiver's own binding from its current storage through a cached property node. The storage and the binding are read on every send, so changes made after the import stay visible. An absent binding, or one that is not a Closure, takes the complete selection as before. There are no new Java classes.

Truffle precedent: `PyObjectGetMethod.getAttr` in GraalPy reads the receiver's own attribute, including that of a module, through `ReadAttributeFromObjectNode`. That node uses `@Cached DynamicObject.GetNode`. The selected callable is returned in a `BoundDescriptor`.

## 4. Before and after

Linux x86-64 with 16 processors, 2026-12-28. Median (minimum to maximum) of 3 processes, in ns per call. Each process reports the best of 100 rounds of 5,000 calls. The binaries are the baseline and the baseline with this change, before the version was finalized.

| Call | Native before | Native after | JVM before | JVM after |
|---|---:|---:|---:|---:|
| Function in an object | 106 (106 to 107) | 106 (93 to 107) | 118 (115 to 118) | 116 (113 to 117) |
| **Function in a SOURCE module** | 284 (281 to 284) | **92** (92 to 92) | 192 (190 to 200) | **100** (97 to 104) |
| The same function, extracted first | 91 (91 to 91) | 93 (91 to 103) | 90 (76 to 100) | 96 (96 to 97) |
| `gcd` of `std:math/integer` (MODULE) | 731 (723 to 731) | 672 (672 to 701) | 405 (381 to 414) | 409 (406 to 420) |
| `gcd`, extracted first | 730 (724 to 734) | 670 (669 to 674) | 391 (385 to 392) | 386 (385 to 396) |

On Native, both `gcd` rows are about 60 ns lower after the change. The change does not explain it, because the extracted function does not use the new entry, so it is not claimed as a result.

[run.sh](run.sh) runs [Sends.protos](Sends.protos) and [Modules.protos](Modules.protos) from the repository root. It expects a Native distribution in `new-native/`, next to the script. The outputs are [before.log](before.log) and [after.log](after.log).

### Existing benchmarks

The `micro`, `runtime` and `collections` benchmarks were compared on Native, as whole processes. The five with the least clear results were repeated 60 times, alternating both binaries ([benchmarks.log](benchmarks.log)):

| Benchmark | Median before | Median after | Change |
|---|---:|---:|---:|
| `micro/closure-call` | 57.9 ms | 57.6 ms | -0.5% |
| `micro/delegation-shallow` | 53.7 ms | 53.7 ms | 0.0% |
| `collections/array-reduce` | 108.4 ms | 110.2 ms | +1.6% |
| `collections/array-map` | 53.6 ms | 53.4 ms | -0.4% |
| `runtime/monomorphic-dispatch` | 56.4 ms | 57.1 ms | +1.2% |

The standard deviations are between 1.8 and 3.6 ms, larger than every difference. A small effect on `array-reduce` is not ruled out. Most of these times are process startup.

## 5. Validation

| Check | Result |
|---|---|
| `module-source-separation.protos`, with 3 new cases | 25 passed, 0 failed |
| Affected Java tests | 1,165 run, 0 failed, 1 skipped |
| `make check` | passed |
| Java smoke tests | 40 passed, 0 failed |
| Core Protos suite | 1,644 passed, 0 failed |

The last three rows are the parts of `make check-all`, run separately. The new cases cover bindings that are created, changed, removed, created again or not callable, the value of `this`, and inherited messages.

There is no change to `spec/`, semantics or public API. The [guide on modules](https://github.com/protoslang/protos/blob/9f484710f57d970ffa1f4e5735bed31639aeb565/docs/guide/06-modules-and-imports.md), tutorials and examples need no change: modules are used as before.

## 6. Limits

- Messages that a module inherits, such as `hasSlot`, still take the complete selection.
- The effect on [`protos-in-protos`](https://github.com/protoslang/protos-in-protos), where this cost was found ([PERF102 #1895](https://github.com/protoslang/protos/issues/1895)), was not measured.
- One machine. The measurements were not repeated on a build of the integrated revision.
