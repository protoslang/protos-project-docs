# I262 — Native benchmark measurements

Historical, non-normative measurement record for [I262 #2012](https://github.com/protoslang/protos/issues/2012). Times of the native benchmarks of `protos-in-protos`, which do not use `context`, between [`d419f8a`](https://github.com/protoslang/protos-in-protos/commit/d419f8abddae2837d4e7c91a98cfb26afb0f66b8) and [`2b10375`](https://github.com/protoslang/protos-in-protos/commit/2b103750d349056054f3f18216643309df9b6cf5). User time, the process fixed to one processor, both revisions alternating.

The LLVM IR of each program is the same in both revisions except numbers: the differences of the whole file are the new global of the prototype of the contexts, the parent of the maps of the objects of modules, and four instructions more in the prelude, which freezes `Context`.

## First session, 2026-12-29

Three rounds of each executable, alternating. Median:

| Program | Before | After | Change |
|---|---:|---:|---:|
| `Cleanups.protos` | 0.536 s | 0.459 s | -14.4 % |
| `Maps.protos` | 0.995 s | 0.880 s | -11.6 % |
| `Ranges.protos` | 0.675 s | 0.598 s | -11.4 % |
| `Strings.protos` | 0.624 s | 0.556 s | -10.9 % |
| `Parser.protos` | 0.288 s | 0.272 s | -5.6 % |
| `Arguments.protos` | 1.095 s | 1.056 s | -3.6 % |
| `Library.protos` | 0.212 s | 0.208 s | -1.9 % |
| `Returns.protos` | 1.774 s | 1.749 s | -1.4 % |
| `Futures.protos` | 1.510 s | 1.506 s | -0.3 % |
| `Sends.protos` | 1.572 s | 1.593 s | +1.3 % |
| `Objects.protos` | 0.438 s | 0.447 s | +2.1 % |
| `Fibonacci.protos` | 0.392 s | 0.400 s | +2.0 % |
| `Errors.protos` | 0.720 s | 0.736 s | +2.2 % |
| `Construction.protos` | 1.832 s | 1.875 s | +2.3 % |
| `Modules.protos` | 0.672 s | 0.701 s | +4.3 % |
| `Arrays.protos` | 0.569 s | 0.640 s | +12.5 % |

`Arrays.protos` was the only one outside the band that [I261](../I261/I261_PROTOS_IN_PROTOS_NATIVE_LOOPS_AND_STRUCTURE_2026_12_29.md) measured and the owner accepted, between -11.0 % and +6.4 %, with the same code for the program. The owner asked for a new measurement instead of accepting it.

## Second session, 2026-12-30

Seven rounds of three programs, alternating. `Fibonacci` and `Maps` are controls. Median:

| Program | Before | After | Change |
|---|---:|---:|---:|
| `Arrays.protos` | 0.456 s | 0.435 s | -4.6 % |
| `Fibonacci.protos` | 0.392 s | 0.399 s | +1.8 % |
| `Maps.protos` | 0.764 s | 0.744 s | -2.6 % |

## Verdict

The revision after I262 is not slower. The +12.5 % of `Arrays.protos` in the first session was the state of the machine, not the change: the same executable of the revision before, untouched, has a median of 0.569 s in the first session and 0.456 s in the second, a difference of 24 % between sessions on one identical binary, while `Fibonacci.protos` gives the same 0.392 s in both. No loss remains outside the noise of the machine, and the owner accepted this verdict on 2026-12-30.

_Written with Claude Code._
