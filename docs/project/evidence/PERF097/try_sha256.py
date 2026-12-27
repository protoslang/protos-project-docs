"""PERF097: std:crypto/sha256 as it is against a copy that compresses each block in its own function.
Usage: try_sha256.py PROTOS [pairs]. 'control' is a second copy of the current code: its difference is the noise."""
import hashlib, os, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

PROTOS = str(Path(sys.argv[1]).resolve())
PAIRS = int(sys.argv[2]) if len(sys.argv) > 2 else 7
REPO = Path("/workspaces/protos")
HERE = Path(__file__).resolve().parent
LOG = (HERE / f"try-sha256-{time.strftime('%H%M%S')}.log").open("w")
WORK = Path(tempfile.mkdtemp(prefix="work-", dir=HERE))


def say(text):
    print(text, flush=True)
    LOG.write(text + "\n")
    LOG.flush()


def once(text, old, new):
    assert text.count(old) == 1, f"the library changed: {old!r} appears {text.count(old)} times"
    return text.replace(old, new)


current = once((REPO / "protos/lib/crypto/sha256/module.protos").read_text(), "this.digest: (bytes) =>", "digest: (bytes) =>")
opening, closing = "    while(blockOffset < paddedSize) {\n", "        blockOffset = blockOffset + 64\n    }\n"
start = current.index(opening)
end = current.index(closing, start)
body = current[start + len(opening):end]
for index, name in enumerate("abcdefgh"):
    body = once(body, f"        {name}: h{index}\n", f"        {name}: state[{index}]\n")
    body = once(body, f"h{index} = (h{index} + {name}) & mask32", f"state[{index}] = (state[{index}] + {name}) & mask32")
function = ("// Compresses the block of `message` at `blockOffset` into the eight words of `state`.\n"
            "compress: (message, blockOffset, schedule, roundConstants, state) => {\n    mask32: 4294967295\n" + body + "}\n\n")
split = (current[:start] + "    state: Array(h0, h1, h2, h3, h4, h5, h6, h7)\n" + opening
         + "        compress(message, blockOffset, schedule, roundConstants, state)\n" + current[end:])
split = once(split, "for(value in Array(h0, h1, h2, h3, h4, h5, h6, h7))", "for(value in state)")
position = split.index("digest: (bytes) =>")
position = split.rfind("\n\n", 0, position) + 2
split = split[:position] + function + split[position:]

MAIN = """Digest: import("./Digest.protos")
part: "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+/"
while(part.size() < 8192) { part = part + part }
text: ""
count: 0
while(count < PARTS) {
    text = text + part
    count = count + 1
}
bytes: Encoding.UTF8.encode(text)
count = 0
while(count < ROUNDS) {
    before: timing.monotonicNanoseconds()
    result: Digest.digest(bytes)
    print((timing.monotonicNanoseconds() - before).div(1000))
    value: 0
    for(octet in result) { value = value * 256 + octet }
    print(value)
    count = count + 1
}
"""
CASES = {"64 KB": (8, 1), "424 KB": (53, 14), "2 MB": (256, 1)}  # parts of 8 KB, rounds
VARIANTS = {"current": current, "control": current, "split": split}
for variant, source in VARIANTS.items():
    (WORK / variant).mkdir()
    (WORK / variant / "Digest.protos").write_text(source)
    for case, (parts, rounds) in CASES.items():
        (WORK / variant / f"Main{parts}.protos").write_text(MAIN.replace("PARTS", str(parts)).replace("ROUNDS", str(rounds)))

env = {**os.environ, "XDG_CACHE_HOME": str(WORK / "cache")}
if Path(PROTOS).is_relative_to(REPO):
    env["PROTOS_HOME"] = str(REPO)


def run(variant, case):
    parts, rounds = CASES[case]
    done = subprocess.run([PROTOS, str(WORK / variant / f"Main{parts}.protos")], env=env, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True)
    lines = done.stdout.split()
    unit = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+/" * 128
    expected = str(int.from_bytes(hashlib.sha256(unit * parts).digest(), "big"))
    if done.returncode != 0 or len(lines) != 2 * rounds or set(lines[1::2]) != {expected}:
        raise SystemExit(f"FAILED {variant} {case}: status {done.returncode}\n{done.stdout[:800]}\n{done.stderr[:2500]}")
    return [int(value) / 1000 for value in lines[::2]]


try:
    say(f"{PROTOS}  load {os.getloadavg()}")
    times = {}
    for variant in VARIANTS:  # fills the code cache and checks the digests
        for case in CASES:
            run(variant, case)
    say("digests are correct")
    order = list(VARIANTS)
    for pair in range(PAIRS):
        for case in CASES:
            for variant in order[pair % 3:] + order[:pair % 3]:
                result = run(variant, case)
                times.setdefault((case + ", first digest", variant), []).append(result[0])
                if len(result) > 1:
                    times.setdefault((case + ", warm (last 4)", variant), []).append(statistics.median(result[-4:]))
                    times.setdefault((case + ", all rounds", variant), []).append(sum(result))
        say(f"pair {pair + 1} of {PAIRS}")
    for measure in dict.fromkeys(name for name, _ in times):
        base = times[measure, "current"]
        say(measure)
        for variant in VARIANTS:
            values = times[measure, variant]
            change = statistics.median(v / b - 1 for v, b in zip(values, base)) * 100
            say(f"  {variant:<8} median {statistics.median(values):8.1f} ms  (min {min(values):.1f}, max {max(values):.1f})"
                + ("" if variant == "current" else f"  {change:+6.1f} %, faster in {sum(v < b for v, b in zip(values, base))} of {PAIRS}"))
    say(f"load at the end {os.getloadavg()}\nlog: {LOG.name}")
    (HERE / "Split.protos").write_text(split)
finally:
    shutil.rmtree(WORK, ignore_errors=True)
