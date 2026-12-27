# D324-F — Append a range of Bytes, and extract text ranges in the runtime

Owner-selected and ratified design, 2026-12-27. Durable non-normative decision record. [I235 #1857](https://github.com/protoslang/protos/issues/1857) added the normative text and the implementation on the same day ([evidence](../../evidence/I235/I235_D324_F_PUBLICATION_AND_MEASUREMENTS_2026_12_27.md)).

- Owning decision: [D324 #1852](https://github.com/protoslang/protos/issues/1852).
- Comparison: [decision packet](../../work/D324/D324_TEXT_AND_BYTE_RANGES_PACKET.md), candidate F.
- Measurements: [evidence](../../evidence/D324/D324_RANGE_MEASUREMENTS_2026_12_27.md).
- Product baseline of the decision: [`bc674fed`](https://github.com/protoslang/protos/commit/bc674fedb1c51ec39d0f04729a8dc064bb412ee5).
- Normative owner: `spec/semantics/VALUES_AND_COLLECTIONS.md`, in the sections on standard Bytes.

## Approval

The candidates, the exact contract and the measurements were presented in the active interaction of 2026-12-27. The owner was asked to approve D324-F with the four points below, and answered "apruebo D324-F con los cuatro puntos". This is agent-recorded approval provenance, not an owner-authored comment.

1. `Bytes.addRange(source, start, end)`, with the exact contract below.
2. Range extraction of `std:text` in the runtime, through a private facility and with no change to a public contract.
3. The least Java needed for both, following the precedents cited in the packet.
4. The deferrals listed at the end.

## Selected contract

```protos
output.addRange(source, start, end)   // answers output
```

- **Effect:** appends to `output` the octets of `source` at `[start, end)`, in order. Existing octets do not change.
- **Receiver:** it must own standard Bytes state and be open, as for `add`.
- **`source`:** it must own standard Bytes state. It may be open, closed or frozen, and it is not modified.
- **Range:** `start` and `end` are semantic Integers with `0 <= start <= end <= source.size()`. An empty range is valid and appends nothing. No value is converted.
- **Result:** the receiver.
- **Failure:** any violation signals `Error` before any octet changes.
- **Same object:** when `source` is the receiver, the appended octets are those that it held when the operation began.
- **Execution:** it runs no user code and does not suspend.
- **Arguments:** exactly three, positional.

A range is copied by appending it to an empty Bytes, so no separate copy operation is added.

`Text.slice` keeps its ratified contract. So do `split`, `splitFirst`, `lines` and `trim`, which use the same private extraction. The extracted String must not keep the whole source text in memory.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| D324: scalar indexing, `String` immutability, no implicit normalization, encoding or locale | Preserved |
| D324: contracts of `std:text`, `std:markdown`, `std:json/json` and `std:io/files` | Preserved |
| D324: Protos first; no library algorithm moves to Java | Preserved. Only the copy of a range is native |
| D141: strict `concat`, no public builder | Preserved |
| D157 and D318-E: text operations belong to the library; Core `String` does not change | Preserved |
| D161: no byte regions, reservations or shared writable views | Preserved. The octets are copied |
| PLAT082: the standard codecs stay in the runtime | Preserved |
| Bytes: every operation that changes the length requires an open receiver | Preserved, and extended to `addRange` |

No earlier decision is reopened.

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

- **Scalar values of a String as Integers.** Only one measured consumer, the `decode` function of `std:markdown`.
- **Search for the next element of a set.** `leafOrdinary` in `std:markdown` also handles links and exceptions, so a simple search does not replace it.
- **Views without a copy.** They would add shared memory and another kind of value.

Each can be added later without changing this contract.
