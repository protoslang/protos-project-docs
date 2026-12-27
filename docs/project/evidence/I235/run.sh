#!/bin/sh
# run.sh PROTOS : three processes per case, one at a time. Size 0 is the whole source.
here=$(dirname "$0")
for process in 1 2 3; do
    for size in 1 2 4 8 32 1024 0; do
        for case in octets-loop octets-range text-loop text-range; do
            nice -n 10 "${1:?usage: run.sh PROTOS}" "$here/Ranges.protos" "$case" "$size"
        done
    done
done
