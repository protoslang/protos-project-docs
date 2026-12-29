# D331 — Cost of the state of a collector

Historical, non-normative evidence for [D331 #2004](https://github.com/protoslang/protos/issues/2004). The [ratification](../../decisions/language/D331_D_STD_COLLECTIONS_COLLECTOR_RATIFIED_2026_12_29.md) uses it. The public collector did not exist yet, so these programs contain small versions of it.

## Method

- **Runtime:** `bin/protos` of the maintainer's checkout, on the JVM. The checkout was at [`3d01b2e1`](https://github.com/protoslang/protos/commit/3d01b2e190da71f4551563e9d4817b0a26229bc8), but the revision of the build was not recorded.
- **Machine:** development container on an AMD Ryzen 7 3700X, 16 processors. Its load was not controlled.
- **Work:** each value is the time to collect 131,072 elements in collectors of one size, with their creation, `toArray()` and a check of the result.
- **Runs:** the owner ran one process for each program on 2026-12-29. The order of the variants rotates in each round. The first 3 rounds of the first program and the first 6 of the second are warm-up.

| Program | Output | Rounds measured |
|---|---|---:|
| [StateModels.protos](StateModels.protos) | [state-models.log](state-models.log) | 5 |
| [StateModelsAndFreeze.protos](StateModelsAndFreeze.protos) | [state-models-and-freeze.log](state-models-and-freeze.log) | 7 |

After the runs, only the name of the file in the comment of each program changed.

## First program

Median, in ms. `facade` captures its state in Closures, `receiver` keeps it in its own slots, and `chunks` has blocks of 64 elements.

| Size | `facade` | `receiver` | `chunks` |
|---:|---:|---:|---:|
| 1 | 227.6 | 270.9 | 943.4 |
| 2 | 93.5 | 112.2 | 448.1 |
| 8 | 32.7 | 48.6 | 134.9 |
| 64 | 9.4 | 27.5 | 17.4 |
| 1,024 | 7.7 | 26.8 | 27.5 |
| 65,536 | 6.4 | 26.5 | 17.4 |

## Second program

Median, in ms. `tuned` is `receiver` with one read of the buffer for each `add`. `mixed` captures the buffer and has only the count in a slot.

| Size | `facade` | `receiver` | `tuned` | `mixed` |
|---:|---:|---:|---:|---:|
| 1 | 163.6 | 273.8 | 198.7 | 183.6 |
| 2 | 88.8 | 102.6 | 103.9 | 112.0 |
| 8 | 30.7 | 42.2 | 43.4 | 48.3 |
| 64 | 8.9 | 23.8 | 25.1 | 27.9 |
| 1,024 | 4.9 | 22.8 | 22.8 | 23.9 |
| 65,536 | 4.8 | 21.5 | 21.7 | 23.3 |
| `add` after `freeze()` | accepted | rejected | rejected | rejected |

## What this shows

- `receiver` took 1.2 to 4.7 times as long as `facade` in the second program. In long lists it is about 0.13 µs more for each element, or 13 ms for 100,000.
- One count in a slot is enough to lose the advantage of `facade`. The access to slots of the receiver is the probable cause, but it was not profiled.
- A frozen `receiver` rejects `add` and keeps its contents.

## Limits

- The times of size 1 vary much between rounds.
- The Native executable, memory and the first use were not measured.
- All the variants share the same call to `add`, which a real program may not do.
- `chunks` is a simple version. It does not show how fast the private collectors of CSV, Markdown, TOML and XML are.
