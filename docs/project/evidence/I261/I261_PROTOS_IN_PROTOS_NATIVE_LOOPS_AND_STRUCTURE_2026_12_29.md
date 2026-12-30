# I261 — The remaining loops and the structure of objects in native code

Historical, non-normative evidence for [I261 #2011](https://github.com/protoslang/protos/issues/2011), a step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The next step was [I262](../I262/I262_PROTOS_IN_PROTOS_NATIVE_CONTEXTS_2026_12_29.md).

## 1. Identity

| Item | Value |
|---|---|
| Implementation | [`d419f8abddae2837d4e7c91a98cfb26afb0f66b8`](https://github.com/protoslang/protos-in-protos/commit/d419f8abddae2837d4e7c91a98cfb26afb0f66b8) |
| Baseline | [`ebeb582a501ce483c099e1de0fe74d580c632ed2`](https://github.com/protoslang/protos-in-protos/commit/ebeb582a501ce483c099e1de0fe74d580c632ed2) |
| Host | Linux x86-64, the repository's development runtime. The starting point recorded in the Issue, at the baseline, was Protos 0.5.49-SNAPSHOT, LLVM 23.1.7 |

The work session did not post a separate record for this step; this evidence is written from the repository. Every fact below is either read from the commit or sourced from the records named with it.

## 2. Change

Read in the commit (11 files, +711 −74):

- `src/closures/Standard.protos`: `newInstance` now rejects a Closure receiver, `Objects.isObject(receiver) && !Objects.isClosure(receiver)`, so `construct` of a Closure signals an `Error` before creating an object or sending `init`. This is the part of [BUG086 #1988](https://github.com/protoslang/protos/issues/1988) that belongs to this backend; BUG086 keeps the correction of Protos and remains open.
- `src/native/Compiler.protos`, `src/native/Prelude.protos` and `src/native/Runtime.protos`: the standard control messages accept any value as their block, with the validation that the specification requires; `whileFalse`, `untilTrue` and `untilFalse`; `createSlot`, `updateSlot`, `removeSlot`, `slotNames`, `close`, `alias` and `without` on ordinary objects, with a computed slot name; and `hasSlot` and `slotValue` of standard objects for the slots that native programs have.
- `tests/NativeControl.protos` and `tests/NativeStructure.protos`: new programs that `make test-native` compares with the output of Protos, including each failure. `NativeStructure` also covers the D330-A receiver domains — `5.close()`, `"a".close()`, `true.close()`, `null.close()` — as native programs.
- `tests/ProgramTest.protos`: the `construct` test covers a Closure, a Closure with slots of its own, an override that sends `super.construct`, an extracted and a copied standard `construct`, that `init` is not sent, and that constructing from an object that delegates to a Closure still works.
- `README.md` explains what works and what is missing.

## 3. Results

The numbers come from the starting point recorded in the Issue and from the before-state recorded in I262's record, both written from the runs of `make test-conformance-native`:

| Check | Baseline `ebeb582` | This commit |
|---|---:|---:|
| Pass | 653 | 824 |
| Without support | 784 | 613 |
| Another result | 2 | 2 (unchanged; they need `Vector` and `Matrix`) |
| Files that do not load | 6 | 6 |

No test that passed at the baseline has another result at this commit. The complete validation of the work session — `make test` (129 passed), `make -j4 test-native`, `make test-native-library`, `make test-native-self`, and the native benchmarks before and after in one session with the process fixed to one processor, with no loss beyond the noise of the machine — is recorded in I262's record at the following commit, whose tree includes this change.

## 4. Limits

- The design precedents of this step, which the Issue's constraints require in its record, were not posted by the work session and are not restated here.
- A separate benchmark record for this step was not posted; the recorded benchmark evidence covers the state after I262, which includes this change.
- The exact Protos revision of the runs is not recorded in the Issue; the anchor is the starting point at the baseline.

## 5. Specification and documentation

The work found no ambiguity in the specification that required an owner decision, and the public API, guides, tutorials and examples of Protos need no change. The D330-A receiver domains that [I260](../I260/I260_PUBLICATION_AND_VALIDATION_2026_12_29.md) put in the specification are covered as native programs by `NativeStructure`.
