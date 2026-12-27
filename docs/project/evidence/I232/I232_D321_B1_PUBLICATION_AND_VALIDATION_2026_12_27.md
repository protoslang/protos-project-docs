# I232 / D321-B1 — File permissions, exclusive move and private temporary entries: publication and validation

Historical, non-normative evidence for [I232 #1815](https://github.com/protoslang/protos/issues/1815), which implements [D321-B1](../../decisions/language/D321_B1_FILE_PERMISSIONS_AND_EXCLUSIVE_MOVE_RATIFIED_2026_12_27.md).

## Publication

- [PR #1823](https://github.com/protoslang/protos/pull/1823): merged 2026-12-27 06:12:35 UTC.
- Implementation commit: [`4f45c73c6ad88ab8d5727cbad9f2ed0274e9c74e`](https://github.com/protoslang/protos/commit/4f45c73c6ad88ab8d5727cbad9f2ed0274e9c74e).
- Substantive head, after merging `main` at `45d909a8cb12f37e7aae397ac58f700c0f816be2`: [`cdb8065521da1c75f3fac0bcc417fa7b78ed27a2`](https://github.com/protoslang/protos/commit/cdb8065521da1c75f3fac0bcc417fa7b78ed27a2). The only conflict was in `protos/tutorials/README.md`; the rows of I232 and I233 were both kept.
- Finalized head: [`5254ff356078c8ae1008209a4d87cc1cab84268e`](https://github.com/protoslang/protos/commit/5254ff356078c8ae1008209a4d87cc1cab84268e).
- Integrated revision: [`871a754a57844839659c14fca7c5df1e9e647b5c`](https://github.com/protoslang/protos/commit/871a754a57844839659c14fca7c5df1e9e647b5c), 0.5.11-SNAPSHOT, specification revision 0.1.550.
- The finalized and integrated revisions have the same tree, `20303b2d286bd1d6e47798a37497f51608957bbe`.

## Change

- **Specification, inside I232:** `spec/io/FILESYSTEM.md` section 20.5.
- **`std:io/files`, from 23 to 25 operations:** `setPermissions` and `moveNew` are new, `metadata` has the slot `permissions`, and `copy` and `copyTree` accept `keepPermissions`.
- **Temporary entries:** accessible to their owner only from creation, where the provider has POSIX permissions.
- **Protos and Java:** `moveNew`, the copy policy and the order in which permissions are applied are Protos source. Java observes and changes permissions, creates private entries and exposes this through the private bridge, in the portable and reinforced providers. There is no new production class.
- **Learning materials:** two guide pages, two extended lessons, one extended example and both READMEs.

## Truffle precedent

| Here | Precedent |
|---|---|
| Create a file with initial permissions | GraalPy `EmulatedPosixSupport.openat`: `newByteChannel` with POSIX attributes |
| Read permissions | GraalPy `EmulatedPosixSupport.posixStat` |
| Change permissions, portable provider | GraalPy `EmulatedPosixSupport.fchmodat`: `setPosixPermissions` with link options |
| Create a directory with a mode | TruffleRuby `Dir.mkdir(path, mode)`, which calls the native `mkdir` |
| Change permissions through a descriptor, reinforced provider | TruffleRuby `File#chmod`, which calls the native `fchmod` |

The PR says that the last two had no verified precedent. They were found after the merge, in [TruffleRuby at `3fd2a83e`](https://github.com/truffleruby/truffleruby/tree/3fd2a83eed9932bbf8a187950c7160260f754016/src/main/ruby/truffleruby/core) (`dir.rb`, `file.rb` and `posix_functions.rb`), so the check came later than the Issue required.

**No-follow option:** the source of the default Polyglot filesystem (`NIOFileSystem` in `FileSystems.java` of `oracle/graal`) passes the options and attributes of `setAttribute`, `newByteChannel` and `createDirectory` unchanged to the NIO provider. The default branch was read, not the exact 25.6.5.1 tag. The tests also confirm that a link is refused and its target keeps its permissions.

## Validation

On Linux. The maintainer made the local runs and the agent read their logs.

- **Before merging `main`:** 352 focal Java tests, with 3 skipped (two bind-mount cases and one for Windows). Two failed on outdated counts in existing tests; both were corrected, and their two classes then passed (40 tests). `make check-all` passed with 1,634 Protos tests.
- **Native, before merging `main`:** `make build-native` and `scripts/native-test.sh` passed. `files-permissions-and-moves.protos` passed with both providers. An earlier attempt failed at startup because it used an older executable built from the I233 branch.
- **After merging `main`:** 183 focal Java tests, 0 failures. `make check-all` passed with 1,634 Protos tests.
- [FULL CI 52065385374](https://github.com/protoslang/protos/actions/runs/52065385374), attempt 1: success, 34 of 34 jobs, including the Native regressions.
- [Exhaustive acceptance 52067231802](https://github.com/protoslang/protos/actions/runs/52067231802), attempt 1: success.

## Acceptance criteria

| Criterion | Evidence |
|---|---|
| Both providers, on JVM and Native | `files-permissions-and-moves.protos` in the four combinations. **Met in part for Native:** the cases marked "JVM only" below were not run there |
| Exact nine bits, special bits, umask, links and FIFOs, an entry its owner cannot read | `files-permissions-and-moves.protos` |
| Captured and read-only Filesystems | `tree-capture-verify.protos` and `ProtosNioOrdinaryReadOnlyFilesystemTest`. JVM only |
| `moveNew`: occupied targets, competing moves, target below the source | `files-permissions-and-moves.protos` |
| `moveNew`: target filled after the claim, failure and cancellation around `replace` | `files-move-custody.protos`, with a controlled provider. JVM only |
| `moveNew` between devices | `ProtosFilesystemLanguageConformanceTest`, portable provider. JVM only |
| `keepPermissions`: directories after descendants, private partial result | `files-permissions-and-moves.protos` |
| `keepPermissions`: refusal before any effect without permissions | Implemented by checking the parent of the target first. The test covers a missing parent; no test uses a writable provider without POSIX permissions |
| Temporary entries private from creation | `files-permissions-and-moves.protos` observes the permissions. `ProtosFilesystemLibraryConformanceTest` checks that the creation itself asks for them |
| No-follow option forwarded | See Truffle precedent |

## Not verified

- Windows and macOS. No support is claimed there.
- The two changed lessons and the changed example were not run, and no automated test runs them.
- Performance.
