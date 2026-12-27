# PERF097 — Launching programs without copying the environment or the memory

Historical, non-normative evidence for [PERF097 #1818](https://github.com/protoslang/protos/issues/1818). It continues the [first PERF097 record](PERF097_SHORT_SCRIPTS_PUBLICATION_AND_MEASUREMENTS_2026_12_27.md) and closes the Issue. Section 6 lists the costs that remain.

After the first three changes, the source style guard of [I230 #1780](https://github.com/protoslang/protos/issues/1780) still took 17 to 19 s for 20 commits. Two more causes were found in the launch of programs. The guard now takes 6.1 to 6.9 s.

## 1. Identity

| | Environment names | Launch with `vfork` |
|---|---|---|
| Pull Request | [#1840](https://github.com/protoslang/protos/pull/1840) | [#1843](https://github.com/protoslang/protos/pull/1843) |
| Merged (UTC, 2026-12-27) | 10:26:33 | 11:08:23 |
| Integrated revision | [`7e3eea2dffcd6bd6c2b1684304ee3ade26db1c18`](https://github.com/protoslang/protos/commit/7e3eea2dffcd6bd6c2b1684304ee3ade26db1c18) | [`4e5daafecad99465c6bbfa8426d93087226ae37b`](https://github.com/protoslang/protos/commit/4e5daafecad99465c6bbfa8426d93087226ae37b) |
| Version | 0.5.18-SNAPSHOT | 0.5.20-SNAPSHOT |
| Substantive head | `4a8d574a44aa828bda1eaaecea17e24dee76555c` | `88ed13c6c97b611d7587bedcd2425ce9090aec63` |
| FULL validation of that head | [CI 52092443006](https://github.com/protoslang/protos/actions/runs/52092443006): 34 of 34 jobs | [CI 52097694155](https://github.com/protoslang/protos/actions/runs/52097694155): 34 of 34 jobs |
| Finalized head | `98227e0cb7cc43a36818792a9e5a8c64fe446f09` | `d40f26532ee186467e0717c7fb0037de5344d130` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52094645854](https://github.com/protoslang/protos/actions/runs/52094645854) | [CI 52099307385](https://github.com/protoslang/protos/actions/runs/52099307385) |
| Tree, equal in the finalized and integrated revisions | `f5033e1b6814e8742b808ecc38d8b3f544c18cb4` | `be2da478137dc41d414e3c5bee4bc082abb17688` |

## 2. Finding the cause

[split_guard.py](split_guard.py) runs an instrumented copy of the guard on 20 fixed commits. About 12 of its 17 s were 213 calls of `git show`, 54 to 57 ms each. Git alone needs about 2.4 ms.

| Explanation | Result |
|---|---|
| Slow regular expressions | Rejected: the six style patterns add up to less than 2 s |
| Copying the output byte by byte in Protos | Rejected: 107 KB take less than 1 ms |
| Comparing the environment names | A real cost, repaired in #1840, but it did not make the guard faster |
| `fork` with much memory in use | First check, with a few large blocks: only 3 to 8 ms more with 768 MB. Confirmed later inside the guard |

The first check of `fork`, [fork_cost.py](fork_cost.py), was misleading. The guard peaks at about 900 MB of mostly small objects. Large blocks probably need far smaller page tables, which would explain the difference; this was not measured.

Launching `/bin/true` with an empty environment inside the guard settled it: 57 to 64 ms for the launch alone, 0.5 ms until the program ended and 0.1 ms for a Task that does nothing.

## 3. Changes

**Environment names.** Every Protos program checks at its start that no two environment variables have the same name, and again for each program it launches. Every pair was compared, and each comparison created a `ProcessBuilder`, which copies the whole environment: 1,953 copies for 63 variables. All the names now go into one native map, which still decides which names are equal. Precedent: `EmulatedPosixSupport` in GraalPy builds the environment of a child in one map.

**Launch.** `fork` copied the page tables of the whole process, and then each page written by either side. Ordinary launches now use `vfork`: the child shares the memory of the host until it executes the program. Signals are blocked before creation, and until then the child changes only its own locals, state that the kernel keeps apart, and `errno`, which the host does not read when creation succeeds. Programs in their own process group still use `fork`. Precedent: `fork_exec.c` in GraalPy.

## 4. Measurements

Run by the maintainer on 2026-12-27 in the development container, on Native. The machine had other work, more of it during the later measurements. Builds were compared at different times, without a control.

**Environment names**, with [env_cost.py](env_cost.py). Rows with 32 and 63 variables average two series.

| Variables | Empty file, before | After | `/bin/true` with all the variables, before | After |
|---:|---:|---:|---:|---:|
| 32 | 16.4 ms | 16.0 ms | 11.0 ms | 9.8 ms |
| 63 | 21.8 ms | **15.5 ms** | 17.5 ms | **10.3 ms** |
| 126 | 64.2 ms | **16.7 ms** | 51.2 ms | **11.8 ms** |

**Launch**, inside the instrumented guard, two runs each:

| | `fork` | `vfork` |
|---|---:|---:|
| Launch `/bin/true` | 57 to 64 ms | **0.6 to 0.7 ms** |
| `git show`, output included | 61 to 70 ms | **4.8 to 4.9 ms** |
| Whole guard, with the extra launches of the probes | 38.5 to 43.8 s | 6.5 to 7.1 s |
| Processor time in the system | 50.5 to 52.7 s | 2.4 to 2.5 s |
| Page faults | 9.2 to 9.8 million | 0.7 million |

**The source style guard**, 20 commits:

| Build | Time |
|---|---:|
| 0.5.7 (recorded in I230) | 24.8 to 26.3 s |
| 0.5.15-SNAPSHOT, after the first record (I230) | 18.7 to 19.3 s |
| With the environment names, light instrumentation | 17.0 to 18.3 s |
| With `vfork`, not instrumented, three runs | **6.1 to 6.9 s** |

The three final runs gave the same report.

## 5. Validation

| Check | Environment names | `vfork` |
|---|---|---|
| Focal Java tests | 224 run, 0 failures | 209 run, 0 failures |
| `make check-all` | 40 Java and 1,634 Protos tests, 0 failures | 40 Java and 1,634 Protos tests, 0 failures |
| `make build-native` | PASS | PASS |

New tests check that the duplicate names agree with the pairwise comparison, that launches leave the directory and signals of the host unchanged, also when they fail, and that 80 launches from four threads keep their own arguments.

There is no change to `spec/`, semantics or public API. The guides, tutorials and examples need no change: programs are written as before, and the process and library guides give no advice about the cost of a launch.

## 6. Remaining costs and limits

- **Programs in their own process group** still use `fork`, so their launch still grows with the memory in use.
- **Passing 63 variables** costs about 6 ms more than an empty environment in a small script. The cause was not measured.
- **The guard has no dominant cost left.** Git, Markdown fences, white space, literals and patterns take between 0.5 and 1.5 s each. It uses 23 to 26 s of processor time in 6 to 7 s; background compilation is a likely reason, not a proven one.
- The costs in section 7 of the first record remain, among them warm regular expressions.
- One machine and Native only. Other ports of I230 were not measured again.
