# BUG088 — Boolean result of a custom `==`

Historical, non-normative publication and validation evidence, recorded on 2026-12-30 for [BUG088 #2043](https://github.com/protoslang/protos/issues/2043).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2044](https://github.com/protoslang/protos/pull/2044), merged into main on 2026-12-30 |
| PROTOS_REVISION | `042cdfdc5b367eac191e9c5d049cb3b6df3d5b18` |
| Substantive PR head | `8bd59d06fc2030fc21edc707cae460a3b08557ff` |
| Finalized PR head | `694986665668fb8396706fbc2f451883d3ea0e1c` |
| Validated prospective commit | `b7a93bdc274d253b762aab9a1698adc3ed59267b` |
| Shared validated, finalized and integrated tree | `e1e6caff1d953e1ed6639bf21f17f0cca2c5dee5` |
| Validation base | `b8912179449811ba41ebf31544ebbc52f0277554` |
| Implementation version | `0.5.57-SNAPSHOT` |
| Specification revision | `0.1.563` |

## Behavior

- A custom `==` that answers a value other than `true` or `false` signals an `Error` wherever `a == b` is used, also through `Object.match`, `match` and `caseOf`. Before, `a == b` answered that value.
- The Issue did not mention a second path. Comparisons written in default parameter values, such as `(x: a == b) => x`, are compiled to an ordinary send that did not check the result of `==`, `<`, `<=`, `>` or `>=`. They follow the same rule now.
- A matcher that defines its own `match` does not change.

## Implementation and precedent

- `ProtosRichCompareEqNode.doGeneric` passes the answer of the program's `==` through the existing `requireBoolean` check, as the ordering operators do.
- `CanonicalToBytecodeLowerer.emitComposedDefaultSend` emits the existing `RequireCanonicalBooleanResult` operation after a comparison.
- No class, node or cache is added. The specializations for numbers, Strings and Booleans do not change.
- Precedent: GraalPy, `TpSlotInquiry.CallNbBoolPythonNode`. Its `@Specialization` method `doIt` calls the program's method and raises a TypeError when the result is not a bool.

## Specification, documentation and tests

- `spec/semantics/VALUES_AND_COLLECTIONS.md`, "Equality and Identity", already required `true`, `false` or an Error. `spec/semantics/MATCHING.md` §2.1 now says that the result of `Object.match` is that canonical Boolean, as D081 decided. The semantics do not change.
- The guide, chapters 5 and 12, states the rule. Tutorials, examples and the public API needed no change.
- [derived-inequality-and-custom-equality.protos](https://github.com/protoslang/protos/blob/042cdfdc5b367eac191e9c5d049cb3b6df3d5b18/protos/tests/conformance/equality/derived-inequality-and-custom-equality.protos) has two new Tests: `==` used as a value, with five invalid answers, and comparisons in default parameter values.
- Tests that fixed the wrong result now expect the Error, or answer a Boolean when they check something else.

## Validation

- Local, run by the maintainer, with the logs read by the agent: ten Java test classes, 270 tests, PASS; the conformance files of equality and `caseOf`, PASS; the program of the Issue prints `failed` twice; `make check-all`, PASS, with 1713 Protos tests and 40 Java smoke tests.
- The first local run of the equality file failed to load, because the new Test used `=` instead of `:` for a default value. Only the Test was corrected.
- [FULL run 52738274035, attempt 1](https://github.com/protoslang/protos/actions/runs/52738274035): 34 of 34 jobs succeeded. Artifact `18236491534`, digest `sha256:1ee73930164f0c1ba35864251f72cfb6b947c7553d8fc518dc77c1f65dd8e394`.
- [Acceptance run 52740648318, attempt 1](https://github.com/protoslang/protos/actions/runs/52740648318/job/163233017220): verdict `ACCEPTED`, bound to the revisions of the table. Artifact `18236128233`.

## Not met when recorded

- **Closure backend of Protos in Protos.** The Issue includes it in its scope. At protos-in-protos [`c654d45f`](https://github.com/protoslang/protos-in-protos/commit/c654d45fd427dcf32ca25280b09d4d47de349d70), `match` in `src/closures/Standard.protos` answers the result of `==` without a check, and no check was found for `a == b`. This comes from reading the source, not from running it. The repository was not changed.
- **Speed.** The benchmarks of `==` and of matching were not run, so the criterion that they keep their speed is not proven.

## Licensing

The changed Java files keep their APL 1.0 Part 5 notice. This record changes no product source.

_Prepared with AI assistance._
