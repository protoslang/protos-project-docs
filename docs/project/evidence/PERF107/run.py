#!/usr/bin/env python3
"""run.py time|trace VARIANT... [--platform native|jvm] [--processes N] [--rounds N] [--mode both|lex] [--option K=V]"""
import argparse, datetime, time, os, pathlib, re, statistics, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
root = pathlib.Path(os.environ.get("ROOT", here / "roots/base"))
p = argparse.ArgumentParser()
p.add_argument("what", choices=["time", "trace"]); p.add_argument("variants", nargs="+")
p.add_argument("--platform", action="append"); p.add_argument("--processes", type=int, default=5)
p.add_argument("--rounds", type=int, default=6); p.add_argument("--mode", default="both")
p.add_argument("--quiet", type=float, default=0, help="minutes: discard and repeat launches that met other work on the machine")
p.add_argument("--show", default="1,2,3,6"); p.add_argument("--listing", default="compiler"); p.add_argument("--option", action="append", default=[])
a = p.parse_args()
out = here / "results" / datetime.datetime.now().strftime("%m%d-%H%M%S-" + a.what); out.mkdir(parents=True)
(out / "command.txt").write_text(" ".join(sys.argv) + "\nload %s\n" % (os.getloadavg(),))
waited = [0.0, 0]
deadline = time.time() + 60 * a.quiet
def busy():
    f = lambda: list(map(int, open("/proc/stat").readline().split()[1:9]))
    x = f(); time.sleep(0.25); y = f(); d = [j - i for i, j in zip(x, y)]
    return 1 - (d[3] + d[4]) / max(1, sum(d))
def settle():  # other work on the machine: wait for idle processors, at most 6 s
    s = time.time()
    while busy() > 0.25:
        if time.time() - s > 6: waited[1] += 1; break
    waited[0] += time.time() - s
def launch(platform, variant, label, options, rounds=None, listing=None):
    flags = ["-Dpolyglot." + o for o in options]
    if flags: flags.insert(0, "-Dpolyglot.engine.AllowExperimentalOptions=true")
    env = dict(os.environ, PROTOS_HOME=str(root), XDG_CACHE_HOME=str(here / "cache" / platform))
    env.pop("JDK_JAVA_OPTIONS", None)
    if platform == "native": argv = [str(root / "target/native/protos"), *flags]
    else:
        jar = [j for j in (root / "target").glob("protos-*.jar")][0]
        argv = [os.environ["JAVA_HOME"] + "/bin/java", "--enable-native-access=ALL-UNNAMED", "--sun-misc-unsafe-memory-access=allow",
                *flags, "-cp", "%s:%s/target/runtime/*" % (jar, root), "com.protoslang.protos.cli.ProtosCli"]
    argv += [str(here / "variants" / variant / "Main.protos"), str(here / ((listing or a.listing) + ".txt")), str(rounds or a.rounds), a.mode]
    log = out / (label + ".log")
    if not a.quiet: settle()
    while True:
        while a.quiet and busy() > 0.27 and time.time() < deadline: waited[0] += 1; time.sleep(1)
        x, c, w = list(map(int, open("/proc/stat").readline().split()[1:9])), os.times(), time.time()
        with open(log, "w") as f: code = subprocess.run(argv, cwd=here, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
        w = time.time() - w; y = list(map(int, open("/proc/stat").readline().split()[1:9])); e = os.times()
        used = sum(j - i for i, j in zip(x, y)) - (y[3] + y[4] - x[3] - x[4])
        own = 100 * (e.children_user + e.children_system - c.children_user - c.children_system)
        other = (used - own) / 100 / w / os.cpu_count()
        if not a.quiet or other < 0.27: break
        waited[1] += 1
        if time.time() > deadline: sys.exit("no quiet machine in %.0f minutes" % a.quiet)
    r = [l.split() for l in log.read_text(errors="replace").splitlines() if l.startswith("round ")]
    if code or not r: sys.exit("FAILED %s: %s\n%s" % (code, log, log.read_text(errors="replace")[-3000:]))
    return [(int(x[2]) / 1e6, int(x[3]) / 1e6) for x in r]
for platform in a.platform or ["native", "jvm"]:
    for v in a.variants: launch(platform, v, "warm-" + v, [], 1, "tiny")
    data = {v: [] for v in a.variants}
    n = 1 if a.what == "trace" else a.processes
    opts = a.option + (["engine.TraceCompilation=true"] if a.what == "trace" else [])
    for k in range(n):
        order = a.variants[k % len(a.variants):] + a.variants[:k % len(a.variants)]
        for v in order: data[v].append(launch(platform, v, "%s-%s-%d" % (platform, v, k), opts))
    print("== %s, %d processes; ms: lexer | engine | total, median (min..max); change against %s: median of pairs, faster in" % (platform, n, a.variants[0]))
    for part, get in (("lex", lambda x: x[0]), ("engine", lambda x: x[1]), ("total", sum)):
        for r in range(len(data[a.variants[0]][0])):
            if str(r + 1) not in a.show.split(',') and r + 1 != a.rounds: continue
            for v in a.variants:
                x = [get(d[r]) for d in data[v]]; b = [get(d[r]) for d in data[a.variants[0]]]
                s = "%-7s round %2d %-14s %7.1f (%.0f..%.0f)" % (part, r + 1, v, statistics.median(x), min(x), max(x))
                if v != a.variants[0] and min(b) > 0: s += "  %+6.1f%%  %d of %d" % (100 * statistics.median(i / j - 1 for i, j in zip(x, b)), sum(i < j for i, j in zip(x, b)), len(x))
                print(s)
print("waited %.0f s, %d launches on a busy machine%s; load %s; results %s" % (waited[0], waited[1], " (repeated)" if a.quiet else "", os.getloadavg(), out))
