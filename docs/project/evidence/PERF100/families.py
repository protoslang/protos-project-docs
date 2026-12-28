"""families.py: std:html benchmark families, base against new, Native, 3 processes."""
import collections, os, pathlib, statistics, subprocess, sys
here = pathlib.Path(__file__).resolve().parent; root = "/workspaces/protos"
t = collections.defaultdict(list)
for n in range(3):
    for v in ("base", "new")[::1 if n % 2 == 0 else -1]:
        r = subprocess.run([root + "/target/native/protos", str(here / "variants" / v / "Families.protos")], cwd=root, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PROTOS_HOME=root, XDG_CACHE_HOME=str(here / "cache/native")))
        if r.returncode: sys.exit(v + "\n" + r.stdout[-2000:])
        for l in r.stdout.splitlines():
            w = l.split()
            if w and w[0] == "case": t[w[1], v, int(w[2])].append(int(w[3]) / 1e6)
m = lambda f, v, rs: statistics.median(x for r in rs for x in t[f, v, r])
print("%-32s %9s %9s   %9s %9s" % ("ms, medians", "first", "new", "r5-8", "new"))
for f in dict.fromkeys(k[0] for k in t):
    print("%-32s %9.1f %9.1f   %9.1f %9.1f" % (f, m(f, "base", [1]), m(f, "new", [1]), m(f, "base", range(5, 9)), m(f, "new", range(5, 9))))
