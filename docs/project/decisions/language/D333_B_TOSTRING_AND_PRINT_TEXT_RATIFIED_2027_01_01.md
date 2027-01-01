# D333-B — `toString()` and the text that `print` writes

**Status: RATIFIED — 2027-01-01.** Decision selected by the owner. The normative text and the implementation are pending in [I282 #2079](https://github.com/protoslang/protos/issues/2079).

- Issue: [D333 #2077](https://github.com/protoslang/protos/issues/2077).
- Comparison, candidates and scores: [evidence](../../evidence/D333/D333_TOSTRING_DIRECTION_AND_COMPARISON_2027_01_01.md).
- Protos revision: [`6bde5865`](https://github.com/protoslang/protos/tree/6bde58650f83042752af7cef7f3894bf7e319b45).
- **Amends** rule 7 of [D332-C](D332_C_NUMBER_TEXT_RATIFIED_2026_12_30.md), the text of Complex. That record stays as it was written.

## 1. Approval

All on 2027-01-01, in the active session. These are records made by the agent, not statements written by the owner on GitHub.

1. The owner asked that objects choose their text with a message, and approved the rules and the text of each family: "apruebo este nuevo camino" ("I approve this new path").
2. The owner accepted the rules for foreign values and for changes during the walk, and rejected `IdentityMap{...}` and `Bytes[1, 2]`, because they look like syntax.
3. The agent proposed the rule of section 2.3, new texts for those two, and the other open points. The owner answered: "apruebo todo, ratifica D333" ("I approve everything, ratify D333").

## 2. Contract

### 2.1 The message

1. `Object` supplies `toString()`, an ordinary message without arguments. Any object can replace it by ordinary delegation.
2. The default recognizes the genuine members of the families in section 2.4. It answers `<object>` for any other receiver. An object that only delegates to a family is not a member. The prototype of a family, such as `Complex`, is not a member either.
3. There is no implicit conversion. `+` and `concat` still require Strings.
4. `toString` is a name that a foreign member never satisfies, like `hash` and `==`. The text of a raw foreign value never runs foreign code.

### 2.2 `print`

1. `print(x)` writes a genuine String as it is. To any other value it sends `toString()` once, and writes the result.
2. The result must be a genuine String. Any other result signals an `Error`.
3. The text is complete before the write. If `toString` fails, the failure leaves `print` and nothing is written.
4. Authority, line end, encoding, order of writes and return value do not change.
5. The REPL and the report of an uncaught Error do not send `toString`. Their text keeps its own policy (D063).

### 2.3 Rule for the default texts

- A value that is only its content shows its content. A value with identity, state or authority shows only its family.
- **A text that looks like code uses the syntax of Protos. Any other text goes between `<` and `>`.** The notation of numbers is the exception.
- This is not a promise that the text can be read back as source. For example, `1/2` as a key needs parentheses in source.

### 2.4 Default texts

| Value | Text |
| --- | --- |
| `null`, `true`, `false` | `null`, `true`, `false` |
| String | itself |
| Integer, Float, Fraction | as in D332-C |
| Complex | section 2.5 |
| Array | `[1, "a"]`, empty `[]` |
| Map | `%{"a": 1; "b": 2}`, empty `%{}` |
| IdentityMap | `<identity-map "a": 1, "b": 2>`, empty `<identity-map>` |
| Bytes | `<bytes 01 02 ff>`: two lowercase hexadecimal digits for each byte; empty `<bytes>` |
| Vector | `Vector(1, 2)` |
| Matrix | `Matrix(2, 1, 5, 6)`: rows, columns and the values by rows |
| Path | `a/b`, the result of `format` of `std:io/paths`; the empty Path is `""`, a text without characters |
| Path that `format` rejects | `<path>` |
| Error | `<SlotNotFound>`, section 2.6 |
| Closure, Future | `<closure>`, `<future>` |
| ActorRef, GroupRef | `<actor-ref>`, `<group-ref>` |
| Send operation, to one Actor or to a Group | `<send-operation>`, `<group-send-operation>` |
| File, Filesystem | `<file>`, `<filesystem>` |
| TCP connection, TCP listener | `<tcp-connection>`, `<tcp-listener>` |
| Process, standard stream, Network | `<process>`, `<process-stream>`, `<network>` |
| Encoding, Environment | `<encoding>`, `<environment>` |
| Clock, Entropy, Resolver, external execution | `<clock>`, `<entropy>`, `<resolver>`, `<execution>` |
| Timing, HostPaths | `<timing>`, `<host-paths>` |
| Raw foreign value | `<foreign>` |
| Anything else | `<object>` |

No text shows the state of a Future, the path of a File, the variables of an Environment or any other protected fact.

### 2.5 Complex: amendment of D332-C

`numberText`, `toString` and `print` give the same text for every Number. For a Complex it is, in this order:

1. the D332-C text of the real part;
2. `-` if the imaginary part is negative or `-0.0`, and `+` otherwise, also for NaN;
3. the D332-C text of the magnitude of the imaginary part;
4. `*`, only if that magnitude is `Infinity` or `NaN`;
5. `i`.

| Value | Text |
| --- | --- |
| `Complex(0, 4)` | `0+4i` |
| `Complex(0.0, 4)` | `0.0+4i` |
| `Complex(1, -0.0)` | `1-0.0i` |
| `Complex(1 / 2, 2 / 3)` | `1/2+2/3i` |
| `Complex(0.0, 1.0 / 0.0)` | `0.0+Infinity*i` |
| `Complex(0.0, 0.0 / 0.0)` | `0.0+NaN*i` |

The identity law of D332-C is preserved: two Numbers have the same text if and only if they are `===`. The other rules of D332-C do not change.

### 2.6 Errors

If the receiver is a standard Error prototype, or delegates to one, the text is the name of the nearest one between `<` and `>`. The receiver itself is the first candidate. The standard prototypes are those in the table of [`ERRORS.md`](https://github.com/protoslang/protos/blob/6bde58650f83042752af7cef7f3894bf7e319b45/spec/semantics/ERRORS.md). They are found by identity in the delegation chain, without sending messages. An Error of the program that delegates directly to `Error` is `<Error>`.

### 2.7 Inside an Array, a Map or an IdentityMap

1. Elements, keys and values are written in the order of the collection.
2. A genuine String goes between double quotes, with these escapes: `\\`, `\"`, `\n`, `\r`, `\t`, `\b`, `\f`. Any other control character (U+0000 to U+001F, U+007F to U+009F) and the separators U+2028 and U+2029 are written `\u{HEX}`, in uppercase without leading zeros. Nothing else is escaped.
3. Any other value is sent `toString()`, and the result must be a String. That result gets no quotes and no escapes.
4. If a nested collection still has the standard `toString`, the same walk writes it. If the program replaced it, the walk sends the message.
5. A collection that the walk is already inside is `<cycle>`. The same collection twice, without a cycle, is written twice.
6. Each collection is copied when the walk enters it. Later changes do not affect the text.
7. There is no limit of levels or of elements.
8. A `toString` of the program that reaches itself again is an ordinary infinite recursion. The runtime does not guard against it.

## 3. Details the agent derived

The owner approved the rules, and these details follow from them. They were not shown one by one before the approval:

- **Map entries are separated by `;`.** The example that was approved had one entry. Comma is not valid between the entries of a Map literal, so the rule of section 2.3 requires `;`.
- The form of `\u{HEX}`, and U+2028 and U+2029 as line breaks.
- An Error prototype answers its own name. `ERRORS.md` says that each one is itself an ordinary Error object.
- A TCP acceptor, an external child and its exit status were not in the approved table. By rule 2 of section 2.1 they are `<object>`.

## 4. Earlier decisions

| Authority | Result |
| --- | --- |
| D332-C | Rule 7 is amended. In rule 8, `print` of a Number still gives the same text as `numberText` |
| [D063](../tooling/D063_CLI_DIAGNOSTIC_INSPECTION_GUEST_STACK.md), inspection in the CLI | Preserved. It said that a protocol for programs needs its own decision; this is it, for program output only |
| D141 and D150, strict composition and no interpolation | Preserved |
| D109, TOML; JSON and Logging | Preserved, byte for byte |
| `IO_CORE.md`, which excludes `print` and the text of objects | Changed: the specification now owns this text |
| Foreign Values, names that a foreign member never satisfies | Extended with `toString` |

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## 5. Rejected

- `print` decides the text alone: objects could not choose it.
- Two messages, as `str` and `repr` in Python: the walk already adds the quotes.
- An optional slot that only `print` looks for: a program could not ask for the same text.
- No definition: each implementation could print something different.
- `IdentityMap{...}` and `Bytes[1, 2]`: they look like syntax that does not exist.

The strongest argument against the decision is that `print` can now fail, wait or not finish. Only an object that replaces `toString` can cause this, and the REPL never runs it.

## 6. Implementation

[I282 #2079](https://github.com/protoslang/protos/issues/2079) owns the normative text, the code, the tests, the public API documentation, the guide, the tutorials and the examples. There is no separate Issue for the specification.

Deferred: format options, a second message for inspection, a version that writes to a TextWriter, and the use of `toString` by libraries.
