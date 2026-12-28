#!/usr/bin/env python3
"""WEB025: Markdown projection before (BASE commit) and after (working tree).
  python3 tmp/web025/measure.py [--base 2cab91f] [--processes 5] [--rounds 16]
"""
import argparse, os, pathlib, shutil, statistics, subprocess, sys, tarfile, io
here = pathlib.Path(os.path.abspath(__file__)).parent          # tmp may be a symlink
site = pathlib.Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
protos = site.parent / "protos"
p = argparse.ArgumentParser()
p.add_argument("--base", default="2cab91f7daec7bb741da9014d15f18333276a807")
p.add_argument("--processes", type=int, default=5)
p.add_argument("--rounds", type=int, default=16)
p.add_argument("--runtime", default=str(here.parent / "protos-0.5.22-native-linux-x86_64"))
a = p.parse_args()
binary = pathlib.Path(a.runtime) / "bin/protos"
work = site / ".prepared/web025"
shutil.rmtree(work, ignore_errors=True)
for side in ("before", "after"):
    (work / side).mkdir(parents=True)
    shutil.copy(here / "Main.protos", work / side)
archive = subprocess.check_output(["git", "-C", str(site), "archive", a.base, "Site"])
tarfile.open(fileobj=io.BytesIO(archive)).extractall(work / "before", filter="data")
shutil.copytree(site / "Site", work / "after/Site")

def launch(side, *arguments):
    r = subprocess.run([str(binary), str(work / side / "Main.protos"), *map(str, arguments)],
                       cwd=work / side, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode:
        sys.exit("%s %s failed (%d):\n%s" % (side, arguments, r.returncode, r.stdout[-3000:]))
    return r.stdout.splitlines()

say = lambda *x: print(*x, flush=True)
say((pathlib.Path(a.runtime) / "SOURCE.txt").read_text().split("\n")[0], "| base", a.base, "| load", os.getloadavg())
say("documents from protos", subprocess.check_output(["git", "-C", str(protos), "rev-parse", "HEAD"], text=True).strip())

# 1. Equal pages: every document under spec/ and docs/, and one with NUL.
nul = work / "nul.md"
nul.write_bytes(b"# a\0b &#0;\n\na\0b `c\0d` ![e\0f](x.png) <i title=\"\0\">\n\n```protos\n// g\0h\n```\n\n    i\0j\n\n<div>\0</div>\n\n| k\0l |\n| - |\n| &#x0; |\n")
names = subprocess.check_output(["git", "-C", str(protos), "ls-files", "spec/*.md", "docs/*.md"], text=True).split("\n")
listing = work / "documents.txt"
listing.write_text("\n".join([str(protos / n) for n in names if n] + [str(nul)]))
say("comparing pages...")
before, after = launch("before", "pages", listing), launch("after", "pages", listing)
different = [x for x, y in zip(before, after) if x != y]
expected = len([n for n in names if n]) + 1
if different or len(before) != expected or len(after) != expected:
    sys.exit("PAGES DIFFER: %s (%d and %d of %d)" % (different[:10], len(before), len(after), expected))
say("pages: %d documents, all identical" % expected)

# 2. Times, one process at a time, alternating the order.
marks = [n for n in (1, 2, 6, 16) if n <= a.rounds]
summary = []
for label, name in (("large", "spec/semantics/VALUES_AND_COLLECTIONS.md"), ("small", "spec/PROTOS_LANGUAGE_SPEC.md")):
    say(label, name, (protos / name).stat().st_size, "bytes")
    runs, hashes = {"before": [], "after": []}, set()
    for process in range(a.processes):
        for side in ("before", "after") if process % 2 == 0 else ("after", "before"):
            lines = launch(side, "time", protos / name, a.rounds)
            rounds = [[int(v) / 1e6 for v in l.split()[2:]] for l in lines if l.startswith("round ")]
            hashes.add(lines[-1])
            runs[side].append(rounds)
            say("  %-6s process %d, projection ms: %s" % (side, process + 1, " ".join("%.0f" % r[0] for r in rounds)))
    if len(hashes) != 1:
        sys.exit("HTML DIFFERS: %s" % hashes)
    for phase, k in (("projection", 0), ("html render", 1)):
        for side in runs:
            cells = []
            for n in marks:
                v = [r[n - 1][k] for r in runs[side]]
                cells.append("%.1f (%.1f to %.1f)" % (statistics.median(v), min(v), max(v)))
            summary.append("| %s | %s | %s | %s |" % (label, phase, side, " | ".join(cells)))
say("\nMilliseconds, median (min to max) of %d processes\n" % a.processes)
say("| Document | Phase | | " + " | ".join("Round %d" % n for n in marks) + " |")
say("|---|---|---|" + "---:|" * len(marks))
say("\n".join(summary))
