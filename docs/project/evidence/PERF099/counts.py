"""counts.py LOG: executed roots and inline blocks per function, from cputracer."""
import re, sys, collections, pathlib
fn = {}
def owner(path, line):
    if path not in fn:
        starts = []
        for n, t in enumerate(pathlib.Path(path).read_text().split("\n"), 1):
            m = re.match(r"(?:this\.)?(\w+): .*=> *\{", t)
            if m: starts.append((n, m[1]))
        fn[path] = starts
    name = "<module>"
    for n, f in fn[path]:
        if n <= line: name = f
    return name
root = pathlib.Path("/home/vscode")
tot = collections.Counter(); comp = collections.Counter(); al = 0
for l in open(sys.argv[1]):
    m = re.match(r"\s*\S+\s+\|\s+(\d+)\s+[\d.]+% \|\s+(\d+).*?\|\s+(\d+)\s+[\d.]+% \| (.*?)~(\d+)", l)
    if not m: continue
    c, i, k, path, line = int(m[1]), int(m[2]), int(m[3]), m[4], int(m[5]); al += c
    if ".claude" in path:
        path = str(root / path[path.index(".claude"):])
        key = pathlib.Path(path).stem + "." + owner(path, line)
    else: key = path
    tot[key] += c; comp[key] += k
print("all", al)
for k, v in tot.most_common(32): print("%-45s %9d %5.1f%%  compiled %3.0f%%" % (k, v, 100 * v / al, 100 * comp[k] / v))
