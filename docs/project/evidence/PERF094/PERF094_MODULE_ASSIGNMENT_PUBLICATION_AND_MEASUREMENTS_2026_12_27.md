# PERF094 — Interpreter host inlining: findings, first change and measurements

Historical, non-normative evidence for [PERF094 #1796](https://github.com/protoslang/protos/issues/1796). The Issue stays open; section 7 lists what is missing.

Tail-call handlers and host inlining work on Native. The largest cost found was elsewhere: every assignment to a module variable did a full uncached property lookup. With a cached write, a loop at the top level of a file takes 47.8% less time without guest compilation and 36.7% less with it.

## 1. Identity

| Item | Value |
|---|---|
| Pull Request | [#1808](https://github.com/protoslang/protos/pull/1808), merged 2026-12-26 19:38:20 UTC |
| Integrated revision | [`c11b96c871e1853044f4d70c99f474387f17ef97`](https://github.com/protoslang/protos/commit/c11b96c871e1853044f4d70c99f474387f17ef97), 0.5.7-SNAPSHOT |
| Parent on `main` | `8d49136b25d73541e329ad86165e7e257e9aaac5` |
| Substantive head | `567a1ddad880e28e5bfc2d4f759409146ddce016` |
| Finalized head | `5645cb6727bbb967d76f38116e029f194f447ab2` |
| Common tree of the finalized and integrated revisions | `cc1a28229938764d7a7a7dd72697c3d33950d4e7` |
| FULL validation of the substantive head | [CI 51996309017](https://github.com/protoslang/protos/actions/runs/51996309017): 34 of 34 jobs successful |
| Acceptance of the finalized head | [CI 51998243140](https://github.com/protoslang/protos/actions/runs/51998243140): `protos-pr-exhaustive` successful |
| Baseline of the measurements | `main` at `ef69ec7af57fe088b6304c6464a7eb54f20540e4` |

## 2. State of the interpreter before the change

- **Tail calls:** the Native executable has 596 separately compiled handlers, so tail calls are active there. The generated code selects them only in ahead-of-time builds. On the JVM it uses the plain `switch` loop.
- **Branches:** the host-inlining log shows no leftover calls in branch handlers.
- **Calls:** call handlers made one virtual `getBytecodeIndex` call whose result was not used. Section 5 covers its removal.
- **Numbers:** numeric handlers grow from a cost of 68 to about 30,000, because the fallback of the operator selection is inlined into them. Several generic numeric handlers are too large to explore or have too many calls.
- **Budgets:** no change to the default host-inlining budgets was found in the build files inspected for GraalPy, GraalJS and TruffleRuby. None was made or tested here.
- **Module variables:** each assignment crossed a `@TruffleBoundary` with uncached lookups. Without guest compilation, one million iterations of a counting loop took about 900 ms at the top level of a file and about 57 ms inside a function, startup excluded.

The log came from a Native build with these options in `NATIVE_IMAGE_OPTIONS`:

```text
-H:+UnlockExperimentalVMOptions
-H:Log=HostInliningPhase,~CanonicalizerPhase,~GraphBuilderPhase
-H:+TruffleHostInliningPrintExplored
-H:MethodFilter=com.protoslang.protos.*.*
-H:-UnlockExperimentalVMOptions
```

## 3. Integrated change

- `WriteGlobal` keeps a cached `DynamicObject.PutNode` and writes with `executeIfPresent`.
- If the module is frozen, its storage was replaced or the binding is absent, nothing is written. The previous path then decides the outcome, with the same Errors.
- Two entries of the generated-bytecode baseline changed from `bci+4` to `bci+8`, because the instruction now carries the cached node.
- The precedent is TruffleRuby `SetClassVariableNode`, which uses the same cached node and method and takes a slow path when the method returns false.

There is no change to `spec/`, semantics or public API. The guides, tutorials and examples need no change, because programs are written as before.

## 4. Measurements

- Run by the maintainer on 2026-12-26 on an AMD Ryzen 7 3700X, in the development container, with GraalVM CE 25.6.5.1 (JDK 25.0.5.1).
- Command: `python3 compare_native.py protos-base protos-final`, with [compare_native.py](compare_native.py), which contains the programs. It checks that both executables print the same output.
- Each load has 12 pairs. The two processes of a pair run at the same time on separate groups of 4 CPUs. Groups and start order alternate.
- Every pair is followed by one that runs the baseline against itself. That control shows the error of the method.
- Times are medians of the whole process, startup included. "Change" is the median of the ratios of the pairs, so it can differ slightly from the ratio of the medians.

| Load | Before | After | Change | Faster | Baseline against itself |
|---|---:|---:|---:|---:|---:|
| **Without guest compilation** | | | | | |
| Startup | 54.0 ms | 53.7 ms | -1.3% | 8/12 | -0.2% |
| Message sends | 344.0 ms | 341.2 ms | -0.3% | 7/12 | -3.2% |
| Numbers | 111.5 ms | 111.0 ms | +0.0% | 6/12 | +0.9% |
| Top-level loop | 537.3 ms | 279.8 ms | **-47.8%** | 12/12 | -0.8% |
| Bubble sort | 266.8 ms | 270.4 ms | +1.7% | 2/12 | -1.3% |
| Parser | 431.6 ms | 431.8 ms | -0.2% | 7/12 | +1.2% |
| **With guest compilation** | | | | | |
| Startup | 63.2 ms | 63.7 ms | +1.1% | 3/12 | -1.6% |
| Message sends | 262.5 ms | 262.8 ms | +0.1% | 6/12 | -0.1% |
| Numbers | 138.2 ms | 138.6 ms | +0.6% | 4/12 | -0.3% |
| Top-level loop | 493.5 ms | 312.2 ms | **-36.7%** | 12/12 | +0.3% |
| Bubble sort | 297.5 ms | 300.6 ms | +2.1% | 4/12 | -2.6% |
| Parser | 545.5 ms | 554.5 ms | -0.4% | 6/12 | +0.2% |

Only the top-level loop shows a clear difference. Bubble sort without guest compilation was slower in 10 of 12 pairs, by a median of 1.7%. A small regression there is not ruled out.

**Acceptance threshold.** A threshold of 2% was fixed before the first comparison. An identical copy of the baseline then differed from it by 3.5% in bubble sort, in the same direction in 10 of 10 pairs. That comparison had no control and kept the executables on different file systems. The 2% threshold was therefore not usable, and the later comparisons judge each load against its own control.

## 5. Rejected candidate

Removing the unused `getBytecodeIndex` call from the six call nodes eliminated all 137 occurrences in the host-inlining log. It was not integrated:

| Load | Change without guest compilation | Change with guest compilation |
|---|---:|---:|
| Message sends | -1.1% (control +0.3%) | -0.2% (control +0.2%) |
| Top-level loop | +3.8% (control -0.3%) | +6.6% (control +0.4%) |

It gave no clear gain in message sends, and top-level loops became slower. The cause of that slowdown is not known.

## 6. Validation

Run by the maintainer on the change before it was updated to the final `main`:

| Check | Result |
|---|---|
| New Protos test `execution-context/module-variable-assignment.protos` | PASS, on JVM (in `make check-all`) and on a Native build that also contained the rejected candidate |
| Focal Java tests, 6 classes | 143 run, 0 failures |
| `make check-all` | PASS: 40 Java and 1,634 Protos tests, 0 failures |
| `make build-native` | PASS |

The new test covers a warm loop, changes of value type, and removal, recreation and freezing while the value is computed.

## 7. Limits and remaining work

- The measurements predate the update to `main` that brought in [#1804](https://github.com/protoslang/protos/pull/1804) and [#1807](https://github.com/protoslang/protos/pull/1807). They were not repeated on the integrated revision.
- One machine, and Native only. JVM warmup and the JVM interpreter were not measured.
- Memory, executable size and build time were not compared.
- A top-level loop is still several times slower than the same loop inside a function. The cause is not known.
- The large numeric handlers have not been changed.
- Website first response and desktop first usable frame were not measured.
