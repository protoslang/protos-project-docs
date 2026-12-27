# D324 — Cost of copying ranges octet by octet

Historical, non-normative evidence for [D324 #1852](https://github.com/protoslang/protos/issues/1852). The [ratification](../../decisions/language/D324_F_BYTE_AND_TEXT_RANGES_RATIFIED_2026_12_27.md) uses it. The operations of D324 did not exist yet, so these figures compare the present loops with a stand-in.

## Method

- **Runtime:** development Native distribution 0.5.17-SNAPSHOT, source revision [`b10656c0`](https://github.com/protoslang/protos/commit/b10656c0557cb86dbfeee414f255c1581777aa2b), Linux x86-64.
- **Machine:** development container on an AMD Ryzen 7 3700X, 16 processors.
- **Document:** `spec/semantics/VALUES_AND_COLLECTIONS.md`, 264,452 bytes and 264,284 scalars.
- **Runs:** 3 processes for each case, one at a time, with 6 rounds each. The owner ran them on 2026-12-27.
- **Stand-in:** a Latin1 round trip, `Encoding.Latin1.encode(Encoding.Latin1.decode(bytes))`. It keeps every octet and copies natively, but more than once.

[Ranges.protos](Ranges.protos) is the program, [run.sh](run.sh) starts it and [ranges.log](ranges.log) is the complete output. After the run, `run.sh` was changed to take the document as an argument.

## Results

Median of 3 processes (minimum to maximum), in ms:

| Case | Round 1: loop | Round 1: stand-in | Round 6: loop | Round 6: stand-in |
|---|---:|---:|---:|---:|
| Copy the whole document | 33.8 (25.8 to 45.2) | 0.4 (0.4 to 0.5) | 2.8 (2.6 to 6.2) | 0.4 (0.3 to 0.4) |
| Read the whole file | 21.6 (20.6 to 28.2) | 2.3 (1.8 to 2.9) | 16.9 (16.6 to 20.1) | 1.7 (1.6 to 2.4) |
| Copy and decode each line | 41.9 (40.3 to 56.4) | 20.9 (20.8 to 22.0) | 14.6 (14.4 to 18.7) | 8.0 (7.4 to 9.3) |
| `Text.slice` of the whole text | 101.8 (99.2 to 132.6) | none | 41.8 (31.4 to 50.1) | none |

## What this shows

- **Long copies and whole-file reads:** the stand-in is faster in every round.
- **Short lines:** it is faster in rounds 1, 5 and 6. In rounds 2 to 4 it ties or is slower. The stand-in makes three native calls for each line; `addRange` followed by a decode would make two.
- **`Text.slice`** is the slowest case. `split`, `splitFirst`, `lines` and `trim` extract text with the same loop.
- **Markdown would gain little.** Copying the whole text once takes about 34 ms, against the 849 ms of the first parse that [PERF099](../PERF099/PERF099_MARKDOWN_PARSE_PUBLICATION_AND_MEASUREMENTS_2026_12_27.md) measured. That suggests about 4% at most if each character is copied once.

## Limits

- One machine, whose load was not controlled. JVM was not measured.
- The runtime is older than the baseline of the decision.
- The benefit of the real operations is not established. Their implementation has to be measured.
