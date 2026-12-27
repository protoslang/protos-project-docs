# I235 — `Bytes.addRange` and text ranges in one operation

Historical, non-normative evidence for [I235 #1857](https://github.com/protoslang/protos/issues/1857), which this record closes. It implements [D324-F](../../decisions/language/D324_F_BYTE_AND_TEXT_RANGES_RATIFIED_2026_12_27.md).

Long ranges are much faster on Native and JVM. Very short ones are slower in some cases, and the owner accepted that loss (section 5).

## 1. Identity

| | |
|---|---|
| Pull Request | [#1862](https://github.com/protoslang/protos/pull/1862), merged 2026-12-27 17:43:15 UTC |
| Integrated revision | [`cca7de7b463c6e7783c8e7ea29ba7838c174e8ed`](https://github.com/protoslang/protos/commit/cca7de7b463c6e7783c8e7ea29ba7838c174e8ed), 0.5.27-SNAPSHOT |
| Substantive head | `8ac3faf9b09f9d2a755a422922099feb098d73a4` |
| FULL validation of that head | [CI 52144297501](https://github.com/protoslang/protos/actions/runs/52144297501): 34 of 34 jobs |
| Finalized head | `09410abe2ec5ad5cdb47f57dfb2b5d9f91721bb9` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52146841044](https://github.com/protoslang/protos/actions/runs/52146841044) |
| Tree, equal in the finalized and integrated revisions | `94c59072d8a380d28d1c5ba2705b9897fc7d28c1` |
| Base of the change | `49da70060704ed9790c85e1d5b0b47f773bab367` |

## 2. What changed

- **`Bytes.addRange(source, start, end)`** appends the octets at `[start, end)` and answers the receiver. Every operand is checked before any octet changes.
- **`std:text`:** `slice`, `split`, `splitFirst`, `lines` and `trim` extract each range in one runtime operation. The facility is private to that module, and the contracts do not change.
- **Library loops:** the private loops that copied a range or a complete Bytes now use `addRange`, including whole-file reads in `std:io/files`. Loops that transform or reverse octets, and loops that read native memory, stay.
- **Java:** no new files. The two operations are kernels of the existing Bytes and String protocols.
- **Specification:** `VALUES_AND_COLLECTIONS.md`, `BYTE_IO.md`, the informative `ABSTRACT_RUNTIME.md` and a changelog fragment.
- **Learning materials:** chapter 5 of the guide, the library pages of HTTP and XML, five tutorial files and seven example files.

**Stricter for wrong types.** Some old loops accepted an Array of octets where the contract requires Bytes, for example from `read()` of a custom HTTP body stream. That now signals an `Error`.

## 3. Method

- **Machine:** development container on an AMD Ryzen 7 3700X, Linux x86-64. Its load was not controlled.
- **Build:** the measured Native and JVM builds have the sources of `4469bb39ed37686c147a19453f92a9c2cd09538f`, 0.5.24-SNAPSHOT. The integrated revision was not measured again.
- **Runs:** 3 processes for each case, one at a time, with 6 rounds each. The owner ran them on 2026-12-27. Every process gave the expected total.
- **Work:** each round copies a source of 278,528 octets, or 245,760 characters, in pieces of one size.

[Ranges.protos](Ranges.protos) is the program. [run.sh](run.sh) runs every case and [text.sh](text.sh) only the short texts. `OldText.protos`, which the program imports, is `protos/lib/text/module.protos` at `bc674fedb1c51ec39d0f04729a8dc064bb412ee5`.

## 4. Results

Medians of 3 processes, in ms, old loop → new operation.

### Octets

Logs: [native.log](native.log) and [jvm.log](jvm.log).

| Piece | Native, round 1 | Native, round 6 | JVM, round 1 | JVM, round 6 |
|---|---:|---:|---:|---:|
| 1 | 85.5 → 88.3 | 61.7 → 59.9 | 310 → 403 | 148 → 122 |
| 2 | 50.1 → 52.2 | 30.0 → 35.1 | 270 → 405 | 122 → 82 |
| 4 | 32.4 → 34.7 | 15.7 → 15.7 | 249 → 324 | 53 → 51 |
| 8 | 26.6 → 24.2 | 10.0 → 9.2 | 309 → 309 | 125 → 29 |
| 32 | 22.7 → 7.6 | 4.6 → 2.9 | 268 → 170 | 9.6 → 8.4 |
| 1,024 | 20.5 → 1.0 | 2.8 → 1.0 | 215 → 24.5 | 4.6 → 4.4 |
| 278,528, in one piece | 28.1 → 0.2 | 2.5 → 0.1 | 281 → 1.9 | 2.9 → 0.2 |

Some middle rounds are slower with the new operation: 32 octets on Native in rounds 2 and 3 (4.6 → 6.9 and 4.7 → 6.2), and 1,024 octets on the JVM in round 2 (6.5 → 54.9).

### `Text.slice` on Native

Log: [native-text-modules.log](native-text-modules.log). Both sides are complete imported modules, the previous `std:text` and the new one.

| Piece | Round 1 | Round 6 | Sum of 6 rounds |
|---|---:|---:|---:|
| 1 | 269.7 → 356.7 | 187.3 → 290.9 | +38% |
| 2 | 211.3 → 205.3 | 111.0 → 143.6 | +11% |
| 4 | 141.9 → 123.8 | 73.6 → 82.4 | -3% |
| 8 | 116.0 → 92.0 | 41.7 → 39.4 | -22% |
| 32 | 90.9 → 35.7 | 18.7 → 10.5 | -56% |

The whole text in one piece went from 55.5 to 0.1 ms in round 1 on Native, and from 551 to 3.5 ms on the JVM. Those two figures come from the first run.

### Comparisons that were not fair

The first two versions of the text comparison had mistakes in the program, so their short sizes are not used as results:

1. In `native.log` and `jvm.log`, the copy of the old loop did not check its arguments, as the real `Text.slice` did.
2. In [native-text.log](native-text.log) and [jvm-text.log](jvm-text.log), the old loop was a local function, while the new one was called through an imported module.

Both mistakes favor the old loop. The JVM was not repeated with two modules. With the second mistake present, the sums there were +2% for 1 character and between -24% and -40% for 2 to 32.

## 5. Accepted loss for very short pieces

I235 required that short ranges not become slower, or that the result return to the owner. It returned, because:

- `Text.slice` on Native costs about 0.42 µs more per call for 1 character and 0.27 µs more for 2, in round 6.
- `addRange` of 2 octets on Native is 6% slower over the six rounds, about 0.04 µs per call in round 6.
- On the JVM, `addRange` of 1, 2 and 4 octets is 30% to 50% slower in the first round. Over the six rounds it is +3%, +11% and -10%.

The owner accepted the Native loss on 2026-12-27 ("acepto la pérdida"). The JVM figures were reported before that question and again before the Pull Request, but the question itself named only Native. This is agent-recorded provenance.

The exact cause is not established. `text[i]` runs inside the bytecode, while the new operation enters through the general call of a native function, but `addRange` uses that same path and almost ties. The 11 calls to the five text operations in `protos/lib` and `protos/tools` extract names, lines and fields.

## 6. Validation

| Check | Result |
|---|---|
| Focal Java tests of Bytes, String, the native boundary and lazy module members | Passed |
| `make test-protos-libs` | Passed |
| Bytes contract test, on JVM and Native, and `std:text` tests | Passed |
| Learning materials and HTTP Java tests | Passed |
| Native build and `scripts/native-test.sh` | Passed |
| `make check-all`, on `bc674fed` plus the change | Passed; 1,641 Protos tests in its last stage |
| FULL CI, including the Native image with TLS | 34 of 34 jobs |

An earlier [CI run](https://github.com/protoslang/protos/actions/runs/52142402895) failed in one test that counts the builtin kernels: it expected 30 and there are now 32. `make check-all` does not run that class. The count was corrected in the substantive head.

## 7. Limits

- One machine, without control of its load.
- Whole-file reads, HTTP and the other changed libraries were not timed separately.
- Memory use was not measured. A unit test checks that an extracted text does not keep the storage of its source.
