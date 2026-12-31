# I275 — The experimental command `protos-llvm`

Historical, non-normative evidence for [I275 #2058](https://github.com/protoslang/protos/issues/2058), which delivers the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) as a command that compiles and runs a file. It changes neither the language nor the generated code.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I272) | [`a482a97eda4a6cee194aa9a63a0ed8e602ae41d7`](https://github.com/protoslang/protos-in-protos/commit/a482a97eda4a6cee194aa9a63a0ed8e602ae41d7) |
| Command, distribution, tests, example and README | [`aec2475cd64a3a5908574af14c31daa6632baa7f`](https://github.com/protoslang/protos-in-protos/commit/aec2475cd64a3a5908574af14c31daa6632baa7f) |

Protos v0.5.56 and its Standard Library, LLVM 23.1.7, GCC 16.2.1, Linux 7.3.11 x86-64.

## 2. What it has

- `bin/protos-llvm` is a shell script. It checks the file, the installation and the tools, runs the native compiler, `opt`, `llc` and `cc` in a new temporary directory, and then runs the program. `protos` is a link to it.
- `make distribution` puts the script, the native compiler, the runtime and prelude, the Standard Library and both licenses in `target/protos-llvm`, which can be moved. Its `SOURCE.txt` has the revision. Protos is needed only to build it.
- The compiler now reports a syntax error with its file, line, column and code, also in an imported file.
- The command accepts only a file and the arguments of its program, and `--help`. It rejects any other option.

The program takes the place of the script with `exec`, so its signals, streams and status are its own. Nothing can clean up afterwards, so the temporary directory is removed before, and the program runs from a file that is already open, through `/proc/self/fd`.

## 3. Precedents

| Choice | Precedent |
|---|---|
| The compiled program replaces the process | Zig 0.13.0, `runOrTest` in `src/main.zig`, with `execve`; read in an extracted summary, not in the exact text. Cargo has the same operation, `exec_replace` in `crates/cargo-util/src/process_builder.rs`; its use by `cargo run` was not checked |
| A temporary executable that is deleted | Crystal, `run_command` and `execute` in `src/compiler/crystal/command.cr` |
| The script finds its installation through links | Crystal, `bin/crystal` |

Crystal waits for the program and deletes the executable afterwards. Deleting it before `exec` joins both choices. No precedent of exactly that was looked for.

## 4. Results

| Check | Result |
|---|---|
| `make test` | 132 passed, 0 failed |
| `make test-native`, `make test-native-library`, `make test-native-self` | Pass |
| `make test-conformance-native` | 1399 pass, 80 without support, 2 with another result and 2 files that do not load, the same totals as the baseline |
| `make test-native-launcher` | Pass |

They ran on the working tree before the commit. The regression checks ran before the link `protos` and before the script learned to find the distribution from the sources. Neither change touches the compiler. No test covers running `bin/protos-llvm` from the sources.

`make test-native-launcher` copies the distribution to a directory with a space in its name and calls it through a link. Its environment has only a `PATH` with links to `as`, `cc`, `dirname`, `ld`, `llc`, `mktemp`, `opt`, `readlink` and `rm`, so neither Protos nor Java is found. It checks:

- the same output, error output and status as Protos for Hello World, and for a program with arguments that have spaces, Unicode and shell characters, standard input, local and library imports, a file, Futures and the status 7, also from another directory and with an absolute path;
- a missing source, a directory, syntax errors, a missing import, something without support, an Error of the program, a missing tool, a tool that fails and an incomplete installation, each with its status and message;
- four programs with the same file name at once;
- SIGTERM while it compiles and while the program runs;
- no temporary files left after any of them.

## 5. Cost of a run

Seconds, median of three runs of each program from the distribution of `aec2475`, alternating both, with `bash -x` and the time of each command. The command keeps no cache, so each run compiles everything. The files were already in the memory of the system.

| Step | Hello World | `tests/launcher/Everything.protos` |
|---|---:|---:|
| Protos to LLVM IR | 0.365 | 1.017 |
| `opt` | 1.268 | 2.701 |
| `llc` | 1.382 | 3.328 |
| `cc`, which links | 0.020 | 0.034 |
| The program, approximately | 0.003 | 0.009 |
| Total | 3.030 | 7.037 |

The totals were 2.954, 3.169 and 3.030 s, and 7.037, 7.000 and 7.301 s. `opt` and `llc` take most of the time, because the prelude is compiled with every program.

## 6. Limits

- It is only for Linux x86-64 with `/proc`, and needs LLVM, a C compiler, libgc and libgmp.
- The temporary directory has to allow executables.
- The program has the permissions of any executable. There are no options to limit them.
- Only the part of Protos that the native backend supports works. Anything else fails with a message.

## 7. Maintained documentation

- Updated: the README of `protos-in-protos`, with the command, its installation, requirements and limits, and the new example `examples/helloworld.protos`.
- Unchanged: the specification, the public API, and the guides, tutorials and examples of `protoslang/protos`. They describe the reference command and do not mention this backend. The language and its library do not change.
