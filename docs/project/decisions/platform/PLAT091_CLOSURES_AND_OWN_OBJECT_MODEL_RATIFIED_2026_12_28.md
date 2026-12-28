# PLAT091 — Execution target and object model of Protos in Protos (RATIFIED, 2026-12-28)

Issue: [PLAT091 #1888](https://github.com/protoslang/protos/issues/1888). Status: RATIFIED — candidates T1 and O3 of the [decision packet](https://github.com/protoslang/protos/issues/1888#issuecomment-8135664157), explicitly approved by the owner on 2026-12-28 ([approval record](https://github.com/protoslang/protos/issues/1888#issuecomment-8135683797)). Not implemented.

## 1. Decision

[`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) holds a compiler for Protos written in Protos, with Protos as its backend.

1. **Target.** The compiler turns each canonical node into a Protos closure that receives the activation. Running a program is calling the closure of its root.
2. **Object model.** Each object of the executed program is a record with a Map of slots, its parent and its open, closed or frozen state. Lookup, `this`, `methodHome`, `super`, closures and activations are written in Protos. Numbers, Strings, Booleans and `null` are host values, reached through a table of primitives.

Canonicalization is an internal phase of the compiler.

## 2. Reasons

- Closures decide the kind of each node once, when compiling, and need no code format.
- `hasSlot`, `slotValue` and similar operations are messages that any object may override. With host objects, a slot named `hasSlot` in the executed program would change the lookup of the compiler itself.
- Bare names search the lexical contexts and then `this`. Host delegation does not do this.

## 3. Invariant check (GITHUB021)

| Invariant | Result |
|---|---|
| Owner direction of 2026-12-28: the backend is Protos, and the design is kept simple | Preserved |
| `spec/` in `protoslang/protos` is the only language authority | Preserved: no change and no second specification |
| PLAT083: production keeps the Java canonicalizer | Preserved: production is not touched |

## 4. Alternatives

- **Walk the tree.** Viable, with about the same cost in the probe. It decides the node kind at every execution.
- **Generate Protos source.** No way to evaluate source from Protos was found in the specification.
- **Use host objects,** directly or only as storage. Rejected for the `hasSlot` problem.

The packet has the prior art and the scores.

## 5. Probe

One run by the maintainer with Protos 0.5.17-SNAPSHOT on a development machine. The source is in the packet. `fib(18)`, best of 15 rounds:

| Form | Time |
|---|---:|
| Direct Protos | 2.18 ms |
| Closures | 29.6 ms |
| Walked tree | 30.7 ms |

A guest return implemented with `^` worked, and 30,000 nested additions ran as closures. The probe did not cover the object model, errors, `ensure` or Futures. The closures also created a return closure per call, which the tree did not.

## 6. Consequences and limits

- Programs run much slower than direct Protos: about 14 times in the probe.
- Standard Library objects of the host do not belong to the own model. To compile itself, the compiler must also compile the libraries it uses. That cost has not been measured.
- Another target would replace only the `compile` phase. Another object model would touch every operation on objects.

Deferred: the exact primitives, imports and Standard Library loading, Futures, Actors, I/O, the self-compilation criterion and performance targets.
