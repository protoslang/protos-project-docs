#!/bin/sh
# run.sh DOCUMENT PLATFORM PROCESSES CASE... -- BUILD=COMMAND...
# One process at a time; the builds alternate. Writes the format of the logs.
here=$(dirname "$0")
document=$1; platform=$2; processes=$3; shift 3
cases=
while [ "$1" != -- ]; do cases="$cases $1"; shift; done
shift
process=1
while [ "$process" -le "$processes" ]; do
    for case in $cases; do
        for build in "$@"; do
            "${build#*=}" "$here/Bench.protos" "$document" "$case" |
                sed "s/^/$platform ${build%%=*} $process /"
        done
    done
    process=$((process + 1))
done
