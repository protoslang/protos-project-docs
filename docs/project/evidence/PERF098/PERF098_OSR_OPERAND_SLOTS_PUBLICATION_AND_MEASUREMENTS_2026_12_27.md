# PERF098 — Rejected OSR entries: publication and measurements

Historical, non-normative evidence for [PERF098 #1819](https://github.com/protoslang/protos/issues/1819).

Truffle could reject the compiled code of a large loop on entry, and then interpret and compile the loop again. Protos now clears four unused operand slots at the end of each iteration of a large `while` loop. In the final comparison on the JVM, a JSON parse of 10.2 million characters had rejected entries in 6 of 12 runs before the change and in 0 of 12 after it. The mean time fell 15.4%.

This is a workaround for [oracle/graal#15456](https://github.com/oracle/graal/issues/15456), tracked in [UPSTREAM009 #1649](https://github.com/protoslang/protos/issues/1649).

## 1. Identity

| Item | Value |
|---|---|
| Pull Request | [#1832](https://github.com/protoslang/protos/pull/1832), merged 2026-12-27 08:12:22 UTC |
| Integrated revision | [`1355347794db3b24152e84f2792e874a9dcc6799`](https://github.com/protoslang/protos/commit/1355347794db3b24152e84f2792e874a9dcc6799), 0.5.16-SNAPSHOT |
| Parent on `main` | `e72abe2b776f82579e1c433fcc3e7449326aad30` |
| Substantive head | `6110bbd5a023283f385bb0448871c280bde79407` |
| Finalized head | `a94d5c3654e9c92b361e9e11208de9ea325d6731` |
| Common tree of the finalized and integrated revisions | `b83a8d623bf8662386a6ffe40769180c09793708` |
| FULL validation of the substantive head | [CI 52078021147](https://github.com/protoslang/protos/actions/runs/52078021147): 34 of 34 jobs successful |
| Acceptance of the finalized head | [CI 52079644966](https://github.com/protoslang/protos/actions/runs/52079644966): `protos-pr-exhaustive` successful |
| Baseline of the final comparison | `main` at `a413b446e544118ad98dc5a77974b3aba7b98ac1` |
| Measured candidate | The same revision plus the change. Its three production Java files are identical to those of the integrated revision |

## 2. Cause

- Truffle compares the type tag of every frame slot with the tag it saw when it requested the compilation (`BytecodeOSRMetadata.transferLoop`).
- The interpreter does not clear consumed `long` and `double` operands. Slots above the stack pointer keep a tag that depends on the last branch taken.
- One different tag is enough to reject valid compiled code. The loop is then interpreted and compiled again.

GraalPy 25.6.5.1 also rejects entries at the same check, so the defect is not specific to Protos.

## 3. Integrated change

- **`ClearOperandSlots`:** an operation without effect that consumes four nulls at the end of the body. The slots just above the loop are then clear when it branches back.
- **`CanonicalExpressionSize`:** only bodies of at least 200 canonical expressions get the operation. Comments and layout do not count. Small loops keep the same bytecode.

No Truffle class was patched or copied, and OSR and boxing elimination stay enabled.

**Precedent.** No other Truffle language is known to do this. The maintainer approved an exception to the precedent rule for `main` on 2026-12-27; the decisions are in #1819.

There is no change to `spec/`, semantics or public API. The guides, tutorials and examples need no change, because programs are written as before.

## 4. Final comparison

- Run by the maintainer on 2026-12-27 in the development container: GraalVM CE 25.6.5.1 on the JVM, AMD Ryzen 7 3700X.
- One parse per process. Base and candidate run at the same time on separate halves of the CPU, and swap halves on every run.
- Commands: `./compare.sh trace 12 json` and `./compare.sh time 24 json`, with `BASE` and `CAND` set to the two builds, then `python3 verdict.py TRACE_DIR TIME_DIR`. Each build needs its own complete source tree, because the Standard Library is prepared inside the JAR.
- Files: [compare.sh](compare.sh), [verdict.py](verdict.py), [json.protos](json.protos) and [all the runs](final_comparison_runs.csv).

The rule was published in #1819 before measuring. "Good" base runs are those under 9.5 s.

| Condition | 4 slots | 8 slots |
|---|---|---|
| At most 1 of 12 traced runs with a rejected entry | 0 (base 6): met | 0 (base 7): met |
| Median at most 3% above the good base runs | 7,291 against 7,726 ms, -5.6%: met | 7,541 against 7,313 ms, +3.1%: **not met** |
| Mean below the base | 7,466 against 8,829 ms, -15.4%: met | 7,709 against 9,089 ms, -15.2%: met |
| Slowest run, candidate and base | 8,363 and 10,764 ms | 8,297 and 11,781 ms |

The gain is the removed slow runs. Three base runs of the 4-slot series took 9.2 to 9.4 s. Counting them as slow, the second condition gives +0.1%, which still passes.

## 5. Variants not adopted

- **Clearing in every loop:** bubble sort was slower. That comparison used a wrong base and was not repeated.
- **16 slots:** 0 of 12 rejected entries on every valid base. Before [#1824](https://github.com/protoslang/protos/pull/1824), JSON on the JVM improved. On `a413b446`, the untraced median was 11.2% above the base, over the limit.
- **8 slots:** just over the limit of the second condition.

On Native, with 16 slots on `871a754a57844839659c14fca7c5df1e9e647b5c`, rejected entries fell from 5 of 12 to 0 of 12. The untraced median did not change (+0.1%). Native traces do not print the rejection; the signal there is that the loop is compiled more than once.

**Void results.** The first base JAR was built from a branch with unpublished changes, not from `main`. Those comparisons were corrected in #1819 and #1649 and are not used here.

## 6. Validation

| Check | Result |
|---|---|
| Focal Java tests | 32 run, 0 failures, 1 skipped (an opt-in graph capture) |
| `make check-all` on `876869844e53046e3c4160ca1a0cde8c88e29707` plus the change | PASS: 40 Java and 1,634 Protos tests, 0 failures |

`ProtosPerf098LoopOperandSlotsTest` checks the emitted bytecode and the results of the loops. It does not check the rejection itself, which depends on compilation timing.

## 7. Limits

- With 4 slots, Native, bubble sort, the lexer, Markdown and SHA-256 were not measured.
- The measurements were not repeated on the integrated revision, which also contains the PERF097 changes.
- A loop with more than four such slots can still be rejected. It then behaves as before.
- One JSON compilation per run is still invalidated for another reason (`local tags updated`).

## 8. Removal

When a Truffle version fixes oracle/graal#15456, repeat this comparison with and without the workaround, and remove it if entries are no longer rejected. #1649 tracks this.
