# D331-D — A public collector in `std:collections/collector`

Owner-selected and ratified design, 2026-12-29. Durable non-normative decision record. The normative text and the implementation belong to [I263 #2016](https://github.com/protoslang/protos/issues/2016).

- Owning decision: [D331 #2004](https://github.com/protoslang/protos/issues/2004).
- Comparison: [decision packet](../../work/D331/D331_COLLECTOR_PACKET.md), candidate D.
- Measurements: [evidence](../../evidence/D331/D331_COLLECTOR_STATE_MEASUREMENTS_2026_12_29.md).
- Product baseline of the decision: [`3d01b2e1`](https://github.com/protoslang/protos/commit/3d01b2e190da71f4551563e9d4817b0a26229bc8).
- Normative owner: `spec/semantics/VALUES_AND_COLLECTIONS.md`.

## Approval

The candidate, its measurements and the five points below were presented in the active interaction of 2026-12-29. The owner was asked to approve that exact version, including the third point, and answered "SI". This is agent-recorded approval provenance, not an owner-authored comment.

1. Its own module, `std:collections/collector`, with only `add`, `size` and `toArray`.
2. When it is frozen, `add` signals an `Error` and changes nothing. `size` and `toArray` still work.
3. When it is closed with `close()`, it **still accepts** `add`, unlike `Bytes` and `Map`.
4. It cannot be sent to another Actor. Its Array can, if its elements can. Nothing new is promised in isolated parallel work.
5. D213 is reopened only in "no public builder". Arrays keep their fixed size.

## Selected contract

```protos
Collector: import("std:collections/collector")

lines: Collector()
lines.add("a")            // "a"
lines.size()              // 1
result: lines.toArray()   // ["a"]
```

| Operation | Contract |
|---|---|
| `Collector()` | Answers a fresh, empty, open collector |
| `add(value)` | Adds exactly one element at the end, also `null` or an Array, and answers it |
| `size()` | Answers the number of elements |
| `toArray()` | Answers a fresh open standard Array with the same elements, in order. The collector does not change and can still be used |

- **State.** It is in slots of the collector. Reflection can see them, but to change them is outside the contract, as in `std:observable`.
- **Descendants.** An object that delegates to a collector and has no state of its own signals an `Error` in the three operations.
- **Transfer.** The ordinary rules apply. Another Actor rejects a collector with `NonTransferableValue`, because it reaches Closures.
- **Cost.** To add *n* elements copies O(*n*) in total, although one `add` can copy them all. `toArray()` copies O(*n*). The capacity and how it grows are not public.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| D213: no public builder | **Reopened and replaced** by point 5 of the approval |
| D213: its functions, and no collection hierarchy | Preserved |
| D213, AUD009-B9 and AUD023: Core Arrays have a fixed size | Preserved |
| AUD023: `add` has no universal meaning, and each family has its own states | Preserved. The difference with `Bytes` when closed was approved explicitly |
| D141: no public String builder | Preserved |
| D330-A: `close()` and `freeze()` of ordinary objects | Preserved |
| Actor transfer and parallel projection | Preserved |

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Known cost

This design took 1.2 to 4.7 times as long as one that captures its state in Closures, but that one accepts `add` after `freeze()`. The owner approved D with this difference in view. A consumer that becomes slower can keep its private collector.

## Not added

- `at` and `atPut`: the Array is read and changed after `toArray()`. The known consumers can do it with small changes.
- `clear`, `last`, `each`, `addAll`, removal and capacity. They can be added later without a break, with new evidence.
- Native support, and changes in Core Arrays.
