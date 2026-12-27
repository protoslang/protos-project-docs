"""verdict.py TRACE_DIR TIME_DIR: the three conditions fixed in PERF098."""
import sys, re, glob, statistics as st
t, u = sys.argv[1:3]
rej = [open(e).read().count('BytecodeOSRMetadata.transferLoop') + open(e[:-3] + 'out').read().count('BytecodeOSRMetadata.transferLoop') for e in glob.glob(t + '/json-cand-*.err')]
rb = [open(e).read().count('BytecodeOSRMetadata.transferLoop') + open(e[:-3] + 'out').read().count('BytecodeOSRMetadata.transferLoop') for e in glob.glob(t + '/json-base-*.err')]
rows = [l.split() for l in open(u + '/runs.txt') if l.startswith('json')]
b = [int(x[3]) for x in rows if x[1] == 'base']; c = [int(x[3]) for x in rows if x[1] == 'cand']
g = [x for x in b if x < 9500]; k = sum(x > 0 for x in rej); cost = 100 * (st.median(c) / st.median(g) - 1)
print('candidate root:', [l.strip() for l in open(u + '/revision.txt') if l.startswith('cand:')])
print(f'1. rejected: cand {k}/{len(rej)} (base {sum(x > 0 for x in rb)}/{len(rb)})', 'OK' if k <= 1 else 'NO')
print(f'2. median {st.median(c):.0f} vs good base {st.median(g):.0f} (n={len(g)}) {cost:+.1f}%', 'OK' if cost <= 3 else 'NO')
print(f'3. mean {st.mean(c):.0f} vs {st.mean(b):.0f}', 'OK' if st.mean(c) < st.mean(b) else 'NO', '| max', max(c), 'vs', max(b))
