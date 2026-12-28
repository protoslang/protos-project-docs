# PERF100 — First construction and serialization of large HTML pages

Historical, non-normative evidence for [PERF100 #1859](https://github.com/protoslang/protos/issues/1859), which this record closes. Section 7 lists the costs that remain.

On Native, the first page built from a 266 KB document takes 18% less time to serialize (344 to 281 ms) and 14% less to construct (147 to 126 ms) with `std:html`. On the JVM the first round of a 26 KB document improves, and no gain is established for the large one. The output does not change. Only Protos code in the library changed.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1908](https://github.com/protoslang/protos/pull/1908), merged 2026-12-28 11:28:39 UTC |
| Integrated revision | [`2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d`](https://github.com/protoslang/protos/commit/2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d), 0.5.31-SNAPSHOT |
| Substantive head | `a17fa9c3839c6d1eb2eef9d0d33d42566e5171d2` |
| FULL validation of that head | [CI 52282993757](https://github.com/protoslang/protos/actions/runs/52282993757): 34 of 34 jobs |
| Finalized head | `cbea444503ae31251845439714d6caba6fee06ba` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52285412178](https://github.com/protoslang/protos/actions/runs/52285412178) |
| Tree, equal in the finalized and integrated revisions | `3d73ede934327f9fa143d3e2665569851e778c21` |
| Library before the change | `97f0e724edc237d9e14f32063c2e93d48cdf1108` |

## 2. What was measured

[Main.protos](Main.protos) parses a Markdown document of the repository and turns it into plain data outside the measured time. It then times the construction of the nodes and `Html.render` separately, without website code. The page has no code highlighting and no site template, so the figures are not directly comparable with those in the Issue.

Documents, at the integrated revision:

| | Bytes | Blob | Elements | Without attributes |
|---|---:|---|---:|---:|
| Large: `spec/semantics/VALUES_AND_COLLECTIONS.md` | 265610 | `7b0c2cb0eefcda3322796889ea466fd5a4fb7e22` | 4,220 | 3,957 |
| Small: `spec/PROTOS_LANGUAGE_SPEC.md` | 26278 | `ce5437f3eb8de24ee36dde9e70f839c0a77b427c` | 365 | 281 |

Walking the prepared data, without `std:html`, takes about 29 ms of the construction of the large page. So most of the measured construction belongs to the library, and so does the whole serialization.

## 3. Where the first round goes

**It runs almost entirely interpreted on Native.** With guest compilation disabled, the first round took 152 ms to construct and 369 ms to serialize, against 168 and 349 ms with compilation in the same session. Loading `std:html` takes about 30 ms and is not part of those figures.

To attribute the serialization, one part of the library was removed at a time. These diagnostic copies are not valid implementations. The parts overlap with noise of tens of milliseconds, so the figures only give an order of magnitude:

| Part removed | Native | Without compilation, one process |
|---|---:|---:|
| Search for characters to escape | 64 ms | 80 ms |
| Recognition of nodes | 22 ms | 52 ms |
| Accumulation of the output | 17 ms | 39 ms |
| Accounting of limits | 10 ms | 24 ms |
| Admission of empty attributes | 12 ms | 17 ms |

Recognition of nodes also takes about 50 ms of the construction. The outputs are [parts.log](parts.log) and [interpreter.log](interpreter.log).

## 4. Changes

All are in `protos/lib/html/internal`. Each row compares two variants of the same run, first Native round, large page.

| Change | Phase | Before | After |
|---|---|---:|---:|
| An element without attributes skips their admission. `meta` and `input` still fail without them | construct | 150 ms | 125 ms |
| The output accumulates as octets with `Bytes.addRange`, and `Output.protos` is removed | serialize | 345 ms | 300 ms |
| A table decides which octets are escaped, instead of a call for each one | serialize | 302 ms | 276 ms |

Three changes were within the noise and were dropped: testing for elements before the other kinds of node, recognizing nodes without closures, and scanning with `for` instead of `while`.

The checks that the serializer repeats after the constructor stay, because the specification requires them: a tree can be built or changed by hand.

## 5. Before and after

Linux x86-64, 16 processors, 2026-12-28. Median (minimum to maximum) of 3 processes, in ms. Both columns use the same binaries, which already include PERF103, PERF104 and PERF105. Only the copy of the library differs, and the new copy has the files of the integrated revision.

| | | | Round 1 | Round 2 | Round 6 |
|---|---|---|---:|---:|---:|
| Native, large | construct | Before | 146.8 (146 to 152) | 157.6 (145 to 176) | 59.8 (55 to 61) |
| | | After | **126.1** (122 to 129) | 110.8 (106 to 114) | 43.4 (40 to 43) |
| | serialize | Before | 343.9 (339 to 352) | 244.6 (232 to 261) | 95.4 (86 to 99) |
| | | After | **280.9** (276 to 302) | 227.4 (219 to 235) | 89.8 (89 to 95) |
| Native, small | construct | Before | 13.7 (14 to 14) | 12.8 (12 to 14) | 12.6 (12 to 14) |
| | | After | 12.5 (12 to 13) | 11.5 (11 to 12) | 10.7 (11 to 11) |
| | serialize | Before | 32.5 (32 to 33) | 45.5 (44 to 49) | 23.5 (23 to 24) |
| | | After | **26.4** (26 to 27) | 25.4 (25 to 26) | 20.9 (21 to 23) |
| JVM, large | construct | Before | 505.3 (494 to 524) | 151.5 (148 to 153) | 27.7 (26 to 35) |
| | | After | 448.8 (427 to 506) | 150.8 (146 to 164) | 28.3 (26 to 28) |
| | serialize | Before | 660.7 (649 to 672) | 68.8 (65 to 71) | 46.9 (45 to 49) |
| | | After | 644.3 (588 to 724) | 60.1 (58 to 108) | 46.9 (44 to 48) |
| JVM, small | construct | Before | 152.5 (142 to 186) | 84.4 (69 to 85) | 32.3 (28 to 34) |
| | | After | 134.0 (132 to 141) | 74.5 (74 to 82) | 21.6 (19 to 23) |
| | serialize | Before | 295.7 (284 to 301) | 116.4 (116 to 121) | 46.5 (41 to 50) |
| | | After | **232.7** (230 to 238) | 131.4 (129 to 136) | 43.3 (35 to 48) |

On the JVM with the large page, the ranges overlap in every round, so no gain is established there.

Families of the `std:html` benchmark on Native, medians of 3 processes in ms. Every result was checked against an expected value that does not use `std:html`.

| Family | Size | First, before | First, after | Rounds 5 to 8, before | Rounds 5 to 8, after |
|---|---:|---:|---:|---:|---:|
| `escape-dense` | 4096 | 42.0 | **25.3** | 13.3 | 3.0 |
| `escape-attribute-replacements` | 4096 | 88.2 | **47.8** | 7.2 | 6.7 |
| `render-mixed-text` | 4096 | 72.0 | **23.8** | 31.3 | 5.7 |
| `render-shared` | 1024 | 47.1 | 38.7 | 37.1 | 32.4 |
| `construct-small` | 1024 | 108.9 | 90.6 | 84.9 | 80.5 |
| `document` | 64 | 73.3 | 66.2 | 71.0 | 62.1 |

The other six families changed by less than 2 ms. The outputs are [native.log](native.log), [jvm.log](jvm.log) and [families.log](families.log).

[variants.py](variants.py), [steps.py](steps.py) and [final.py](final.py) prepare the copies, [run.py](run.py) measures them, and [families.py](families.py) runs [Families.protos](Families.protos). The scripts contain local paths of the development container.

## 6. Validation

| Check | Result |
|---|---|
| `make test-protos-lib LIB=html` | 221 passed, 0 failed |
| `make check-all`, before updating to PERF105 | 1,646 Protos tests passed, 0 failed |
| Output before and after for the 191 Markdown files of the repository, with [same.py](same.py) | identical |

The other library suites and the complete Java suite were not run locally. FULL CI passed on the final change.

No test is new. The existing ones already covered U+0000, U+000D, `meta` and `input` without attributes, and the exact reflective observations of the serializer.

There is no change to Java, `spec/`, semantics, limits or public API. The guide, tutorials and examples need no change: the module is used as before, and the guide makes no statement about its speed.

## 7. Remaining costs and limits

- **The search for characters to escape** still takes about 51 ms of the first serialization (299 to 248 ms without it, 5 processes, [search.log](search.log)). It visits every octet, and only 165 characters of the Markdown source need escaping as text. An operation that finds the next element of a set could reduce it; [D325 #1858](https://github.com/protoslang/protos/issues/1858) will decide whether Protos should have one.
- **The rest** is spread over the work for each node, with no single dominant part.
- The page of the website was not measured again.
- One machine, which was not idle. The binaries include the Java code of PERF105, but were built before the version was finalized as 0.5.31-SNAPSHOT.
