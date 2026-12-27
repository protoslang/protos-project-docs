"""PERF097: cost of launching a program against the memory in use. Usage: fork_cost.py PROTOS
/bin/true with an empty environment; only the memory the script keeps changes. About 15 s, up to about 2 GB."""
import os, resource, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

REPO = Path("/workspaces/protos")
HERE = Path(__file__).resolve().parent
SCRIPT = """
now: () => { timing.monotonicNanoseconds() }
block: "0123456789abcdef"
while(block.size() < 33554432) {
    block = block + block
}
kept: Array()
count: 0
while(count < BLOCKS) {
    kept = [...kept, Encoding.UTF8.encode(block)]
    count = count + 1
}
count = 0
while(count < 30) {
    before: now()
    child: execution.start("/bin/true", [], Map(), null).value()
    started: now()
    child.stdin().close().value()
    child.wait().value()
    child.stdout().close().value()
    child.stderr().close().value()
    print((started - before).div(1000))
    print((now() - started).div(1000))
    count = count + 1
}
print(kept.size())
"""


def main():
    protos = str(Path(sys.argv[1]).resolve())
    log = (HERE / f"fork-cost-{time.strftime('%H%M%S')}.log").open("w")
    work = Path(tempfile.mkdtemp(prefix="work-", dir=HERE))

    def say(text):
        print(text, flush=True)
        log.write(text + "\n")
        log.flush()

    try:
        archive = subprocess.run(["git", "archive", "HEAD", "protos/lib"], cwd=REPO, check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", str(work)], input=archive.stdout, check=True)
        env = {"PROTOS_HOME": str(work), "XDG_CACHE_HOME": str(work / "cache"), "PATH": "/usr/bin:/bin", "HOME": str(work)}
        say(f"{protos}  load {os.getloadavg()}\nkept by the script | peak memory | launch | rest, until it ended")
        for blocks in (0, 8, 24, 8, 0):
            script = work / "run.protos"
            script.write_text(SCRIPT.replace("BLOCKS", str(blocks)))
            with (work / "out").open("w+") as out, (work / "err").open("w+") as err:
                child = subprocess.Popen([protos, str(script)], env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
                _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
                out.seek(0), err.seek(0)
                lines, errors = out.read().split(), err.read()
            if child.returncode != 0 or len(lines) != 61:
                say(f"FAILED: status {child.returncode}, {len(lines)} lines\n{errors[-2000:]}")
                raise SystemExit(1)
            values = [int(line) / 1000 for line in lines[:60]]
            launch, rest = statistics.median(values[10::2]), statistics.median(values[11::2])
            say(f"{blocks * 32:15d} MB | {usage.ru_maxrss // 1024:8d} MB | {launch:5.1f} ms | {rest:5.1f} ms")
        say(f"load at the end {os.getloadavg()}\nlog: {log.name}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
