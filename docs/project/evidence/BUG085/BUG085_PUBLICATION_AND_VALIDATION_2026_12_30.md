# BUG085 — `^` in module-level callbacks written in place: publication and closure

Historical, non-normative implementation evidence for [BUG085 #1983](https://github.com/protoslang/protos/issues/1983).

## Publication

- [PR #2021](https://github.com/protoslang/protos/pull/2021): merged 2026-12-30 02:22:46 UTC.
- Baseline: [`eb3e8beee068d790ac17386765d68404fd459a08`](https://github.com/protoslang/protos/commit/eb3e8beee068d790ac17386765d68404fd459a08).
- Substantive commit and validated head: [`7da762d0e78e3f8ff684e9a8e4ab9e3b941f1328`](https://github.com/protoslang/protos/commit/7da762d0e78e3f8ff684e9a8e4ab9e3b941f1328).
- Finalized head: [`d81d2dc483bc6ac4b2f8a35a30541c23aa2b831d`](https://github.com/protoslang/protos/commit/d81d2dc483bc6ac4b2f8a35a30541c23aa2b831d).
- Integrated revision: [`869d15872b70501f3f9139738a9e0dd6f920e587`](https://github.com/protoslang/protos/commit/869d15872b70501f3f9139738a9e0dd6f920e587), 0.5.53-SNAPSHOT. Its tree, `fc2eafe9bdeaa7b3a339c4da38871b8c48468a1f`, is identical to the finalized head's tree.

## Cause and repair

At module level, a Closure written directly as the callback of a standard message signaled `InvalidReturn` when it executed `^`, while the same Closure stored in a binding first returned from its own invocation.

The unification of the inline decision in I218 (#1572) dropped the guard that I115 had for this case. The callback was inlined into the module root, which has no return home, so its `^` had no target.

The guard is restored at the single inline decision, `inlineRegionUnder` in `CanonicalToBytecodeLowerer`: a callback created by a module root that may observe a return home keeps its genuine activation. Callbacks inside a function are still inlined, and their `^` still returns from that function.

## Truffle precedent

TruffleRuby also selects the return target during translation: `YARPTranslator.visitReturnNode` keeps an `InvalidReturnNode` for a return under `ReturnID.MODULE_BODY`, and `YARPBlockNodeTranslator.lambdaCompiler` replaces it with a `DynamicReturnNode` for a body that owns its return, caught by that body's own `RubyLambdaRootNode`. Read at upstream revision `3fd2a83eed9932bbf8a187950c7160260f754016`. No node, annotation, cache or call protocol was added.

## Validation

Maintainer reported PASS, on the candidate before integration:

- Focal Java tests of the I218 guarded region, non-local return, PERF025, PERF026, PERF045 and I095 classes.
- The reproduction, which signaled `InvalidReturn` without the repair.
- `make check-all`.

Remote gates:

- [FULL validation, CI run 52660285876](https://github.com/protoslang/protos/actions/runs/52660285876), attempt 1, on the validated head `7da762d0`: success, 34 of 34 jobs.
- [`protos-pr-exhaustive` acceptance in CI run 52662186614](https://github.com/protoslang/protos/actions/runs/52662186614): success for the finalized head `d81d2dc4`.

## Acceptance

The new conformance source `protos/tests/conformance/regression/module-level-callback-return.protos` covers, at module level, the Boolean controls, the contextual forms, `and` and `or`, immediately invoked literals, `caseOf`, `Error.handle`, loops, `each`, stepped `for`, nesting, and the unchanged behavior inside a function.

## Limits

- `untilFalse` has no direct module-level Test; it uses the same inline decision.
- The performance effect was not measured. Only module-level callbacks that may observe a return home stop being inlined.
- No specification change: `CALLABLES.md` section 13 already states that such an invocation establishes its own return home.
