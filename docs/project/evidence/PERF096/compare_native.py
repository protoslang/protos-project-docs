"""Compare two Native executables: compare_native.py BASE NEW [pairs]

Each pair runs two executables at the same time on separate 4-CPU groups of an
8-core machine. Every pair of BASE and NEW is followed by a pair of BASE and
BASE, which shows the error of the method. Each process runs a fresh copy with a
name of fixed length, and the CPU groups and the start order alternate.
The parser load runs without the prepared code cache, so it does parse. The last
columns are the median peak memory of BASE and NEW.
"""
import os, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

base, new = map(os.path.abspath, sys.argv[1:3])
pairs = int(sys.argv[3]) if len(sys.argv) > 3 else 12
CPUS = ("2,3,10,11", "6,7,14,15")
LOOP = "run: () => {\n    i: 0\n    sink: 0\n    while(i < %d) {\n    %s\n        i = i + 1\n    }\n    sink\n}\nprint(run())\n"
parser = "".join(
    f"part{n}: (first, second) => {{\n"
    f"    total: first + second * {n}\n"
    f"    if(total > {n}) {{ total = total - 1 }}\n"
    f"    pair: [total, \"text {n}\"]\n    pair.size()\n}}\n" for n in range(160)) + "print(part7(1, 2))\n"
bubble = """sort: (seed) => {
    values: [ITEMS]
    end: 64
    while(end > 1) {
        j: 0
        while(j + 1 < end) {
            if(values[j] > values[j + 1]) {
                held: values[j]
                values[j] = values[j + 1]
                values[j + 1] = held
            }
            j = j + 1
        }
        end = end - 1
    }
    values[10]
}
""".replace("ITEMS", ", ".join(f"{k * 37 % 101} + seed" for k in range(64)))
WORK = {
    "startup": "print(1)\n",
    "sends": "target: {\n    none: () => { 1 }\n    one: (a) => { a }\n    two: (a, b) => { b }\n}\n"
             + LOOP % (300000, "    sink = sink + target.none() + target.one(i) + target.two(i, 1)"),
    "numbers": LOOP % (1000000, "    sink = sink + i * 3 - i"),
    "top-level": "i: 0\nsink: 0\nwhile(i < 500000) {\n    sink = sink + i * 3 - i\n    i = i + 1\n}\nprint(sink)\n",
    "bubble-sort": bubble + LOOP % (300, "    sink = sink + sort(i)"),
    "parser": parser,
}

def run(binary, cpus, path, jit):
    args = ["taskset", "-c", cpus, binary]
    if not jit:
        args += ["-Dpolyglot.engine.AllowExperimentalOptions=true",
                 "-Dpolyglot.engine.Compilation=false"]
    start = time.perf_counter()
    process = subprocess.Popen(args + [path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               env=dict(os.environ, PROTOS_CODE_CACHE="off") if "parser" in path else None)
    output = process.stdout.read()
    _, status, usage = os.wait4(process.pid, 0)
    process.returncode = os.waitstatus_to_exitcode(status)
    elapsed = time.perf_counter() - start
    if process.returncode:
        sys.exit(f"FAILED {binary} {path}\n{output.decode()}")
    return elapsed * 1000, usage.ru_maxrss / 1024, output

def pair(pool, folder, left, right, n, path, jit):
    copies = []
    for slot, binary in enumerate((left, right)):
        copies.append(os.path.join(folder, f"protos-{slot}"))
        if os.path.exists(copies[slot]):
            os.remove(copies[slot])
        shutil.copy(binary, copies[slot])
    order = (0, 1) if n // 2 % 2 else (1, 0)
    futures = {slot: pool.submit(run, copies[slot], CPUS[(slot + n) % 2], path, jit) for slot in order}
    a, b = futures[0].result(), futures[1].result()
    if a[2] != b[2]:
        sys.exit(f"DIFFERENT OUTPUT in {path}: {a[2]!r} {b[2]!r}")
    return a, b

def summary(rows):
    ratios = [b[0] / a[0] for a, b in rows]
    quart = statistics.quantiles(ratios, n=4)
    return (f"{(statistics.median(ratios) - 1) * 100:+7.1f}%{sum(r < 1 for r in ratios):5}/{len(rows)}"
            f"{(quart[2] - quart[0]) * 100:7.1f}%")

table = [f"{'':24}{'base ms':>9}{'new ms':>9}{'change':>8}{'faster':>8}{'spread':>8}  | base against base{'':10}| base MB  new MB"]
with tempfile.TemporaryDirectory(dir="/tmp") as folder, ThreadPoolExecutor(2) as pool:
    for jit in (False, True):
        for name, source in WORK.items():
            label = ("jit " if jit else "interpreter ") + name
            path = os.path.join(folder, name + ".protos")
            with open(path, "w") as file:
                file.write(source)
            changed, same = [], []
            for n in range(pairs):
                changed.append(pair(pool, folder, base, new, n, path, jit))
                same.append(pair(pool, folder, base, base, n, path, jit))
                print(f"  {label} {n + 1}/{pairs}: base {changed[-1][0][0]:.0f} ms, new {changed[-1][1][0]:.0f} ms"
                      f" | base {same[-1][0][0]:.0f} ms, base {same[-1][1][0]:.0f} ms", flush=True)
            med = lambda k, value=0: statistics.median(row[k][value] for row in changed)
            table.append(f"{label:24}{med(0):9.1f}{med(1):9.1f}{summary(changed)}  | {summary(same)}  |{med(0, 1):8.1f}{med(1, 1):8.1f}")
print("\n".join(table))
