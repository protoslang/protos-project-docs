#!/usr/bin/env bash
# compare.sh trace|time RUNS WORKLOAD...
# Base and candidate run at the same time, each on its own L3 cache, and swap
# halves of the CPU on every run. CAND=<root> replaces the candidate; the base
# root itself gives a base-against-base control. PLATFORM=native runs the
# Native executables.
MODE=$1; RUNS=$2; shift 2
PLATFORM=${PLATFORM:-jvm}
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=$HERE/results/$(date +%Y%m%d-%H%M%S)-compare-$PLATFORM-$MODE; mkdir -p "$OUT"
declare -A ROOTS=([base]=${BASE:-$HERE/roots/main3} [cand]=${CAND:-$HERE/roots/cand3})
OPTS="-Xmx6g"
[ "$MODE" = trace ] && OPTS="$OPTS -Dpolyglot.engine.AllowExperimentalOptions=true -Dpolyglot.engine.TraceCompilation=true -Dpolyglot.engine.TraceTransferToInterpreter=true -Dpolyglot.engine.TraceStackTraceLimit=20"
CPUS=(0-3,8-11 4-7,12-15)
for l in base cand; do echo "$l: ${ROOTS[$l]}"; cat "${ROOTS[$l]}/REVISION"; done > "$OUT/revision.txt"
diff -ru "${ROOTS[base]}/src" "${ROOTS[cand]}/src" >> "$OUT/revision.txt"
for l in base cand; do
  if [ "$PLATFORM" = native ]; then sha256sum "${ROOTS[$l]}/target/native/protos"; else sha256sum "${ROOTS[$l]}"/target/protos-*.jar; fi
done >> "$OUT/revision.txt" || { echo "missing build"; exit 1; }
one() { # label workload run cpus
  local f=$OUT/$2-$1-$3
  if [ "$PLATFORM" = native ]; then
    PROTOS_HOME=${ROOTS[$1]} PROTOS_CODE_CACHE=off timeout 180 taskset -c "$4" "${ROOTS[$1]}/target/native/protos" $OPTS --allow-timing "$HERE/$2.protos" > "$f.out" 2> "$f.err"
  else
    PROTOS_CODE_CACHE=off JDK_JAVA_OPTIONS="$OPTS" timeout 180 taskset -c "$4" "${ROOTS[$1]}/bin/protos" --allow-timing "$HERE/$2.protos" > "$f.out" 2> "$f.err"
  fi
  local code=$? ns rej=- osr=- inv=-
  ns=$(sed -n 's/.*ELAPSED \([0-9]*\).*/\1/p' "$f.out")
  if [ "$MODE" = trace ]; then
    rej=$(cat "$f.out" "$f.err" | grep -c 'BytecodeOSRMetadata.transferLoop')
    osr=$(cat "$f.out" "$f.err" | grep 'opt done' | grep -c '<OSR')
    inv=$(cat "$f.out" "$f.err" | grep 'opt inval' | grep -c '<OSR')
  fi
  [ -n "$ns" ] && ns=$((ns/1000000)) || ns=FAILED
  echo "$2 $1 $3 $ns $rej $osr $inv $code" | tee -a "$OUT/runs.txt"
}
echo "workload version run ms rejected osr_done osr_inval exit"
for r in $(seq "$RUNS"); do for w in "$@"; do
  one base "$w" "$r" "${CPUS[$((r%2))]}" & one cand "$w" "$r" "${CPUS[$(((r+1)%2))]}" & wait
done; done
echo; echo "workload version median_ms min max runs_with_rejection"
for w in "$@"; do for l in base cand; do
  awk -v w="$w" -v l="$l" '$1==w && $2==l && $4!="FAILED" {print $4, $5}' "$OUT/runs.txt" | sort -n | awk -v n="$w $l" '{a[NR]=$1; if($2>0) c++} END {if(NR) print n, (NR%2 ? a[(NR+1)/2] : (a[NR/2]+a[NR/2+1])/2), a[1], a[NR], c+0 "/" NR}'
done; done | tee "$OUT/summary.txt"
echo "results: $OUT"
