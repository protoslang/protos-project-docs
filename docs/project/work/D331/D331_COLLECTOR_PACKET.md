# D331 — A public collector to build Arrays of unknown size: decision packet

Historical, non-normative comparison for [D331 #2004](https://github.com/protoslang/protos/issues/2004), 2026-12-29. Candidate D was [ratified](../../decisions/language/D331_D_STD_COLLECTIONS_COLLECTOR_RATIFIED_2026_12_29.md). It follows the [first checkpoint](https://github.com/protoslang/protos/issues/2004#issuecomment-8194364280) of the Issue, and was read at [`3d01b2e1`](https://github.com/protoslang/protos/commit/3d01b2e190da71f4551563e9d4817b0a26229bc8).

## Corrections to the previous evidence

- **There are more private collectors than five.** Also `toml/toml/internal/Builders.protos`, `xml/xml/internal/Builders.protos`, the list in `i18n/internal/Templates.protos`, `protos/tools/test/ArrayAccumulator.protos`, and the same technique inside `SuiteGraph.protos` and `Manifest.protos`. With PERF108, twelve. Three techniques: doubling, chunks of 64, and merges by level (`O(n log n)`).
- **A public linear way exists**, but by hand: a doubled buffer, or a `Map` with Integer keys. What is missing is an API.
- **AUD023 ([#1087](https://github.com/protoslang/protos/issues/1087)), approved by the owner, applies** and was not cited. It keeps `add` without a universal meaning, and records the state rules of each family.
- **A public API is quadratic today**: `events` of `std:logging/memory_sink` are kept with `Array(...retained, event)`, without a limit of capacity.
- The lexical facade of the first checkpoint **ignores `freeze()`**. `Array`, `Bytes`, `Map`, the Sets and `Vector` reject writes when frozen. `std:observable` does not, and its specification says so; it is not a collection.

## Invariants

Kept: Core Arrays have a fixed size (D213, AUD009-B9, AUD023); the functions of D213 do not change; no hierarchy, iterator, syntax, native support or new transfer rule. Reopened and replaced with this approval: only "no public builder" of D213. AUD023 is kept: `add` has no universal meaning, and the difference with `Bytes` when closed is explicit.

## Prior art

| System | Design | What it gives |
|---|---|---|
| [Self](https://handbook.selflanguage.org/2024.1/collections.html) | `collector`: "a collection under construction", "not itself a collection", converted with `asVector` | Name and role, in the closest prototype language. Its `&` is for small collections |
| [Pharo `OrderedCollection`](https://github.com/pharo-project/pharo/blob/Pharo13/src/Collections-Sequenceable/OrderedCollection.class.st) | Array of fixed size plus a growable object; `add:` answers the element; `at:put:` cannot append; `asArray` is a copy | Same split as Protos, and the same contracts as `Bytes.add` and `atPut` |
| [Kotlin `buildList`](https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.collections/build-list.html) | The collector is valid only inside a block | No later lifecycle, but no use across calls |
| [Java `ArrayList`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html) | Growable list, independent `toArray()` | Reusable, private capacity |
| [Rust `Vec`](https://doc.rust-lang.org/std/vec/struct.Vec.html), [.NET `ImmutableArray.Builder`](https://learn.microsoft.com/en-us/dotnet/api/system.collections.immutable.immutablearray-1.builder?view=net-10.0) | Hand over the storage without a copy | Needs ownership, or an exact capacity; Protos has neither |
| [Erlang](https://www.erlang.org/docs/28/system/listhandling.html) | Prepend and reverse | No indexed writes |

Io, Lua and JavaScript have one growable sequence, so the question does not arise there.

## Candidates

- **A.** No public collector.
- **B.** Functions over a data record, as `std:collections/set`: `Collectors.add(c, value)`.
- **C.** Lexical facade in `std:collections/array`, with six operations (first checkpoint).
- **D.** Ordinary object with its state in its own slots and shared operations, in its own module, with three operations.
- **E.** Scoped block, as Kotlin: `Arrays.build((add) => { ... })`.

Rejected before scoring: growable Core Array and native support (out of scope); one-shot `finish` (most private ones are used again, and there is no storage to hand over); a full list with insertion, removal and sorting (no consumer).

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| Correctness, invariants | 5 H | 4 M | 3 H: `freeze()` has no effect | 4 H: `freeze()` works, `close()` does not stop `add` | 4 M: use after the block must be defined |
| Protos alignment | 3 H | 3 H: functions instead of messages | 3 H | 5 H: ordinary prototype and slots | 4 M |
| Present need | 2 H: twelve copies | 4 H | 4 H: `clear` has one consumer | 5 H: each operation is necessary | 2 H: not for collectors kept between calls |
| Incremental growth | 4 H | 4 H | 4 H | 5 H: operations are added | 3 M |
| Future options | 5 H | 4 M | 3 M | 4 M | 4 M |
| Scalability | 2 H | 4 H | 4 H | 4 H | 4 H |
| Conceptual simplicity | 3 H | 3 H | 3 H | 4 H | 4 H |
| Portability | 5 H | 5 H | 5 H | 5 H | 5 H |
| Runtime cost | 2 H | 3 L | 5 M: fastest measured | 3 M: 1.2 to 4.7 times C | 4 L |
| Failure, operability | 2 H | 3 M: accepts any record | 4 M | 4 M: slots are visible | 3 M |
| Deferral, migration | 3 H | 3 M | 3 M: state model is hard to change | 4 M | 4 M: can be added on D |
| Evidence, risk | 5 H | 4 H: Sets, CSV | 4 H: four private ones | 4 H: `std:observable`, Pharo | 3 M |

Runtime cost was measured only for C and D. Red flags: A and E are too small for the known consumers; C has an operation without enough evidence. Totals do not decide.

## Recommendation: D

```js
Collector: import("std:collections/collector")

lines: Collector()
lines.add("a")          // answers "a"
lines.size()            // 1
result: lines.toArray() // fresh open Array; the collector can still be used
```

| Operation | Contract |
|---|---|
| `Collector()` | A fresh, empty, open collector |
| `add(value)` | Adds exactly one element, also `null` or an Array, and answers it |
| `size()` | The number of elements |
| `toArray()` | A fresh open base Array, in order, with the same elements; the collector does not change |

- **State.** Frozen: `add` signals an `Error` and nothing changes; `size` and `toArray` work. Closed: `add` still works, because closing fixes the slots and not their values. `Bytes` and `Map` reject growth when closed; Protos has no public way to ask for that state. This difference must be accepted explicitly.
- **Slots.** Visible to reflection; to change them is outside the contract, as in `std:observable`.
- **Descendants.** An object that delegates to a collector without its own state signals on writes and reads.
- **Transfer.** No new rule. To another Actor: `NonTransferableValue`, because its operations are Closures. In isolated parallel work, the ordinary projection applies and no result is promised. The Array of `toArray()` crosses if its elements do.
- **Cost.** `n` additions copy `O(n)` in total; one addition can copy everything. `toArray()` copies `O(n)`. Capacity and growth are not public. Elements that were replaced can stay referenced while the collector exists.

**Why its own module.** The Sets and Range have one each; the source parser would not load the Array algorithms. `Arrays.Collector()` would be a message to `Arrays`, not a construction (`MODULES.md`).

**Why it is not a list.** It has no indexed access: a collector is written, and the Array is read, changed and searched. The consumers do not need more. In PERF108, `functionText` replaces lines when the function is complete, so it can do it in the Array; only `compileWhile` replaces before, and it can note the change for the end, as the compiler already does with `function.calls`. The source library reads by index after the collection ends, except `items.last()` in `ParserEngine.protos`, where a variable can keep the last element.

**Strongest argument against.** These consumers need small changes instead of a direct replacement, and `toArray()` before a change copies once more. `close()` also differs from `Bytes`.

## Incremental design

- **Smallest sufficient:** `add` and `toArray`. `size` is also needed while collecting: PERF108 numbers its functions, sites and lists with it.
- **Left out, and can be added without a break:** `clear` (only CSV, and it depends on a measurement), `at`, `atPut`, `last`, `each`, `addAll`, capacity, removal, and E.
- **Hard to change later:** name, module, reuse after `toArray`, the answer of `add`, and `freeze()`. These need the decision now.
- **If omitted now:** no semantics are lost; each program keeps its copy, and each copy is migrated later.
- **Regret case:** a need to send a half-built collector to an Actor. Escape: send `toArray()` and build again, or a separate decision.
- **Stress:** many small collectors cost 1.2 to 1.7 times C ([measured](../../evidence/D331/D331_COLLECTOR_STATE_MEASUREMENTS_2026_12_29.md)); very large ones have a pause at each growth; Tasks of one Actor cannot interrupt an operation, since none suspends; an Error or cancellation between operations leaves a valid collector; no host mechanism is involved.

## Migration

1. Direct: `std:text`, `memory_sink`, `ArrayAccumulator` and its two copies. With the small changes above: the source `ArrayBuilder` (`sized` stays) and PERF108.
2. With an adapter: `cli`, which rejects use after `finish`.
3. Only if measurements allow: CSV, Markdown, TOML, XML and i18n. PERF090 is a warning: doubling improved first parses and made one warm parse 14% slower.

Specification: a section in `VALUES_AND_COLLECTIONS.md`. Documentation: guide 05, and the examples that build with `Arrays.append` in a loop.

## Measurement

The owner measured C and D twice on 2026-12-29: [results](../../evidence/D331/D331_COLLECTOR_STATE_MEASUREMENTS_2026_12_29.md). D took 1.2 to 4.7 times as long as C, about 0.13 µs more for each element in long lists. Only C accepted `add` after `freeze()`.

D is still recommended: `freeze()` is a public contract that is hard to change later, and the cost of a slot can improve without changing it. A hot consumer, such as the source parser, can keep its private collector if the change makes it slower.
