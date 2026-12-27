"""PERF097: cost of the number of environment variables. Usage: env_cost.py PROTOS
Only that number changes. About 15 s, one program at a time."""
import os, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

REPO = Path("/workspaces/protos")
HERE = Path(__file__).resolve().parent
SCRIPT = """
Commands: import("std:io/commands")
run: (environment) => {
    command: Commands.command("/bin/true", [], environment, null)
    count: 0
    while(count < 20) {
        before: timing.monotonicNanoseconds()
        Commands.run(execution, [command], null, null, [null]).wait().value()
        print((timing.monotonicNanoseconds() - before).div(1000))
        count = count + 1
    }
}
run(Map())
run(Commands.environment(process.environment()))
"""


def main():
    protos = str(Path(sys.argv[1]).resolve())
    log = (HERE / f"env-cost-{time.strftime('%H%M%S')}.log").open("w")
    work = Path(tempfile.mkdtemp(prefix="work-", dir=HERE))

    def say(text):
        print(text, flush=True)
        log.write(text + "\n")
        log.flush()

    def once(script, env):
        before = time.monotonic()
        done = subprocess.run([protos, str(script)], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        if done.returncode != 0:
            say(f"FAILED {script.name}: status {done.returncode}\n{done.stderr[-2000:]}")
            raise SystemExit(1)
        return (time.monotonic() - before) * 1000, done.stdout

    try:
        (work / "empty.protos").write_text("null\n")
        (work / "run.protos").write_text(SCRIPT)
        archive = subprocess.run(["git", "archive", "HEAD", "protos/lib"], cwd=REPO, check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", str(work)], input=archive.stdout, check=True)
        base = {"PROTOS_HOME": str(work), "XDG_CACHE_HOME": str(work / "cache"), "PATH": "/usr/bin:/bin", "HOME": str(work)}
        say(f"{protos}  load {os.getloadavg()}\nvariables | empty file | /bin/true, empty environment | /bin/true, all the variables")
        for size in (4, 32, 63, 126, 63, 32, 4):
            env = {**base, **{f"VARIABLE_{i}": "x" * 40 for i in range(size - len(base))}}
            once(work / "empty.protos", env)
            starts = [once(work / "empty.protos", env)[0] for _ in range(10)]
            times = [int(line) / 1000 for line in once(work / "run.protos", env)[1].split()]
            none, every = statistics.median(times[5:20]), statistics.median(times[25:40])
            say(f"{size:9d} | {statistics.median(starts):7.1f} ms | {none:9.1f} ms | {every:9.1f} ms")
        say(f"load at the end {os.getloadavg()}\nlog: {log.name}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
