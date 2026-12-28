# BUG076 — Fractions and Complex numbers in `print`: publication and closure

Historical, non-normative implementation evidence for [BUG076 #1921](https://github.com/protoslang/protos/issues/1921).

## Publication

- [PR #1926](https://github.com/protoslang/protos/pull/1926): merged 2026-12-28 16:34:51 UTC.
- Baseline: [`5e265f2fff7ca2c41a0b1e2082117c2ca9f4f9cb`](https://github.com/protoslang/protos/commit/5e265f2fff7ca2c41a0b1e2082117c2ca9f4f9cb).
- Substantive commit and validated head: [`168f2746e1e3056568d47a0ae0f06529b196b23e`](https://github.com/protoslang/protos/commit/168f2746e1e3056568d47a0ae0f06529b196b23e).
- Finalized head: [`80adb3e46ffdc13c024d73e094d2984b98cbe2d8`](https://github.com/protoslang/protos/commit/80adb3e46ffdc13c024d73e094d2984b98cbe2d8).
- Integrated revision: [`905773c2344d1353996dfd428e63101c33fbe21b`](https://github.com/protoslang/protos/commit/905773c2344d1353996dfd428e63101c33fbe21b), 0.5.36-SNAPSHOT. Its tree, `87028f26a42425314975b7c48060296ae078444c`, is identical to the finalized head's tree.

## Cause and repair

`ProtosValueRenderer`, which gives `print` its text, had cases for Integer and Float but none for Fraction or Complex. They reached its last case, which shows `<object>`.

| Program | Before | After |
|---|---|---|
| `print(1 / 2)` | `<object>` | `1/2` |
| `print(Complex(3, 4))` | `<object>` | `Complex(3, 4)` |
| `print([1 / 2, 0.5])` | `[<object>, 0.5]` | `[1/2, 0.5]` |

- The project owner confirmed the text on 2026-12-28, before the implementation. It is the one the REPL has used since [BUG031 #997](https://github.com/protoslang/protos/issues/997).
- The repair is two cases in the existing class. It uses the same numeric accessors as the REPL inspector, which did not change.
- Truffle precedent: `JSRuntime.toDisplayStringImpl` in GraalJS, host code outside compilation that chooses the text by value type, with a case for each kind of number; and `ComplexBuiltins.ReprNode` in GraalPy, which builds the text from the real and imaginary parts.

## Validation

- Focal tests, run locally: `ProtosCliTest` 40, `ProtosReplTest` 47 and `ProtosDiagnosticInspectorTest` 15, with 0 failures.
- `make check-all`, run locally on the change over `3e25f01f900e41232e8eb9780e83412b05ea770c`: PASS, including the Native Image runtime-compilation check, 40 Java smoke tests and 1,649 Protos tests. Its Java selection does not include the new tests.
- [FULL CI 52334882386](https://github.com/protoslang/protos/actions/runs/52334882386), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 52337977449](https://github.com/protoslang/protos/actions/runs/52337977449), attempt 1, on the finalized head: success.
- An earlier run, [52334683394](https://github.com/protoslang/protos/actions/runs/52334683394), stopped at admission because `main` had moved to the baseline above. It did not report a test failure.

## Acceptance criteria

| Criterion | Result |
|---|---|
| `print` shows the confirmed text, alone and inside Arrays, Maps and IdentityMaps | Met |
| Tests cover negative and large Fractions, and Complex numbers with Fraction and Float components, including NaN, infinities and signed zeros | Met |
| What `print` writes for other values does not change | Met: only the two cases were added; a test checks an ordinary object and the `Fraction` and `Complex` prototypes |
| Production Java follows verified Truffle precedent | Met |
| Focal tests and `make check-all` pass | Met |

## Related surfaces

- No specification change: `spec/io/IO_CORE.md` leaves `print` and the textual representation of objects out of its scope.
- No guide, tutorial or example described the old text, so none changed.
- Protos in Protos needs no change. At [`c2522fee19ac0eae4a4fd6a0b8b8b7e4ad1c969e`](https://github.com/protoslang/protos-in-protos/commit/c2522fee19ac0eae4a4fd6a0b8b8b7e4ad1c969e), `src/Printer.protos` passes these numbers unchanged to the `print` of the host, so it shows the new text when it runs on a Protos with this repair. This was read in the source, not run.
