# D329 — Slots of extracted Closures and receivers of collection factories

Owner-selected and ratified design, 2026-12-28. Durable non-normative decision record. Protos already behaves this way; the specification does not say it yet. [I245 #1938](https://github.com/protoslang/protos/issues/1938) owns the normative text, the tests and the learning materials.

- Owning decision: [D329 #1935](https://github.com/protoslang/protos/issues/1935).
- Evidence: [comparison, scores and source review](../../evidence/D329/D329_COMPARISON_AND_SOURCE_REVIEW_2026_12_28.md).
- Product baseline of the decision: [`e56bc325`](https://github.com/protoslang/protos/commit/e56bc325d5830cd9145388aa0d02792029660fa3).

## Approval

The comparison and the proposed text were presented in the active interaction of 2026-12-28. The owner was asked to approve C1 and R1, with R1 extended to `Vector` and `Matrix`, and answered "apruebo C1 y R1, incluyendo Vector y Matrix". This is [agent-recorded approval provenance](https://github.com/protoslang/protos/issues/1935#issuecomment-8158993786), not an owner-authored comment.

## Selected contract

### C1: extraction copies the slots and keeps the state

> The extracted Closure has its own local slots. At extraction they are a shallow copy of the local slots of the stored Closure, with the same names and the exact same values. It is open, closed or frozen as the stored Closure is at that moment. Later changes to either Closure do not affect the other.

The text belongs in `CALLABLES.md` §11. `OBJECT_MODEL.md` §22 refers to it, because it says that objects start open.

### R1: a factory requires a receiver that delegates to it

For `Array`, `Map`, `IdentityMap`, `Bytes`, `Vector` and `Matrix`:

> The receiver must be the standard factory object itself or an object that delegates to it, directly or indirectly. Any other receiver signals an `Error`, and no object is created. Copying `construct` does not change this rule.

The text belongs in `VALUES_AND_COLLECTIONS.md`. The condition is to delegate to the factory, not to have inherited `construct`: an object that delegates to `Map` and has a copied `construct` is admitted.

`Integer`, `Float`, `Complex`, `Range` and `InvertedRange` keep their own receiver rules.

## Why these options

- **C1.** Three ratified operations need it: `Server.serveOne.owning`, `Client.exchangeOne.owning` and `Client.handshake.owning`. In each one, `owning` is a slot of an extracted Closure.
- **The state.** If the extraction of a frozen Closure were open, a change to it would seem to work and would be lost.
- **R1.** Every Array that the factory creates delegates to `Array`, so it has `at` and `size`. The error appears where the mistake is. Admitting more receivers later is compatible; the reverse is not.

The accepted cost of C1 is that a change to a temporary extraction, such as `dog.speak.note = 8`, is lost when the stored Closure is not frozen.

Rejected: an extracted Closure without slots, one that is always open, a live view of the slots of the stored Closure, factories that admit any object, and leaving the behavior unspecified.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| `CALLABLES.md` §11: each extraction is a different Closure | Preserved |
| Every Closure delegates directly to `Object` | Preserved |
| D013 and D207: `call` is an ordinary slot | Preserved. A copied `call` is found by the ordinary lookup |
| D239: `construct` is an ordinary message, and native factories keep their receiver checks | Preserved |
| D215, D218 and D220: the `owning` operations | Preserved |
| D214: `Vector` and `Matrix` are ordinary objects of their module | Preserved. Their receiver check is now stated |
| `OBJECT_MODEL.md` §22: objects start open | **Narrowed**, with explicit approval: an extracted Closure keeps the state of the stored one |

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

A warning for changes to a temporary extraction. It can be added later without changing this contract.
