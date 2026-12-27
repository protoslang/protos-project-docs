# PERF099 — Less time to parse large Markdown documents

Historical, non-normative evidence for [PERF099 #1849](https://github.com/protoslang/protos/issues/1849), which this record closes. Section 7 lists the costs that remain.

On Native, the first parse of a 264 KB specification document in a new process went from 1,413 to 849 ms (-39.9%). The parsed trees do not change. Only Protos code in the library changed.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1853](https://github.com/protoslang/protos/pull/1853), merged 2026-12-27 14:44:06 UTC |
| Integrated revision | [`bc674fedb1c51ec39d0f04729a8dc064bb412ee5`](https://github.com/protoslang/protos/commit/bc674fedb1c51ec39d0f04729a8dc064bb412ee5), 0.5.24-SNAPSHOT |
| Substantive head | `31b4883f2727927574ce0e004961f839a61e320e` |
| FULL validation of that head | [CI 52122945786](https://github.com/protoslang/protos/actions/runs/52122945786): 34 of 34 jobs |
| Finalized head | `f978e512b8c6c4d5fe8be11163b6d61d704dee49` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52124662008](https://github.com/protoslang/protos/actions/runs/52124662008) |
| Tree, equal in the finalized and integrated revisions | `6a449b9d3a53acfc0993bfa4eec4ace9417f5e69` |
| Baseline | `925afbcbf61ce2eb68be28900d6a83b214fdf9e7` |

## 2. Where the time of a page goes

These figures come from the task brief: 0.5.22 Native, the 264 KB document, 2 or 3 processes per figure, read from a file. They were not repeated here, and the page was not measured again after the change.

| Phase | Round 1 | Round 6 |
|---|---:|---:|
| `std:markdown` parse | 1,308 to 1,399 ms | 614 to 625 ms |
| HTML serialization and page assembly | 440 to 442 ms | 180 to 194 ms |
| SHA-256 of the page | 347 to 349 ms | 8 to 9 ms |
| Projection from tree to HTML (website code) | 271 to 279 ms | 128 to 140 ms |
| Highlighting | under 40 ms | under 40 ms |

The parse was the largest phase. Its first-round time did not grow faster than the document: 482 ms for 62 KB, 871 ms for 134 KB and about 1,350 ms for 264 KB.

## 3. Why the first parse is slow

- **It runs mostly interpreted.** With guest compilation disabled, Native takes 2.0 to 2.3 s in every round. Doing less work per character, line and token is what helps the first round.
- **Two functions dominated.** On the JVM, `leafOrdinary` and `decode` in `Source.protos` made 47.6% of the 8.0 million block and function executions of the first run. After most of the changes the total was 4.3 million. These are counts, not shares of time.
- **Loading the internal modules** took 67 to 82 ms of the first parse, a cost that the Issue did not separate.

The GraalVM CPU sampler recorded no samples on this runtime. The attribution therefore uses execution counts on the JVM and phase timers, and there is no time profile by function.

## 4. Changes

All are in `protos/lib/markdown/internal`. Times are medians of the first Native round with phase timers. Each row compares the step before with the step after in the same run, so the rows are not a single series.

| Change | Phase | Before | After |
|---|---|---:|---:|
| Column and line start are computed only when asked for | prepare | 221 ms | 94 ms |
| Ordinary text stops only at characters that can matter | inline scan | 515 ms | 407 ms |
| Closing backticks are found by searching forward, without an index per paragraph | inline scan | 368 ms | 279 ms |
| ASCII text is copied without a call per character | tree building | 226 ms | 158 ms |
| A table is looked for only on lines that can be a delimiter row | blocks | 294 ms | 226 ms |
| Entity and case-folding tables load on first use | load | 67 ms | 27 ms |
| The final check reads slots directly | verify | 40 ms | 24 ms |

A document that names an entity, such as `&copy;`, still loads that table once.

Three small edits gave no measurable gain of their own and were kept because they are simple: handling line breaks earlier, not computing extents that nobody reads, and skipping the autolink pass when no autolink is possible.

## 5. Before and after

Development machine with 16 processors, 2026-12-27. Median (minimum to maximum) of 3 processes, in ms, GFM profile, `positions: false`. The binaries are the 0.5.22 candidate, with the library before and after the change. The compared copies have the same files as the baseline and integrated revisions; `module.protos` is only renamed.

Documents: `spec/semantics/VALUES_AND_COLLECTIONS.md` (264,452 bytes, blob `b8bacb2826d45e68af98a420e336044072556b21`) and `spec/PROTOS_LANGUAGE_SPEC.md` (26,278 bytes, blob `ce5437f3eb8de24ee36dde9e70f839c0a77b427c`).

| | | Round 1 | Round 2 | Round 6 | Round 16 |
|---|---|---:|---:|---:|---:|
| Native, 264 KB | Before | 1,413 (1,309 to 1,421) | 965 (944 to 1,047) | 766 (746 to 770) | 453 (450 to 501) |
| | After | **849** (827 to 867) | 643 (624 to 644) | 531 (516 to 562) | 330 (322 to 341) |
| Native, 26 KB | Before | 225 (207 to 226) | 120 (113 to 124) | 101 (87 to 105) | 62 (59 to 63) |
| | After | **126** (122 to 128) | 59 (59 to 59) | 59 (58 to 63) | 46 (44 to 48) |
| JVM, 264 KB | Before | 5,638 (5,339 to 6,336) | 1,199 (1,074 to 1,272) | 456 (402 to 640) | not measured |
| | After | **4,006** (3,996 to 4,243) | 941 (614 to 1,027) | 328 (295 to 622) | not measured |
| JVM, 26 KB | Before | 1,876 (1,874 to 1,933) | 632 (616 to 686) | 189 (177 to 208) | not measured |
| | After | **1,147** (1,136 to 1,157) | 443 (428 to 496) | 139 (134 to 140) | not measured |

The machine was not idle. In round 6 of the 264 KB document on the JVM the ranges overlap, so that gain is not established.

[variants.py](variants.py) prepares the copies and [run.py](run.py) measures them with [Main.protos](Main.protos). [counts.py](counts.py) groups the execution counts by function. The scripts contain the local paths of the development container.

## 6. Validation

| Check | Result |
|---|---|
| `make test-protos-lib LIB=markdown`, with the official and adversarial suites | 3,105 passed, 0 failed |
| `make check-all` | 1,634 Protos tests passed, 0 failed |
| Old and new trees compared node by node, with [same.py](same.py) and [Same.protos](Same.protos) | About 1,700 documents, both profiles, with and without positions: no difference |
| 12 families of adversarial text at doubling sizes, with [Growth.protos](Growth.protos) | Time still grows linearly |

The comparison covers the Markdown files of the repository and generated text with tabs, CR, NUL and unfinished syntax. It also detected a library broken on purpose. The HTML and highlighting suites were not run locally, because that code does not use `std:markdown`; the FULL validation ran every library suite.

There is no change to Java, `spec/`, semantics, limits or public API. The [guide](https://github.com/protoslang/protos/blob/bc674fedb1c51ec39d0f04729a8dc064bb412ee5/docs/guide/library/markdown.md), tutorials and examples need no change: the module is used as before, and the guide makes no statement about its speed.

## 7. Remaining costs and limits

- **The rest of the parse** is spread over the parser. The three loops that visit every character still made 47% of the counted executions after most of the changes. Operations on whole ranges of text could reduce them; [D324 #1852](https://github.com/protoslang/protos/issues/1852) will decide whether Protos should have them.
- **Other phases of the page**, in section 2, were not changed.
- **Reading the file** with `std:io/files` runs one block per byte, outside the parse. It was not changed.
- One machine, with a control for equal trees but not for time.
- The measurements were not repeated on a build of the integrated revision.
