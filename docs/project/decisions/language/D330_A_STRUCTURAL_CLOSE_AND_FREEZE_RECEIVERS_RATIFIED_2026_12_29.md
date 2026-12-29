# D330-A — Structural close and freeze receiver domains

Owner-ratified on 2026-12-29. This is a non-normative decision record for
[D330 #2003](https://github.com/protoslang/protos/issues/2003).
Normative authority remains in `protoslang/protos/spec/`.

## Approval provenance

After the comparative investigation, invariant review, exact proposed text and
implementation handoff were presented, the owner was asked:

> ¿Apruebas D330-A y el texto normativo exacto anterior, incluido el rechazo de
> `close()` sobre String, `true`, `false` y `null`?

The owner replied in the active interaction on 2026-12-29:

> si la apruebo.

The same instruction requested publication of evidence in this repository and
Issue reconciliation in `protoslang/protos`, explicitly authorizing commit and
push here. This records the actual chat approval; an agent-authored Issue
comment is not represented as a separate owner approval.

## Selected contract

The standard structural `Object.close()` and `Object.freeze()` behaviors signal
an `Error` on semantic Number values of every numeric family, String values,
canonical `true`, canonical `false`, and canonical `null`. Repeated attempts
signal again. Ordinary objects delegating to those values retain their ordinary
state transitions and exact-receiver successful results.

This is the closed Core v0.1 value-identity set, not a rule rejecting every
immutable object. Ordinary frozen objects, including Arrays, Closures, Range
instances and standard prototype objects, retain their existing contracts.

## Exact approved normative text

Replace the Number-specific paragraph in `OBJECT_MODEL.md` §22 with:

> Semantic value immutability is distinct from the open/closed/frozen structural state of ordinary objects. The Core v0.1 values with value identity — Number values of every numeric family (`SmallInteger`, `BigInteger`, `Float`, `Fraction`, and `Complex`), String values, the canonical Boolean values `true` and `false`, and canonical `null` — are immutable by their value semantics; they are not ordinary objects in the FROZEN state.
>
> When the original receiver is one of these values, the standard structural `Object.close()` and `Object.freeze()` behaviors signal an `Error` and produce no normal result. Repeated attempts signal again. This rule depends on the receiver’s semantic value category, not its physical representation.
>
> An ordinary object whose delegation chain reaches one of these values remains an ordinary object. When lookup selects the standard structural behavior, `close()` and `freeze()` apply to that ordinary receiver under the existing state-transition and result rules. Delegation does not transfer the parent value’s semantic category or structural restrictions to the child.
>
> These receiver-domain rules do not change ordinary message lookup or overriding. They govern the standard structural behaviors, not an independently defined behavior with the same selector.

Existing `ERRORS.md` rules supply a fresh generic Error occurrence for each
failure. No new Error prototype or required diagnostic payload is selected.

## Invariant and delta consistency

| Applicable invariant or prior approval | Result |
| --- | --- |
| Number values reject both structural operations | Preserved for all numeric families and representations |
| I256 records owner acceptance of scalar `freeze()` rejection | Preserved; exact text is now separately approved |
| Every value is an object and may be a delegation parent | Preserved; operation receiver domains do not change parentability |
| Delegation does not confer semantic-family membership | Preserved; ordinary descendants keep structural rights |
| Ordinary frozen receivers admit idempotent structural operations | Preserved |
| Structural transitions are shallow | Preserved; no graph traversal or deep freeze |
| Resource `close()` has its separately selected lifecycle contract | Preserved; the rule governs standard structural behavior only |

The newly explicit `close()` rejection on String, Booleans and `null` was
surfaced in the approval question. No applicable invariant is reopened or
silently replaced. The approved normative wording is reproduced unchanged.

## Implementation ownership and authority boundary

[I260 #2010](https://github.com/protoslang/protos/issues/2010) owns the complete
implementation: normative reconciliation, conformance, guide, relevant tutorial,
runnable example, public API documentation, changelog fragments and applicable
validation. No separate normative-reconciliation Issue is required.

The research baseline is Protos
[`35a74b936adc861a467d31031ddbd90a0f3a3d9b`](https://github.com/protoslang/protos/commit/35a74b936adc861a467d31031ddbd90a0f3a3d9b).
That revision is inspected evidence, not an implementation publication of
D330-A. This record does not claim that the approved wording has already been
integrated into the normative specification or that new tests passed.

The research and rejected alternatives are retained in the
[comparative evidence](../../evidence/D330/D330_COMPARISON_AND_SOURCE_REVIEW_2026_12_29.md).

Prepared with OpenAI Codex.
