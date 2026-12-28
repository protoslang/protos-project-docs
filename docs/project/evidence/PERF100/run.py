#!/usr/bin/env python3
"""run.py [VARIANT...] [--platform native|jvm] [--processes N] [--rounds N] [--interpreter]"""
import argparse, collections, datetime, glob, os, pathlib, statistics, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
root = pathlib.Path(os.environ.get("ROOT", "/workspaces/protos"))
documents = {"large": root / "spec/semantics/VALUES_AND_COLLECTIONS.md", "small": root / "spec/PROTOS_LANGUAGE_SPEC.md"}
p = argparse.ArgumentParser()
p.add_argument("variants", nargs="*")
p.add_argument("--platform", action="append", choices=["native", "jvm"])
p.add_argument("--document", action="append", choices=["large", "small"])
p.add_argument("--processes", type=int, default=3)
p.add_argument("--rounds", type=int, default=6)
p.add_argument("--interpreter", action="store_true")
a = p.parse_args()
documents = {k: v for k, v in documents.items() if k in (a.document or ["large"])}
a.platform = a.platform or ["native"]
variants = a.variants or ["base", "scan", "bare", "kind"]
out = here / "results" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
out.mkdir(parents=True, exist_ok=True)
jars = [j for j in glob.glob(str(root / "target/protos-*.jar")) if "shaded" not in j]
jar = max(jars, key=os.path.getmtime) if jars else ""
print("jar", jar, "load", os.getloadavg(), flush=True)

def launch(platform, variant, document, rounds, label):
    flags = ["-Dpolyglot.engine.AllowExperimentalOptions=true", "-Dpolyglot.engine.Compilation=false"] if a.interpreter else []
    env = dict(os.environ, PROTOS_HOME=str(root), XDG_CACHE_HOME=str(here / "cache" / platform))
    for k in ("PROTOS_CODE_CACHE", "JDK_JAVA_OPTIONS"): env.pop(k, None)
    if platform == "native": argv = [str(root / "target/native/protos"), *flags]
    else: argv = [os.path.join(os.environ["JAVA_HOME"], "bin/java"), "--enable-native-access=ALL-UNNAMED",
                  "--sun-misc-unsafe-memory-access=allow", *flags, "-cp", "%s:%s/*" % (jar, root / "target/runtime"),
                  "com.protoslang.protos.cli.ProtosCli"]
    r = subprocess.run(argv + [str(here / "variants" / variant / "Main.protos"), str(document), str(rounds)],
                       cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    (out / (label + ".log")).write_text(r.stdout)
    if r.returncode: sys.exit("exit %d: %s\n%s" % (r.returncode, label, r.stdout[-3000:]))
    return r.stdout.splitlines()

times, outputs, info = collections.defaultdict(list), collections.defaultdict(set), {}
for platform in a.platform or ["native", "jvm"]:
    for v in variants: launch(platform, v, root / "spec/PROTOS_LANGUAGE_SPEC.md", 1, "warm-%s-%s" % (platform, v))  # fills the code cache
    for doc, path in documents.items():
        for n in range(a.processes):
            for v in variants if n % 2 == 0 else variants[::-1]:
                for l in launch(platform, v, path, a.rounds, "%s-%s-%s-%d" % (platform, doc, v, n)):
                    w = l.split()
                    if w and w[0] in ("load", "construct", "render"): times[platform, doc, w[0], v, int(w[1])].append(int(w[2]) / 1e6)
                    elif w and w[0] == "output" and v in ("base", "scan", "bare", "kind", "recognize", "loop", "bytes", "A", "B", "new"): outputs[doc].add(l)
                    elif w and w[0] == "elements": info[doc] = l
            print("%s %s process %d done" % (platform, doc, n), flush=True)
shown = [r for r in (1, 2, 6, 16) if r <= a.rounds]
print("\n%-34s" % "ms: median (min..max)", *["%20s" % ("round %d" % r) for r in shown])
for key in dict.fromkeys(k[:4] for k in times):
    cells = [times.get((*key, r)) for r in shown]
    print("%-34s" % " ".join(key), *["%20s" % ("%.1f (%.0f..%.0f)" % (statistics.median(c), min(c), max(c)) if c else "-") for c in cells])
for doc in documents: print(doc, info.get(doc), "outputs", "EQUAL" if len(outputs[doc]) == 1 else "DIFFERENT %s" % outputs[doc])
print("results", out)
