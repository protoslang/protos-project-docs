"""PERF097: where the time of a short Protos script goes. Usage: measure.py PROTOS [part ...]
Parts: launch imports programs library real together. Default: all, in that order."""
import os, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

PROTOS = str(Path(sys.argv[1]).resolve())
PARTS = sys.argv[2:] or ["launch", "imports", "programs", "library", "real", "together"]
REPO = Path("/workspaces/protos")
HERE = Path(__file__).resolve().parent
LOG = (HERE / f"measure-{time.strftime('%H%M%S')}.log").open("w")
WORK = Path(tempfile.mkdtemp(prefix="work-", dir=HERE))
CACHE = WORK / "cache"


def say(text):
    print(text, flush=True)
    LOG.write(text + "\n")
    LOG.flush()


def script(name, text):
    path = WORK / name
    path.write_text(text)
    return str(path)


def once(args, cwd=WORK, cache=CACHE):
    """Wall and CPU milliseconds of one run (CPU includes the programs it started), and its output."""
    env = {**os.environ, "XDG_CACHE_HOME": str(cache)}
    if Path(PROTOS).is_relative_to(REPO):
        env["PROTOS_HOME"] = str(REPO)  # a build of the checkout has no library beside it
    with tempfile.TemporaryFile() as out:
        start = time.monotonic()
        child = subprocess.Popen([PROTOS, *args], cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=out)
        _, status, usage = os.wait4(child.pid, 0)
        wall = time.monotonic() - start
        child.returncode = os.waitstatus_to_exitcode(status)
        out.seek(0)
        text = out.read().decode(errors="replace")
    if child.returncode != 0:
        say(f"  FAILED ({child.returncode}): {args}\n{text[:1500]}")
    return wall * 1000, (usage.ru_utime + usage.ru_stime) * 1000, text


def row(name, args, runs=7, **options):
    once(args, **options)  # fills the code cache
    results = [once(args, **options) for _ in range(runs)]
    walls = [r[0] for r in results]
    say(f"  {name:<34} wall {statistics.median(walls):7.0f} ms (min {min(walls):.0f}, max {max(walls):.0f})"
        f"   cpu {statistics.median(r[1] for r in results):7.0f} ms")


NOTHING = script("nothing.protos", "null\n")


def launch():
    say("LAUNCH: empty script")
    row("-e null", ["-e", "null"])
    row("file", [NOTHING])


def imports():
    say("IMPORTS: a script that only imports one module (compare with 'file')")
    for module in ["std:collections/array", "std:text", "std:json/json", "std:io/files", "std:io/process_streams",
                   "std:io/commands", "std:cli/command_line", "std:regex/regex", "std:crypto/sha256"]:
        row(module, [script(module[4:].replace("/", "_") + ".protos", f'import("{module}")\nnull\n')], runs=5)


ROUNDS = """
now: () => { timing.monotonicNanoseconds() }
round: (name, body) => {
    count: 0
    while(count < ROUNDS) {
        before: now()
        body()
        print(name)
        print((now() - before).div(1000))
        count = count + 1
    }
}
"""


def rounds(title, text, count):
    path = script(title.split()[0].replace(":", "") + ".protos", ROUNDS.replace("ROUNDS", str(count)) + text)
    once([path])
    say(title)
    for attempt in range(2):
        wall, cpu, output = once([path])
        lines = output.split("\n")
        series = {}
        for name, value in zip(lines[::2], lines[1::2]):
            series.setdefault(name, []).append(value)
        for name, values in series.items():
            try:
                shown = " ".join(f"{int(v) / 1000:.1f}" for v in values)
            except ValueError:
                shown = "unexpected output: " + repr(values[:3])
            say(f"  run {attempt + 1}  {name:<20} ms per round: {shown}")
        say(f"  run {attempt + 1}  process: wall {wall:.0f} ms, cpu {cpu:.0f} ms")


def programs():
    rounds("PROGRAMS: /bin/true, first through the capability alone, then through std:io/commands", """
Commands: import("std:io/commands")
raw: () => {
    before: now()
    child: execution.start("/bin/true", [], Map(), null).value()
    started: now()
    print("  start"); print((started - before).div(1000))
    child.stdin().close().value()
    child.wait().value()
    print("  wait"); print((now() - started).div(1000))
    child.stdout().close().value()
    child.stderr().close().value()
}
round("capability", raw)
command: Commands.command("/bin/true", [], Map(), null)
round("commands", () => { Commands.run(execution, [command], null, null, [null]).wait().value() })
""", 12)


def library():
    rounds("REGEX: 1,000 full matches of a text of 60 scalars per round", """
Regex: import("std:regex/regex")
pattern: null
round("compile", () => { pattern = Regex.compile("([a-z_]+/)*[A-Za-z0-9_]+[.](protos|java|py)") })
text: "protos/tests/conformance/library/collections/array_map.protos"
round("match", () => {
    index: 0
    while(index < 1000) {
        pattern.fullMatch(text)
        index = index + 1
    }
})
""", 6)
    rounds("SHA256: one digest of 64 KB per round", """
Digest: import("std:crypto/sha256")
bytes: Encoding.UTF8.encode("")
size: 0
while(size < 65536) {
    bytes.add(size & 255)
    size = size + 1
}
round("digest", () => { Digest.digest(bytes) })
""", 10)


PORTS = WORK / "ports"


def ports():
    if not PORTS.exists():
        PORTS.mkdir()
        archive = subprocess.run(["git", "-C", str(REPO), "archive", "origin/i230-legacy-execution-guard", "scripts/automation"],
                                 check=True, capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", str(PORTS)], input=archive, check=True)
    directory = PORTS / "scripts/automation"
    return {
        "validation_impact --exhaustive": [str(directory / "validation_impact.protos"), "--exhaustive"],
        "directory_file_limit check": [str(directory / "directory_file_limit.protos"), "check"],
    }


def real():
    say("REAL: ports of I230")
    for name, args in ports().items():
        empty = WORK / "empty-cache"
        shutil.rmtree(empty, ignore_errors=True)
        wall, cpu, _ = once(args, cwd=REPO, cache=empty)
        say(f"  {name + ', no code cache':<48} wall {wall:.0f} ms, cpu {cpu:.0f} ms")
        row(name, args, runs=5, cwd=REPO)


def together():
    say("TOGETHER: copies of one port at the same time")
    args = ports()["directory_file_limit check"]
    once(args, cwd=REPO)
    from concurrent.futures import ThreadPoolExecutor
    for copies in (1, 4, 8):
        with ThreadPoolExecutor(copies) as pool:
            results = list(pool.map(lambda _: once(args, cwd=REPO), range(copies)))
        say(f"  {copies} at once: wall {statistics.median(r[0] for r in results):.0f} ms each, "
            f"cpu {statistics.median(r[1] for r in results):.0f} ms each")


try:
    say(f"{PROTOS}  {subprocess.run([PROTOS, '--version'], capture_output=True, text=True).stdout.strip()}  load {os.getloadavg()}")
    for part in PARTS:
        globals()[part]()
    say(f"load at the end {os.getloadavg()}\nlog: {LOG.name}")
finally:
    shutil.rmtree(WORK, ignore_errors=True)
