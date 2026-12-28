#!/usr/bin/env python3
"""final.py: A = bare + octet output; B = A + the code table."""
import shutil
import variants as V, steps as S
def octets(d):
    S.octets(d)
    p = d / "internal/Escape.protos"
    V.edit(p, [("scan(source, attribute)\n    if(first", "scan(source, count, attribute)\n    if(first")])
def classic(d):
    p = d / "internal/Escape.protos"
    t = p.read_text()
    a = t.index("append: (output")
    p.write_text(t[:a] + t[a:].replace("    codes: codesOf(attribute)\n", "").replace("codes[octet]", "classify(octet, attribute)"))
for name, chain in (("A", [V.bare, octets, classic]), ("B", [V.scan, V.bare, octets])):
    t = V.here / "variants" / name
    shutil.copytree(V.lib, t / "html")
    (t / "html/module.protos").rename(t / "html/Library.protos")
    for x in chain: x(t / "html")
    (t / "Main.protos").write_text(S.main.replace("@LIB@", "./html/Library.protos"))
