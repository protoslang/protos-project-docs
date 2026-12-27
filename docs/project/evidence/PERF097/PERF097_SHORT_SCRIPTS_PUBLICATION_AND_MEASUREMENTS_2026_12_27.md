# PERF097 — Less time for short scripts: programs, SHA-256 and regular expressions

Historical, non-normative evidence for [PERF097 #1818](https://github.com/protoslang/protos/issues/1818). The Issue stays open. Section 7 lists the costs that remain.

Three causes were measured, presented to the owner and fixed. On Native, waiting for a short program no longer adds about 20 ms, the first SHA-256 digest of 424 KB takes 78.3% less time, and the first 1,000 matches of a path pattern take 32.6% less.

## 1. Identity

| | Programs | SHA-256 | Regular expressions |
|---|---|---|---|
| Pull Request | [#1826](https://github.com/protoslang/protos/pull/1826) | [#1828](https://github.com/protoslang/protos/pull/1828) | [#1831](https://github.com/protoslang/protos/pull/1831) |
| Merged (UTC, 2026-12-27) | 07:20:58 | 07:39:15 | 07:55:08 |
| Integrated revision | [`30f4308b7096b0cb4032d8344bbfd62636ba2a42`](https://github.com/protoslang/protos/commit/30f4308b7096b0cb4032d8344bbfd62636ba2a42) | [`876869844e53046e3c4160ca1a0cde8c88e29707`](https://github.com/protoslang/protos/commit/876869844e53046e3c4160ca1a0cde8c88e29707) | [`e72abe2b776f82579e1c433fcc3e7449326aad30`](https://github.com/protoslang/protos/commit/e72abe2b776f82579e1c433fcc3e7449326aad30) |
| Version | 0.5.13-SNAPSHOT | 0.5.14-SNAPSHOT | 0.5.15-SNAPSHOT |
| Substantive head | `b2197242d92027cb9740c8f4ae8533ddda3b8f4b` | `80d969920217dc83df64f33a06e321b37bd876b8` | `2cabb0fd738fc864fc8d6db98f64ba87fc1f5979` |
| FULL validation of that head | [CI 52072819274](https://github.com/protoslang/protos/actions/runs/52072819274): 34 of 34 jobs | [CI 52074442079](https://github.com/protoslang/protos/actions/runs/52074442079): 34 of 34 jobs | [CI 52076342731](https://github.com/protoslang/protos/actions/runs/52076342731): 34 of 34 jobs |
| Finalized head | `6da8fb55697c2bfa6bb64bfcc10dfbcb4d9e93ea` | `a620c164868facec6782bf3ef2f7e00a7fa48451` | `59a3856a33d9f2e8e47b6fb8eb4e5992a67bf994` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52074299031](https://github.com/protoslang/protos/actions/runs/52074299031) | [CI 52076201586](https://github.com/protoslang/protos/actions/runs/52076201586) | [CI 52077812308](https://github.com/protoslang/protos/actions/runs/52077812308) |
| Tree, equal in the finalized and integrated revisions | `ea933c03d2805b3614d71c4277e91e85334d9070` | `51a77680f111e4aef0c539cbfb7543bfbc4b542a` | `02daba0f92966a8a7be139457221336b9db5db63` |

## 2. Where the time went

The baseline is the published Native 0.5.7, measured with [measure.py](measure.py).

| Work | Time |
|---|---:|
| Empty file | 27 ms |
| `validation_impact --exhaustive`, code not yet in the disk cache | 531 to 553 ms |
| The same, code in the disk cache | 88 to 89 ms |
| `/bin/true` through the process capability | about 24 ms, of which 20 ms waiting for its end |
| 1,000 matches of a path pattern, first round | 1.4 to 2.0 s |
| The same, once warm | 0.34 to 0.48 s |
| SHA-256 of 64 KB, first six rounds | 120 to 215 ms |
| The same, once warm | 5 ms |

The disk cache of [I231 #1801](https://github.com/protoslang/protos/issues/1801) had already removed most of the start of a script that uses the library, so start-up was not chosen.

## 3. Causes and changes

**Programs.** The wait checked every 20 ms whether the program had ended. It now blocks in `waitid` with `WNOWAIT`, which leaves the program to be collected by the existing code. The precedent for blocking is `Process.wait` in TruffleRuby and the process reaper of the JDK.

**SHA-256.** The whole digest was one function with 77 KB of compiled code. Its first compilation took about 570 ms, and the digest ran interpreted until the next call after that. Each block is now compressed in its own function. This is a change in Protos code only.

**Regular expressions.** The two largest functions of the matcher took about 1.3 s each to compile, so their code arrived when the first 1,000 matches were almost done. The function that follows a thread now has one function per phase, and the work at one position has its own. This is also a change in Protos code only.

No compilation was rejected or invalidated in the SHA-256 and regular expression traces, so they are not cases of [PERF098 #1819](https://github.com/protoslang/protos/issues/1819).

## 4. Measurements of each change

Run by the maintainer on 2026-12-27 in the development container, on Native.

**Programs**, `/bin/true`, two runs of 12 rounds, typical round after the first. The two columns are different builds and there was no control.

| | 0.5.7 | With the change |
|---|---:|---:|
| Waiting for its end | 20.2 ms | 0.7 ms |
| Through the process capability | about 24 ms | about 3.1 ms |
| Through `std:io/commands` | about 25 ms | about 4.2 ms |

**SHA-256**, with [try_sha256.py](try_sha256.py), medians of 7 alternated runs. The control is an identical copy of the original code.

| | Before | After | Change | Faster | Control |
|---|---:|---:|---:|---:|---:|
| 424 KB, first digest | 798.6 ms | 174.4 ms | **-78.3%** | 7/7 | -0.5% |
| 424 KB, warm | 33.4 ms | 12.5 ms | **-62.9%** | 7/7 | -0.3% |
| 2 MB, first digest | 899.7 ms | 295.2 ms | **-66.2%** | 7/7 | -6.4% |
| 64 KB, first digest | 133.2 ms | 134.9 ms | +1.6% | 3/7 | +0.7% |

**Regular expressions**, with [try_regex.py](try_regex.py), 1,000 matches per round, medians of 5 alternated runs, or 2 for the warm row.

| | Before | After | Change | Faster | Control |
|---|---:|---:|---:|---:|---:|
| First round | 1,346 ms | 895 ms | **-32.6%** | 5/5 | -0.7% |
| Second round | 411 ms | 378 ms | -4.9% | 4/5 | -3.9% |
| Warm | 315 ms | 305 ms | -3.0% | 2/2 | +2.3% |

Only the first round is an established gain. The rule fixed before measuring asked for at least 30% less in the first round and at most 5% more once warm. Moving only the work of one position gave -4.7% and was not enough. Before timing, all variants gave the same matches for 15 patterns, 3 flag settings and 9 texts. The integrated code differs from the measured copy in comments and one redundant `null`.

Both scripts compare against the library in the checkout. To repeat them, use a checkout of the parent revision: `30f4308b` for SHA-256 and `a413b446` for the matcher.

## 5. Representative scripts, before and after

These times were recorded in [I230 #1780](https://github.com/protoslang/protos/issues/1780), three runs each. "Before" is the port on 0.5.7. "Now" is a local Native build of `main`, 0.5.15-SNAPSHOT.

| Script | Before | Now |
|---|---:|---:|
| `-e null` | 59 to 67 ms | 53 to 56 ms |
| `validation_impact --exhaustive`, first launch and then cached | 576, then 96 ms | 187, then 84 ms |
| Legacy execution guard, 20 commits | 8,050 to 8,390 ms | 6,050 to 6,270 ms |
| Source style guard, 20 commits | 24,800 to 26,300 ms | 18,700 to 19,300 ms |
| TOML projection check | 2,090 to 2,740 ms | 1,990 to 2,130 ms |
| Markdown projection check | 3,520 to 4,030 ms | 3,460 to 3,580 ms |

These gains do not belong to PERF097 alone. The new build also contains PERF094, PERF096, I232 and I233, and the ports themselves changed to use the new library operations.

## 6. Validation

| Check | Result |
|---|---|
| Programs: focal Java tests, with a new one for a blocked wait that is observed and terminated | 206 run, 0 failures |
| SHA-256: library tests of `sha256`, `hmac_sha256`, `password` and `jwt` | 20, 24, 12 and 41 passed |
| Regular expressions: library tests of `regex` and `text` | 144 and 75 passed |
| `make check-all`, once for each change | 40 Java and 1,634 Protos tests, 0 failures |

One CI attempt of #1826 failed in a test of nested `P`. The cause is unknown and is tracked in [BUG075 #1829](https://github.com/protoslang/protos/issues/1829). The FULL validation of the integrated content passed.

There is no change to `spec/`, semantics or public API. The guides, tutorials and examples need no change: programs are written as before, and a search of the guides and README found no advice about these costs.

## 7. Remaining costs and limits

- **Warm regular expressions** still cost about 0.3 ms per match of a 60-character path. The cost is per character, even with a single alternative. Reducing it needs a different engine design.
- **A first SHA-256 digest of 64 KB** still takes about 130 ms, because it ends before its compiled code is ready.
- **Several scripts at once:** 8 copies of one script took 2.6 s each, against 1.0 s alone. Each used 4 to 5 s of processor time, so background compilation is a likely cause, but this was not proven.
- **First use of other library code**, such as `JSON.parse` of 1 MB or `Text.split` of 6,000 texts, was not measured again.
- One machine, shared with other work, and Native only. The JVM was not measured.
- The individual measurements were not repeated on the integrated revisions.
