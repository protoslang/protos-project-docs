# I286 — Portable library contracts: publication and validation

This is non-normative publication evidence for [I286 #2087](https://github.com/protoslang/protos/issues/2087). The normative authority is the product specification at the exact revision below.

## Exact product publication

- Pull Request: [#2092](https://github.com/protoslang/protos/pull/2092), merged into main on 2027-01-02 at 05:19:32 UTC.
- PROTOS_REVISION: `e4dcc3d05387a61df648c320b058cbfb474338bd` ([integrated commit](https://github.com/protoslang/protos/commit/e4dcc3d05387a61df648c320b058cbfb474338bd)).
- Unfinalized substantive head: `7ec9a55b19f4661169fc0654c6e6b92796c4d20a`.
- Finalized PR head: `bb7f034b7c375ac64483529aa7395848bf39b1c4`.
- Base validated for this publication: `b8edf8f6bc6ca5513b029c22c5ce79b62d47a27b`.
- Product version: `0.5.64-SNAPSHOT`; consolidated specification revision: `0.1.568`, verified in the integrated product POM and specification changelog.

## Explicit owner approval and invariant review

The three pending choices were presented separately in the active implementation interaction. On 2027-01-02 the owner answered:

1. “Aprobar límite portátil de 131072 unidades UTF-16”.
2. “Aprobar backend Protos bajo esas condiciones”.
3. “Aprobar contratos normativos en spec/”.

The exact questions and the [approval checkpoint](https://github.com/protoslang/protos/issues/2087#issuecomment-8299186141) specify their scope: a portable inclusive preprocessing bound; a fully Protos HMAC backend only under the entire existing public contract; and normative ownership of existing logging/regex behavior without API redesign.

The HMAC choice explicitly reopens only the backend-selection aspect of [D244-C](../../decisions/language/D244_HMAC_SHA256_PRIVATE_BACKEND_C_RATIFIED_2026_11_07.md). Its earlier comparison had not selected pure Protos composition because of key-bearing guest operations, timing-assurance limitations and large-message cost. Those objections were shown before the new choice. The publication permits a conforming Protos backend; it neither certifies another implementation nor establishes a universal constant-time or perfect-erasure guarantee.

Invariant review: actual Bytes domains and bounds, snapshots, independent state, synchronous fresh output, complete equal-length tag comparison and Error failure channels are preserved. No automatic backend switching on failure is allowed. The password post-NFC bound and error channel, logging event-family rule and portable scalar regex baseline are preserved.

DECISION_APPROVAL_PROVENANCE=PASS for these three choices.
DECISION_INVARIANT_CONSISTENCY=PASS for this bounded reopening.

## Published normative contracts

- [PASSWORD.md §2](https://github.com/protoslang/protos/blob/e4dcc3d05387a61df648c320b058cbfb474338bd/spec/semantics/PASSWORD.md#2-inputs-and-unicode-policy): at most 131072 UTF-16 code units before NFC, inclusive, independent of String storage; a supplementary scalar counts as two. The existing limit of 65536 post-NFC UTF-8 octets remains. Overflow fails the operation's Future with PasswordError kind invalidArgument.
- [CRYPTO.md §§3–5](https://github.com/protoslang/protos/blob/e4dcc3d05387a61df648c320b058cbfb474338bd/spec/semantics/CRYPTO.md#5-private-replaceable-backend-and-failure-semantics): private HMAC computation may be entirely in Protos, including SHA-256 composition, while preserving the complete public contract. Backend failure signals Error and never triggers an automatic switch.
- [LOGGING.md](https://github.com/protoslang/protos/blob/e4dcc3d05387a61df648c320b058cbfb474338bd/spec/semantics/LOGGING.md): existing levels, event state and snapshots, explicit loggers, time-source and sink behavior, and deterministic formatters now have one normative owner. Recognition checks frozen valid state, immediate Actor-local LogEvent-module parent and exactly five local slots without executing candidate behavior. Conforming separately constructed state is admitted; recognition does not require a recorded factory call.
- [REGEX.md](https://github.com/protoslang/protos/blob/e4dcc3d05387a61df648c320b058cbfb474338bd/spec/semantics/REGEX.md): existing scalar dialect, flags, captures, match selection, traversal, replacement, escaping, resource/complexity guarantees and implementation freedom now have one normative owner. Flag i uses Unicode 17.0.0 simple default C/S folding without full F or Turkic T mappings or implicit normalization. Escaping syntax does not disable case folding.

The language-specification navigation and SPEC_MAP link the new owners. I286 resolved its normative questions inside its own Issue; no separate reconciliation Issue was created.

## Documentation, tutorials, examples and public API

Published changes cover the crypto, logging and regex guides; public module comments for password, HMAC, LogEvent and regex; the HMAC, regular-expression and structured-logging tutorials; and the password example. The HMAC and console logging examples and existing guide/tutorial/example navigation were reviewed and needed no executable change.

No production implementation logic, tests, dependencies or packaging changed. Source edits are documentation comments only, and the existing APL 1.0 Part 5 notices were preserved. Integration finalization consolidated both pending changelog fragments and incremented the product version.

## Validation and provenance

- Maintainer-reported `git diff --check`: clean.
- Maintainer-reported final local `make check-all`: PASS, with returned Protos summary `1754 passed, 0 failed`.
- [Prospective validation run 53251713572](https://github.com/protoslang/protos/actions/runs/53251713572), bound to the unfinalized substantive head: all 34 returned checks on that run succeeded, including `validation / protos-pr-validation`.
- [Finalized acceptance run 53253291100](https://github.com/protoslang/protos/actions/runs/53253291100), bound to the finalized PR head: `protos-pr-exhaustive` succeeded, including “Verify exact FULL evidence of the finalized candidate”. Its validation job was intentionally skipped; this is acceptance of prior exact FULL evidence, not a second test execution.
- GitHub PR metadata confirms the main merge. The four normative contract sections, product version and consolidated specification entry were independently re-read at PROTOS_REVISION.
- The agent inspected CI metadata and step conclusions, did not rerun tests and did not open successful test logs. No aggregate per-case remote test counts or independent cryptographic certification are claimed.

## Closure and cross-references

All four I286 acceptance criteria are satisfied. GitHub closed the Issue on integration; its stale status label was replaced with `status:closed` at the owner's explicit request. No review state or dependent implementation reopening is needed.

[Related I280 #2075](https://github.com/protoslang/protos/issues/2075), D244, [D245 #1071](https://github.com/protoslang/protos/issues/1071) and [D187 #809](https://github.com/protoslang/protos/issues/809) retain their independent scope. This publication does not claim a fresh conformance audit of the separate native implementation.

PROTOS_REVISION above binds the product links. The containing project-record commit binds this evidence, its ledger entry and the D244 amendment note; the Issue closure comment supplies that exact PROJECT_RECORD_REVISION. These records are non-normative and do not replace live GitHub coordination.

AI assistance: substantial.
