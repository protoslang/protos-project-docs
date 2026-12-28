# PERF106 — Load time of programs in Protos in Protos

Historical, non-normative evidence for [PERF106 #1915](https://github.com/protoslang/protos/issues/1915).

## 1. Identity

| Version of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) | Revision |
|---|---|
| Before | [`4dc23a0a4ca5ca3dadb362f077c614f6c638ed46`](https://github.com/protoslang/protos-in-protos/commit/4dc23a0a4ca5ca3dadb362f077c614f6c638ed46) |
| After | [`c2522fee19ac0eae4a4fd6a0b8b8b7e4ad1c969e`](https://github.com/protoslang/protos-in-protos/commit/c2522fee19ac0eae4a4fd6a0b8b8b7e4ad1c969e) |

Host: Protos 0.5.34-SNAPSHOT+c902c2887658, Native, Linux x86-64, 16 hardware threads.

## 2. Time by step

A temporary copy of the "before" version added the time of each step without counting nested imports twice. It was not published. Each value is the first load of a new process, in milliseconds. Another validation was running on the machine, so the proportions are more reliable than the times.

| Step | Parser of the Standard Library | Median | Compiler with itself | Median |
|---|---|---:|---|---:|
| Read | 117, 24, 126 | 117 | 91, 38, 68 | 68 |
| Parse | 1255, 1006, 962 | 1006 | 1469, 1557, 1500 | 1500 |
| Simplify the tree | 73, 92, 67 | 73 | 92, 144, 163 | 144 |
| Compile to closures | 235, 200, 212 | 212 | 394, 317, 309 | 317 |
| Run the modules | 164, 127, 129 | 129 | 1573, 1547, 1571 | 1571 |
| Files and characters | 23, 198,166 | | 35, 299,347 | |

- **Warming up:** loading the parser eight times in one process took its parsing from 1,045 ms to between 315 and 540 ms from the third load.
- **Comments:** without comment lines, the sources of the parser are 32 % shorter. Parsing took 1071, 996 and 905 ms, almost the same.
- **The prelude:** the inner compiler spent 1262, 1271 and 1242 ms after its imports. Its prelude was a program of 2.7 K characters, parsed by the interpreted parser. With an almost empty prelude, that part went from 1623, 2888 and 2543 ms to 189, 206 and 337 ms, on a busier machine.

## 3. Change

`Standard.protos` now defines the whole prelude directly, and `Prelude.protos` was removed. 30 new test cases on ranges and matchers pass in both versions.

## 4. Result

Both versions alternated, in new processes, with no other work on the machine. Milliseconds.

| | Before | Median | After | Median |
|---|---|---:|---|---:|
| Load the compiler with itself | 3478, 3453, 3713, 3494, 3496 | 3494 | 2337, 2451, 2333, 2419, 2354 | 2354 |
| First program with that compiler | 489, 482, 492, 476, 549 | 489 | 975, 977, 992, 1062, 997 | 992 |
| Load the parser | 1442, 1456, 1484 | 1456 | 1423, 1506, 1420 | 1423 |
| First parse of `src/Maps.protos` | 1282, 1278, 1188 | 1278 | 1255, 1382, 1310 | 1310 |
| Best parse of `src/Maps.protos` | 431, 445, 455 | 445 | 433, 459, 452 | 452 |
| Fibonacci | 22.03, 22.16, 22.12 | 22.12 | 22.13, 23.75, 22.86 | 22.86 |
| Words | 5.25, 5.48, 5.15 | 5.25 | 4.50, 5.85, 5.04 | 5.04 |

Loading the compiler with itself takes 33 % less, but the first program that it runs takes about 0.5 s more. Both together go from 3,983 to 3,346 ms, 16 % less. The likely reason, not verified, is that parsing the prelude warmed up the inner parser.

## 5. Validation

`make test`: 68 passed, 0 failed. `make test-library` passes, `make test-parser` gives equal trees for the 13 files of `src`, and the compiler still runs itself.

## 6. What remains

Parsing takes about two thirds of the load of the parser. Its code is `std:source/parser`, in `protoslang/protos`, which PERF106 excludes.
