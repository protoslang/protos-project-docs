# PERF095: Truffle compilation policy

**Date:** 2026-12-26

**Disposition:** measurement complete; **default policy kept** by owner decision on 2026-12-27. No tested setting meets the acceptance rule. Nothing was changed in the product. Live state belongs to [PERF095 #1797](https://github.com/protoslang/protos/issues/1797).

## 1. Identity

| Item | Value |
|---|---|
| Product revision | [`25c14494a`](https://github.com/protoslang/protos/commit/25c14494a7c15c3b44a69ad0aa59089d5bfb2e64), 0.5.5-SNAPSHOT, built from a clean export with `make build-native` |
| JVM JAR SHA-256 | `2c43282a1f53c823fe5f4b4ea9804cf0aa0dce936e7e7593fc0b81c5a1736278` |
| Native executable SHA-256 | `2814360675711486f556dff2f7d611fe44ff7980a18a9d8caffdcadfc3da9d38` |
| Website revision | `c221a515bdc4fe071b2d003823dbd30cc1cb7f9f` |
| Environment | GraalVM CE 25.6.5.1 (JDK 25.0.5.1), Linux x86_64, AMD Ryzen 7 3700X (8 cores, 16 threads) |

## 2. Effective defaults

Read from the pinned `truffle-runtime` JAR. Protos sets none of them. Native accepted every option used here.

| Option | Default | Stability |
|---|---|---|
| `engine.Mode` | `default`, two tiers | stable |
| `engine.CompilerThreads` | automatic; 6 with 16 processors | stable |
| `engine.FirstTierCompilationThreshold` | 400 | experimental |
| `engine.LastTierCompilationThreshold` | 10,000 | experimental |
| `engine.OSRCompilationThreshold` | 100,352 | experimental |
| `engine.DynamicCompilationThresholds` | on, for loads above 90 queued tasks per thread | experimental |
| `engine.TraversingQueueFirstTierPriority` | off | experimental |

Users can already set these options: `-Dpolyglot.engine.Mode=latency` before the arguments of the Native executable, or through `JDK_JAVA_OPTIONS` on the JVM.

## 3. Acceptance rule

Fixed before the comparison, for JVM and Native separately:

- at least 10 % less accumulated time in the first rounds, in two or more of JSON, lexer and Markdown, winning every pair and exceeding the difference between two identical configurations (`control`);
- no measure more than 5 % slower that also loses every pair, including bubble-sort and startup;
- at most 10 % more memory.

**Deviations.** After a short trial run the series were shortened: "the first rounds" became the first 20 instead of the first 30, and the comparison used three alternating repetitions instead of five. The website, added later, used five. The results are far enough from the rule that this does not change the outcome.

## 4. Method

One process at a time, rotating the order of the configurations. Every run checked its result. The prepared-code cache was filled before measuring.

- **Rounds:** bubble-sort of 256 reversed Integers; parsing and encoding a 40,000-character JSON document; lexing 9,000 characters; parsing 6,000 characters of Markdown. 1,500 rounds for bubble-sort and 100 for the others. A longer series used 400 rounds.
- **Desktop:** `protos/benchmarks/ui/Desktop.protos`. The first frame is measured from process launch.
- **Website:** the real service in a network namespace without outside access. First response from launch, then the largest changelog page and 40 tours of 11 static pages.
- **Startup:** `print("hello")`, ten repetitions.

All values are in [the measurements file](2026-12-26-compilation-policy-measurements.csv).

## 5. What the traces show

Separate diagnostic runs, not used as timings. The JVM and Native traces ran at the same time, which lengthens the queue.

| Workload | Median wait, default | Median wait, `latency` | Compile time, tier 1 + tier 2, default |
|---|---:|---:|---:|
| JSON, JVM / Native | 7 / 1,050 ms | 0 / 119 ms | 15.9 / 19.6 s |
| Lexer, JVM / Native | 32 / 666 ms | 3 / 106 ms | 23.5 / 23.1 s |
| Markdown, JVM / Native | 2,100 / 5,434 ms | 261 / 5,097 ms | 61.4 / 76.1 s |
| Desktop, JVM / Native | 221 / 463 ms | 100 / 257 ms | 46.7 / 56.3 s |

- The compilation queue is saturated in Markdown, mostly by the compilation time of tier 1 itself.
- No compilation failed. There were 0 to 12 invalidations per run.
- The dynamic thresholds never acted: the scale was 1.00 in every trace. They were not varied.
- Tier 1 did no inlining. Its inlining and economy options were not varied.
- The traces count OSR compilations (0 to 6 per run) but not successful entries, which were not measured. Rejected entries remain in [UPSTREAM009 #1649](https://github.com/protoslang/protos/issues/1649).

## 6. Results by setting

Accumulated time of the first 20 rounds against the default, as JVM / Native:

| Setting | JSON | Lexer | Markdown | Reason for rejection |
|---|---:|---:|---:|---|
| `control` (identical) | −1 / +4 % | +1 / −2 % | +2 / −2 % | |
| `Mode=latency` | −3 / −1 % | −5 / −5 % | −6 / −2 % | gain below 10 %; steady bubble-sort 2.2 / 3.0 times as slow |
| `Mode=throughput` | +5 / +5 % | −2 / +6 % | +1 / −2 % | no gain |
| `CompilerThreads=12` | +9 / +9 % | +10 / +8 % | +15 / +2 % | slower; up to 72 % more memory |
| `CompilerThreads=4` | −6 / +3 % | −6 / +5 % | +13 / 0 % | Markdown and Native slower |
| `TraversingQueueFirstTierPriority=true` | +3 / −3 % | +4 / −2 % | −3 / −3 % | gain below 10 % |
| `LastTierCompilationThreshold=20000` | −6 / −1 % | +1 / +1 % | −2 / −1 % | gain below 10 % |
| `FirstTierCompilationThreshold=800` | +15 / +4 % | +7 / −3 % | +6 / −4 % | slower on the JVM |
| `FirstTierCompilationThreshold=200` | +7 / +1 % | +3 / 0 % | −1 / −2 % | no gain |

More compiler threads do not shorten the queue usefully on 8 physical cores: 12 threads used up to 84 % more CPU.

Startup is the same in every tested mode, within 1 %.

## 7. Where `latency` helps

`Mode=latency` is not a suitable default, but it has a measurable profile:

| Measure | JVM | Native |
|---|---:|---:|
| Website, first response | **−10 %** (6.9 to 6.2 s, 5 of 5 pairs) | −4 % |
| Website, 40 tours | −12 % | −3 % |
| Desktop, whole program | −19 % | −12 % |
| Desktop, first frame | +2 % | +13 % |
| CPU in the 400-round series | −30 to −48 % | −47 to −62 % |
| Peak memory in the 400-round series | −9 to −20 % | −20 to −48 % |
| Steady round after 400 rounds | +6 to +32 % slower | +2 to +9 % slower |
| Steady bubble-sort | +118 % slower | +197 % slower |

**Crossover** of accumulated time, from which the default stays ahead:

| Workload | JVM | Native |
|---|---|---|
| JSON | after 4.0 to 5.8 s | not reached in 7 s |
| Lexer | after 4.1 to 4.9 s | not reached in 7 s |
| Markdown | not reached in 17 s | not reached in 20 s |

Bubble-sort crosses within the first second. Short parsing work benefits, and so did the website under light traffic. Numeric loops lose from the first second, and long JSON and lexer work on the JVM loses after a few seconds. The gains depend on the workload, which is the case for which the Issue asks to keep the defaults and to obtain design approval before adding user-facing profiles.

## 8. Limitations

- One machine and one processor count. Containers with few processors were not measured.
- Settings were varied one at a time; combinations were not tested.
- The website was measured with sequential requests and little traffic, not under sustained load.
- The interpreter-only control was run once per platform in a trial, only to confirm that the workloads depend on compilation. It is not in the measurements file.
- `protos test` was not measured; suite times belong to [PERF093 #1789](https://github.com/protoslang/protos/issues/1789).

## 9. Decision

On 2026-12-27 the project owner decided to close PERF095 without changes. Protos keeps the default compilation policy of the engine on the JVM and in Native.

The two alternatives were not chosen: documenting `engine.Mode=latency` as an existing option, and opening design work for a user-facing profile.
