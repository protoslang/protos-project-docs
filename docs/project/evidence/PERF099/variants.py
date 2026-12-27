#!/usr/bin/env python3
"""variants.py NAME [LIBDIR]: variants/NAME (a copy of the library) and
variants/NAME-timed (the same with phase timers). Without LIBDIR: this checkout."""
import pathlib, shutil, sys
here = pathlib.Path(__file__).resolve().parent
name = sys.argv[1]
lib = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "/workspaces/protos/protos/lib/markdown")
main = (here / "Main.protos").read_text()
PHASES = "load prepare blocks tasks inlines calls scan resolve extend materialize verify".split()

def program(target, library, timed):
    text = main.replace("@LIB@", library)
    text = text.replace("@CLOCK@", 'Clock: import("./markdown/internal/Clock.protos")\nClock.state.timing = timing' if timed else "")
    text = text.replace("@RESET@", "Clock.reset()" if timed else "")
    report = "\n        ".join('print("phase %s " + decimal(Clock.state.%s))' % (p, p) for p in PHASES)
    (target / "Main.protos").write_text(text.replace("@REPORT@", report if timed else ""))

def edit(path, pairs):
    text = path.read_text()
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit("%s: %d matches for %r" % (path, text.count(old), old))
        text = text.replace(old, new)
    path.write_text(text)

def timed_call(phase, statement):
    return "%s0: Clock.now()\n%s\nClock.state.%s = Clock.state.%s + Clock.now() - %s0" % (phase, statement, phase, phase, phase)

for suffix in ("", "-timed"):
    target = here / "variants" / (name + suffix)
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    shutil.copytree(lib, target / "markdown")
    # A relative import cannot name module.protos.
    (target / "markdown/module.protos").rename(target / "markdown/Library.protos")
    program(target, "./markdown/Library.protos", bool(suffix))
internal = target / "markdown" / "internal"
(internal / "Clock.protos").write_text(
    "state: { timing: null; %s }\n" % "; ".join(p + ": 0" for p in PHASES)
    + "now: () => { state.timing.monotonicNanoseconds() }\n"
    + "reset: () => { %s }\n" % "; ".join("state.%s = 0" % p for p in PHASES))
module = target / "markdown" / "Library.protos"
edit(module, [('    Limits: import("./internal/Limits.protos")\n', '    Clock: import("./internal/Clock.protos")\n    load0: Clock.now()\n    Limits: import("./internal/Limits.protos")\n'),
              ('    Parser: import("./internal/Parser.protos")\n', '    Parser: import("./internal/Parser.protos")\n    Clock.state.load = Clock.now() - load0\n')])
edit(internal / "Parser.protos", [
    ('Tasks: import("./TaskLists.protos")\n', 'Tasks: import("./TaskLists.protos")\nClock: import("./Clock.protos")\n'),
    ("    prepared: Source.prepare(source)\n", timed_call("prepare", "    prepared: Source.prepare(source)") + "\n"),
    ("    blocks: Blocks.parse(prepared.lines, extension, budget, names)\n", timed_call("blocks", "    blocks: Blocks.parse(prepared.lines, extension, budget, names)") + "\n"),
    ("        finalized = Inlines.parse(", "        inlines0: Clock.now()\n        finalized = Inlines.parse("),
    ("frame.depth, parseState.names)\n", "frame.depth, parseState.names)\n        Clock.state.inlines = Clock.state.inlines + Clock.now() - inlines0\n        Clock.state.calls = Clock.state.calls + 1\n"),
    ("    Limits.verify(root.result, prototype)\n", timed_call("verify", "    Limits.verify(root.result, prototype)") + "\n    root.result\n"),
])
edit(internal / "Inlines.protos", [
    ('Limits: import("./Limits.protos")\n', 'Limits: import("./Limits.protos")\nClock: import("./Clock.protos")\n'),
    ("    length: Source.size(s)\n    while(i < length) {\n        c: Source.at(s, i)\n        handled: false\n", "    scan0: Clock.now()\n    length: Source.size(s)\n    while(i < length) {\n        c: Source.at(s, i)\n        handled: false\n"),
    ("    Delimiters.resolve(delimiters, 0)\n    if(admitted) { extend(sequence, s) }\n    materialize(sequence, positions, budget, depth)\n",
     "    resolve0: Clock.now()\n    Clock.state.scan = Clock.state.scan + resolve0 - scan0\n    Delimiters.resolve(delimiters, 0)\n    extend0: Clock.now()\n    Clock.state.resolve = Clock.state.resolve + extend0 - resolve0\n    if(admitted) { extend(sequence, s) }\n    materialize0: Clock.now()\n    Clock.state.extend = Clock.state.extend + materialize0 - extend0\n    answer: materialize(sequence, positions, budget, depth)\n    Clock.state.materialize = Clock.state.materialize + Clock.now() - materialize0\n    answer\n"),
])
std = here / "variants" / "std"
std.mkdir(exist_ok=True)
program(std, "std:markdown", False)
