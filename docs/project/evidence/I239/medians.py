"""medians.py LOG : medians in ms of each round and of the sum of the rounds."""
import statistics
import sys
from collections import defaultdict

runs = defaultdict(list)
totals = defaultdict(set)
for line in open(sys.argv[1]):
    platform, build, process, case, _, microseconds, total = line.split()
    runs[platform, case, build, process].append(int(microseconds) / 1000)
    totals[case].add(total)
assert all(len(values) == 1 for values in totals.values()), "results differ"
for key in sorted({run[:3] for run in runs}):
    values = [rounds for run, rounds in runs.items() if run[:3] == key]
    rounds = [round(statistics.median(column)) for column in zip(*values)]
    print(*key, len(values), rounds, "sum", round(statistics.median(map(sum, values))))
