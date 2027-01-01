# I278 — Time, entropy, files and external processes in native code

Historical, non-normative evidence for [I278 #2073](https://github.com/protoslang/protos/issues/2073). Programs of `protos-llvm` have `clock`, `timing`, `entropy`, `filesystem`, `hostPaths` and `execution`.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I277) | [`9fa930bf461999e25d8a50a3fcc33a991731cfa4`](https://github.com/protoslang/protos-in-protos/commit/9fa930bf461999e25d8a50a3fcc33a991731cfa4) |
| Deadlines, clocks and entropy | [`5ecf276dd47559bcd9440765f028b0212ab4cf2b`](https://github.com/protoslang/protos-in-protos/commit/5ecf276dd47559bcd9440765f028b0212ab4cf2b) |
| Files | [`031eb1fbf3c4436e98b3da857624c4ddc97c1fe4`](https://github.com/protoslang/protos-in-protos/commit/031eb1fbf3c4436e98b3da857624c4ddc97c1fe4) |
| External processes | [`962599373468020a2edaeb91ef9707b8f5cd2eba`](https://github.com/protoslang/protos-in-protos/commit/962599373468020a2edaeb91ef9707b8f5cd2eba) |

LLVM 23.1.7, Linux x86-64. The conformance tests and their library are those of `protoslang/protos` at `6bde58650f83042752af7cef7f3894bf7e319b45`, the revision of the Issue. The other tests and the examples used `7d26f00cf9b975a98c89729a52d26b04374f66e0`. The commits of files and processes are on top of [`2e54b3a`](https://github.com/protoslang/protos-in-protos/commit/2e54b3a09bf4c2b20813e9fe15f31704860570ba), of I280, and were tested with it.

## 2. Results

Agents and the owner ran these checks.

- Conformance as native code at `962599373468020a2edaeb91ef9707b8f5cd2eba`: **7833 passed**, 0 without support, 0 different, 0 files that do not load.
- `test-native`, `test-native-library`, `test-native-self`, `test-native-launcher`, `test`, `test-library` and `test-files` pass.
- The 18 files of the Issue give the same output and status as `protos`, and finish as their text says. Those of processes, `library-files` and `cli-confined-data` also ran with their arguments, in clean directories and, for `hidden-secret`, also with a terminal.
- New native tests cover deadlines, entropy, files, children, groups, more than 256 open files, and the end of a program with children alive. Those of clocks and of children also run with one processor.
- A program that waits 5 seconds for a child uses about 3 ms of processor.

## 3. Design

- Each capability is an optional file of the prelude, in Protos. Only the programs that can have it have its code, and only the file of the program receives it.
- A thread without ready Tasks sleeps in `poll` until something is ready or the nearest deadline.
- The Filesystem is the portable one of FILESYSTEM.md §20.1, as the default of `protos`.
- Only the first thread starts children and uses their pipes. The other domains send it their operations.
- The new LLVM IR declares functions of the system and calls them. The Issue has the precedent of each one in Crystal, Rust, Zig, Tokio, mio or LLVM.

## 4. Decisions of the owner

On 2027-01-01:

- The Issue closes with the suite of its fixed revision.
- A program can have 16 children at once, as in `protos`. Another one gives `IOCapacityExhausted`.
- The thread can wait while `posix_spawn` starts a child.
- An empty executable or directory, and an environment name that is empty or has `=`, give `InvalidIOArgument`, as in `protos`. The specification does not say it yet: [I284 #2083](https://github.com/protoslang/protos/issues/2083).

## 5. Errors found on the way

- A directory with more than 16 entries corrupted memory.
- `poll` received only the first octet of a file number, so a number from 256 on was wrong.
- A relative entry of `PATH` counted from the directory of the child.
- `setPermissions` failed for a file that its owner can only write.
- The operations of a closed File gave another Error.

## 6. Limits

- A failure inside the runtime, which no handler receives, does not ask the children that still run to end.
- An empty or relative directory of a child is not accepted.
- With the suite of protos `7d26f00cf`, 19 tests and 8 files needed the text of objects, which [I283 #2082](https://github.com/protoslang/protos/issues/2082) added later.

## 7. Specification and maintained documentation

- Updated: the README of `protos-in-protos`.
- The guides, examples and tutorials describe `protos`, and do not mention `protos-llvm`, so they do not change.
