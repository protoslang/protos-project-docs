# PERF094 — Top-level loops: one argument header and no lookup for absent variables

Historical, non-normative evidence for [PERF094 #1796](https://github.com/protoslang/protos/issues/1796). The Issue stays open; section 8 lists what is missing. It continues the [first PERF094 record](PERF094_MODULE_ASSIGNMENT_PUBLICATION_AND_MEASUREMENTS_2026_12_27.md), which left open why a loop at the top level of a file was several times slower than the same loop in a function.

With guest compilation, a program with a 500,000-iteration top-level loop takes 46.3% less time, startup included. Two causes were found in compiled code. They had to be fixed together: one of the fixes alone made these loops several times slower. The interpreter cost did not change.

## 1. Identity

| Item | Value |
|---|---|
| Pull Request | [#1822](https://github.com/protoslang/protos/pull/1822), merged 2026-12-27 05:21:48 UTC |
| Integrated revision | [`45d909a8cb12f37e7aae397ac58f700c0f816be2`](https://github.com/protoslang/protos/commit/45d909a8cb12f37e7aae397ac58f700c0f816be2), 0.5.10-SNAPSHOT |
| Parent on `main` | `72a387ef8e1bb8cb9cd263d6cd973750ea733f1d` |
| Change commit | `f6d1d3623599a6cf6609584cd70bf2ef5448e073` |
| Substantive head, after merging `main` | `9f1980d6616b6ee79ecd40d9715e2669cce77122` |
| Finalized head | `010f2010896ddc8b22049a9870ee43ae0a08e97b` |
| Common tree of the finalized and integrated revisions | `510649fbd7209ab99923fcd619fcd0067f126c97` |
| FULL validation of the substantive head | [CI 52060257188](https://github.com/protoslang/protos/actions/runs/52060257188): 34 of 34 jobs successful |
| Acceptance of the finalized head | [CI 52062118718](https://github.com/protoslang/protos/actions/runs/52062118718): `protos-pr-exhaustive` successful |
| Baseline of the measurements | `main` at `c11b96c871e1853044f4d70c99f474387f17ef97` |

## 2. Where the time went

**Interpreter.** Cost per operation without guest compilation, obtained with [toplevel_costs.py](toplevel_costs.py) by subtracting a loop without the operation:

| Operation | Top level | Function |
|---|---:|---:|
| Write a constant integer | 49.2 ns | 3.2 ns |
| Copy a string | 46.9 ns | 3.4 ns |
| Copy a small integer | 61.4 ns | 2.8 ns |
| Copy a large integer | 63.2 ns | 2.6 ns |
| Add two integers and store the result | 124.6 ns | 12.0 ns |

Small and large integers cost almost the same, so creating `Long` objects is not the main cost. Typed property reads were not pursued for that reason.

**Compiled code.** The same loops were also slow once compiled, and their first compilation was invalidated about 1 ms after it finished. For 8 copies, the two compilations took 362 and 334 ms and produced 46,757 bytes of code. The function needed one compilation of 26 ms and 3,641 bytes.

## 3. Causes

**Two argument layouts.** Module roots were entered with their activation as the only argument. Functions receive a 7-slot header. The same operations read both.

A Native build with `-H:+IncludeNodeSourcePositions`, made while testing the profile alone, reported these origins for the repeated deoptimizations:

- `BoundsCheckException` in `ProtosExperimentalReadGlobalNode.ownModuleContextOrNull`, which reads only slot 0; and
- `TransferToInterpreter` in `ProtosFrameArguments.admittedPreludeOrNull`, at its length check.

The explanation that fits is that the compiler merged the argument checks and required the function layout in a module root. The compiler graphs were not inspected. Entering modules with the common header removed the invalidation, which supports it.

**The lookup for an absent variable.** Every read, target selection and write of a module variable contained a call to the general lookup, for the case in which the variable no longer exists. These loops never take it.

## 4. Integrated change

- `ProtosFrameArguments.moduleInvocation` builds the common header with the activation in slot 0. Programs, REPL units, host evaluations, imported modules and Core sources use it.
- `ReadGlobal`, `SelectWriteGlobal` and `WriteGlobal` guard their absent-variable paths with an `InlinedBranchProfile`, so those paths are compiled only after a program has needed them.
- The generated-bytecode baseline changed. The module variable instructions are 2 bytes shorter, because their state moved to the node, and `IS_STRUCTURED_ENSURE` now fits in the main switch.
- The precedent is GraalPy. `PArguments` gives modules (`withGlobals`) and functions one header. `ReadGlobalOrBuiltinNode` leaves its fast path when the global is missing, and uses `InlinedBranchProfile`.

There is no change to `spec/`, semantics or public API. The guides, tutorials and examples need no change: programs are written as before, and a search of the guides, tutorials, examples and README found no performance advice about top-level code.

## 5. Comparison with a control

- Run by the maintainer on 2026-12-27 in the development container, with [compare_native.py](compare_native.py), 12 pairs per load. The method is described in the first record.
- The new executable was built from the content of `f6d1d362`, before `main` was merged into the branch.
- Times are medians of the whole process, startup included.

| Load | Before | After | Change | Faster | Baseline against itself |
|---|---:|---:|---:|---:|---:|
| **Without guest compilation** | | | | | |
| Startup | 20.4 ms | 20.5 ms | +0.8% | 3/12 | +0.8% |
| Message sends | 289.2 ms | 295.3 ms | +1.3% | 4/12 | +0.4% |
| Numbers | 73.5 ms | 74.2 ms | +0.7% | 1/12 | +0.3% |
| Top-level loop | 231.0 ms | 230.7 ms | -0.5% | 7/12 | +0.3% |
| Bubble sort | 213.8 ms | 204.5 ms | **-4.5%** | 12/12 | -0.3% |
| Parser | 25.2 ms | 25.5 ms | +0.5% | 4/12 | +0.0% |
| **With guest compilation** | | | | | |
| Startup | 20.3 ms | 20.3 ms | +0.6% | 5/12 | +0.3% |
| Message sends | 205.4 ms | 192.0 ms | **-7.1%** | 12/12 | +0.4% |
| Numbers | 61.5 ms | 61.8 ms | +0.5% | 3/12 | -0.2% |
| Top-level loop | 239.3 ms | 128.7 ms | **-46.3%** | 12/12 | -0.3% |
| Bubble sort | 204.4 ms | 188.2 ms | -7.0% | 8/12 | +0.0% |
| Parser | 25.0 ms | 25.2 ms | +0.8% | 2/12 | +0.3% |

Bubble sort with guest compilation has a spread of 14.5%, so its gain is not established. Message sends without guest compilation have a spread of 5.6%, so a small regression is neither shown nor ruled out.

## 6. Cost per iteration once compiled, and rejected variants

[toplevel_loops.py](toplevel_loops.py) runs each loop for 3, 6 and 12 million iterations, 5 times each. The cost per iteration is the slope between the medians at 6 and 12 million. These are single series without a control.

| Loop body | Baseline | Profile alone | Profile and reordered checks | Common header alone | Header and profile (integrated) |
|---|---:|---:|---:|---:|---:|
| Top level, counter only | 12.9 ns | 182.0 ns | 155.6 ns | 12.9 ns | **2.0 ns** |
| Top level, 8 writes | 48.2 ns | 539.1 ns | 548.3 ns | 51.4 ns | **10.4 ns** |
| Top level, 8 copies | 166.9 ns | 759.6 ns | 606.2 ns | 160.3 ns | **5.8 ns** |
| Top level, 8 additions | 275.4 ns | 1,217.5 ns | 1,204.0 ns | 265.5 ns | **10.5 ns** |
| Function, 8 copies | 0.4 ns | 0.5 ns | 91.5 ns | 0.6 ns | 0.6 ns |
| Function, 8 additions | 0.4 ns | 0.7 ns | 150.6 ns | 0.3 ns | 0.7 ns |

- **Profile alone: rejected.** The code for 8 copies shrank to 11,365 bytes, but it was invalidated on every entry until the compiler gave up with `Deopt taken too many times`. The JVM also compiled that loop 8 times.
- **Profile, with `admittedPreludeOrNull` selecting the layout by length: rejected.** The invalidations continued and also reached functions.
- **Common header alone:** one compilation instead of two and no invalidation on entry. The cost per iteration stayed the same.
- **Header and profile: integrated.** One compilation, of 152 ms and 11,365 bytes for 8 copies.

The acceptance rule was fixed before the first variant was measured: at least 30% less cost per iteration in the copies and the additions. No change in functions and no compilation discarded on entry were added before the second.

## 7. Validation

| Check | Result |
|---|---|
| `execution-context/module-variable-assignment.protos`, extended with a variable removed and created again after 1,000 reads | PASS |
| Focal Java tests, 10 classes | 361 run, 0 failures |
| Generated-bytecode guard | PASS: no risky or unknown transitions |
| `make check-all`, before and after merging `main` | PASS; the merged run had 40 Java and 1,634 Protos tests, 0 failures |
| `make build-native`, before merging `main` | PASS |

## 8. Limits and remaining work

- One machine, and timings on Native only. JVM warmup and the JVM interpreter were not measured.
- The measurements were not repeated after merging [#1816](https://github.com/protoslang/protos/pull/1816) and [#1820](https://github.com/protoslang/protos/pull/1820).
- The parser load takes 25 ms, against about 430 ms in the first record. The prepared-code cache of [#1804](https://github.com/protoslang/protos/pull/1804) is the probable reason, so this load no longer measures the parser well.
- In the interpreter, each write of a module variable still costs about 40 to 50 ns, against about 3 ns for a local variable.
- The large numeric handlers have not been changed.
- Memory, executable size and build time, website first response and desktop first usable frame were not compared.
