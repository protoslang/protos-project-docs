# I270 — Text streams and standard streams in native code

Historical, non-normative evidence for [I270 #2041](https://github.com/protoslang/protos/issues/2041), which gives text streams and the standard streams of the process to the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967).

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline | [`670175875234614096446552c131ed3b732cfb49`](https://github.com/protoslang/protos-in-protos/commit/670175875234614096446552c131ed3b732cfb49) |
| Implementation, tests and README | [`97b0ef098e0ee7e9e5a653be5a4ec861b6a42965`](https://github.com/protoslang/protos-in-protos/commit/97b0ef098e0ee7e9e5a653be5a4ec861b6a42965) |

## 2. What works

- `TextReader` and `TextWriter`, in UTF-8, UTF-16LE, UTF-16BE and Latin-1, with the limits of `readLine` and `LineTooLong`.
- `BufferedReader` and `BufferedWriter`.
- `process.stdin()`, `process.stdout()` and `process.stderr()`, whose encodings are always UTF-8.
- Other Tasks run while a standard stream waits. A pipe that nothing reads gives an `IOError`.

## 3. Design and precedents

The streams are Protos, in `src/native/prelude/Streams.protos`. The LLVM IR of the runtime gains the calls to `poll`, `fflush` and `sigaction`, and three prototypes. The operations of each stream, reader or writer keep their order in a queue. Before the program ends, it writes the output that is pending.

Each choice was checked in the source of a language with an LLVM backend.

| Choice | Precedent |
|---|---|
| `poll` before a read or a write of an inherited descriptor, without `O_NONBLOCK` | GHC 9.12.1, `FD.hs` and `inputReady.c` |
| The process waits for the streams only when no Task is ready | GHC 9.12.1, `Select.c`; Crystal 1.15.1, `scheduler.cr` |
| Text is decoded as its octets come | Crystal 1.15.1, `encoding.cr` |
| Buffers over another stream | Crystal 1.15.1, `buffered.cr` |
| SIGPIPE does not end the process, so the write fails | GHC 9.12.1, `Signals.c`; Crystal 1.15.1, `signal.cr` |

## 4. Results

| Check | Result |
|---|---|
| `make test` | 132 passed, 0 failed |
| `make test-native`, `make test-native-library`, `make test-native-self` | Pass |
| Conformance tests of `text-reader/` and `text-writer/` as native programs | The 39 pass |

| `make test-conformance-native` | Before | After |
|---|---:|---:|
| Pass | 1286 | 1326 |
| Without support | 177 | 141 |
| Another result | 2 | 2 |
| Files that do not load | 4 | 2 |

The two different results are the same as before, and need `Vector` and `Matrix`. After these runs only the numbers of the README changed.

The new native tests cover the end of the input, lines that are too long, invalid text, closed streams, an input that comes late, and an output that nothing reads. `Streams`, `Buffers`, `Echo` and `Waiting` are compared with the output of Protos.

## 5. Benchmarks

Of the 19 native benchmarks, 16 stay between -6 % and +2 % of user time. The other three:

| | User time | Instructions | Cycles |
|---|---:|---:|---:|
| `Errors` | +12 % | -0.6 % | +9.9 % |
| `Construction` | +5 % | -0.3 % | +6.2 % |
| `Futures` | +5 % | +1.2 % | +0.2 % |

`Errors` and `Construction` do not run more instructions. The change in cycles depends on where the code is in memory, as these alignments of `llc` show:

| Option of `llc` | `Errors` | `Construction` |
|---|---:|---:|
| None | +9.4 % | +6.7 % |
| `-align-loops=32` | -0.1 % | +1.2 % |
| `-align-loops=64` | -6.3 % | +2.4 % |
| `-align-all-functions=6` | -1.4 % | -1.2 % |
| `-align-all-nofallthru-blocks=5` | -2.6 % | -5.0 % |

`Futures` checks at each change of Task whether the program uses the standard streams.

`tests/native/Echo.protos` copies 1,000,000 lines from the standard input to the standard output in 7.7 s as native code, and in 167.8 s directly in Protos. This is one run of each on one machine. The native copy was identical to its input; the other was not compared in this run.

## 6. Limits

- The writes that wait have no limit, so `IOCapacityExhausted` is missing.
- A factory derived from one of the readers or writers ends the program with a message.
- After a failure, later operations of a reader or writer fail with that same Error, as Protos does. The specification says that they fail, but not with which Error.

## 7. Maintained documentation

The README of `protos-in-protos` says what works and what is missing. The specification already defined this behavior, so it needs no change, and neither do the public API, guides, tutorials and examples of Protos.
