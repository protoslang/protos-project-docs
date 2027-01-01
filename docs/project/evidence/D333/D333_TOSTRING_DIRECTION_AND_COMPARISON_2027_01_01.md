# D333 — Text of objects with `toString()`: approved direction and comparison

**Status: direction approved by the owner on 2027-01-01. D333 is not ratified.** The default texts in section 4 are still open, and there is no normative text or implementation.

_Addendum 2027-01-01:_ the open texts were decided and D333 was [ratified](../../decisions/language/D333_B_TOSTRING_AND_PRINT_TEXT_RATIFIED_2027_01_01.md) later the same day. This document keeps the state before the ratification.

- Issue: [D333 #2077](https://github.com/protoslang/protos/issues/2077).
- Protos revision: [`6bde5865`](https://github.com/protoslang/protos/tree/6bde58650f83042752af7cef7f3894bf7e319b45).
- Method: reading of the specification, the sources and the tests. No program, build or test was run.

## 1. The decision and why it is needed

No normative text says what `print` writes for a value that is neither a String nor a Number. [`ProtosValueRenderer`](https://github.com/protoslang/protos/blob/6bde58650f83042752af7cef7f3894bf7e319b45/src/main/java/com/protoslang/protos/cli/ProtosValueRenderer.java) chooses it:

- An object of the program is always `<object>`. It cannot choose its text.
- The difference between `<object>` and `<value>` is whether the Java class extends `ProtosObjectValue`. A File is `<object>` and a Path is `<value>`. Another implementation cannot derive this from the specification.

The native backend of Protos in Protos needs a defined text, because its tests compare what both implementations print.

## 2. What the owner approved

The owner first asked that objects choose their text with a message. After seeing the rules below, the owner wrote on 2027-01-01: "apruebo este nuevo camino" ("I approve this new path"). The same message sets that an earlier decision is not rewritten: **a new D amends it.** This is a record made by the agent, not a statement written by the owner on GitHub.

1. `print(x)` writes a String as it is. To any other value it sends `toString()` once and writes the result.
2. `Object` supplies the default `toString`. It recognizes the standard families, and answers `<object>` for the rest. A prototype such as `Complex` is not a member of its family, so its text is `<object>` and not an Error.
3. Arrays and Maps send `toString()` to their elements. Only genuine Strings get quotes. There is one message, not a pair.
4. The result must be a String. Any other result is an `Error`, as with an `==` that does not return a Boolean.
5. The text is complete before it is written. If `toString` fails, the Error leaves `print` and nothing is written.
6. There is no implicit conversion. `"a" + 1` is still an Error.
7. The REPL and the report of an uncaught Error do not send `toString`.
8. A cycle through Arrays and Maps is `<cycle>`. A `toString` of the program that reaches itself again is an ordinary infinite recursion, and the runtime does not guard against it.

```js
point: {
    x: 3
    y: 4
    toString: () => "(" + x.toString() + ", " + y.toString() + ")"
}

print(point)            // (3, 4)
print([point, "a"])     // [(3, 4), "a"]
```

### Text of the standard families

| Value | Text |
| --- | --- |
| `null`, `true`, `false` | `null`, `true`, `false` |
| Integer, Float, Fraction | as in D332 |
| Complex | `0+4i`, see below |
| Vector | `Vector(1, 2)` |
| Matrix | `Matrix(2, 1, 5, 6)`: rows, columns and values |
| Path | `a/b` |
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

The rule behind the table: a value that is only its content shows its content. A value with identity, state or authority shows only its family, never the state of a Future, the path of a File or the variables of an Environment.

### Amendment of D332: the text of Complex

[D332-C](../../decisions/language/D332_C_NUMBER_TEXT_RATIFIED_2026_12_30.md) selected `Complex(0, 4)`. D333 amends only its rule 7 when it is ratified; until then D332 applies unchanged. `numberText`, `toString` and `print` give the same text for every Number.

The text is the real part, the sign of the imaginary part, its magnitude and `i`. If the magnitude is `Infinity` or `NaN`, `*` goes before `i`. NaN has the sign `+`. Each part keeps its D332 text, so an exact `0` and `0.0` stay different.

| Value | Text |
| --- | --- |
| `Complex(0, 4)` | `0+4i` |
| `Complex(0.0, 4)` | `0.0+4i` |
| `Complex(1, -0.0)` | `1-0.0i` |
| `Complex(1 / 2, 2 / 3)` | `1/2+2/3i` |
| `Complex(0.0, 1.0 / 0.0)` | `0.0+Infinity*i` |
| `Complex(0.0, 0.0 / 0.0)` | `0.0+NaN*i` |

The identity law of D332 still holds: two Numbers have the same text if and only if they are `===`. The last `+` or `-` that does not follow an `E` separates the parts, and each part has a unique text. No other Number ends in `i`.

The REPL keeps `Complex(0, 4)`.

## 3. Consequences found after the approval

These follow from the approved rules or protect them. They were not presented one by one, so the owner must confirm them with the final contract.

- **Foreign values.** [Foreign Values, "Member read"](https://github.com/protoslang/protos/blob/6bde58650f83042752af7cef7f3894bf7e319b45/spec/semantics/VALUES_AND_COLLECTIONS.md#member-read) lists names that a foreign member never satisfies, such as `hash` and `==`. `toString` must join them. Otherwise `print` would run Java or Python code.
- **Nested collections.** If a nested Array or Map still has the standard `toString`, the same walk writes it. This is how the walk finds a cycle. If the program replaced it, the walk sends the message.
- **Changes during the walk.** A `toString` can change the collection that is being written. Each collection is copied when the walk enters it, as the present code does.
- **Receivers that only delegate.** An object that delegates to Path is not a Path. Its default text is `<object>`.
- **`Object.slotNames()`** gains the name `toString`. Local slots of other objects do not change, so the tests that require `hasSlot("toString") === false` in styled text are not affected.

## 4. Still open

| Question | Present text or options |
| --- | --- |
| Map | `{k: v}` today; the literal is `%{k: v}` |
| IdentityMap | `IdentityMap{k: v}` today |
| Ordinary object | `<object>`, or its slots |
| Error | `<object>` today; the nearest standard prototype, such as `<SlotNotFound>`, is possible |
| Bytes | `<object>` today; the REPL shows `Bytes[1, 2]` |
| String inside a collection | quotes and backslashes are escaped today; line breaks and control characters are not |
| Limit of levels | `...` after 8 levels today |
| Path that `std:io/paths` cannot format | a component with `/`, `\`, `:` or NUL; also the empty Path, whose text is `""` |

## 5. Constraints and earlier decisions

| Authority | Effect |
| --- | --- |
| D332-C, text of Numbers | Amended only for Complex, as above |
| [D063](../../decisions/tooling/D063_CLI_DIAGNOSTIC_INSPECTION_GUEST_STACK.md), inspection in the CLI | Preserved. The inspector stays separate and runs no code of the program |
| D141, strict String composition | Preserved. `+` and `concat` still require Strings |
| D150, no interpolation | Preserved |
| `IO_CORE.md`, which leaves `print` and the text of objects outside | Changed: the text gets an owner in the specification. Authority, line end, encoding and order of writes do not change |
| D333 as first written | Extended. It had left a conversion method out of scope, and asked if `print` still calls no code of the program. Now it does |

D063 rejected a protocol that programs can change for the inspector, and said that one needs its own decision. D333 is that decision, for program output only.

## 6. Comparison

Checked in the linked sources.

| System | Message | In a collection | Cycle | Complex |
| --- | --- | --- | --- | --- |
| Python 3.13 | [`__str__`, or `__repr__` if absent](https://docs.python.org/3/reference/datamodel.html); a result that is not a string is [an error](https://github.com/python/cpython/blob/v3.13.0/Objects/object.c#L750) | [`repr` of each element](https://github.com/python/cpython/blob/v3.13.0/Objects/listobject.c#L591) | `[...]`, with state that outlives the call | [`4j`, `(1+4j)`](https://github.com/python/cpython/blob/v3.13.0/Objects/complexobject.c) |
| Ruby 3.4 | `to_s` and `inspect` | [`inspect` of each element](https://github.com/ruby/ruby/blob/v3_4_1/array.c#L2976) | `[...]` | [`0+4i`](https://docs.ruby-lang.org/en/3.3/Complex.html), and [`*i`](https://github.com/ruby/ruby/blob/v3_4_1/complex.c) after a part that does not end in a digit |
| Java 25 | `toString` | `toString` of each element | [only a collection directly inside itself](https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/share/classes/java/util/AbstractCollection.java#L459) | none |
| Go 1.24 | [`String`](https://pkg.go.dev/fmt) | `String` of each element | none: the documentation warns of infinite recursion | [`(0+4i)`](https://github.com/golang/go/blob/go1.24.0/src/fmt/print.go#L467) |
| Julia 1.11 | [`show`](https://docs.julialang.org/en/v1/manual/types/) | `show` of each element | not checked | [`0 + 4im`](https://github.com/JuliaLang/julia/blob/v1.11.0/base/complex.jl), and `*im` if it is not finite |
| Lua 5.4 | [`__tostring`](https://www.lua.org/manual/5.4/manual.html), which must [return a string](https://www.lua.org/source/5.4/lauxlib.c.html) | tables are not walked | not applicable | none |
| JavaScript | `toString` | [`join` of the elements](https://developer.mozilla.org/docs/Web/JavaScript/Reference/Global_Objects/Array/toString) | the repeated element is left empty | none |
| Node.js 22 | [`util.inspect.custom`](https://github.com/nodejs/node/blob/v22.12.0/doc/api/util.md), separate from `toString` | its own walk | `[Circular *1]` | none |

What they contribute:

- Every one of them lets a program choose the text of its own values. None keeps it closed.
- Python and Ruby need two messages because a String inside a list needs quotes. Protos gets the quotes from the walk, so one message is enough. The cost is that an object cannot have one text alone and another one inside an Array.
- Lua and Python reject a result that is not a string. Protos follows them.
- Ruby, Go, Julia and Python write a Complex as a sum. None of them writes a constructor call.

Smalltalk (`printString`, `displayString`) was searched only in mailing lists. Self and Io were not checked.

## 7. Candidates

- **A. `print` decides.** The present design, with the texts defined.
- **B. `toString()` in `Object`.** The approved direction.
- **C. Two messages,** one to read and one to inspect.
- **D. An optional slot that only `print` looks for,** without a default in `Object`.
- **E. Define nothing.**

Scores from 1 to 5. Confidence is high unless marked M (medium).

| Dimension | A | B | C | D | E | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| Correctness | 4 | 4 | 4 | 3 | 1 | E leaves implementations free to differ; D gives `print` a text that a program cannot ask for |
| Protos alignment | 2 | 5 | 3 | 2 | 1 | B is an ordinary inherited message, like `==` and `hash`; A and D make `print` special |
| Present need | 3 | 4 | 2 | 3 | 1 | The owner needs own texts; nobody asked for a second message |
| Incremental growth | 3 | 5 | 4 | 3 | 3 | B accepts a second message later |
| Future options | 3 | 4 | 3 | 3 | 4 | B takes one name in `Object` |
| Scalability | 4 | 4 M | 4 M | 4 M | 4 | The text of a large collection is built in memory in all of them |
| Conceptual simplicity | 4 | 4 | 2 | 3 | 3 | C makes each author choose between two messages |
| Portability | 4 | 4 | 4 | 4 | 1 | E depends on each host |
| Runtime cost | 5 | 4 M | 4 M | 4 M | 5 | B adds one lookup and call per value |
| Failure | 5 | 3 | 3 | 3 | 3 | Code of the program can fail or not finish |
| Cost of deferral | 2 | 4 | 3 | 3 | 1 | Adding B after A changes the output of objects that already define the name |
| Evidence | 4 | 5 | 5 | 4 | 3 | B and C are the common designs |

The choice does not depend on the sum. A fails the requirement of the owner, E fails portability, and D makes a program unable to build the same text that `print` writes. C pays now for a second message whose main use, the quotes, the walk already solves.

## 8. Required questions

- **Smallest sufficient solution.** One message in `Object` and its use in `print`. The default texts are needed in any case, for portability.
- **Can it be added later?** Yes, but the output of each object that already has a slot `toString` would change. Three definitions exist today, all in tests: they check that other operations do not call it.
- **What would be rewritten later?** The text of `print`, its tests, and the same part of Protos in Protos.
- **What would we regret building too early?** A second message, format options, or a guard of cycles kept by each Task.
- **What future need would make us regret B?** A debugger or log that needs a text that never runs code of the program. Escape: the inspector of D063 already does this.
- **Another one:** very large values, where one String is too costly. Escape: a later message that writes to a TextWriter, with `toString` built on it.
- **Tasks, Actors and Processes.** `toString` is an ordinary call in the current Task. It adds no shared state. A reference to an Actor answers locally and sends no message to the Actor.
- **Cancellation and failure.** Ordinary rules. Since the text is complete before the write, no partial line appears.

## 9. Strongest argument against

`print` is used to find errors, and now it can itself fail, wait or never finish, because it runs code of the program. Today it cannot. Two things limit this: only an object that defines `toString` runs code, and the REPL never does.

## 10. Who depends on the present text

- `ProtosCliTest` and `ProtosNumberTextCliTest`: text of collections, `<object>`, `<cycle>` and `Complex(...)`.
- `NumberTextTest.protos` and `number-text-vectors.tsv`: text of Complex.
- `docs/guide/library/text.md`, the tutorial `18-application-libraries/08-text-operations.protos` and the example `basics/number-text.protos`: each shows `Complex(1/2, -0.0)`.
- Protos in Protos: its text of Complex, recorded in [I266](../I266/I266_PROTOS_IN_PROTOS_NATIVE_NUMBERS_2026_12_30.md).

This list is not complete. The implementation must search again.

## 11. Next steps

1. The owner decides section 4 and confirms section 3.
2. D333 is ratified with the exact contract, as an amendment of D332-C.
3. One I-family Issue does the normative text, the implementation, the tests, the public API documentation, the guide, the tutorials and the examples. It is not created before the ratification.
