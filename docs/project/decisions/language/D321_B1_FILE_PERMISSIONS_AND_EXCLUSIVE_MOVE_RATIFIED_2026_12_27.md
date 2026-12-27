# D321-B1 — File permissions, exclusive move and private temporary entries

Owner-selected and ratified design, 2026-12-27. Durable non-normative decision record. The normative text and the implementation were published by [I232 #1815](https://github.com/protoslang/protos/issues/1815) in [main `871a754a`](https://github.com/protoslang/protos/commit/871a754a57844839659c14fca7c5df1e9e647b5c); see the [evidence](../../evidence/I232/I232_D321_B1_PUBLICATION_AND_VALIDATION_2026_12_27.md).

- Owning decision: [D321 #1813](https://github.com/protoslang/protos/issues/1813).
- Comparison and evidence: [decision packet](../../work/D321/D321_FILE_PERMISSIONS_AND_EXCLUSIVE_MOVE_PACKET.md), candidate B1.
- Product baseline of the research: [`c11b96c87`](https://github.com/protoslang/protos/commit/c11b96c871e1853044f4d70c99f474387f17ef97).
- Normative owner: `spec/io/FILESYSTEM.md` section 20.5.
- Continues [D276-L2-R1](D276_L2_R1_FILESYSTEM_PATH_LIBRARY_RATIFIED_2026_12_03.md).

## Approval

The exact proposal was published in the Issue and summarized to the project owner in the active interaction. The question named the changes to D276 and the removal of links, `touch` and overwriting copy. The owner answered "apruebo D321-B1 tal como está publicada". This is agent-recorded approval provenance, not an owner-authored comment.

## Selected contract

Sections 2.1 to 2.5 of the packet are the exact contract. In summary, for `std:io/files`:

| Change | Contract |
|---|---|
| `metadata` | New slot `permissions`: Integer from `0` to `0o777`, or `null` when there are none |
| `setPermissions(fs, path, permissions)` | Sets those nine bits on one regular file or directory, without following links |
| `moveNew(fs, source, target)` | Claims an unoccupied name with an empty entry, then applies the atomic `replace`. Exclusive, but not one single transition |
| `copy`, `copyTree` | New option `keepPermissions: false` |
| Temporary entries | Owner-only from creation where the provider has POSIX permissions |

The module goes from 23 to 25 operations. There is no new Core selector, Error category, permission flag, authority or CLI option.

## Invariant check

| Earlier decision | Result |
|---|---|
| D276: exact `metadata` slots, no permissions, no privacy promise for temporary entries, no deletion by name | Changed by the approved contract |
| D276 and D294: 23-operation surface | Changed to 25 |
| D041: atomic `replace` | Preserved; `moveNew` composes it |
| D280: one authorized provider, no bypass, no emulated guarantee | Preserved |
| PLAT072, PLAT073 | Preserved; no new platform decision |
| D170, D171, D250, D294 | Preserved |

## Accepted consequences

- Another program can briefly see the empty claim of `moveNew`, and a forced termination can leave it. Content that another program writes into a claimed file before the replacement is lost.
- A temporary file moved into place keeps `0o600` unless the program calls `setPermissions` first.
- Windows has no permissions here, and moving a directory there is expected to fail.

## Not selected

Links, metadata that follows links, `touch`, overwriting copy and a native no-clobber rename stay in [INC008 #1267](https://github.com/protoslang/protos/issues/1267). Creating links was not shown to be safe on the portable provider.

## Open before implementation

The Truffle precedent for each Java change and the forwarding of the no-follow option by the default Polyglot provider are not established. `IO_CORE.md` and `PROCESS_IO.md` were read only in part, and the prior art comes from search extracts. I232 owns these checks. No build, test or Windows check was run.
