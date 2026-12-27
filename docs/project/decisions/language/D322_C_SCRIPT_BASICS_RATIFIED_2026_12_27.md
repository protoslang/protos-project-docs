# D322-C — Standard Library operations for scripts

Owner-selected and ratified design, 2026-12-27. Durable non-normative decision record. The normative text and the implementation were published by [I233 #1817](https://github.com/protoslang/protos/issues/1817) in [main `72a387ef`](https://github.com/protoslang/protos/commit/72a387ef8e1bb8cb9cd263d6cd973750ea733f1d); see the [evidence](../../evidence/I233/I233_D322_C_PUBLICATION_AND_VALIDATION_2026_12_27.md).

- Owning decision: [D322 #1814](https://github.com/protoslang/protos/issues/1814).
- Comparison and evidence: [decision packet](../../work/D322/D322_SCRIPT_BASICS_PACKET.md), candidate C.
- Product baseline of the decision: `c11b96c87`.
- Normative owners: `VALUES_AND_COLLECTIONS.md`, `COMMANDS.md`, `FILESYSTEM.md` and, where it lists the operations of `hostPaths`, `PROCESS_IO.md` §22.

## Approval

The packet was linked and its four parts were explained in the active interaction of 2026-12-27. The owner was asked to approve D322 with the four parts, as written in the packet, including the changes to D318, D274 and D310. The owner answered "apruebo D322 con las cuatro partes." This is agent-recorded approval provenance, not an owner-authored comment.

## Selected contract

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

**Example**

```protos
command: Commands.command(
    "git", ["rev-parse", "HEAD"], Commands.environment(process.environment()), null
)
result: Commands.capture(execution, command).value()
if(result.status.exitCode() == 0) {
    HostFiles.writeText(hostPaths, "revision.txt", Encoding.UTF8.decode(result.output), Encoding.UTF8).value()
}
```

## GITHUB021 invariant and delta audit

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

The extended and reopened points were named in the question that the owner answered.

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

A public way to collect items in linear time, scalar values as Integers, output and time limits for `capture`, a text form of its result, and other number formats. All can be added later without changing this contract. The text form of `resolve` on Windows is fixed during I233; a doubt returns to the owner.
