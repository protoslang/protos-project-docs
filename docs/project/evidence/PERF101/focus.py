#!/usr/bin/env python3
"""PERF101: time of the first SHA-256 digests of a process.

  run.py time  [--platform native|jvm] [--processes N]
  run.py trace [--platform native|jvm]   compilation log and interpreter-only time

Every process is new. 'control' is an identical copy of 'base': its difference is the noise.
"""
import argparse, collections, datetime, hashlib, os, pathlib, re, statistics, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
repo = pathlib.Path("/workspaces/protos")
document = repo / "spec/semantics/VALUES_AND_COLLECTIONS.md"
p = argparse.ArgumentParser()
p.add_argument("mode", choices=["time", "trace", "prepare"])
p.add_argument("--platform", choices=["native", "jvm"], action="append")
p.add_argument("--processes", type=int, default=5)
p.add_argument("--variant", action="append")
p.add_argument("--case", action="append")
a = p.parse_args()
platforms = a.platform or ["native", "jvm"]


def edit(text, *pairs):
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit("the library changed; this text must occur once:\n" + old)
        text = text.replace(old, new)
    return text


base = (repo / "protos/lib/crypto/sha256/module.protos").read_text()
ROTATE = [
    ("""            ((e >> 6) | (e << 26)) ~
            ((e >> 11) | (e << 21)) ~
            ((e >> 25) | (e << 7))
""", """            (wideE >> 6) ~ (wideE >> 11) ~ (wideE >> 25)
"""),
    ("        sigma1:\n", "        wideE: e | ((e & 33554431) << 32)\n        sigma1:\n"),
    ("""            ((a >> 2) | (a << 30)) ~
            ((a >> 13) | (a << 19)) ~
            ((a >> 22) | (a << 10))
""", """            (wideA >> 2) ~ (wideA >> 13) ~ (wideA >> 22)
"""),
    ("        sigma0:\n", "        wideA: a | ((a & 4194303) << 32)\n        sigma0:\n"),
]
MAJORITY = [
    ("    round: 0\n    while(round < 64) {\n", "    differentBC: b ~ c\n    round: 0\n    while(round < 64) {\n"),
    ("        majority: (a & b) | (c & (a | b))\n",
     "        differentAB: a ~ b\n        majority: (differentAB & differentBC) ~ b\n"),
    ("        h = g\n", "        differentBC = differentAB\n        h = g\n"),
]
start = base.index("        // Generate each schedule word")
stop = base.index("        sigma1:\n")
EXPAND = [
    (base[start:stop], "        word: schedule[round]\n"),
    ("// Compresses the 64-octet block", """// Fills `schedule` for the 64-octet block of `message` at `blockOffset`.
expand: (message, blockOffset, schedule) => {
    mask32: 4294967295
    round: 0
    while(round < 64) {
""" + base[start:stop].rstrip() + """
        round = round + 1
    }
}

// Compresses the 64-octet block"""),
    ("        compress(message, blockOffset, schedule,", "        expand(message, blockOffset, schedule)\n        compress(message, blockOffset, schedule,"),
]
variants = {
    "base": base, "control": base,
    "rotate": edit(base, *ROTATE), "majority": edit(base, *MAJORITY),
    "both": edit(base, *ROTATE, *MAJORITY), "expand": edit(base, *EXPAND),
    "expandrotate": edit(base, *ROTATE, *EXPAND),
    "all": edit(base, *ROTATE, *MAJORITY, *EXPAND),
}
if a.variant:
    variants = {n: variants[n] for n in ["base", *a.variant]}
for name, text in variants.items():
    (here / "variants" / name).mkdir(parents=True, exist_ok=True)
    (here / "variants" / name / "Digest.protos").write_text(text)
    (here / "variants" / name / "Main.protos").write_text((here / "Main.protos").read_text())
if a.mode == "prepare":
    sys.exit(0)

out = here / "results" / (datetime.datetime.now().strftime("%Y%m%d-%H%M%S-") + a.mode)
out.mkdir(parents=True)
version = re.search(r"<artifactId>protos</artifactId>\s*<version>([^<]+)", (repo / "pom.xml").read_text()).group(1)
jar = repo / "target/protos-0.5.30-SNAPSHOT.jar"
for needed in [jar, repo / "target/native/protos"]:
    if not needed.is_file():
        sys.exit(f"missing {needed}; run: make build-native")
PATTERN = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+/"
digests = collections.defaultdict(set)


def launch(platform, variant, case, rounds, label, options=()):
    env = dict(os.environ, PROTOS_HOME=str(repo), XDG_CACHE_HOME=str(here / "cache" / platform))
    env.pop("PROTOS_CODE_CACHE", None)
    env.pop("JDK_JAVA_OPTIONS", None)
    flags = ["-Dpolyglot." + o for o in options]
    if flags:
        flags.insert(0, "-Dpolyglot.engine.AllowExperimentalOptions=true")
    if platform == "native":
        argv = [str(repo / "target/native/protos"), *flags]
    else:
        argv = [os.path.join(os.environ["JAVA_HOME"], "bin/java"), "--enable-native-access=ALL-UNNAMED",
                "--sun-misc-unsafe-memory-access=allow", *flags, "-cp", f"{jar}:{repo}/target/runtime/*",
                "com.protoslang.protos.cli.ProtosCli"]
    mode, value = case if isinstance(case, tuple) else ("plain", str(case))
    argv += [str(here / "variants" / variant / "Main.protos"), mode, value, str(rounds)]
    log = out / (label + ".log")
    with log.open("w") as f:
        status = subprocess.run(argv, cwd=here, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
    lines = log.read_text(errors="replace").splitlines()
    sizes = [int(l.split()[1]) for l in lines if re.fullmatch(r"size \d+", l)]
    found = [l.split() for l in lines if re.fullmatch(r"round \d+ \d+ \d+", l)]
    if status or len(sizes) != 1 or len(found) != rounds:
        sys.exit(f"FAILED {label}, status {status}, see {log}\n" + "\n".join(lines[-25:]))
    size = sizes[0]
    seen = {f[3] for f in found}
    if mode == "plain":
        expected = (PATTERN * (size // 64 + 1))[:size]
        if seen != {str(int.from_bytes(hashlib.sha256(expected).digest(), "big"))}:
            sys.exit(f"WRONG DIGEST in {label}, see {log}")
    else:
        digests["page"] |= seen
        if len(digests["page"]) != 1:
            sys.exit(f"DIFFERENT PAGE DIGESTS, last in {label}, see {log}")
    return size, [int(f[2]) / 1e6 for f in found]


page = ("page", str(document))
settled = ("settled", str(document))
summary = [f"{version}, load {os.getloadavg()}, {' '.join(sys.argv)}"]


def say(text):
    print(text, flush=True)
    summary.append(text)


for platform in platforms:
    pageSize, _ = launch(platform, "base", page, 1, f"{platform}-size")
    say(f"\n== {platform}: the page has {pageSize} octets")
    cases = {"1 KB": (1024, 1), "64 KB": (65536, 1), "424 KB": (434176, 14),
             "page alone": (pageSize, 1), "page": (page, 1)}
    if a.case:
        cases = {c: cases[c] for c in a.case}
    if a.mode == "time":
        for variant in variants:  # fills the code cache
            launch(platform, variant, 1024, 1, f"{platform}-{variant}-warm")
        times = collections.defaultdict(list)
        names = list(variants)
        for process in range(a.processes):
            order = names[process % len(names):] + names[:process % len(names)]
            for case, (value, rounds) in cases.items():
                for variant in order:
                    label = f"{platform}-{variant}-{case.replace(' ', '')}-{process}"
                    _, r = launch(platform, variant, value, rounds, label)
                    times[case + ", first", variant].append(r[0])
                    if rounds > 4:
                        times[case + ", warm", variant].append(statistics.median(r[-4:]))
            print(f"process {process + 1} of {a.processes}", flush=True)
        for process in range(0 if a.case else 3):
            _, r = launch(platform, "base", settled, 1, f"{platform}-base-settled-{process}")
            times["page after 20 s of waiting, first", "base"].append(r[0])
        for measure in dict.fromkeys(m for m, _ in times):
            say(measure)
            reference = times[measure, "base"]
            for variant in names:
                v = times.get((measure, variant))
                if v:
                    line = f"  {variant:<9} {statistics.median(v):8.2f} ms ({min(v):.2f} to {max(v):.2f})"
                    if variant != "base":
                        change = statistics.median(x / y - 1 for x, y in zip(v, reference)) * 100
                        line += f" {change:+6.1f} %  faster in {sum(x < y for x, y in zip(v, reference))} of {len(v)}"
                    say(line)
    else:
        for case, (value, rounds) in cases.items():
            name = case.replace(" ", "")
            _, r = launch(platform, "base", value, 1, f"{platform}-interpreter-{name}", ["engine.Compilation=false"])
            say(f"{case}: only interpreted {r[0]:.1f} ms")
            for variant in ["base", "expand"]:
                _, r = launch(platform, variant, value, 1, f"{platform}-trace-{variant}-{name}",
                              ["engine.TraceCompilation=true", "engine.TraceCompilationDetails=true"])
                log = out / f"{platform}-trace-{variant}-{name}.log"
                say(f"{case}, {variant}, traced: first {r[0]:.1f} ms")
                for l in log.read_text(errors="replace").splitlines():
                    if "[engine]" in l and re.search(r"\b(compress|expand|digest)\b", l):
                        say("    " + l[:330])
say(f"\nload at the end {os.getloadavg()}")
(out / "summary.txt").write_text("\n".join(summary) + "\n")
print(f"summary: {out / 'summary.txt'}")
