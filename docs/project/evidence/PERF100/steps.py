#!/usr/bin/env python3
"""steps.py: cumulative candidates on top of `bare`: recognize, loop, bytes."""
import shutil, pathlib
import variants as V
here = V.here
def recognize(d):
    p = d / "internal/Nodes.protos"
    t = p.read_text()
    a, b = t.index('    value.hasSlot("kind").ifFalse'), t.index("// Shallow child admission")
    p.write_text(t[:a] + '''    if(!value.hasSlot("kind")) { fail() }
    kind: value.slotValue("kind")
    if(!String.recognizes(kind)) { fail() }
    size: value.slotNames().size()
    if(kind == "element") {
        if(size != 4) { fail() }
        if(!(value.hasSlot("name") && value.hasSlot("attributes") && value.hasSlot("children"))) { fail() }
        if(!Rules.isElement(value.slotValue("name"))) { fail() }
        if(!isMap(value.slotValue("attributes"))) { fail() }
        if(!Array.recognizes(value.slotValue("children"))) { fail() }
        ^elementNode
    }
    if(kind == "fragment") {
        if((size != 2) || !value.hasSlot("children")) { fail() }
        if(!Array.recognizes(value.slotValue("children"))) { fail() }
        ^fragmentNode
    }
    if((kind != "doctype") || (size != 1)) { fail() }
    doctypeNode
}

''' + t[b:])
def loop(d):
    p = d / "internal/Escape.protos"
    t = p.read_text()
    a = t.index("scan: (source, count, attribute) => {"); b = t.index("// Answers the exact escaped octet count")
    p.write_text(t[:a] + '''scan: (source, attribute) => {
    codes: codesOf(attribute)
    index: 0
    for(octet in source) {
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

''' + t[b:].replace("scan(source, count, attribute)", "scan(source, attribute)"))
    V.edit(d / "internal/Serializer.protos", [("Escape.scan(source, count, attribute)", "Escape.scan(source, attribute)")])
def octets(d):
    p = d / "internal/Escape.protos"
    t = p.read_text()
    a = t.index("// Answers the escaped String of a measured")
    p.write_text(t[:a] + '''// Appends to `output` the escaped octets of a measured `source` whose first
// replacement is at `first`, copying every unchanged run in one operation.
append: (output, source, count, first, attribute) => {
    codes: codesOf(attribute)
    start: 0
    index: first
    while(index < count) {
        octet: source[index]
        if(octet <= highest) {
            code: codes[octet]
            if(code != 0) {
                output.addRange(source, start, index)
                replaced: replacementOctets[code]
                output.addRange(replaced, 0, replaced.size())
                start = index + 1
            }
        }
        index = index + 1
    }
    output.addRange(source, start, count)
}

// Output octets start with a synthetic BOM. The ordinary UTF-8 decoder consumes
// it: it is private state, never counted as emitted output or logical work, and
// any supplied U+FEFF follows it and therefore survives, even at the beginning.
create: () => { Encoding.UTF8.encode("\\u{feff}") }
finish: (output) => { Encoding.UTF8.decode(output) }

// Public escaping: the complete input is screened, and an input that needs no
// replacement is answered unchanged.
escape: (text, attribute) => {
    if(!String.recognizes(text)) { fail() }
    source: Encoding.UTF8.encode(text)
    count: source.size()
    first: scan(source, attribute)
    if(first < 0) { ^text }
    measure(source, count, first, attribute)
    output: create()
    append(output, source, count, first, attribute)
    finish(output)
}
''')
    (d / "internal/Output.protos").unlink()
    V.edit(d / "internal/Rules.protos", [
        ("        opening: \"<\".concat(name)\n        bareOpening: opening.concat(\">\")\n        closing: \"</\".concat(name, \">\")\n",
         "        opening: markup(\"<\".concat(name))\n        bareOpening: markup(\"<\".concat(name, \">\"))\n        closing: markup(\"</\".concat(name, \">\"))\n"),
        ("// with its attribute policy, context flags and prepared ASCII markup. The\n// descriptors are never stored in nodes.\n",
         "// with its attribute policy, context flags and prepared markup octets. The\n// descriptors are never stored in nodes.\nmarkup: (text) => { Encoding.UTF8.encode(text).freeze() }\n")])
    V.edit(d / "internal/Serializer.protos", [
        ("materialized, and the output accumulates as render-local String fragments.", "materialized, and the output accumulates as render-local UTF-8 octets."),
        ('Output: import("./Output.protos")\n', ''),
        ('doctypeMarkup: "<!DOCTYPE html>"\ndoctypeSize: doctypeMarkup.size()\n',
         'prepared: (text) => { Encoding.UTF8.encode(text).freeze() }\ndoctypeMarkup: prepared("<!DOCTYPE html>")\ndoctypeSize: doctypeMarkup.size()\nspace: prepared(" ")\nvalueStart: prepared("=\\"")\nvalueEnd: prepared("\\"")\ntagEnd: prepared(">")\n'),
        ("Output.create()", "Escape.create()"), ("Output.finish(output)", "Escape.finish(output)"),
        ("    // Admits and emits prepared ASCII markup of exactly `octets` octets.\n    markup: (text, octets) => {\n        Limits.output(state, octets)\n        Output.add(output, text)\n",
         "    // Admits and emits prepared markup of exactly `size` octets.\n    markup: (octets, size) => {\n        Limits.output(state, size)\n        output.addRange(octets, 0, size)\n"),
        ("admitted before a changed fragment is materialized; an unchanged String\n    // is emitted as it is.", "admitted before anything is emitted."),
        ('            Output.add(output, "\\n")\n', '            output.add(10)\n'),
        ("            Output.add(output, text)\n        } else {\n            Output.add(output, Escape.materialize(source, count, first, attribute))\n",
         "            output.addRange(source, 0, count)\n        } else {\n            Escape.append(output, source, count, first, attribute)\n"),
        ("                name: entry[1]\n                value: entry[2]\n", "                name: Rules.keyOf(entry)\n                nameSize: name.size()\n                value: entry[2]\n"),
        ("Limits.output(state, 1 + name.size())\n                    Output.add(output, \" \")\n                    Output.add(output, name)\n",
         "Limits.output(state, 1 + nameSize)\n                    output.addRange(space, 0, 1)\n                    output.addRange(name, 0, nameSize)\n"),
        ("Limits.output(state, 3 + name.size())\n                    Output.add(output, \" \")\n                    Output.add(output, name)\n                    Output.add(output, \"=\\\"\")\n",
         "Limits.output(state, 3 + nameSize)\n                    output.addRange(space, 0, 1)\n                    output.addRange(name, 0, nameSize)\n                    output.addRange(valueStart, 0, 2)\n"),
        ('markup("\\"", 1)', "markup(valueEnd, 1)"), ('markup(">", 1)', "markup(tagEnd, 1)")])
main = (here / "Main.protos").read_text()
chain = [V.scan, V.bare]
for name, e in (("recognize", recognize), ("loop", loop), ("bytes", octets)):
    chain.append(e)
    t = here / "variants" / name
    shutil.copytree(V.lib, t / "html")
    (t / "html/module.protos").rename(t / "html/Library.protos")
    for x in chain: x(t / "html")
    (t / "Main.protos").write_text(main.replace("@LIB@", "./html/Library.protos"))
