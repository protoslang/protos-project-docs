# D324 — Bulk operations on ranges of text and Bytes: decision packet

Non-normative decision packet for [D324 #1852](https://github.com/protoslang/protos/issues/1852), prepared 2026-12-27 under GITHUB010/GITHUB021. **The owner approved candidate F on 2026-12-27**; see the [ratification record](../../decisions/language/D324_F_BYTE_AND_TEXT_RANGES_RATIFIED_2026_12_27.md) for the exact contract. The packet was presented in the active interaction in Spanish; this is its English record.

Source revision: [`bc674fed`](https://github.com/protoslang/protos/commit/bc674fedb1c51ec39d0f04729a8dc064bb412ee5). Statements about Protos come from reading source and specification, except the [measurements](../../evidence/D324/D324_RANGE_MEASUREMENTS_2026_12_27.md), which the owner ran.

## 1. Decision

Should Protos offer operations that work on a whole range of a String or of Bytes at once? If so, which ones, and where?

## 2. Findings

- **Extracting a range of a String is already decided.** It is `Text.slice` (D318-E). A new `String` message would duplicate it and reopen that decision. What is missing is speed: today it reads each scalar as a String and joins them.
- **Copying octets by hand is widespread.** About 25 files in 17 library areas of `protos/lib` have such a loop: http, cli, csv, files, paths, commands, logging, regex, toml, uri, jwt, sqlite, html, markdown, source, xml and clipboard. The JSON parser also copies ordinary octets while it scans.
- **There are two systems of positions.** Those libraries use octets; `std:markdown` uses scalars. An operation on Bytes therefore does not remove its `leafAppend` loop, while a fast `Text.slice` can.
- **Reading whole files could improve without this decision.** Each chunk can be decoded as Latin1, joined with `concat` and encoded again. `std:http` already copies octets with that round trip. It costs more temporary memory.
- **Markdown gains little.** Of its three loops, which made 47% of the counted executions, only `leafAppend` (17.8%) is addressed. Those are counts, not time.

## 3. Constraints

- Core `String` does not change (D157, D318-E), and there is no public builder (D141).
- No byte regions or reservations (D161). The standard codecs stay in the runtime (PLAT082).
- D318 required a measurement before moving work of `std:text` to Java.
- A native method without a declared signature admits no named arguments, so the new message takes three positional ones.

## 4. Prior art

| System | Operation | Contribution |
|---|---|---|
| [Java](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/io/ByteArrayOutputStream.java) | `write(b, off, len)` | One operation appends a range |
| [Go](https://github.com/golang/go/blob/9affd0ffedd88def8409d99a04ac54a53fec1dc1/src/bytes/buffer.go) | `Buffer.Write` | Appends a slice, a view that Protos does not have |
| [Rust](https://github.com/rust-lang/rust/blob/3abb83799b03e46a3118eab6902110cf31d651f3/library/alloc/src/vec/mod.rs) | `extend_from_slice`, `extend_from_within` | Separate operation to append a range of the same vector |
| [JavaScript](https://github.com/oracle/graaljs/blob/86e6ac75253305216b40b1b2664443447bd5e1fe/graal-js/src/com.oracle.truffle.js/src/com/oracle/truffle/js/builtins/TypedArrayPrototypeBuiltins.java) | `TypedArray.set` | With overlap, it acts as if the source were copied first |
| [Pharo](https://github.com/pharo-project/pharo/blob/62d432c7705c41cf9fa0681a9a0285fc71d1f6c8/src/Collections-Sequenceable/SequenceableCollection.class.st) | `copyFrom:to:`, `replaceFrom:to:with:startingAt:` | Copy and replace as messages |
| [Erlang](https://github.com/erlang/otp/blob/master/lib/stdlib/src/binary.erl) | `binary:part` | Range of an immutable value |
| [Lua](https://github.com/lua/lua/blob/master/ltablib.c) | `table.move` | Moves a range between tables |

**Truffle precedents, read in their source:**

- **`addRange`:** `IAddNode.extendWithBuffer` in [ByteArrayBuiltins](https://github.com/oracle/graalpython/blob/33c1fda5b0685ded88c42c76b16e59faeebc1181/graalpython/com.oracle.graal.python/src/com/oracle/graal/python/builtins/objects/bytes/ByteArrayBuiltins.java) of GraalPy. It checks that the receiver can be resized, ensures capacity, copies the range and answers the receiver.
- **Text ranges:** [StringBuiltins](https://github.com/oracle/graalpython/blob/33c1fda5b0685ded88c42c76b16e59faeebc1181/graalpython/com.oracle.graal.python/src/com/oracle/graal/python/builtins/objects/str/StringBuiltins.java) of GraalPy extracts ranges with `TruffleString.SubstringNode`, for example in `partition`. [StringNodes](https://github.com/apple/pkl/blob/7aa945e20a804a9462a28903fbe3b31882b79fa3/pkl-core/src/main/java/org/pkl/core/stdlib/base/StringNodes.java) of Pkl has `substring` by code points. `String.at` of Protos already uses the same node, with length 1.

## 5. Candidates and scores (1–5)

- **A.** No change.
- **B.** No new contract: fast extraction in `std:text`, and Latin1 round trips where they serve.
- **C.** Only `Bytes.addRange`.
- **F.** `Bytes.addRange` and fast extraction in `std:text`. **Selected.**
- **G.** F, plus scalar values as Integers and search for a set.

Discarded without scoring: new messages on `String`, which D318-E already answered, and `add` accepting a Bytes, which would mix two operations. Separate copy and append messages are unnecessary, because appending to an empty Bytes copies.

Confidence is high for precedents and medium for the rest. The scores were set before the measurements, when the confidence in the runtime cost was low.

| Criterion | A | B | C | F | G | Main reason |
|---|--:|--:|--:|--:|--:|---|
| Correctness | 3 | 4 | 5 | 5 | 4 | One tested contract replaces about 25 copies |
| Protos alignment | 3 | 4 | 4 | 4 | 2 | G is a collection of features |
| Pay for what you need | 3 | 4 | 4 | 4 | 2 | G covers uses that nobody measured |
| Grow as you need | 4 | 4 | 5 | 5 | 3 | C and F admit additions |
| Future options | 5 | 5 | 4 | 4 | 3 | Every public name is a commitment |
| Scalability | 2 | 3 | 4 | 5 | 5 | A runs a loop body for every element |
| Simplicity | 3 | 3 | 4 | 4 | 2 | Latin1 hides the intention in B |
| Portability | 5 | 4 | 5 | 4 | 4 | Fast extraction needs a private facility |
| Runtime cost | 1 | 3 | 3 | 4 | 5 | Native copies avoid interpreted loops |
| Operability | 3 | 3 | 4 | 4 | 4 | Uniform errors |
| Reversibility | 5 | 5 | 3 | 3 | 2 | A public message is hard to withdraw |
| Evidence | 3 | 3 | 4 | 4 | 2 | Direct precedents |
| **Total** | **40** | **45** | **49** | **50** | **38** | |

**Red flags:** G is overengineered. C and F almost tie; the measured cost of `Text.slice` decides between them, not the total.

## 6. Incremental design

- **Smallest sufficient solution:** B covers the two loops with measured counts, `leafAppend` and whole-file reads. `addRange` goes beyond it because of the duplicated copies, and because it needs no detour through a String.
- **Pay for what you need:** programs that do not use it carry one more slot on the Bytes prototype.
- **Cost of deferral:** nothing would be redesigned. The private copies would stay.
- **Complexity to regret:** a search for sets or a scalar conversion shaped by one parser.

## 7. Stress and failure

- **Very large buffers:** copying can dominate. The escape path is to add views later; `addRange` does not change.
- **Appending a Bytes to itself:** defined by the contents at the start, so it always ends.
- **Tasks, Actors, cancellation and distribution:** the operation is local and synchronous. It adds no lock and no shared state.
- **Retention:** a short slice must not keep a large document in memory, so the text is copied.
- **Other runtimes:** the contract depends on no host facility.

## 8. Consequences

- **Specification:** the Bytes sections of `VALUES_AND_COLLECTIONS.md`; the operation list in `spec/io/BYTE_IO.md`; the informative `ABSTRACT_RUNTIME.md`.
- **Java:** one copy method and its message, and a private facility for `std:text`. The test that fixes the Bytes selectors changes.
- **Libraries:** the private loops can use `addRange` without changing their contracts.

## 9. Strongest argument against F

B covers both loops with measured counts and adds no public name. `addRange` rests mostly on the duplicated code. F is still preferred: the copies are many, and an explicit operation is clearer than a round trip through Latin1.
