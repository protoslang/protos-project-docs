# D322 — Standard Library operations for scripts: decision packet

Durable non-normative decision packet for [D322 #1814](https://github.com/protoslang/protos/issues/1814), prepared 2026-12-27 under GITHUB010/GITHUB021. **The owner approved candidate C on 2026-12-27**; see the [ratification record](../../decisions/language/D322_C_SCRIPT_BASICS_RATIFIED_2026_12_27.md) for the exact contract.

Source revision: [`c11b96c87`](https://github.com/protoslang/protos/commit/c11b96c871e1853044f4d70c99f474387f17ef97). Statements about Protos come from reading source and specification.

## 1. Decision

Which operations that nearly every script needs should Protos offer once, and where?

### Real use

Calls in the 29 entry scripts ported for [I230](https://github.com/protoslang/protos/issues/1780) and their shared modules, 59 files in total. The ports are on a local branch. Counts come from a text search and are approximate.

| Private operation | Calls | Files |
|---|---:|---:|
| Decimal text of an Integer | 104 | 24 |
| Sort Strings | 46 | 20 |
| Read a file as text | 46 | 17 |
| Run a program and keep its output (all variants) | 39 | up to 23 |
| Integer of a decimal text | 35 | 12 |
| Absolute path of a text (starts `realpath`) | 34 | 16 |
| Write a file | 24 | 15 |
| Create missing directories | 13 | 7 |
| Read a file as bytes | 12 | 10 |
| Collect items in linear time | 15 | 3 |
| Scalar values of a String | 2 | 1 |

The decimal text also has private versions in the Terminal editor, the TOML encoder, the Package Tool, benchmarks and examples; most of them encode a JSON number. The order of Strings has private versions in the HTML and logging modules.

## 2. Constraints

- **D318:** `std:text` exports exactly nine functions; more can be added later. A public builder was discarded.
- **D274:** `std:io/commands` exports exactly two functions. It inherits no environment, converts no bytes to text and does not capture whole output.
- **D310-G:** `hostPaths` has one operation, `locate`, which creates nothing and requires the parent to exist. Converting a location back to host text and creating missing parents were deferred.
- **D276:** `std:io/files` does not follow a final link.
- There is no default encoding and no ambient authority.

## 3. Prior art

| System | Running a program | Files and paths |
|---|---|---|
| [Python](https://github.com/python/cpython/blob/main/Doc/library/subprocess.rst) | `run(capture_output=True, input=…)`; a nonzero exit is data | [`write_text`](https://github.com/python/cpython/blob/main/Doc/library/pathlib.rst) does not create parents; `resolve()` accepts a missing remainder |
| [Go](https://github.com/golang/go/blob/master/src/os/exec/exec.go) | `Output()` answers bytes; a nonzero exit is an error | [`WriteFile`](https://github.com/golang/go/blob/master/src/os/file.go) does not create parents; [`Abs`](https://github.com/golang/go/blob/master/src/path/filepath/path.go) is lexical |
| [Rust](https://github.com/rust-lang/rust/blob/master/library/std/src/process.rs) | `output()` answers status and bytes; only a failure to start or to read is an error | [`fs::write`](https://github.com/rust-lang/rust/blob/master/library/std/src/fs.rs) does not create parents; `canonicalize` requires existence |
| [Ruby](https://github.com/ruby/ruby/blob/master/lib/open3.rb) | `capture3` answers output, errors and status | Not consulted |
| [Elixir](https://github.com/elixir-lang/elixir/blob/main/lib/elixir/lib/system.ex) | `cmd` answers output and status | Not consulted |
| [Node.js](https://github.com/nodejs/node/blob/main/doc/api/child_process.md) | Captures with a `maxBuffer` limit | Not consulted |

Development branches were read on 2026-12-27. All of them capture output with one call. Python, Rust, Ruby and Elixir answer a nonzero exit as data. The file functions of Python, Go and Rust leave parent directories to a separate call.

## 4. Candidates

- **A.** No change. Each program keeps its own helpers.
- **B.** One module for scripts, such as `std:script`, with everything and with text and UTF-8 by default.
- **C.** Small additions where each subject already lives, one small module for files named by text, and one new `hostPaths` operation. **Selected.**
- **D.** C without the file module and without the `hostPaths` operation.
- **E.** Messages on `Integer`, `String` and the execution capability.

### Exact contract of C

**1. `std:text`: three more functions**

| Function | Result |
|---|---|
| `decimal(value)` | Shortest decimal text of an Integer of any size, with `-` when negative |
| `integer(text)` | The Integer of a text that is exactly an optional `-` and one or more ASCII digits. `null` for any other String. Leading zeros are admitted |
| `precedes(left, right)` | Whether `left` comes before `right` in Unicode scalar order. A proper prefix comes first; equal Strings answer `false` |

An argument of the wrong type signals `Error`. Nothing depends on a locale. `precedes` can order an Array with `Arrays.sort`.

**2. `std:io/commands`: two more functions**

```text
Commands.capture(execution, command, input: null) -> Future of { status, output, errors }
Commands.environment(environment) -> Map
```

- `capture` runs one command description. `input` is `Bytes`, copied at the call, or `null` for no input.
- The result is frozen. `status` is the verified `ExitStatus`; `output` and `errors` are the complete `Bytes`. A nonzero exit or an end by signal is a result, not an error.
- If the program cannot start, or a transfer fails, the Future fails with the `error` of the underlying run.
- Cancelling the Future follows COMMANDS §10. All output stays in memory, so large output still belongs to `run`.
- `environment` answers a new open Map with the entries of `process.environment()`, which the program can change and pass to `command`. Inheritance stays explicit.

**3. New module `std:io/host_files`: five functions, each answering a Future**

```text
HostFiles.readText(hostPaths, text, encoding, followLink: false)
HostFiles.readBytes(hostPaths, text, followLink: false)
HostFiles.writeText(hostPaths, text, content, encoding)
HostFiles.writeBytes(hostPaths, text, bytes)
HostFiles.createDirectories(hostPaths, text)
```

- `text` has the meaning and errors of `hostPaths.locate`. Reading and writing then behave as the functions of `std:io/files`: writing replaces the contents in place and is not atomic.
- Writing does not create directories. `createDirectories` creates every missing one and accepts existing ones. A `..` after a missing component fails with `InvalidIOArgument`.
- Write operations answer `null`.

**4. `hostPaths.resolve(text) -> Future of String`**

- Answers the absolute host text of an entry, with links resolved, including a final one. A missing remainder is appended as it is written; a `..` in that remainder fails with `InvalidIOArgument`.
- Creates nothing and gives no authority. It adds one operation to the capability, with a Java implementation.
- A loop of links or a directory that cannot be read fails with `IOError`. A result that is not representable as a String fails with `InvalidIOArgument`.

### Example

```protos
command: Commands.command(
    "git", ["rev-parse", "HEAD"], Commands.environment(process.environment()), null
)
result: Commands.capture(execution, command).value()
if(result.status.exitCode() == 0) {
    HostFiles.writeText(hostPaths, "revision.txt", Encoding.UTF8.decode(result.output), Encoding.UTF8).value()
}
```

## 5. Scores (1–5)

Confidence is high, except runtime cost and evidence for `resolve`, which are medium.

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| Correctness | 2 many copies, some partial | 3 hidden defaults | 5 one contract each | 5 same, fewer | 4 one contract |
| Protos alignment | 3 unchanged | 1 default encoding and one large module | 4 functions over capabilities | 5 no new capability operation | 2 larger Core |
| Pay for what you need | 2 need unmet | 2 all or nothing | 4 justified by use | 4 leaves measured needs | 3 every value carries it |
| Grow as you need | 3 more copies | 2 hard to reduce | 5 additive | 5 additive | 3 additive in Core |
| Future options | 4 open | 2 fixes a bundle | 4 fixes eleven names | 4 fixes five names | 2 fixes Core names |
| Scalability | 2 quadratic helpers | 3 unlimited capture | 4 `run` remains for large output | 4 same | 4 same |
| Simplicity | 2 private rules everywhere | 3 one place, mixed subjects | 4 found by subject | 3 path work stays split | 4 direct |
| Portability | 2 needs `realpath` | 3 depends on contents | 4 works without external tools | 2 needs `realpath` | 4 independent |
| Runtime cost | 2 one more process per path | 3 larger import | 4 small imports | 3 one more process per path | 5 native |
| Operability | 2 errors differ | 3 uniform, hidden choices | 5 uniform and explicit | 4 uniform | 4 uniform |
| Reversibility | 5 nothing adopted | 2 bundle to keep | 4 additive | 5 additive | 1 Core to keep |
| Evidence | 3 current ports | 3 scripting libraries | 5 five systems and measured use | 4 same, partial | 3 object languages |
| Total | 32 | 30 | **52** | 48 | 39 |

**Red flags:** B is overengineered. A is underengineered. In C, only `resolve` needs Java; it is separable.

## 6. Incremental design

- **Smallest sufficient solution:** parts 1 and 2. Part 3 is justified by 95 calls and by `createDirectories`, which `locate` cannot express in one step. Part 4 is justified by 34 calls in 16 files that otherwise start a program.
- **If omitted today:** every part can be added later without changing an existing contract. The cost of waiting is that ports and programs keep private copies.
- **What would have to be rewritten later:** the shared modules of the ports, not each script.
- **Complexity to regret:** time limits, output limits or a default encoding, added before a program needs them.

| Left out | Present alternative |
|---|---|
| Collect items in linear time | A private helper; D318 discarded a public builder |
| Scalar values as Integers | A private helper; used by one script |
| Output of a program to a file | `Commands.run` with an open File as `stdout` |
| Output left on the streams of the Process | `Commands.run` with `process.stdout()` and `process.stderr()` |
| Output limit and time limit | `Commands.run` with an own writer and `stop()` |
| Absent entry, kind, listing and removal by text | `hostPaths.locate` with `std:io/files` |
| Grouped digits, other bases, padding | None; no measured need |

## 7. Stress and failure

- **Large output:** `capture` can exhaust memory. The escape path is `run`; an optional limit can be added later.
- **Both streams full:** `run` already reads both at once, so `capture` cannot block on one of them.
- **A descendant keeps the output open:** `capture` waits, as `run` does.
- **Race after `resolve`:** the answer describes one moment. It is for messages and for arguments of other programs, not a check before use.
- **Actors and other Processes:** they receive nothing new, because `hostPaths` and `execution` are not inherited.
- **Windows:** `resolve` accepts the forms that `locate` accepts. Its text form must be fixed during implementation; a doubt returns to the owner.
- **What would make us regret C:** if text output is nearly always wanted, decoding by hand is repetitive. A text form can be added later.

## 8. GITHUB021 invariant and delta audit

| Earlier decision | Result |
|---|---|
| D318: exactly nine functions, no conversions | **Extended** to twelve. Conversion happens only when `decimal` or `integer` is called |
| D274: exactly two functions, no whole-output capture | **Reopened** for `capture` and `environment` |
| D274: explicit execution and environment, no text conversion, custody and cancellation | Preserved; `capture` is built on `run` |
| D310-G: one operation on `hostPaths` | **Reopened** for `resolve` |
| D310-G: `locate` creates nothing and gives the writable parent | Preserved. `createDirectories` uses the authority already given |
| D276: a final link is not followed | Preserved by default; `followLink: true` is explicit, as in D310-G |
| D141: no builder, interpolation or implicit conversion | Preserved |
| Core `Integer` and `String` | Preserved |

Approval of C must cover the three reopened or extended points.

## 9. Consequences

- **Normative owners:** `VALUES_AND_COLLECTIONS.md`, `COMMANDS.md`, `FILESYSTEM.md` and, for `resolve`, `PROCESS_IO.md` §22 if it lists the operations.
- **Implementation:** parts 1 to 3 in Protos source. Part 4 needs Java and its Truffle precedent check.
- **Existing copies:** the private versions in the library and the tools can use `std:text` where their rules are equal.
- **Compatibility:** additive; no existing program changes.

## 10. Strongest argument against C

It spreads the needs of one kind of program over three modules and one capability. A newcomer who wants "run git and save the result" must know all of them, while `std:script` would be one import. C is still preferred because each piece also serves programs that are not scripts, and a convenience module could be built over it later.
