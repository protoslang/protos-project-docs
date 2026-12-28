#!/bin/sh
# final.sh PROTOS DOCUMENT : three processes per case, one at a time.
here=$(dirname "$0")
for process in 1 2 3; do
    for case in tight-decode regex-decode regex-search-total graphemes-decode \
        graphemes-now graphemes-tight graphemes-free markdown-decode markdown-total \
        find-markdown-loop find-markdown-native; do
        "$1" "$here/Final.protos" "$2" "$case" || echo "FAILED $case"
    done
done
