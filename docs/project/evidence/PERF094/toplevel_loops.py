"""toplevel_loops.py PROTOS: cost per iteration once compiled, then the compilation trace."""
import os, re, statistics, subprocess, sys, tempfile, time
binary = os.path.abspath(sys.argv[1])
NAMES = ['i: 0', 'out: 0', 'big: 1000000', 'text: "b"', 'other: "c"']
CASES = {"loop only": None, "write string": 'text = "a"', "copy string": "text = other", "add": "out = big + i"}
LIMITS = (3000000, 6000000, 12000000)

def source(statement, limit, function):
    lines = NAMES + [f"while(i < {limit}) {{"] + (["    " + statement] * 8 if statement else []) + ["    i = i + 1", "}"]
    if function:
        return "run: () => {\n" + "\n".join("    " + s for s in lines + ["i"]) + "\n}\nprint(run())\n"
    return "\n".join(lines + ["print(i)"]) + "\n"

def run(path, options=()):
    start = time.perf_counter()
    done = subprocess.run(["taskset", "-c", "2,3,10,11", binary, *options, path],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if done.returncode:
        sys.exit(f"FAILED {path}\n{done.stdout.decode()}")
    return (time.perf_counter() - start) * 1000, done.stdout.decode()

with tempfile.TemporaryDirectory(dir="/tmp") as folder:
    path = os.path.join(folder, "case.protos")
    print(f"{'ms (median of 5)':26}" + "".join(f"{n // 1000000:>9}M" for n in LIMITS) + "   steady ns/iteration")
    for name, statement in CASES.items():
        for function in (False, True):
            row = []
            for limit in LIMITS:
                open(path, "w").write(source(statement, limit, function))
                row.append(statistics.median(run(path)[0] for _ in range(5)))
            label = name + (" function" if function else " top")
            print(f"{label:26}" + "".join(f"{v:10.0f}" for v in row)
                  + f"{(row[2] - row[1]) / (LIMITS[2] - LIMITS[1]) * 1e6:14.1f}", flush=True)
    for function in (False, True):
        open(path, "w").write(source(CASES["copy string"], LIMITS[0], function))
        print(f"\n=== trace: copy string, {'function' if function else 'top level'}")
        out = run(path, ["-Dpolyglot.engine.AllowExperimentalOptions=true",
                         "-Dpolyglot.engine.TraceCompilationDetails=true"])[1]
        for line in out.splitlines():
            print(re.sub(r" {2,}", "  ", line)[:330])
