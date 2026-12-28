# D325 — Scalar values of a String and search for a set: decision packet

Non-normative decision packet for [D325 #1858](https://github.com/protoslang/protos/issues/1858), prepared 2026-12-28 under GITHUB010/GITHUB021. **The owner approved candidate C on 2026-12-28**; see the [ratification record](../../decisions/language/D325_C_TEXT_SCALAR_VALUES_RATIFIED_2026_12_28.md) for the exact contract. The packet was presented in the active interaction in Spanish; this is its English record.

Source revision: [`2cab0f18`](https://github.com/protoslang/protos/commit/2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d). Statements about Protos come from reading source and specification, except the [measurements](../../evidence/D325/D325_SCALAR_VALUES_MEASUREMENTS_2026_12_28.md), which the owner ran.

## 1. Decision

Should Protos offer the scalar values of a String as Integers, a search for the next element of a set, both, or neither? D324-F deferred both.

## 2. Findings

- **Scalar values have more consumers than the Issue lists.** `std:regex/regex` and `std:text/graphemes` also decode a whole String into an Array of Integers. The XML, source and logging libraries decode one scalar at a time.
- **Markdown gains little from scalar values alone.** Its `decode` also looks for LF, CR and NUL to build the lines, so a loop over the text remains.
- **The set consumers do not share a unit.** JSON, CSV, HTML and source search octets. Markdown and regex search an Array of scalars.
- **Markdown stops often.** With extensions, the scalars that interest `leafOrdinary` are about 14 apart. I235 found that a native range operation barely wins at 8 elements and clearly wins at 32.
- **A better loop does not replace the operation.** In graphemes it gained 6% on Native and lost 9% on the JVM, over 8 rounds.

## 3. Constraints

- Core `String` does not change (D157, D318-E). There is no public builder (D141).
- D324-F stays as ratified. The standard codecs stay in the runtime (PLAT082).
- Scalar indexing, immutability, and no implicit normalization, encoding or locale.
- New Java needs a verifiable precedent in another Truffle language and the least possible code.

## 4. Prior art

| System | Scalar values | Search for a set |
|---|---|---|
| [TruffleRuby](https://github.com/oracle/truffleruby/blob/master/src/main/java/org/truffleruby/core/string/StringNodes.java) | `codepoints` answers an Array | |
| [Pkl](https://github.com/apple/pkl/blob/main/pkl-core/src/main/java/org/pkl/core/stdlib/base/StringNodes.java) | `codePoints` answers a List | |
| [Lua](https://github.com/lua/lua/blob/master/lutf8lib.c) | `utf8.codepoint` answers several values | |
| [Erlang](https://github.com/erlang/otp/tree/master/lib/stdlib/src) | `unicode:characters_to_list` | `binary:match`, with patterns that can be compiled first |
| [Java](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/lang/CharSequence.java) | `codePoints()`, a stream | |
| [Swift](https://github.com/swiftlang/swift/blob/main/stdlib/public/core/StringUnicodeScalarView.swift) | `unicodeScalars`, a view | |
| [Go](https://github.com/golang/go/blob/master/src/bytes/bytes.go) | | `IndexAny` |
| [.NET](https://github.com/dotnet/runtime/blob/main/src/libraries/System.Private.CoreLib/src/System/SearchValues/SearchValues.cs) | | `SearchValues`, a prepared set |
| [Rust `memchr`](https://github.com/BurntSushi/memchr/blob/master/src/memchr.rs) | | Up to 3 octets |
| [Pharo](https://github.com/pharo-project/pharo/blob/HEAD/src/Collections-Strings/String.class.st) | | `findDelimiters:startingAt:` |

**Truffle precedents, read in their source:**

- **Scalar values:** `CodePointsNode` of TruffleRuby reads the String with a code point iterator into an `int[]` and creates an Array from it.
- **Set search:** `TruffleString.ByteIndexOfCodePointSetNode` requires a set that is constant during compilation. GraalPy and GraalJS use it for JSON with fixed sets. No precedent was found for a set that the program chooses.

## 5. Candidates and scores (1–5)

- **A.** No change.
- **B.** Better loops in the libraries, with no new operation.
- **C.** Scalar values as Integers, in `std:text`. **Selected.**
- **D.** Search for the next element of a set.
- **E.** C and D.

Rewriting `std:markdown` to work on octets is part of B, but was not recommended: it changes every position, and its gain is unknown.

The scores were set before the measurements, with high confidence in the precedents and low confidence in the runtime cost.

| Criterion | A | B | C | D | E | Main reason |
|---|--:|--:|--:|--:|--:|---|
| Correctness | 5 | 4 | 5 | 3 | 3 | D has to define a set and a unit |
| Protos alignment | 4 | 5 | 4 | 2 | 2 | B uses what exists |
| Pay for what you need | 5 | 4 | 3 | 2 | 1 | No measured need at that time |
| Grow as you need | 5 | 5 | 4 | 3 | 3 | C and D can be added later |
| Future options | 5 | 5 | 4 | 2 | 2 | D fixes the form of a set |
| Scalability | 2 | 3 | 4 | 4 | 5 | A keeps the loops |
| Simplicity | 4 | 3 | 4 | 2 | 2 | C is one function |
| Portability | 5 | 5 | 5 | 3 | 3 | D does not fit the Truffle node |
| Runtime cost | 2 | 3 | 4 | 3 | 4 | D depends on the distance between stops |
| Operability | 4 | 4 | 4 | 3 | 3 | C has simple errors |
| Reversibility | 5 | 5 | 3 | 2 | 2 | A public name is hard to withdraw |
| Evidence | 4 | 2 | 3 | 2 | 2 | B, C and D were not measured |
| **Total** | **50** | **48** | **47** | **31** | **32** | |

**The recommendation changed.** From these scores, A was proposed first. The owner asked to measure before deciding to do nothing. The measurements showed that decoding matters in graphemes and regex, and that B does not recover it in graphemes. C was then recommended. The scores are kept as they were.

**Red flags:** D and E are overengineered. A, B and C almost tie, so the measurements decide, not the total.

## 6. Incremental design

- **Smallest sufficient solution:** nothing is blocked today, so A is sufficient for function. C goes beyond it because of the measured cost in graphemes and the duplicated decoders.
- **Pay for what you need:** programs that do not import `std:text` pay nothing. A caller pays 8 bytes for each scalar, as the present decoders do.
- **Cost of deferral:** nothing would be redesigned. The private decoders would stay.
- **Complexity to regret:** a kind of set shaped by one parser. That is why D is not added.

## 7. Stress and failure

- **Very large texts:** the Array holds every scalar at once. A caller can work in parts with `Text.slice`. A lazy view could be added later without changing C.
- **Tasks, Actors, cancellation and distribution:** the operation is local and synchronous, with no shared state.
- **Other runtimes:** the contract depends on no host facility.
- **What would make us regret C:** a need for scalars without an Array. The escape path is that lazy view.

## 8. Consequences

- **Specification:** the `std:text` section of `VALUES_AND_COLLECTIONS.md`.
- **Java:** one more operation in the private facility that `std:text` already uses.
- **Libraries:** `std:text/graphemes` first, then `std:regex/regex`. Their contracts do not change.
- **Compatibility:** no existing program changes.

## 9. Strongest argument against C

It is a permanent public name that helps mainly two libraries today, and it saves at most about 14 ms for each 265 KB of text in warm graphemes. C is still preferred: its contract is minimal, its precedent is direct, and it can remove duplicated decoders.

## 10. Coverage

The sections of `VALUES_AND_COLLECTIONS.md` on String, Bytes, Array and encodings were read in full, and also section 15 of `TEXT_IO.md`. The rest of those documents was not read. D141 and D157 were checked through the invariant audit of D324-F.
