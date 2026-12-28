# I241 / D328 — `FFI.bindPointer`: publication and validation

Historical, non-normative evidence for [I241 #1927](https://github.com/protoslang/protos/issues/1927), which implements [D328](../../decisions/language/D328_CALL_C_FUNCTION_THROUGH_POINTER_RATIFIED_2026_12_28.md).

## Publication

| | |
|---|---|
| Pull Request | [#1931](https://github.com/protoslang/protos/pull/1931), merged 2026-12-28 17:19:37 UTC |
| Integrated revision | [`e56bc325d5830cd9145388aa0d02792029660fa3`](https://github.com/protoslang/protos/commit/e56bc325d5830cd9145388aa0d02792029660fa3), 0.5.37-SNAPSHOT, specification revision 0.1.555 |
| Base of the change | `905773c2344d1353996dfd428e63101c33fbe21b` |
| Substantive head | `4e4b88f19f22f06176300cbcaf58e49e2dc29ff2` |
| FULL validation of that head | [CI 52343399160](https://github.com/protoslang/protos/actions/runs/52343399160), attempt 1: 34 of 34 jobs |
| Finalized head | `4516a9e5bec190ec1c9727b015c9beef1696403c` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52346012297](https://github.com/protoslang/protos/actions/runs/52346012297), attempt 1: success |
| Tree, equal in the finalized and integrated revisions | `0d48129c0c71cccc8a31011715d06255c2329576` |

## Change

- **Specification, inside I241:** `spec/semantics/FFI.md` has the ratified contract. The public Closures go from thirty-one to thirty-two, and the text on what a pointer capability can do is corrected. `ACTORS.md`, `ERRORS.md` and `MODULES.md` were reviewed and did not change.
- **`std:ffi` (Protos):** `bindPointer` shares the declaration path and the Closure of `bind`. Only the source of the target changes.
- **FFM provider (Java):** one operation, with no new class. A binding made from a pointer checks on each call that the pointer and the anchor are live, and is not kept in the cache of the session.
- **Truffle precedent:** `signature.bind(symbol)` of Truffle NFI, which TruffleRuby uses for pointers in `FFI::Function`.
- **Native Image:** no new C signature.
- **Learning materials:** the `std:ffi` guide, the FFM provider guide, the lesson `08-language-interactions/11-calling-c-function-pointers.protos` and the example `ffi/function-pointers-public.protos`, with their indexes.

## Validation

Local runs, before the Pull Request:

| Check | Result |
|---|---|
| `make check-all`, on the final files over the base above | Passed: 40 Java smoke tests and 1,649 Protos tests |
| `ProtosI144FfmFixtureAbiTest`, which includes the two new tests | 50 passed |
| `make test-protos-lib LIB=ffi` | 12 passed |
| `test_ci_interop.py`, `test_ci_validation_aggregate.py`, `test_validate_native_ffm` | 103, 58 and 77 passed |
| `scripts/native-test.sh` | Passed. The executable was built before the rebase onto [#1926](https://github.com/protoslang/protos/pull/1926) |

The FULL validation also ran the new program, the lesson, the example and the RootActor program on the JVM, and the new program, the unregistered signature, the lesson and the example on Native. All passed.

A first `make check-all` stopped at the limit of 30 files per directory. The two new test programs moved to `protos/tests/foreign-provider/function-pointers/`.

## Cost of a call

One call to `labs` of the C library, on the JVM: 200,000 calls per round and 10 rounds in one process. The second `bind` is the control.

| Last five rounds | Time per call |
|---|---:|
| `bind` | 649 to 664 ns |
| `bindPointer` | 667 to 681 ns |
| `bind`, control | 651 to 660 ns |

Within each round, `bindPointer` took 9 to 22 ns more than `bind`, 1 to 3%. The cause was not isolated.

## Acceptance criteria

| Criterion | Evidence |
|---|---|
| Scalars, `out`, owned results and by-value groups | `ffm-bind-pointer.protos`, on JVM and Native |
| A different Closure per declaration; descriptors are copied | The same program |
| Rejected arguments, pointers and anchors give an ordinary Error without native entry | The same program, with counters in the C fixture |
| Calls after releasing the anchor or the memory of the pointer | The same program |
| Calls after closing the session | `functionPointerBindingsAreNotCachedAndEndWithTheSession`, on the JVM |
| Only an admitted call revokes borrowed pointers | `ffm-bind-pointer.protos` |
| A pointer written by C as a 64-bit integer; an anchor and a pointer from different libraries | The same program |
| An unregistered signature is rejected on Native | `ffm-bind-pointer-unregistered-native.protos` |
| Another Actor cannot use it | `ffm-root-actor.protos`, on the JVM |
| The lesson and the example run | JVM and Native |
| Focal tests under 10 seconds | The two new Java tests took 0.28 and 0.10 s |

## Not verified

- The cost of a call on Native.
- A real function compiled by LLVM. [I243 #1932](https://github.com/protoslang/protos/issues/1932) is the first user of the operation.
