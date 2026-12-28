# D325-C — Scalar values of a String as Integers in `std:text`

Owner-selected and ratified design, 2026-12-28. Durable non-normative decision record. [I239 #1912](https://github.com/protoslang/protos/issues/1912) added the normative text and the implementation on the same day ([evidence](../../evidence/I239/I239_PUBLICATION_AND_VALIDATION_2026_12_28.md)).

- Owning decision: [D325 #1858](https://github.com/protoslang/protos/issues/1858).
- Comparison: [decision packet](../../work/D325/D325_SCALAR_VALUES_AND_SET_SEARCH_PACKET.md), candidate C.
- Measurements: [evidence](../../evidence/D325/D325_SCALAR_VALUES_MEASUREMENTS_2026_12_28.md).
- Product baseline of the decision: [`2cab0f18`](https://github.com/protoslang/protos/commit/2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d).
- Normative owner: `spec/semantics/VALUES_AND_COLLECTIONS.md`, section "Standard Library text operations".

## Approval

The candidates, the exact contract and the measurements were presented in the active interaction of 2026-12-28. The owner was asked to approve D325-C with the three points below, asked for a summary of what it implies, and then answered "Apruebo D325-C". This is agent-recorded approval provenance, not an owner-authored comment.

1. `Text.scalars(text)` in `std:text`, with the exact contract below.
2. The least Java needed. If the real operation does not improve `std:text/graphemes` on Native and JVM, the result returns to the owner before integration.
3. The search for the next element of a set is not added.

## Selected contract

```protos
Text: import("std:text")

Text.scalars("A😀")   // [65, 128512]
Text.scalars("")      // []
```

- **Result:** a new open standard Array with one semantic Integer for each Unicode scalar of `text`, in order. Its size is `text.size()`.
- **Argument:** `text` must be a semantic String. Any other value signals an ordinary `Error`. Nothing is converted.
- **Execution:** it runs no user behavior, does not suspend, performs no normalization and depends on no locale.
- **Ranges:** there is no range form. `Text.slice` selects a part first.

Core `String` does not change.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| Scalar indexing, `String` immutability, no implicit normalization, encoding or locale | Preserved |
| D157 and D318-E: text operations belong to the library; Core `String` does not change | Preserved. `std:text` gains one function |
| D141: no public builder | Preserved |
| D324-F: contracts of `Bytes.addRange` and `std:text`; both D325 operations could be added later | Preserved |
| No library algorithm moves to Java | Preserved. Only the conversion is native |
| PLAT082: the standard codecs stay in the runtime | Preserved |
| Contracts of `std:text/graphemes`, `std:regex/regex` and `std:markdown` | Preserved |

No earlier decision is reopened.

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Not added

**Search for the next element of a set.** On Native, a stand-in saved about 2% of a first Markdown parse and was about 3 times slower than the present loop in later rounds. The libraries that could use it do not share a unit of position, and no Truffle precedent was found for a set that the program chooses. It can be studied again with new evidence.

A range form, a lazy view, and the conversion from Integers to a String were not proposed, and this decision does not cover them.
