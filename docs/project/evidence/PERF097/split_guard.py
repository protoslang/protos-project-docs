"""PERF097: where the time of the source style guard goes. Usage: split_guard.py PROTOS
Runs an instrumented copy of the port, outside the repository, on 20 fixed commits; two runs of about 20 s."""
import os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

REPO = Path("/workspaces/protos")
HERE = Path(__file__).resolve().parent
RANGE = ["--base", "e72abe2b7~20", "--head", "e72abe2b7"]
SOURCES = "ab4e64f1d"  # the port and the library, whatever the checkout has
ENTRY = "source_style_guard.protos"

CLOCK = """
spent: Map()
calls: Map()
order: []
timed: (name, body) => {
    before: timing.monotonicNanoseconds()
    result: body()
    if(!spent.containsKey(name)) {
        spent[name] = 0
        calls[name] = 0
        order = [...order, name]
    }
    spent[name] = spent[name] + timing.monotonicNanoseconds() - before
    calls[name] = calls[name] + 1
    result
}

Programs: import("./common/Programs.protos")
Programs.probe.timed = timed
Commands: import("std:io/commands")
trueCommand: Commands.command("/bin/true", [], Map(), null)

// The same small program at three levels, inside this process and between its real work.
probes: () => {
    child: timed("probe /bin/true: launch", () => { execution.start("/bin/true", [], Map(), null).value() })
    timed("probe /bin/true: wait for its end", () => {
        child.stdin().close().value()
        child.wait().value()
    })
    timed("probe /bin/true: close its output", () => {
        child.stdout().close().value()
        child.stderr().close().value()
    })
    timed("probe /bin/true: Commands.run", () => { Commands.run(execution, [trueCommand], null, null, [null]).wait().value() })
    timed("probe /bin/true: Commands.capture", () => { Commands.capture(execution, trueCommand).value() })
    timed("probe: a Task that does nothing", () => { (() => { null }).future().value() })
}

styleFamilies: ["""

# Each replacement must match exactly once, so a changed port is reported and not measured wrongly.
EDITS = [
    ("\nstyleFamilies: [", CLOCK),
    ("(total, pattern) => { total + countOf(pattern, code) }", '(total, pattern) => { total + timed("pattern " + pattern.source, () => { countOf(pattern, code) }) }'),
    ("        source = markdownSource(text)", '        source = timed("markdown fences", () => { markdownSource(text) })'),
    ("    code: Code.withoutLiterals(source)", '    code: timed("remove literals", () => { Code.withoutLiterals(source) })'),
    ('        compact: whiteSpace.replaceAll(code, "")', '        compact: timed("remove white space", () => { whiteSpace.replaceAll(code, "") })'),
    ("        requireHelpers: helperCount(requireHelper, compact)", '        requireHelpers: timed("helper require", () => { helperCount(requireHelper, compact) })'),
    ("        if(helperCount(rejectHelper, compact) > 0) {", '        if(timed("helper reject", () => { helperCount(rejectHelper, compact) }) > 0) {'),
    ("        baseText: \"\"\n", "        probes()\n        baseText: \"\"\n"),
    ("            baseText = git.show(base, basePath)", '            baseText = timed("git show", () => { git.show(base, basePath) })'),
    ("familyCounts(pair.head, git.show(head, pair.head))", 'familyCounts(pair.head, timed("git show", () => { git.show(head, pair.head) }))'),
    ("    exceptions: loadExceptions(git, head)", '    exceptions: timed("exceptions, all their work", () => { loadExceptions(git, head) })'),
    ("    pairs: changedPairs(git, base, head)", '    pairs: timed("changed files", () => { changedPairs(git, base, head) })'),
    ("{ report(command, check(git, base, head)) }", """{
        result: timed("WHOLE CHECK", () => { check(git, base, head) })
        for(name in order) {
            command.print("SPLIT " + Text.decimal(spent[name].div(1000000)) + " " + Text.decimal(calls[name]) + " " + name)
        }
        report(command, result)
    }"""),
]

# The inside of each program run. A module has no `timing`, so the entry gives it the clock.
PROGRAMS = [
    ("\nsink: (name) => {", "\nprobe: { timed: (name, body) => { body() } }\n\nsink: (name) => {"),
    ("        command: commandOf(program, arguments, directory, variables)\n        result: Commands.capture(execution, command, input: bytes).value()",
     """        command: probe.timed("  inside: describe the command", () => { commandOf(program, arguments, directory, variables) })
        result: probe.timed("  inside: capture", () => { Commands.capture(execution, command, input: bytes).value() })"""),
    ("text: () => { decoded(program, written) } }", 'text: () => { probe.timed("  inside: decode", () => { decoded(program, written) }) } }'),
]


def main():
    protos = str(Path(sys.argv[1]).resolve())
    log = (HERE / f"split-guard-{time.strftime('%H%M%S')}.log").open("w")
    work = Path(tempfile.mkdtemp(prefix="work-", dir=HERE))

    def say(text):
        print(text, flush=True)
        log.write(text + "\n")
        log.flush()

    try:
        archive = subprocess.run(["git", "archive", SOURCES, "protos/lib", "scripts/automation"], cwd=REPO, check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", str(work)], input=archive.stdout, check=True)
        (work / "scripts/automation").rename(work / "automation")
        text = (work / "automation" / ENTRY).read_text()
        for old, new in EDITS:
            assert text.count(old) == 1, f"the port changed: {old!r}"
            text = text.replace(old, new)
        (work / "automation" / ENTRY).write_text(text)
        programs = work / "automation/common/Programs.protos"
        text = programs.read_text()
        for old, new in PROGRAMS:
            assert text.count(old) == 1, f"the port changed: {old!r}"
            text = text.replace(old, new)
        programs.write_text(text)
        env = {**os.environ, "PROTOS_HOME": str(work), "XDG_CACHE_HOME": str(work / "cache")}
        say(f"{protos}  load {os.getloadavg()}")
        names = subprocess.run(["git", "diff", "--name-only", "--diff-filter=ACMR", RANGE[1], RANGE[3], "--", "protos", "docs/guide", "README.md"],
                               cwd=REPO, check=True, capture_output=True, text=True).stdout.splitlines()
        before = time.monotonic()
        for name in names:
            subprocess.run(["git", "-C", ".", "show", f"{RANGE[3]}:{name}"], cwd=REPO, check=True, capture_output=True)
        say(f"from Python, for reference: git show, {(time.monotonic() - before) * 1000 / len(names):.1f} ms each, {len(names)} files")
        for run in (1, 2):
            before = time.monotonic()
            with (work / "out").open("w+") as out, (work / "err").open("w+") as err:
                child = subprocess.Popen([protos, str(work / "automation" / ENTRY), *RANGE], cwd=REPO, env=env,
                                         stdin=subprocess.DEVNULL, stdout=out, stderr=err)
                _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
                wall = time.monotonic() - before
                out.seek(0), err.seek(0)
                done = subprocess.CompletedProcess([], child.returncode, out.read(), err.read())
            say(f"run {run}: {wall:.1f} s in total, processor {usage.ru_utime:.1f} s user and {usage.ru_stime:.1f} s system, "
                f"peak memory {usage.ru_maxrss // 1024} MB, {usage.ru_minflt} page faults, exit status {done.returncode}")
            rows = [line.split(" ", 3)[1:] for line in done.stdout.splitlines() if line.startswith("SPLIT ")]
            if not rows:
                say(f"FAILED: no times\n{done.stdout[-800:]}\n{done.stderr[-2500:]}")
                raise SystemExit(1)
            for spent, calls, name in sorted(rows, key=lambda row: -int(row[0])):
                say(f"  {int(spent):7d} ms  {calls:>5} calls  {int(spent) / int(calls):7.1f} ms each  {name}")
            for line in done.stdout.splitlines():
                if not line.startswith("SPLIT "):
                    say("  " + line)
        say(f"load at the end {os.getloadavg()}\nlog: {log.name}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
