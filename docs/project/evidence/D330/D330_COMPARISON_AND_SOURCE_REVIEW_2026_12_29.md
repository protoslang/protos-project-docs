# D330 — Comparison and source review

Research snapshot from 2026-12-29 for
[D330 #2003](https://github.com/protoslang/protos/issues/2003), followed by exact
owner approval of D330-A. The
[ratification record](../../decisions/language/D330_A_STRUCTURAL_CLOSE_AND_FREEZE_RECEIVERS_RATIFIED_2026_12_29.md)
owns the approved text and approval provenance. This evidence is non-normative.

## Baseline and problem

Inspected Protos revision:
[`35a74b936adc861a467d31031ddbd90a0f3a3d9b`](https://github.com/protoslang/protos/commit/35a74b936adc861a467d31031ddbd90a0f3a3d9b).
The product working tree was clean. No product files were changed and no
programs, builds, tests or benchmarks were executed for this investigation.

`OBJECT_MODEL.md` §22 explicitly rejects structural `close()` and `freeze()`
on Numbers but does not explicitly settle String, Boolean or `null` receivers.
Their inherited standard structural behavior rejects them in the inspected
implementation. Another implementation cannot derive that complete matrix
uniquely from the existing wording. The required capability is a portable
receiver/result/failure contract for two existing messages, with no new syntax.

## Repository coverage

Complete normative reads, segmented where necessary:

- `spec/PROTOS_LANGUAGE_SPEC.md` (506 lines).
- `spec/semantics/OBJECT_MODEL.md` (850 lines).
- `spec/semantics/VALUES_AND_COLLECTIONS.md` (5,373 lines).
- `spec/semantics/ERRORS.md` (537 lines).

Focused additional reads covered Actor transfer graph closure and P physical
sharing versus shallow freezing. The complete concurrency specifications were
not audited; no concurrency change is selected.

Relevant source and documentation inspected at the baseline:

- `ProtosStandardObjectProtocol`: installation, standard close, shared freeze
  body/kernel and ordinary receiver admission.
- `ProtosObjectValue`: structural state observations and transitions.
- `ProtosValueLookup`: delegation bridge for represented values and Booleans.
- `ProtosStringValue` and `ProtosNullValue`: represented-value declarations.
- `protos/lib/core/Object.protos`: existing source-backed root behavior and
  source documentation surface.
- `protos/tests/conformance/reflection/freeze.protos` and `close.protos`:
  ordinary transitions, exact receiver results, idempotence, arity,
  shallowness and Array/Map mutation permissions.
- `protos/tests/conformance/object/frozen-standard-roots.protos` and
  `ProtosI091NumericStructuralAdmissionTest`: shared-root and numeric
  structural-domain evidence. The latter tests composition/classification,
  not the complete pair of messages.
- `docs/guide/02-objects-delegation-and-composition.md`, the reflective-slots
  object tutorial, extracted-Closure tutorial and Closure operation-variants
  example. Broader tutorial/example selector searches established the affected
  structural versus resource-lifecycle surfaces; they were not full corpus reads.

The explicit numeric paragraph entered the object model in
[`1fc6899bbc6e18359bd84d2357bd63e78523b53c`](https://github.com/protoslang/protos/commit/1fc6899bbc6e18359bd84d2357bd63e78523b53c).
The live D330, I256 and D329 records were inspected. The blocker ledger's
relevant B002 and B010 entries are closed and do not resolve D330's missing
scalar outcome or require reopening for candidate A.

[I256 evidence](https://github.com/protoslang/protos-project-docs/blob/f77bdccfa4074d84a385bbea8ca1f616c2407e63/docs/project/evidence/I256/I256_PROTOS_IN_PROTOS_NATIVE_PARSER_2026_12_29.md)
reports scalar freeze rejection in Protos and the native compiler and records
earlier owner acceptance. Those are historical reports, not tests executed here.
I256's final Issue comment delegates the remaining clarification to D330. D329
is related specification-gap precedent, not authority for these two messages.

## Constraints derived before selection

The closed Core v0.1 value-identity set consists exactly of Numbers, Strings,
canonical Booleans and canonical null. Immutability, freezing or interning alone
does not grant value identity. Delegation does not transfer semantic membership
or state restrictions from a value to an ordinary child.

Existing Number rejection, ordinary frozen-object idempotence, exact successful
receiver results, shallow transitions, normal overriding and resource-lifecycle
close remain established constraints. Existing Errors have fresh occurrence
identity. Scalar failure must not become missing lookup, a new Error category
or fallback dispatch. The ratification record checks each invariant and the
newly explicit close consequence against exact owner approval.

## Comparative systems

Seven systems cover at least three approaches: total operations on already
immutable inputs, restricted structural operations, family-specific immutable
conversion, and slot-level mutability.

| System and primary source | Semantic evidence | Contribution and limit |
| --- | --- | --- |
| [ECMAScript Object operations](https://tc39.es/ecma262/2026/multipage/fundamental-objects.html#sec-object.freeze) and [Reflect](https://tc39.es/ecma262/2024/multipage/reflection.html#sec-reflect.preventextensions) | Object freeze/seal/preventExtensions return non-object inputs unchanged; Reflect.preventExtensions rejects non-object targets | Both convenience and strict structural domains are coherent; JavaScript's primitive/object distinction is not Protos semantics |
| [Ruby frozen objects](https://docs.ruby-lang.org/en/master/language/frozen_objects_md.html) and [Object.freeze](https://docs.ruby-lang.org/en/master/Object.html#method-i-freeze) | Freeze returns the receiver; numeric values, Booleans and nil are already frozen; Strings have a separate freezing transition | Strong generic ensure-frozen precedent, but adopting it would change Protos Number behavior |
| [Luau freeze RFC](https://rfcs.luau.org/function-table-freeze.html) and [library](https://luau.org/library/) | Table-only, shallow in-place freeze; returns input; already-frozen or protected-metatable tables fail | Supports a bounded structural domain; its repeat-failure rule must not replace Protos ordinary idempotence |
| [Racket Strings](https://docs.racket-lang.org/reference/strings.html) and [mutability predicate](https://docs.racket-lang.org/reference/booleans.html) | String-to-immutable conversion returns an already immutable String unchanged; immutable? deliberately does not classify every intrinsically immutable value | Separates family immutability from a state/conversion API; copying conversion differs from Protos structural transition |
| [Python data model](https://docs.python.org/3/reference/datamodel.html) | Mutability and available operations follow type; numbers and Strings are immutable | No universal state transition result to copy; intrinsic immutability is still a distinct model |
| [Lua manual](https://www.lua.org/manual/5.4/manual.html#pdf-rawset) | Strings are immutable sequences; direct structural rawset requires a table | Dynamic dispatch need not make structural operations universal; no equivalent universal freeze |
| [Self language reference](https://handbook.selflanguage.org/2024.1/langref.html#read-write-slots) | Read-only versus assignment-bearing slot structure determines writability | Relevant prototype-language evidence; does not determine whole-object transition results |

Ruby and ECMAScript show that no-op scalar freezing is a credible alternative.
Protos's existing contracts and owner direction select the restricted structural
operation here. No Truffle production mechanism is proposed, so a PLAT-style
runtime survey is not required. Static ownership languages offer a different
mutability model rather than a closer precedent for this dynamic message.

## Candidates and eliminations

- **A:** reject both operations on the complete current value-identity set;
  preserve ordinary transitions. Smallest completion of current behavior.
- **B:** return every scalar unchanged, including Numbers. Good generic API;
  requires reopening Number semantics and recorded scalar freeze direction.
- **C:** reject Numbers but return String, Boolean and null unchanged. Preserves
  Number but creates an unexplained family split and contradicts freeze direction.
- **D:** defer. No immediate machinery, but permits independent divergence.

Boxing/wrapping changes identity or adds an unnecessary carrier. Deep freeze
changes an established shallow contract and adds graph/lifetime machinery.
Representation-dependent outcomes violate portability. Missing-lookup or
fallback behavior contradicts ordinary selection. Splitting close and freeze
has no demonstrated requirement justifying distinct scalar domains.

## Twelve-axis scoring

Scores are 1–5 with a reason in every cell. Confidence is HIGH except migration
predictions marked MEDIUM. B and C remain visible but are inadmissible without
explicitly reopening the conflicting constraint. Totals do not select a design.

| Criterion | A | B | C | D |
| --- | --- | --- | --- | --- |
| Correctness / invariants | 5: preserves constraints | 1: changes Number contract | 2: contradicts freeze direction | 1: divergent outcomes remain |
| Protos alignment | 5: one semantic boundary | 4: uniform convenience | 2: family exception | 2: incomplete contract |
| Present proportionality | 5: wording and coverage | 3: unneeded compatibility work | 3: changes three groups | 4: no immediate machinery |
| Incremental growth | 4: separate helper possible | 4: reusable scalar treatment | 2: perpetuates split | 2: consumers invent assumptions |
| Future-option resilience | 4: explicit alternatives remain | 3: commits total semantics | 2: accumulates exceptions | 2: independent drift |
| Scalability | 5: bounded local decision | 5: bounded local decision | 5: bounded local decision | 3: coordination cost |
| Conceptual simplicity | 4: explicit receiver domain | 5: generic unchanged result | 2: Number exception | 1: unspecified boundary |
| Portability | 5: semantic membership | 5: representation independent | 5: representation independent | 1: different conforming outcomes |
| Runtime / resources | 4: Error on rejection | 5: unchanged scalar result | 5: unchanged scalar result | 3: backend-dependent cost |
| Failure / operability | 5: consistent diagnosis | 3: hides mistaken targets | 2: inconsistent diagnosis | 1: unpredictable portability |
| Deferral / migration | 4 MEDIUM: later total semantics need approval | 2 MEDIUM: changes failure paths | 2 MEDIUM: later unification changes results | 1 MEDIUM: ambiguity spreads |
| Evidence / implementation risk | 5: source and historical reports | 3: mature precedent; migration needed | 2: little semantic justification | 5: no immediate code risk |

B's ergonomic strength does not compensate for an unapproved compatibility
change. C's unexplained exception is a qualitative red flag. D is underspecified.
A does not install speculative public machinery.

## Adversarial cases and scaling

| Case | Selected A outcome |
| --- | --- |
| Literal or computed String, true, false, null; either message | Fresh generic Error; no normal result |
| Repeated rejected invocation | Another failure occurrence, not successful idempotence |
| Every numeric family, boxed or unboxed | Same rejection |
| Ordinary child of any scalar value | Existing transition on the child and exact child result |
| Ordinary frozen root, Closure, Array or Range instance | Existing idempotent result |
| Frozen outer object containing mutable children | Children remain mutable under existing shallow rules |
| User override of either selector | Ordinary selected behavior, no selector-name interception |
| Selected resource-lifecycle close | Existing resource contract |

Lookup, construction, slot ownership, reflection, evaluation order, argument
binding, equality, identity and hashing remain unchanged. No per-value mutable
state, Actor, Task, lock, registry, graph scan, global coordination or hidden
suspension is introduced. Rejection does not scan text contents. Ordinary Error
cost is paid only on the rejected call path.

Large workloads and many Actors retain independent local progress. Persistence,
distribution and alternative JIT/AOT/VM backends must preserve semantic category
and outcome rather than host representation. Freeze remains unrelated to
transitive shareability. Cancellation and unwind use existing control rules;
the operation acquires no resource or independent lifetime. Converted foreign
scalars follow their resulting Protos family; raw references and facades are not
classified by host immutability.

## Incremental design and strongest objection

The smallest sufficient change is exact receiver wording, focused conformance
and consistent public explanation. There is no evidence for a new immutable
hierarchy, wrapper, predicate, protocol, deep traversal or universal helper now.

The strongest objection is generic programming: a routine accepting records and
scalar leaves cannot simply freeze every input. A later explicit library helper
can provide that policy without replacing object state, storage, ownership or
scheduling. Deferral costs API design and tests, not a foundational rewrite.
Changing standard messages later changes observable failure paths and requires
compatibility approval.

A future demonstrated need for universal ensure-immutable behavior is the main
regret scenario. A separate specified operation is the escape path. Building it
into D330 now imposes an unrequested public contract and reopens Number semantics
before that requirement is established.

## Implementation and validation handoff

[I260 #2010](https://github.com/protoslang/protos/issues/2010) owns all normative
reconciliation and implementation, including guide, tutorial, runnable example,
public API documentation, required fragments and applicable conformance. The
ratification record contains the exact approved replacement text.

Production runtime changes are not expected from the inspected source; this is
an expectation to validate against the definitive implementation candidate, not
a PASS claim. Existing focused tests do not establish the complete scalar
matrix. Test both messages for each scalar, repeated failures and fresh generic
Error identity, ordinary descendants, all numeric families, frozen ordinary
idempotence, shallow transitions and overriding.

Human execution of applicable static checks, the complete affected regression
set, final local make check-all and current mandatory remote publication gates
belongs to I260. No product validation is claimed by this research publication.
Publication whitespace evidence and exact record revision belong to the D330
Issue work log after they are known; this document does not predict a PASS.

## Unrelated observations retained without edits

- The Bytes discussion ends with a historical statement that the rule does not
  introduce resizing/removal, despite earlier explicit add/addRange/removeAt
  contracts in the same normative document.
- The inspected integer primitive-call-boundaries conformance source has an
  abbreviated APL notice rather than the complete required Part 5 text. No
  source file was modified during this investigation.

These observations are not new D330 design choices or implementation scope.

Prepared with OpenAI Codex.
