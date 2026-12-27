#!/bin/sh
# run.sh PROTOS DOCUMENT : three processes per case, one at a time.
here=$(dirname "$0")
document=${2:?usage: run.sh PROTOS DOCUMENT}
for process in 1 2 3; do
    for case in copy-loop copy-native slice-loop lines-loop lines-native read-loop read-native; do
        "$1" "$here/Ranges.protos" "$document" "$case"
    done
done
