#!/bin/sh
# usage: run.sh <label>   (from the repository root; needs new-native/ here)
D=$(dirname "$0")
N=$D/new-native/bin/protos
for mode in native jvm; do
  if [ $mode = native ]; then P=$N; else P=bin/protos; fi
  for run in 1 2 3; do
    for f in Sends Modules; do
      echo "== $1 $mode run $run $f"
      "$P" "$D/$f.protos"
    done
  done
done 2>&1 | tee "$D/$1.log"
