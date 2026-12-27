#!/usr/bin/env python3
"""PERF099 measurements, one process at a time.

  run.py time    VARIANT... [--processes N] [--rounds N] [--platform native|jvm]
  run.py trace   VARIANT...   compilation log of one Native and one JVM process
  run.py profile VARIANT...   function profile on the JVM: first round and later rounds
"""
import argparse, collections, datetime, os, pathlib, statistics, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
root = pathlib.Path(os.environ.get("ROOT", pathlib.Path.home() / ".cache/protos/release-candidates/protos-0.5.22-candidate"))
documents = {"large": "/workspaces/protos/spec/semantics/VALUES_AND_COLLECTIONS.md",
             "small": "/workspaces/protos/spec/PROTOS_LANGUAGE_SPEC.md"}
p = argparse.ArgumentParser()
p.add_argument("mode", choices=["time", "trace", "profile"])
p.add_argument("variants", nargs="+")
p.add_argument("--processes", type=int, default=3)
p.add_argument("--rounds", type=int, default=16)
p.add_argument("--platform", choices=["native", "jvm"], action="append")
p.add_argument("--document", choices=list(documents), action="append")
p.add_argument("--part", choices=["first", "interpreter", "later", "counts"], action="append", help="parts of profile")
p.add_argument("--option", action="append", default=[], help="a polyglot option, as engine.Compilation=false")
a = p.parse_args()
platforms = a.platform or ["native", "jvm"]
names = a.document or list(documents)
out = here / "results" / (datetime.datetime.now().strftime("%Y%m%d-%H%M%S-") + a.mode + "".join("-" + x for x in a.part or a.platform or []))
out.mkdir(parents=True)

def launch(platform, variant, document, rounds, label, options=(), show=False):
    flags = ["-Dpolyglot." + o for o in [*options, *a.option]]
    if flags:
        flags.insert(0, "-Dpolyglot.engine.AllowExperimentalOptions=true")
    env = dict(os.environ, PROTOS_HOME=str(root), XDG_CACHE_HOME=str(here / "cache" / platform))
    env.pop("PROTOS_CODE_CACHE", None)
    env.pop("JDK_JAVA_OPTIONS", None)
    if platform == "native":
        argv = [str(root / "target/native/protos"), *flags]
    else:
        java = os.path.join(os.environ["JAVA_HOME"], "bin/java")
        argv = [java, "--enable-native-access=ALL-UNNAMED", "--sun-misc-unsafe-memory-access=allow", *flags,
                "-cp", "%s:%s/*:%s/*" % (root / "target/protos-0.5.22.jar", root / "target/runtime", here / "tools"),
                "com.protoslang.protos.cli.ProtosCli"]
    argv += [str(here / "variants" / variant / "Main.protos"), documents[document], str(rounds)]
    log = out / (label + ".log")
    lines = []
    child = subprocess.Popen(argv, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    with open(log, "w") as f:
        for line in child.stdout:
            f.write(line)
            lines.append(line.rstrip("\n"))
            if a.mode == "trace":  # the log has thousands of lines; the screen shows progress
                if line.startswith("round"):
                    sys.stdout.write("  " + line)
                    sys.stdout.flush()
            elif show or not line.startswith(("round", "phase", "nodes")):
                sys.stdout.write(line)
    if child.wait():
        sys.exit("exit status %s, see %s" % (child.returncode, log))
    return lines

def rounds_of(lines):
    return [int(l.split()[2]) / 1e6 for l in lines if l.startswith("round ")]

def table(results):
    print("\n%-26s %-6s %-6s %21s %21s %21s %21s" % ("milliseconds: median (min..max)", "", "", "round 1", "round 2", "round 6", "round 16"))
    for (platform, variant, document), runs in results.items():
        cells = []
        for n in (1, 2, 6, 16):
            v = [r[n - 1] for r in runs if len(r) >= n]
            cells.append("%7.1f (%.0f..%.0f)" % (statistics.median(v), min(v), max(v)) if v else "-")
        print("%-26s %-6s %-6s %21s %21s %21s %21s" % (variant, platform, document, *cells))

(out / "command.txt").write_text(" ".join(sys.argv) + "\nroot %s\nload %s\n" % (root, os.getloadavg()))
if a.mode == "time":
    results, phases, nodes = collections.OrderedDict(), collections.defaultdict(list), {}
    for platform in platforms:
        for variant in a.variants:  # fills the code cache
            launch(platform, variant, "small", 1, "warm-%s-%s" % (platform, variant))
        for document in names:
            for process in range(a.processes):
                order = a.variants if process % 2 == 0 else a.variants[::-1]
                for variant in order:
                    lines = launch(platform, variant, document, a.rounds, "%s-%s-%s-%d" % (platform, variant, document, process))
                    r = rounds_of(lines)
                    results.setdefault((platform, variant, document), []).append(r)
                    nodes.setdefault(document, set()).add(lines[-1])
                    print("%s %s %s process %d: %s" % (platform, variant, document, process, " ".join("%.0f" % x for x in r)), flush=True)
                    n = 0
                    for l in lines:
                        if l.startswith("round "):
                            n = int(l.split()[1])
                        elif l.startswith("phase "):
                            _, name, value = l.split()
                            phases[platform, variant, document, name, n].append(int(value))
    table(results)
    for document, found in nodes.items():
        print("nodes %s: %s%s" % (document, sorted(found), "" if len(found) == 1 else "  DIFFERENT"))
    keys = list(dict.fromkeys(k[:4] for k in phases))
    if keys:
        print("\nphase medians, ms (calls: a count)          round 1  round 2  round 6 round 16")
        for k in keys:
            s = 1 if k[3] == "calls" else 1e6
            print("%-42s" % " ".join(k), *["%8.1f" % (statistics.median(phases[(*k, n)]) / s) if (*k, n) in phases else "       -" for n in (1, 2, 6, 16)])
elif a.mode == "trace":
    for platform in platforms:
        for variant in a.variants:
            launch(platform, variant, "small", 1, "warm")
            print("%s %s: writing the compilation log" % (platform, variant), flush=True)
            r = rounds_of(launch(platform, variant, "large", a.rounds, "trace-%s-%s" % (platform, variant),
                                 ["engine.TraceCompilation=true", "engine.TraceTransferToInterpreter=true"]))
            print(" ".join("%.0f" % x for x in r))
            r = rounds_of(launch(platform, variant, "large", 3, "interpreter-%s-%s" % (platform, variant), ["engine.Compilation=false"]))
            print("without compilation: " + " ".join("%.0f" % x for x in r))
else:
    sampler = ["cpusampler=true", "cpusampler.Period=20", "cpusampler.ShowTiers=true"]
    for variant in a.variants:
        launch("jvm", variant, "small", 1, "warm")
        for part, rounds, options in [
                ("first", 1, sampler),
                ("interpreter", 1, sampler + ["engine.Compilation=false"]),
                ("later", 25, sampler + ["cpusampler.Delay=12000"]),
                ("counts", 1, ["cputracer=true", "cputracer.TraceRoots=true"])]:
            if part in (a.part or [part]):
                launch("jvm", variant, "large", rounds, part + "-" + variant, options, show=True)
print("\nresults: %s" % out)
