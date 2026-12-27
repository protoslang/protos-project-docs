#!/bin/sh
# text.sh PROTOS : the text cases with short ranges, three processes each.
here=$(dirname "$0")
for process in 1 2 3; do
    for size in 1 2 4 8 32; do
        for case in text-loop text-range; do
            nice -n 10 "${1:?usage: text.sh PROTOS}" "$here/Ranges.protos" "$case" "$size"
        done
    done
done
