#!/usr/bin/env python3
"""same.py NAME: compares variants/base with variants/NAME over the Markdown of the
repository, the official examples and generated documents, on Native in 8 processes."""
import json, os, pathlib, random, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
name = sys.argv[1]
repo = pathlib.Path("/workspaces/protos")
root = pathlib.Path.home() / ".cache/protos/release-candidates/protos-0.5.22-candidate"
work = here / "same"; work.mkdir(exist_ok=True)
files = subprocess.run(["git", "ls-files", "-z", "*.md"], cwd=repo, capture_output=True, text=True).stdout.split("\0")
full = "--full" in sys.argv  # with the changelogs, 3 MB of similar text
files = [str(repo / f) for f in files if f and (full or "CHANGELOG" not in f) and (repo / f).stat().st_size > 0]
rng = random.Random(1849)
atoms = ["\t", "\t\t", " ", "  ", "    ", "\n", "\n\n", "\r", "\r\n", "\0", "a", "word", "w", "h", "www.e.org", "http://e.org/a_(b)",
         "https://e.org.", "a@e.org", "mailto:a@e.org", "xmpp:a@e.org/x", "*", "**", "_", "~", "~~", "~~~", "`", "``", "```", "[", "]", "(", ")",
         "![", "](/u)", "[r]", "[r]: /u 'x'\n", ": /x", "&amp;", "&copy;", "&#0;", "&#x41;", "&bad;", "\\", "\\|", "\\*", "\\\n", "<", ">", "<b>", "</b>", "<!--", "-->",
         "<pre>", "<http://e.org>", "- ", "-\t", "1. ", "2)\t", "> ", ">\t", ">", "#", "# ", "|", "|-|-|\n", "|a|b|\n", ":-:", "---", "===", "+ [x] ", "- [ ]\t",
         "é", "ß", "ſ", "—", "“", "\u00a0", "\ufeff", "\U0001f600", "漢", "@", ".", "!", "'", '"', "\n    ", "\n\t", "\n> ", "\n- "]
generated = work / "generated"; generated.mkdir(exist_ok=True)
for n in range(1500):
    p = generated / ("%04d.md" % n)
    p.write_bytes("".join(rng.choices(atoms, k=rng.choice([4, 12, 40, 160]))).encode())
    files.append(str(p))
for n, text in enumerate(["\t" * 3000 + "a", "- " * 200 + "a", ">\t" * 120 + "a\n", "a\n" + "\t- x\n" * 500, "*a " * 2000, "[" * 2000, "|" + "a\\|" * 1500 + "|\n|-|\n", "a\rb\r\r\nc\r"]):
    p = generated / ("hard%d.md" % n); p.write_bytes(text.encode()); files.append(str(p))
files.sort(key=lambda f: -os.path.getsize(f))
main = here / "variants" / ("Same-%s.protos" % name)
main.write_text((here / "Same.protos").read_text().replace("@NEW@", name))
jobs = 8
children = []
parts = [[] for _ in range(jobs)]; load = [0] * jobs
for f in files:  # the largest first, to the least loaded process
    j = load.index(min(load)); parts[j].append(f); load[j] += os.path.getsize(f) + 2000
for j in range(jobs):
    listing = work / ("%s-list%d" % (name, j)); listing.write_text("\n".join(parts[j]) + "\n")
    children.append(subprocess.Popen([str(root / "target/native/protos"), str(main), str(listing)],
        env=dict(os.environ, PROTOS_HOME=str(root)), cwd=root))
sys.exit(any([c.wait() for c in children]))
