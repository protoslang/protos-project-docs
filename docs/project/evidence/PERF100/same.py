"""same.py: the output of base and new is identical for the repository's Markdown files."""
import os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = pathlib.Path(__file__).resolve().parent; root = pathlib.Path("/workspaces/protos")
files = [root / f for f in subprocess.run(["git", "ls-files", "*.md"], cwd=root, text=True, capture_output=True).stdout.split("\n") if f]
files = [f for f in files if f.exists()]
def one(f):
    o = []
    for v in ("base", "new"):
        r = subprocess.run([str(root / "target/native/protos"), str(here / "variants" / v / "Main.protos"), str(f), "1"], cwd=root, text=True, errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PROTOS_HOME=str(root), XDG_CACHE_HOME=str(here / "cache/native")))
        o.append((r.returncode, [l for l in r.stdout.splitlines() if l.startswith("output")] or r.stdout[-300:]))
    return f, o
with ThreadPoolExecutor(6) as p: res = list(p.map(one, files))
print("files", len(res), "rendered", sum(o[0][0] == 0 for _, o in res), "different", [str(f) for f, o in res if o[0] != o[1] and (o[0][0] == 0 or o[1][0] == 0)])
print("not rendered", [(f.name, o[0][1][:200]) for f, o in res if o[0][0]][:4])
