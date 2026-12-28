# DOC035 — Return home of extracted Closures in the abstract runtime: publication and validation

Historical, non-normative evidence for [DOC035 #1890](https://github.com/protoslang/protos/issues/1890).

## Result

The informative pseudocode of `spec/runtime/ABSTRACT_RUNTIME.md` §14 now agrees with the language about calling an extracted method. The call keeps the return home that the Closure captured, and creates one only when the Closure captured none.

```js
f: () => { o: { leave: (v) => { ^v } }; leave: o.leave; leave(1); 2 }
f()    // the language gives 1; the old pseudocode gave 2
```

## Cause and change

`invoke` sent a `BoundClosure` to `invokeClosureAsMethod`, which always creates a return home. It now creates the activation directly, with the bound receiver and `methodHome`, and sets `establishReturnHome` only when `capturedReturnHome` is `null`.

The rule comes from `spec/semantics/CALLABLES.md` §13, which did not change. There is no change to normative text, code, tests or behavior.

## Publication

- [PR #1919](https://github.com/protoslang/protos/pull/1919): merged 2026-12-28 13:53:03 UTC.
- Validated head: [`6ca9b0a32c480d33ab9485f641022326733667a6`](https://github.com/protoslang/protos/commit/6ca9b0a32c480d33ab9485f641022326733667a6), on `main` at `ae316c477174529eb6d8afccf9e52ea49ac4e83e`.
- Finalized head: [`9a297da184fe53e6699557a8a00dd5589c9302ae`](https://github.com/protoslang/protos/commit/9a297da184fe53e6699557a8a00dd5589c9302ae). It changes only the changelog, its fragment and the version.
- Integrated revision: [`3e25f01f900e41232e8eb9780e83412b05ea770c`](https://github.com/protoslang/protos/commit/3e25f01f900e41232e8eb9780e83412b05ea770c), 0.5.34-SNAPSHOT.

## Validation

- [FULL CI 52306442901](https://github.com/protoslang/protos/actions/runs/52306442901) on the validated head: success.
- [Exhaustive acceptance 52308963402](https://github.com/protoslang/protos/actions/runs/52308963402) on the finalized head: success.

An [earlier CI run](https://github.com/protoslang/protos/actions/runs/52303786653), on the head before the rebase, stopped at `validation / admission` without running tests. Its cause was not investigated.

No test executes the pseudocode. Its agreement with `CALLABLES.md` §13 was checked by reading.
