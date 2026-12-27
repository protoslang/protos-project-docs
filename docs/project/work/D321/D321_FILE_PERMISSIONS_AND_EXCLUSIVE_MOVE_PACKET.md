> Historical copy of the proposal exactly as published in [D321 #1813](https://github.com/protoslang/protos/issues/1813#issuecomment-8110755398) on 2026-12-27. Its "not selected" wording describes the state before the approval. See the [ratification](../../decisions/language/D321_B1_FILE_PERMISSIONS_AND_EXCLUSIVE_MOVE_RATIFIED_2026_12_27.md).

# Decision proposal D321-B1 (not selected; waiting for exact owner approval)

Research revisions: `protos` c11b96c871e1853044f4d70c99f474387f17ef97, `protos-project-docs` 81e8f03224290d35a22b0dedd2deabd504a50634. Nothing was built or run. No specification or code changed.

## 1. Decision and need

Choose the second set of `std:io/files` operations after D276. Real use found:

| Need | Evidence |
|---|---|
| Read, set and copy permissions | I230 #1780: four ports start `stat`, `find`, `chmod` or `cp`. AUD027: 16 scripts |
| Move a finished directory to a name that must not exist | I230: the artifact set starts `mv` |
| Private temporary entries | Python scripts use `tempfile`, which creates them private; Protos does not promise it |
| Create links | One non-test script, `dist/validate_native.py`. It links to host tools **outside** its directory, so confined links would not serve it. The other uses are tests |
| `touch`, overwriting copy | Only `touch` in tests; no port needs overwriting copy |

## 2. Proposed contract

No new Core selector, Error category, permission flag, authority or CLI option. The module goes from 23 to 25 operations.

**2.1 `metadata` gains the slot `permissions`.** It is an Integer from `0` to `0o777` for a regular file or directory, from the same observation as the other slots. It is `null` for links, other entries, captured Filesystems and providers without POSIX permissions, such as Windows. Set-user-ID, set-group-ID and sticky bits are not reported.

**2.2 `setPermissions(fs, path, permissions)` answers a Future of `fs`.**
- `permissions` must be an exact Integer from `0` to `0o777`; otherwise `InvalidIOArgument` before any effect.
- It sets exactly those nine bits on one existing regular file or directory. The process umask does not apply. Special bits are cleared.
- No link is followed. A link, another kind of entry, an absent entry, a read-only or captured Filesystem, or a provider without POSIX permissions fails with `IOError`.
- The provider must open the entry to change it. An entry that its owner can neither read nor write therefore may fail with `IOError`; there is no fallback by pathname.
- The change is the commitment point. Nothing is restored afterwards.

**2.3 `moveNew(fs, source, target)` answers a Future of `fs`.** It moves an entry within one Filesystem and never replaces an entry that already existed.
- The empty Path, `target` equal to `source`, or `target` below `source` fail with `InvalidIOArgument`.
- The source must exist. It then claims `target` with one exclusive creation: an empty directory for a directory, an empty regular file for anything else. An occupied name fails with `IOError` and is not changed.
- It then applies the existing atomic `replace` of section 20.3 over that claim.
- **The move is exclusive, not one single transition.** Another program can briefly see the empty claim. A forced termination can leave it.
- If `replace` does not commit, the claim is removed only while it is still an empty directory or an empty regular file, and the original Error is kept. Cancellation observes the exact `replace` Future first, so a committed move is never undone.
- Exclusive creators that compete for the name are safe. A directory that receives entries after the claim makes the move fail without loss. A program that opens the claimed **file** and writes to it before the replacement loses that content; so does one that replaces the claim by name.
- A provider that cannot replace an empty directory atomically, expected on Windows, fails with `IOError`. Moves across devices also fail. Nothing is copied instead.

**2.4 `copy` and `copyTree` gain `keepPermissions: false`.**
- With `true`, each created file or directory receives the observed permissions of its source. The files are created owner-only and get their final permissions after their content is written and closed. Directories get theirs after their descendants.
- Missing permission support in the source or target fails with `IOError` before any destination effect.
- Times, owner, ACL and special bits are not copied. A failure can leave a partial, owner-only result.
- With `false`, behavior is unchanged.

**2.5 Temporary entries become private.** Where the provider has POSIX permissions, `createTemporaryFile` and `createTemporaryDirectory` create the entry owner-only (at most `0o600` and `0o700`) in the creation itself. Elsewhere, nothing is promised. **Compatibility:** a temporary file later moved into place keeps `0o600`; the program must call `setPermissions` first. The guide, tutorial and example must say so.

## 3. Constraints and invariant check

| Recorded invariant | Result |
|---|---|
| D276: exact `metadata` slots; no permissions; temporaries promise no privacy | **Changed** by 2.1, 2.4 and 2.5; approval must cover this |
| D276: 23-operation surface (with D294) | **Changed** to 25 |
| D041, section 20.3: atomic `replace`, final entries, no implicit order | Preserved; `moveNew` composes it |
| D280, section 20.1: one provider, no bypass, fail instead of emulating a guarantee | Preserved. `moveNew` does not claim a single transition |
| D276: no rollback or deletion by stale name | **Narrow change**: `moveNew` removes its own empty claim |
| PLAT072, PLAT073, Landlock grant | Preserved; mode changes use a confined descriptor |
| D170, D171, D250, D294 | Preserved; `publishBytes` is unchanged |

## 4. Provider findings

- **The portable provider is the default** and the one behind `hostPaths`. A feature only for the reinforced provider would not serve the scripts.
- JDK 25 `UnixFileSystem.move` without `ATOMIC_MOVE` checks the target and then renames. With `ATOMIC_MOVE` it replaces. It offers no atomic no-clobber move.
- JDK 25 changes permissions without following links by opening the entry and calling `fchmod`. That gives the limit in 2.2.
- `rename(2)` lets a directory replace only an **empty** directory. This makes the claim safe for directories.
- The reinforced provider already has `fchmod`, private creation and `renameat2`.

## 5. Prior art

| System | Relevant behavior | Use here |
|---|---|---|
| Go `os.Root` | Has `Chmod`, `Rename`, `Symlink`; creation does not check the link target, access does; documents a `Chmod` race inside the root | Confined permissions are normal; links need a full resolver |
| Rust `cap-std` | Rejects absolute link targets and hides them when read | Same |
| Rust `rename_noreplace` | Experimental; native calls on Linux and Apple | Native route is recent and depends on the platform |
| .NET | Unix mode marked unsupported on Windows; `File.Move` without overwrite uses `link` and `unlink`, two steps | Precedent for failing on Windows and for a two-step exclusive move |
| Python | `os.rename` replaces on Unix and fails on Windows; `tempfile` is private | Shows the portability problem; supports 2.5 |
| Deno | Creating a link needs full read and write permission, after a past sandbox escape | Links are an authority question |
| WASI | Paths relative to a handle; no confirmed general `chmod` | Permissions can be left out where not portable |
| Java NIO | See section 4 | Actual provider |

Sources: [Go Root](https://go.googlesource.com/go/+/master/src/os/root.go), [cap-primitives symlink](https://docs.rs/cap-primitives/4.0.2/src/cap_primitives/fs/symlink.rs.html), [Rust rename_noreplace](https://doc.rust-lang.org/nightly/std/fs/fn.rename_noreplace.html), [.NET FileSystem.Unix](https://source.dot.net/System.Private.CoreLib/src/libraries/System.Private.CoreLib/src/System/IO/FileSystem.Unix.cs.html), [.NET SetUnixFileMode](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.setunixfilemode), [Deno security](https://docs.deno.com/runtime/fundamentals/security), [WASI filesystem](https://github.com/WebAssembly/wasi-filesystem), [rename(2)](https://man7.org/linux/man-pages/man2/renameat.2.html), [MoveFileEx](https://learn.microsoft.com/windows/win32/api/winbase/nf-winbase-movefileexa), [Go CreateTemp mode](https://golang.org/issue/66784).

## 6. Candidates

- **S. Status quo:** keep starting `chmod`, `stat`, `cp` and `mv`.
- **A. Permissions only:** 2.1, 2.2, 2.4 and 2.5.
- **B1. Recommended:** A plus `moveNew`.
- **C. Whole original scope:** B1 plus links, followed metadata, `touch`, overwriting copy and a native no-clobber rename.

Rejected parts:
- **Links (group 2).** Creating them is not shown to be safe on the portable provider. It checks each directory and then opens by pathname, and section 20.1 assumes that nobody, guest code included, introduces a link during an operation. A guest able to create links could break that and leave the root. By the rule in this Issue, the group leaves the scope. Followed metadata leaves with it. Reading a target has no demonstrated need.
- **Native no-clobber rename.** On the portable provider it would bypass the authorized provider and need a PLAT. On the reinforced one alone it would not serve the scripts.
- **`link` plus `unlink`.** Works for files, not for directories, which is the real need.
- **`touch` and overwriting copy.** No current need. The portable provider cannot set times on an open File. A temporary file plus `replace` already covers overwriting.
- **An option for private temporaries.** One more parameter for a safer default that comparable libraries already use.

## 7. Scores (1 to 5)

| Criterion | S | A | B1 | C | Reason |
|---|---:|---:|---:|---:|---|
| Correctness | 5 | 5 | 4 | 2 | B1 shows a brief claim; C can break confinement |
| Protos alignment | 2 | 4 | 5 | 2 | B1 composes existing operations |
| Present need | 2 | 3 | 5 | 2 | A lacks the move; C adds unused parts |
| Incremental growth | 4 | 5 | 5 | 3 | Links can be added later |
| Future options | 4 | 5 | 4 | 3 | `moveNew` fixes a weaker visibility promise |
| Scalability | 3 | 5 | 5 | 4 | S starts processes |
| Simplicity | 4 | 5 | 4 | 2 | C adds link resolution |
| Portability | 2 | 4 | 4 | 2 | Windows support is partial (MEDIUM) |
| Runtime cost | 2 | 5 | 4 | 4 | `moveNew` makes a few extra calls |
| Failure behavior | 3 | 5 | 4 | 2 | A claim can remain after a forced end |
| Deferral and reversibility | 4 | 4 | 4 | 2 | Links are hard to withdraw |
| Evidence | 5 | 4 | 4 | 2 | Not yet run (MEDIUM) |
| **Total** | 40 | 54 | 52 | 30 | |

A scores slightly higher than B1 but does not meet a requirement that exists today, so the total does not decide.

## 8. Stress and incremental analysis

- **Smallest sufficient solution:** B1. Each part has a use in section 1; private creation is also needed so that `keepPermissions` never exposes private content.
- **Added later without breaking the model:** links, `touch`, overwriting copy, owner and ACL. All are new operations.
- **What later work must rewrite:** links need confined resolution in the portable provider. Building it now would add complexity for one script that B1 could not serve anyway.
- **Many Tasks, Actors or processes:** no shared state or lock. Competing `moveNew` calls to one name have at most one winner.
- **Large trees:** `copyTree` keeps its budgets; `keepPermissions` adds one observation and one change per entry.
- **What would make us regret B1:** a program that treats the existence of the target as "finished". **Escape:** a provider may later use one native transition, since the contract allows but does not require the visible claim.
- **Cost when unused:** one extra slot in `metadata`; nothing at startup.

## 9. Implementation and acceptance

One LIB Issue, one branch, one PR; no PLAT. `moveNew` and the copy policy are Protos source. Java changes are limited to the permission observation, the permission change and private creation in both writable providers, plus their private bridge. Each needs the Truffle precedent required by `src/AGENTS.md`, which this research has not established.

Checks: both providers on JVM and Native; special bits; links and FIFOs refused; entry without read permission; umask; private from creation; competing moves; target filled after the claim; cancellation around `replace`; different devices; captured and read-only Filesystems; Windows and macOS before claiming support.

## 10. Limits of this research

- `FILESYSTEM.md` was read in full; `IO_CORE.md` in part (its section 8 onward was only partly read); `PROCESS_IO.md` only by its Filesystem clauses.
- Prior art comes from search extracts of the linked pages, not complete reads. JDK behavior was read in the installed JDK source.
- How the default Polyglot provider forwards the no-follow option was not inspected. Windows behavior was not tested. Both are acceptance gates.

## 11. Strongest argument against

`moveNew` can look atomic and is not: a reader can see an empty target. Waiting for a native primitive would give a stronger promise. I still recommend B1, because no pre-existing entry is lost, the default provider can support it, and the name can later gain the stronger behavior.

## Approval requested

Exact approval of **D321-B1**: sections 2.1 to 2.5, including the changes to D276 in section 3 and the removal of links, followed metadata, `touch` and overwriting copy from this scope back to INC008.
