"""Cost per operation of a top-level loop and of the same loop in a function.

toplevel_costs.py PROTOS [repetitions]

Every load is one counting loop plus eight copies of a statement. The time of
the loop without the copies is subtracted, so each figure is the cost of one
statement in nanoseconds. Startup is subtracted with it.
"""
import os, statistics, subprocess, sys, tempfile, time

binary = os.path.abspath(sys.argv[1])
reps = int(sys.argv[2]) if len(sys.argv) > 2 else 7
COPIES = 8
STATEMENTS = {
    "loop only": None,
    "write constant integer": "out = 1",
    "write constant string": "text = \"a\"",
    "copy string": "text = other",
    "copy small integer": "out = small",
    "copy large integer": "out = big",
    "add integers": "out = big + small",
    "multiply integers": "out = big * small",
    "compare integers": "flag = big < small",
}
NAMES = ['i: 0', 'out: 0', 'small: 3', 'big: 1000000', 'text: "b"', 'other: "c"', 'flag: false']


def source(statement, limit, function):
    body = [statement] * COPIES if statement else []
    lines = NAMES + [f"while(i < {limit}) {{"] + ["    " + s for s in body] + ["    i = i + 1", "}"]
    if function:
        return "run: () => {\n" + "\n".join("    " + s for s in lines + ["i"]) + "\n}\nprint(run())\n"
    return "\n".join(lines + ["print(i)"]) + "\n"


def run(path, jit, limit):
    args = ["taskset", "-c", "2,3,10,11", binary]
    if not jit:
        args += ["-Dpolyglot.engine.AllowExperimentalOptions=true", "-Dpolyglot.engine.Compilation=false"]
    start = time.perf_counter()
    done = subprocess.run(args + [path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    elapsed = time.perf_counter() - start
    if done.returncode or done.stdout.decode().strip() != str(limit):
        sys.exit(f"FAILED {path}\n{done.stdout.decode()}")
    return elapsed


with tempfile.TemporaryDirectory(dir="/tmp") as folder:
    for jit, limit in ((False, 300000), (True, 3000000)):
        paths = {}
        for name, statement in STATEMENTS.items():
            for function in (False, True):
                path = os.path.join(folder, f"{len(paths)}.protos")
                with open(path, "w") as file:
                    file.write(source(statement, limit, function))
                paths[name, function] = path
        startup = os.path.join(folder, "startup.protos")
        with open(startup, "w") as file:
            file.write(f"print({limit})\n")
        paths["startup", False] = startup
        times = {key: [] for key in paths}
        for n in range(reps):
            keys = list(paths) if n % 2 else list(reversed(paths))
            for key in keys:
                times[key].append(run(paths[key], jit, limit))
        med = {key: statistics.median(values) for key, values in times.items()}
        print(f"\n{'WITH' if jit else 'WITHOUT'} guest compilation, {limit} iterations, "
              f"startup {med['startup', False] * 1000:.1f} ms")
        print(f"{'ns per operation':26}{'top level':>12}{'function':>12}{'difference':>12}")
        for name, statement in STATEMENTS.items():
            row = []
            for function in (False, True):
                if statement is None:
                    row.append((med[name, function] - med["startup", False]) / limit * 1e9)
                else:
                    row.append((med[name, function] - med["loop only", function]) / limit / COPIES * 1e9)
            print(f"{name:26}{row[0]:12.1f}{row[1]:12.1f}{row[0] - row[1]:12.1f}", flush=True)
