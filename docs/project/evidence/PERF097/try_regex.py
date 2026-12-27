"""PERF097: the regex matcher as it is against copies with smaller functions. Usage: try_regex.py PROTOS [cold pairs]
'control' is the current code again: its difference is the noise. 'step' moves the work of one position out of `run`;
'phases' also splits `follow` by phase. Every variant is a complete copy of protos/lib, chosen with PROTOS_HOME."""
import os, shutil, statistics, subprocess, sys, tempfile, textwrap, time
from pathlib import Path

REPO = Path("/workspaces/protos")
HERE = Path(__file__).resolve().parent
MATCHER = "protos/lib/regex/regex/internal/Matcher.protos"
TEXT = "protos/tests/conformance/library/collections/array_map.protos"
PATTERN = "([a-z_]+/)*[A-Za-z0-9_]+[.](protos|java|py)"


def cut(text, first, last):
    """The part from the only `first` to the end of the next `last`, with what surrounds it."""
    assert text.count(first) == 1, f"the matcher changed: {first!r}"
    start = text.index(first)
    end = text.index(last, start) + len(last)
    return text[:start], text[start:end], text[end:]


def indented(text, spaces):
    return textwrap.indent(textwrap.dedent(text), " " * spaces)


def step_variant(text):
    before, loop, after = cut(text, "            running: true\n            while(running) {\n",
                              "(position <= size))\n            }\n")
    lines = loop.splitlines(True)
    body = "".join(lines[2:-1])
    return (before + "            running: true\n            advance: () => {\n" + body + "                null\n            }\n"
            + "            while(running) {\n                advance()\n            }\n" + after)


def phases_variant(text):
    before, follow, after = cut(text, "            follow: (firstState, firstMarker, firstCounters, firstCaptures) => {\n",
                                "                        state = targets[next]\n                    }\n                }\n            }\n")
    _, enter, rest = cut(follow, "                    if(phase == 0) {\n", "\n                    }\n")
    _, root, rest = cut(rest, "                    if((phase == 1) && (at == root)) {\n", "\n                    }\n")
    _, leave, rest = cut(rest, "                    if((phase == 1) && (at != root)) {\n", "\n                    }\n")
    _, decide, rest = cut(rest, "                    if(phase == 2) {\n", "\n                    }\n")
    inside = lambda block: indented("".join(block.splitlines(True)[1:-1]), 16)
    function = lambda name, names, block: (f"            {name}: (state, at) => {{\n" + "".join(f"                {n}\n" for n in names)
                                           + "                next: -1\n" + inside(block) + "                next\n            }\n\n")
    functions = ("            // The thread that `follow` advances.\n            marker: -1\n            counters: null\n            captures: null\n\n"
                 + function("enterNode", ["node: nodes[at]", "code: codes[at]"], enter)
                 + function("leaveNode", [], leave)
                 + function("decideRepeat", ["node: nodes[at]"], decide))
    body = f"""            follow: (firstState, firstMarker, firstCounters, firstCaptures) => {{
                state: targets[firstState]
                marker = firstMarker
                counters = firstCounters
                captures = firstCaptures
                while((state >= 0) && firstVisit(state, marker, counters)) {{
                    at: state.div(3)
                    phase: state % 3
                    next: -1
                    if(phase == 0) {{
                        next = enterNode(state, at)
                    }}
{root}                    if((phase == 1) && (at != root)) {{
                        next = leaveNode(state, at)
                    }}
                    if(phase == 2) {{
                        next = decideRepeat(state, at)
                    }}
                    state = next
                    if(next >= 0) {{
                        state = targets[next]
                    }}
                }}
            }}
"""
    return before + functions + body + after


def variants():
    current = (REPO / MATCHER).read_text()
    # The executable holds prepared code only for the exact library sources, so every copy gets a different text.
    mark = lambda text, name: text + f"\n// Variant {name}.\n"
    return {"current": mark(current, "current"), "control": mark(current, "control"),
            "step": mark(step_variant(current), "step"), "phases": mark(phases_variant(step_variant(current)), "phases")}


SPEED = """Regex: import("std:regex/regex")
pattern: Regex.compile("%s")
text: "%s"
count: 0
while(count < ROUNDS) {
    before: timing.monotonicNanoseconds()
    index: 0
    while(index < 1000) {
        pattern.fullMatch(text)
        index = index + 1
    }
    print((timing.monotonicNanoseconds() - before).div(1000))
    count = count + 1
}
""" % (PATTERN, TEXT)

# Counted, lazy, nullable, anchored and nested patterns: every variant must print the same.
CHECK = """Regex: import("std:regex/regex")
texts: Array("", "a", "aaaa", "abcabc", "ab12-cd34", "foo bar\\nbaz", "xyz.protos", "aab ab b", "((a)(b))")
patterns: Array("a*", "a+?", "(a|ab)(c|bcd)?", "(a{2,3})+", "(a?){3}b?", "(?:a*)*b", "(\\\\w+)\\\\s(\\\\w+)", "^b.*$",
    "\\\\b[a-z]", "([a-z]{2})([0-9]{1,2}?)-?", "(a*?)(a{0,2})$", "(?:(x)|y)*z", "()+", "[^a]{1,}", "(a|b|c){2,}?")
for(source in patterns) {
    for(flags in Array("", "m", "i")) {
        pattern: Regex.compileWithFlags(source, flags)
        for(text in texts) {
            for(match in pattern.findAll(text)) {
                group: 0
                while(group <= match.captureCount) {
                    print(match.start(group))
                    print(match.end(group))
                    group = group + 1
                }
            }
            print(pattern.fullMatch(text) === null)
        }
    }
}
"""


def main():
    protos = str(Path(sys.argv[1]).resolve())
    pairs = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    log = (HERE / f"try-regex-{time.strftime('%H%M%S')}.log").open("w")
    work = Path(tempfile.mkdtemp(prefix="work-", dir=HERE))

    def say(text):
        print(text, flush=True)
        log.write(text + "\n")
        log.flush()

    def run(name, script):
        env = {**os.environ, "PROTOS_HOME": str(work / name), "XDG_CACHE_HOME": str(work / "cache")}
        done = subprocess.run([protos, str(work / script)], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        if done.returncode != 0:
            say(f"FAILED {name} {script}: status {done.returncode}\n{done.stdout[-600:]}\n{done.stderr[:2500]}")
            raise SystemExit(1)
        return done.stdout

    try:
        sources = variants()
        for name, source in sources.items():
            shutil.copytree(REPO / "protos/lib", work / name / "protos/lib")
            (work / name / MATCHER).write_text(source)
        (work / "check.protos").write_text(CHECK)
        (work / "cold.protos").write_text(SPEED.replace("ROUNDS", "2"))
        (work / "warm.protos").write_text(SPEED.replace("ROUNDS", "14"))
        say(f"{protos}  load {os.getloadavg()}")
        expected = run("current", "check.protos")
        for name in sources:
            if run(name, "check.protos") != expected:
                say(f"FAILED {name}: its matches differ from the current ones")
                raise SystemExit(1)
        say(f"every variant finds the same matches ({len(expected.splitlines())} lines)")
        names, times = list(sources), {}
        for pair in range(pairs):
            for name in names[pair % 4:] + names[:pair % 4]:
                first, second = map(int, run(name, "cold.protos").split())
                times.setdefault(("first round", name), []).append(first / 1000)
                times.setdefault(("second round", name), []).append(second / 1000)
            say(f"cold pair {pair + 1} of {pairs}")
        for pair in range(2):
            for name in names if pair == 0 else names[::-1]:
                values = [int(value) / 1000 for value in run(name, "warm.protos").split()]
                times.setdefault(("warm, last 4 rounds of 14", name), []).append(statistics.median(values[-4:]))
            say(f"warm pair {pair + 1} of 2")
        for measure in dict.fromkeys(key for key, _ in times):
            base = times[measure, "current"]
            say(measure)
            for name in names:
                values = times[measure, name]
                change = statistics.median(v / b - 1 for v, b in zip(values, base)) * 100
                say(f"  {name:<8} median {statistics.median(values):7.0f} ms  (min {min(values):.0f}, max {max(values):.0f})"
                    + ("" if name == "current" else f"  {change:+6.1f} %, faster in {sum(v < b for v, b in zip(values, base))} of {len(base)}"))
        say(f"load at the end {os.getloadavg()}\nlog: {log.name}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
