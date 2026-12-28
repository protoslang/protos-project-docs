#!/bin/sh
# run.sh PROTOS DOCUMENT [PROCESSES] : one process at a time.
here=$(dirname "$0")
protos=${1:?usage: run.sh PROTOS DOCUMENT [PROCESSES]}
document=${2:?usage: run.sh PROTOS DOCUMENT [PROCESSES]}
process=1
while [ "$process" -le "${3:-3}" ]; do
    for case in encode regex-decode regex-search-total regex-find-total \
        graphemes-decode graphemes-total markdown-decode markdown-total \
        find-markdown-loop find-markdown-native find-lines-loop find-lines-native \
        find-html-loop find-html-native; do
        "$protos" "$here/Measure.protos" "$document" "$case" || echo "FAILED $case"
    done
    process=$((process + 1))
done
