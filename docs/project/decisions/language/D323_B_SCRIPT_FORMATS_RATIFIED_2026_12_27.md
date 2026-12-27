# D323-B — JSON formats, Base64 and URL parameters

Owner-selected and ratified design, 2026-12-27. Durable non-normative decision record. The normative text and the implementation were published by [I234 #1836](https://github.com/protoslang/protos/issues/1836) in [main `d5bb54a5`](https://github.com/protoslang/protos/commit/d5bb54a58a3e83dd8b98181926a790760dcb68c5); see the [evidence](../../evidence/I234/I234_D323_B_PUBLICATION_AND_VALIDATION_2026_12_27.md).

- Owning decision: [D323 #1833](https://github.com/protoslang/protos/issues/1833).
- Comparison and evidence: [decision packet](../../work/D323/D323_SCRIPT_FORMATS_PACKET.md), candidate B.
- Product baseline of the decision: [`135534779`](https://github.com/protoslang/protos/commit/1355347794db3b24152e84f2792e874a9dcc6799).
- Contract owners: a new Base64 text under `spec/encoding/`; the module documentation of `std:json/json` and `std:uri/form`, which have no text under `spec/`.

## Approval

The packet and its three parts were explained in the active interaction of 2026-12-27. The owner was asked to approve D323-B as written in the packet: the options of `JSON.encode`, `std:text/base64` with `encode` and `decode`, and `std:uri/form` with `encode`, with file times deferred. The owner answered "apruebo D323-B tal como está en el paquete." This is agent-recorded approval provenance, not an owner-authored comment.

## Selected contract

**1. `JSON.encode(root, sortNames: false, indent: null) -> String`**

- With the defaults, the result is exactly the present one.
- `sortNames: true` writes the members of every object in Unicode scalar order of their names, the order of `Text.precedes`. Arrays keep their order. The tree does not change.
- `indent` is `null` or an Integer greater than zero: the number of spaces for each level. Each member or element goes on its own line, separated by U+000A, with `": "` after a name. An empty array or object is `[]` or `{}`. There is no line break at the end.
- The options change only order and whitespace. Strings, escapes and numbers are written as today, so non-ASCII characters are kept.
- Any other option value signals `Error`. Invalid or cyclic nodes signal `Error`, as today.
- The result is **not** a canonical form. The incremental writer does not change.

**2. New module `std:text/base64`, exactly two functions**

```text
Base64.encode(bytes) -> String
Base64.decode(text) -> Bytes
```

- The rules are those of `std:text/base64url`, with the RFC 4648 §4 alphabet (`+` and `/`) and required `=` padding.
- `decode` accepts only what `encode` writes. Whitespace, line breaks, `-`, `_`, missing or extra padding, and nonzero final bits signal `Error`.

**3. New module `std:uri/form`, exactly one function**

```text
Form.encode(parameters) -> String
```

- `parameters` is an Array of `[name, value]` Arrays of two Strings. Order and repeated names are kept. An empty Array answers `""`.
- It writes `name=value`, joined with `&`, by the WHATWG `application/x-www-form-urlencoded` rules over UTF-8: ASCII letters, digits and `*-._` stay, a space is `+`, and every other byte is `%` with two uppercase hexadecimal digits.
- Anything else signals `Error`; no value is converted to text. The result has no `?` and is a valid `query` for `std:uri`.

No function needs authority, a Clock or a chosen encoding.

## GITHUB021 invariant and delta audit

| Earlier decision | Result |
|---|---|
| D323: no ambient authority, implicit Clock or default encoding | Preserved. Form encoding always uses UTF-8 because its standard fixes it |
| D323: present results of `JSON.encode`, `std:text/base64url` and `Files.setTimes` | Preserved |
| D246-C: `std:text/base64url` has two operations and is not a general framework | Preserved; Base64 is a separate module |
| LIB008: `std:uri` has three operations and does not turn a query into pairs | Preserved; `std:uri/form` is the separate facility that it foresaw |
| D276, D280 and D321 on files | Preserved; nothing about files changes |

No earlier decision is reopened.

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

- **File times in the default filesystem mode.** `Files.setTimes` changes an open File without looking for its name again, which the default provider cannot do. The only present effect found is one timestamp, which `Files.metadata` can read. An option `keepTimes` for copies can be added later, but it would reopen D276 and D280.
- ASCII-only JSON, short escapes, RFC 8785, lenient Base64, decoding of URL parameters and `%20`.
- The other items that D323 lists as deferred. They stay recorded in that Issue.

The two small corrections that D323 names, for `std:cli/command_line` and for the `XDG_CACHE_HOME` warning, add no operation. I234 owns them.

No build, test or Protos program was run for this decision.
