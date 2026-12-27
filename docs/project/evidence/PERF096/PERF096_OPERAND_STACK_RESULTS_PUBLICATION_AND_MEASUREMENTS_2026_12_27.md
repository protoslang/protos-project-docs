# PERF096 — Results on the operand stack: publication and measurements

Historical, non-normative evidence for [PERF096 #1794](https://github.com/protoslang/protos/issues/1794).

Indexed operations, Array constructions and calls stored each result in a local, and the next instruction read it back. They now answer it on the operand stack. On Native, bubble sort takes 35.2% less time without guest compilation and 6.6% less with it.

## 1. Identity

| Item | Value |
|---|---|
| Pull Request | [#1824](https://github.com/protoslang/protos/pull/1824), merged 2026-12-27 07:05:37 UTC |
| Integrated revision | [`a413b446e544118ad98dc5a77974b3aba7b98ac1`](https://github.com/protoslang/protos/commit/a413b446e544118ad98dc5a77974b3aba7b98ac1), 0.5.12-SNAPSHOT |
| Parent on `main` | `871a754a57844839659c14fca7c5df1e9e647b5c` |
| Substantive head | `96a22da91d4f4af4d69c0ee966d046c069520bf8` |
| Finalized head | `ef77ba08d53703e6e3e668d62acd074a8a6e4f92` |
| Common tree of the finalized and integrated revisions | `d8ecaf315c755157efd58dd966a966b38195d2fa` |
| FULL validation of the substantive head | [CI 52069526144](https://github.com/protoslang/protos/actions/runs/52069526144): 34 of 34 jobs successful |
| Acceptance of the finalized head | [CI 52072672453](https://github.com/protoslang/protos/actions/runs/52072672453): `protos-pr-exhaustive` successful |
| Baseline of the measurements | `main` at `c11b96c871e1853044f4d70c99f474387f17ef97` |
| Measured revision | `f4a922443b0efaee333662dd2f0b9dee2e9122af`, the same change before it was updated to the final `main` |

An earlier run, [CI 52060957647](https://github.com/protoslang/protos/actions/runs/52060957647), stopped before the tests because `main` had moved. [#1822](https://github.com/protoslang/protos/pull/1822) also conflicted with the generated-bytecode baseline, which was regenerated from the merged code.

## 2. What was found

Bytecode histograms, with guest compilation disabled, showed two costs in bubble sort:

- Each `items[i]` was followed by a `pop` of a constant status and a read of the local that held the element. About 16% of the instructions of the hot function did only this.
- `items[j] > items[j + 1]` used the generic comparison in 40,321 of 41,600 executions, because the elements arrived as objects.

The status and the local dated from when a result could be a suspended invocation. That is no longer possible.

## 3. Integrated change

- **Indexed operations:** `BinarySubscript`, `SetItem` and `GetLen` answer `long`, `double`, `boolean` or `Object`. A host `Integer` is normalized in their generic paths instead of in a separate instruction.
- **Array constructions:** `MakeConstantLongArray`, `MakeConstantDoubleArray`, `MakeConstantBooleanArray` and `MakeArray` answer the Array.
- **Calls:** ordinary calls and sends, direct unary calls, `Map` protocol calls and `caseOf` actions no longer pass their result through a local.

No class, operation, annotation or `ForceQuickening` was added.

The precedents are:

- **GraalPy** `e70dd261b0bc3aef909009205929986415e9d925`, `PBytecodeDSLRootNode`: `BinarySubscript`, `GetLen`, `MakeList`, `MakeConstantLongList`, `MakeConstantDoubleList`, `MakeConstantBooleanList`, `CallNilaryMethod` and `CallVarargsMethod`.
- **TruffleRuby** `3fd2a83eed9932bbf8a187950c7160260f754016`: `ArrayWriteNormalizedNode.writeWithin`.

There is no change to `spec/`, semantics or public API. The guides, tutorials and examples need no change, because programs are written as before.

## 4. Executed instructions

Whole program, guest compilation disabled. "Phase 1" is indexed operations, "phase 2" adds Array elements and constructions, and "phase 3" adds calls.

| Load | Phase 1 | Phase 2 | Phase 3 |
|---|---:|---:|---:|
| Bubble sort | 2,715,097 | 2,666,408 | 2,620,040 |
| Numbers | 1,127,069 | 1,125,102 | 1,117,368 |
| Message sends | 1,718,206 | 1,715,239 | 1,582,791 |
| Parser | 19,300,796 | 19,144,806 | 18,409,596 |

- Phase 1 reduced the whole bubble-sort program by 9.9% and its hot function by 16.2%, from 1,711,780 to 1,435,160 instructions. Generic comparisons in that function fell from 40,321 to 2.
- Phase 2 reduced the integer Array reads that answered an object from 40,485 to 536 in bubble sort.

## 5. Time and memory

- Run by the maintainer on 2026-12-27, in the development container, on Native executables.
- Command: `python3 compare_native.py protos-base protos-phase3`, with [compare_native.py](compare_native.py), which contains the programs. It checks that both executables print the same output. The parser load runs with `PROTOS_CODE_CACHE=off`, because a cached program is not parsed again.
- Each load has 12 pairs. The two processes of a pair run at the same time on separate groups of 4 CPUs. Groups and start order alternate. Every pair is followed by one that runs the baseline against itself.
- Times are medians of the whole process, startup included. "Change" is the median of the ratios of the pairs. Memory is the median peak resident size.

| Load | Before | After | Change | Faster | Baseline against itself | Memory before | Memory after |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Without guest compilation** | | | | | | | |
| Startup | 20.2 ms | 20.1 ms | -0.5% | 8/12 | -0.5% | 45.5 MB | 46.1 MB |
| Message sends | 304.5 ms | 281.3 ms | **-6.5%** | 12/12 | -1.5% | 95.1 MB | 95.5 MB |
| Numbers | 73.6 ms | 73.5 ms | -0.8% | 8/12 | +0.3% | 46.9 MB | 47.4 MB |
| Top-level loop | 229.6 ms | 222.9 ms | **-3.1%** | 12/12 | -0.0% | 94.6 MB | 94.8 MB |
| Bubble sort | 210.8 ms | 136.7 ms | **-35.2%** | 12/12 | -0.1% | 95.5 MB | 55.3 MB |
| Parser | 425.4 ms | 413.5 ms | **-2.9%** | 12/12 | +0.2% | 116.8 MB | 116.2 MB |
| **With guest compilation** | | | | | | | |
| Startup | 20.2 ms | 20.1 ms | -0.4% | 8/12 | -0.1% | 45.5 MB | 46.1 MB |
| Message sends | 205.6 ms | 206.6 ms | +0.3% | 5/12 | -0.9% | 169.7 MB | 170.8 MB |
| Numbers | 61.5 ms | 61.6 ms | +0.5% | 2/12 | +0.0% | 91.1 MB | 91.3 MB |
| Top-level loop | 240.4 ms | 216.8 ms | **-9.5%** | 12/12 | -0.3% | 175.9 MB | 175.9 MB |
| Bubble sort | 185.9 ms | 176.5 ms | **-6.6%** | 12/12 | +0.6% | 152.4 MB | 135.2 MB |
| Parser | 543.2 ms | 525.4 ms | -2.6% | 7/12 | -2.7% | 204.8 MB | 204.1 MB |

**Acceptance rule, fixed before the first comparison.** A difference counts only if it exceeds the largest deviation of the baseline against itself, 2.7% here, and repeats in at least 10 of 12 pairs. The rows in bold meet it. No load regressed by this rule. The parser meets it by a small margin.

The executable went from 128,912,424 to 127,994,920 bytes, 917,504 fewer.

Each phase was also compared with the previous one:

| Phase | Accepted differences |
|---|---|
| 1 | Bubble sort -30.1% without guest compilation (12/12) and -10.7% with it (12/12) |
| 2 | Bubble sort -6.8% without guest compilation (11/12) and -3.2% with it (11/12) |
| 3 | Message sends -2.3% without guest compilation (10/12) and -2.8% with it (11/12) |

The gain of phase 3 with guest compilation does not appear in the comparison with `main`, so it is not claimed.

## 6. Candidates not adopted

- **`boolean` in `boxingEliminationTypes`:** the ratified list `{long.class, double.class}` stays, by PLAT084-F08F-R1. It was not measured again.
- **New `ForceQuickening` annotations:** not tried. The generic comparisons came from boxed operands, and disappeared when the operands stopped being boxed.
- **`MakeRange`:** unchanged, because no equivalent precedent was found.
- **Normalization after calls:** `MaterializePrimitiveNumericCarrier` stays there, because it was not proved that a call can never answer a host `Integer`.
- **Reads of variables** (`LoadLexicalLocal`, `LoadDeclaredLocal`): the histograms did not justify a change.

## 7. Validation

| Check | Result |
|---|---|
| Focal Java tests of the last phase | 1,112 run, 0 failures, 6 skipped |
| `make check-all`, on the measured revision | PASS: 40 Java and 1,634 Protos tests, 0 failures |
| `LocalAccessor` guard | PASS, 0 risks; 27 entries fewer |
| Generated-bytecode guard, on the merged code | PASS, 0 risks; 380 real compilations, 0 permanent failures |
| `make build-native` | PASS |

## 8. Limits

- The measurements predate the update to `main` that brought in [#1822](https://github.com/protoslang/protos/pull/1822) and other changes. They were not repeated on the integrated revision.
- One machine, and Native only. The interpreter on the JVM was not measured.
- Compiled graph size, deoptimization counts and allocation profiles were not collected. The memory column shows only the peak of the process.
- Website first response and desktop first usable frame were not measured.
