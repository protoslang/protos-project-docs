#!/usr/bin/env python3
"""same.py VARIANT [--all] [--jobs N]: compares it with base over sources of the repository and generated ones."""
import os, pathlib, random, subprocess, sys
here = pathlib.Path(__file__).resolve().parent; root = here / "roots/base"
v = sys.argv[1]; jobs = 6
work = here / "same"; gen = work / "generated"; gen.mkdir(parents=True, exist_ok=True)
rng = random.Random(1928)
files = [str(p) for p in sorted((root / "protos").rglob("*.protos")) if 0 < p.stat().st_size < 260000 and p.name != "UnicodeData.protos"]
if "--all" not in sys.argv: files = rng.sample(files, 350)
files += [l for l in (here / "compiler.txt").read_text().split()]
atoms = ["x", "yy", "if", "while", "for", "in", "match", "until", "else", "return", "this", "context", "super", "true", "null", "1", "0x1F", "1.5e3", "'a'", '"b\\n"', '"""\n c\n """',
  "(", ")", "(", ")", "[", "]", "{", "}", "{", "}", ".", ",", ":", ";", "=", "=>", "+", "-", "*", "==", "&&", "!", "~", "^", "<<", "%", "%{", "...", "..", "\n", "\n", "\r\n", "\r", " ", " ", "  ", "\t", "// c\n", "/* d */", "/*", "'", '"', "é", "e\u0301", "漢", "\U0001f600", "\u00a0", "\ufeff", "@", "$", "?", "`", "#", "&", "|", "_", "=>x", "x:1", "f(x)", "a.b", "if(x){1}", "()=>{x}"]
for n in range(2400):
    p = gen / ("%04d.protos" % n); p.write_bytes("".join(rng.choices(atoms, k=rng.choice([1, 2, 3, 5, 8, 13, 24]))).encode()); files.append(str(p))
seeds = [pathlib.Path(f).read_text() for f in files[:350] if os.path.getsize(f) < 3000]
for n in range(700):  # real code with one deletion, repetition or insertion
    t = rng.choice(seeds); t = t[t.find("\n\n") + 1:]; i = rng.randrange(len(t)); j = min(len(t), i + rng.randrange(1, 6))
    t = [t[:i] + t[j:], t[:j] + t[i:], t[:i] + rng.choice(atoms) + t[i:]][n % 3]
    p = gen / ("m%04d.protos" % n); p.write_bytes(t.encode()); files.append(str(p))
main = here / ("Same-%s.protos" % v); main.write_text((here / "Same.protos").read_text().replace("@NEW@", v))
parts = [[] for _ in range(jobs)]; load = [0] * jobs
for f in sorted(files, key=lambda f: -os.path.getsize(f)):
    k = load.index(min(load)); parts[k].append(f); load[k] += os.path.getsize(f) + 900
ch = []
for k in range(jobs):
    l = work / ("%s-%d.txt" % (v, k)); l.write_text("\n".join(parts[k]) + "\n")
    ch.append(subprocess.Popen(["nice", str(root / "target/native/protos"), str(main), str(l)], env=dict(os.environ, PROTOS_HOME=str(root)), cwd=here))
sys.exit(any([c.wait() for c in ch]))
