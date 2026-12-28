#!/usr/bin/env python3
"""variants.py: writes variants/<name>, each with a private copy of std:html.
Steps are cumulative: base, scan, bare, kind. stub and noscan only attribute cost."""
import pathlib, shutil
here = pathlib.Path(__file__).resolve().parent
lib = here / "head/protos/lib/html"

def edit(path, pairs):
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (str(path), text.count(old), old)
        text = text.replace(old, new)
    path.write_text(text)

def section(path, start, end, new):
    text = path.read_text()
    assert text.count(start) == 1 and text.count(end) == 1, (start, end)
    a, b = text.index(start), text.index(end)
    assert a < b
    path.write_text(text[:a] + new + text[b:])

SCAN = '''// Every octet that may require attention is at most 62 (">"), so the callers
// look up only octets in that range; larger octets are always kept.
highest: 62

// The replacement classification authority: a frozen table per context from an
// octet up to `highest` to its replacement code. U+0000 has the code `rejected`.
rejected: 7
prepareCodes: (attribute) => {
    result: Array(0)
    while(result.size() <= highest) { result = Array(...result, ...result) }
    result[0] = rejected
    result[38] = 1
    result[60] = 2
    result[62] = 3
    result[13] = 4
    if(attribute) {
        result[34] = 5
        result[39] = 6
    }
    result.freeze()
}
textCodes: prepareCodes(false)
attributeCodes: prepareCodes(true)
codesOf: (attribute) => {
    if(attribute) { ^attributeCodes }
    textCodes
}

// Answers the position of the first octet that requires a replacement, or -1.
// When it answers -1 the complete input has been screened for U+0000.
scan: (source, count, attribute) => {
    codes: codesOf(attribute)
    index: 0
    while(index < count) {
        octet: source[index]
        if(octet <= highest) {
            code: codes[octet]
            if(code != 0) {
                if(code == rejected) { fail() }
                ^index
            }
        }
        index = index + 1
    }
    -1
}

// Answers the exact escaped octet count of `source`, whose first replacement
// is at `first`, screening the remaining input. The count starts from the
// source size and grows only by the expansion of each replacement.
measure: (source, count, first, attribute) => {
    codes: codesOf(attribute)
    total: count
    index: first
    while(index < count) {
        octet: source[index]
        if(octet <= highest) {
            code: codes[octet]
            if(code != 0) {
                if(code == rejected) { fail() }
                total = total + growth[code]
            }
        }
        index = index + 1
    }
    total
}

'''
def scan(d):
    p = d / "internal/Escape.protos"
    section(p, "// Every octet that may require attention", "// Answers the escaped String of a measured", SCAN)
    edit(p, [('    output: Encoding.UTF8.encode("\\u{feff}")\n', '    codes: codesOf(attribute)\n    output: Encoding.UTF8.encode("\\u{feff}")\n'),
             ("if(octet <= highest) { code = classify(octet, attribute) }", "if(octet <= highest) { code = codes[octet] }")])

def bare(d):
    edit(d / "internal/Nodes.protos", [
        ("    if(count > 0) {\n        leading: items[0]\n        if(isMap(leading)) {\n            attributes = Map()\n",
         "    if(count > 0) {\n        leading: items[0]\n        if((String.recognizes(leading) == false) && isMap(leading)) {\n            attributes = %{}\n"),
        ("    if(attributes === null) { attributes = Map() }\n    Rules.validate(descriptor, attributes)\n",
         "    if(attributes === null) {\n        // Only an element that requires attributes can reject their absence.\n        attributes = %{}\n        if(descriptor.requiresAttributes) { fail() }\n    } else {\n        Rules.validate(descriptor, attributes)\n    }\n")])
    edit(d / "internal/Rules.protos", [
        ("        descriptor: {\n            name: name\n", '        restriction: restrictions.atIfAbsent(name, noRestriction)\n        descriptor: {\n            name: name\n'),
        ("            restriction: restrictions.atIfAbsent(name, noRestriction)\n            opening",
         "            restriction: restriction\n            requiresAttributes: (restriction == metadataElement) || (restriction == inputElement)\n            opening")])

def kind(d):
    p = d / "internal/Nodes.protos"
    t = p.read_text()
    a, b, c = t.index('    if(kind == "doctype") {'), t.index('    if(kind == "element") {'), t.index("    fail()\n}\n\n// Shallow child")
    p.write_text(t[:a] + t[b:c] + t[a:b] + t[c:])

def noscan(d):
    edit(d / "internal/Escape.protos", [("scan: (source, count, attribute) => {\n", "scan: (source, count, attribute) => {\n    if(count >= 0) { ^(-1) }\n")])

# Diagnostics: each removes one part of the serializer. Never candidates.
def noprep(d):
    edit(d / "internal/Rules.protos", [("prepare: (descriptor, attributes, state) => {\n", "prepare: (descriptor, attributes, state) => {\n    if(attributes.size() == 0) { ^noEntries }\n")])
def nolimits(d):
    section(d / "internal/Limits.protos", "work: (state, units) => {", "// Non-consuming checks", "work: (state, units) => { null }\nnode: (state, depth) => { null }\n")
    p = d / "internal/Limits.protos"; t = p.read_text()
    p.write_text(t[:t.index("workRoom: ")] + "workRoom: (state, units) => { null }\noutputRoom: (state, octets) => { null }\noutput: (state, octets) => { state.bytes = state.bytes + octets }\n")
def noout(d):
    edit(d / "internal/Output.protos", [("add: (output, text) => {\n", "add: (output, text) => {\n    if(output !== null) { ^output }\n")])
def nokind(d):
    edit(d / "internal/Nodes.protos", [("    if(scalar(value)) { fail() }\n", '    if(value.hasSlot("name")) { ^elementNode }\n    if(scalar(value)) { fail() }\n')])

steps = {"base": [], "scan": [scan], "bare": [scan, bare], "kind": [scan, bare, kind], "noscan": [noscan], "noprep": [noprep], "nolimits": [nolimits], "noout": [noout], "nokind": [nokind]}
shutil.rmtree(here / "variants", ignore_errors=True)
main = (here / "Main.protos").read_text()
for name, edits in steps.items():
    t = here / "variants" / name
    t.mkdir(parents=True)
    shutil.copytree(lib, t / "html")
    # A relative import cannot name module.protos.
    (t / "html/module.protos").rename(t / "html/Library.protos")
    for e in edits: e(t / "html")
    (t / "Main.protos").write_text(main.replace("@LIB@", "./html/Library.protos"))
t = here / "variants/stub"
t.mkdir()
(t / "Stub.protos").write_text('element: (name, ...items) => { items }\nrender: (root) => { "" }\n')
(t / "Main.protos").write_text(main.replace("@LIB@", "./Stub.protos"))
