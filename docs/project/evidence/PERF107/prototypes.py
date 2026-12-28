#!/usr/bin/env python3
"""prototypes.py: builds variants/<name> for each combination of the changes below."""
import subprocess, sys, pathlib
here = pathlib.Path(__file__).resolve().parent
def edit(v, file, pairs):
    p = here / "variants" / v / "source/internal" / file
    t = p.read_text()
    for a, b in pairs:
        if t.count(a) != 1: sys.exit("%s %s: %d matches of %r" % (v, file, t.count(a), a))
        t = t.replace(a, b)
    p.write_text(t)

def texts(v):  # fewer calls to extract a text; fixed spellings are not extracted
    edit(v, "Utf8.protos", [
        ("        if(startsWithMark(bytes, first, last)) {\n            result = decodeMarked(bytes, first, last)",
         "        if((bytes[first] == 239) && startsWithMark(bytes, first, last)) {\n            result = decodeMarked(bytes, first, last)"),
        ("                buffer: emptyBytes()\n                appendInterval(buffer, bytes, first, last)\n",
         "                buffer: Encoding.UTF8.encode(\"\")\n                buffer.addRange(bytes, first, last)\n")])
    edit(v, "Scanner.protos", [
        ("            raw: cursor.text(startByte, cursor.byteOffset())\n            pieces.add(newPiece(pieceKind, startScalar, cursor.scalarOffset(), raw, null, Array()))\n",
         "            endByte: cursor.byteOffset()\n            raw: \" \"\n            if(((endByte - startByte) > 1) || (bytes[startByte] != 32)) {\n                raw = cursor.text(startByte, endByte)\n            }\n            pieces.add(newPiece(pieceKind, startScalar, cursor.scalarOffset(), raw, null, Array()))\n"),
        ("                raw: null\n                if(!significantOnly) {\n                    raw = cursor.text",
         "                raw: \"\\n\"\n                if(current == 13) {\n                    raw = cursor.text")])

def dispatch(v):  # tables for the first scalar, frequent cases first, one cursor call per ASCII identifier
    edit(v, "Identifiers.protos", [
        ("// Derived from the identifier predicate itself, including underscore.\nasciiIdentifierContinue: Builder.sized(128, false)\n",
         "// Derived from the identifier predicates themselves, including underscore.\nasciiIdentifierStart: Builder.sized(128, false)\nasciiIdentifierContinue: Builder.sized(128, false)\n"),
        ("    asciiIdentifierContinue[asciiScalar] =", "    asciiIdentifierStart[asciiScalar] = isIdentifierStart(asciiScalar)\n    asciiIdentifierContinue[asciiScalar] ="),
        ("asciiIdentifierContinue.freeze()", "asciiIdentifierStart.freeze()\nasciiIdentifierContinue.freeze()")])
    edit(v, "TokenKinds.protos", [
        ("structuralPunctuation: Map()\n", "structuralPunctuation: Builder.sized(128)\n")])
    edit(v, "Cursor.protos", [
        ("        // ASCII table, then updates both offsets once.\n", "        // ASCII table, then updates both offsets once. Answers the lead byte\n        // that ends the run, or -1 at the end of the source.\n"),
        ("            running: true\n            while(running && (position < byteLimit)) {\n                value: sourceBytes[position]\n                if((value < 128) && table[value]) {\n                    position = position + 1\n                } else {\n                    running = false\n                }\n            }\n            scalarPosition = scalarPosition + (position - bytePosition)\n            bytePosition = position\n            null\n",
         "            stop: -1\n            running: true\n            while(running && (position < byteLimit)) {\n                value: sourceBytes[position]\n                if((value < 128) && table[value]) {\n                    position = position + 1\n                } else {\n                    stop = value\n                    running = false\n                }\n            }\n            scalarPosition = scalarPosition + (position - bytePosition)\n            bytePosition = position\n            stop\n")])
    s = here / "variants" / v / "source/internal/Scanner.protos"
    t = s.read_text()
    a = t.index("        // Bytes ahead are read only after"); b = t.index("        // Every iteration before EOF")
    nl = t[t.index("                cursor.advanceAscii(cursor.newlineLength())"):t.index("                emit(Kinds.NEWLINE")]
    nl = "\n".join(l[4:] if l.startswith("    ") else l for l in nl.split("\n"))
    pad = lambda text, n: "\n".join((" " * n + l if l else l) for l in text.split("\n"))
    chain = '''        // Bytes ahead are read only after an ASCII `/`, `"` or `.`, and only
        // compared with ASCII scalars, so they stand for the scalars ahead.
        // The most frequent beginnings are tested first; all are disjoint.
        punctuation: null
        if(current < 128) {
            punctuation = structuralPunctuation[current]
        }
        if((current < 128) && horizontalWhitespace[current]) {
            cursor.skipAscii(horizontalWhitespace)
            emitTrivia(Kinds.HORIZONTAL_WHITESPACE, startByte, startScalar)
        } else {
            if(((current < 128) && identifierStart[current]) || ((current >= 128) && Identifiers.isIdentifierStart(current))) {
                recognizeIdentifier(startByte, startScalar)
            } else {
                if((punctuation !== null) && ((current != 46) || (cursor.byteAhead(1) != 46) || (cursor.byteAhead(2) != 46))) {
                    cursor.advanceAscii(1)
                    emitKnown(punctuation.kind, startScalar, punctuation.spelling)
                } else {
                    if((current == 10) || (current == 13)) {
@NL@                        emit(Kinds.NEWLINE, startScalar, raw, "\\n", null)
                    } else {
                        recognizeOther(current, startByte, startScalar)
                    }
                }
            }
        }
'''.replace("@NL@", pad("\n".join(l for l in t[t.index("                cursor.advanceAscii(cursor.newlineLength())"):t.index("                emit(Kinds.NEWLINE")].split("\n")), 8).rstrip(" "))
    other = '''    // The less frequent beginnings.
    recognizeOther: (current, startByte, startScalar) => {
        if(current == 47) {
            next: cursor.byteAhead(1)
            if(next == 47) {
                cursor.skipLine()
                emitTrivia(Kinds.LINE_COMMENT, startByte, startScalar)
            } else {
                if(next == 42) {
                    recognizeBlockComment(startByte, startScalar)
                } else {
                    recognizeSymbolic(startByte, startScalar)
                }
            }
        } else {
            if((current < 128) && operatorCharacters[current]) {
                recognizeSymbolic(startByte, startScalar)
            } else {
                if((current >= 48) && (current <= 57)) {
                    found: Numbers.scan(cursor)
                    if(found === null) {
                        emitSpelled(Kinds.NUMBER, startByte, startScalar)
                    } else {
                        malformed(found.code, startByte, startScalar, null, found.hostOffset,
                            () => { found.hostMessage })
                    }
                } else {
                    if((current == 34) || (current == 39)) {
                        recognizeString(startByte, startScalar,
                            (current == 34) && (cursor.byteAhead(1) == 34) && (cursor.byteAhead(2) == 34))
                    } else {
                        if(current == 46) {
                            cursor.advanceAscii(3)
                            emitKnown(Kinds.ELLIPSIS, startScalar, Kinds.ELLIPSIS_SPELLING)
                        } else {
                            cursor.advance()
                            malformed(Errors.UNEXPECTED_SCALAR, startByte, startScalar, null,
                                startScalar, () => { unexpectedScalarMessage(current) })
                        }
                    }
                }
            }
        }
        null
    }

'''
    t = t[:a] + chain + t[b:]
    m = "    // An interpreter line is recognized only"
    t = t.replace(m, other + m)
    old = t[t.index("        ascii: cursor.leadByte() < 128\n"):t.index("        endByte: cursor.byteOffset()\n        normalized: true")]
    new = '''        // The start scalar also continues an identifier, so the runs below
        // consume it.
        ascii: true
        running: true
        while(running) {
            running = false
            if((cursor.skipAscii(identifierContinue) >= 128) && Identifiers.isIdentifierContinue(cursor.peek())) {
                ascii = false
                cursor.advance()
                running = true
            }
        }
'''
    t = t.replace(old, new)
    t = t.replace("identifierContinue: Identifiers.asciiIdentifierContinue\n", "identifierStart: Identifiers.asciiIdentifierStart\nidentifierContinue: Identifiers.asciiIdentifierContinue\nstructuralPunctuation: Kinds.structuralPunctuation\n")
    s.write_text(t)

def index(v):  # one pass of the parser cursor over the pieces, one lookup per piece
    edit(v, "ParserCursor.protos", [
        ("isMemberName: (kind) => {", '''// What each kind is to the delimiter index. Every kind that a strict lexer
// answers is present.
ORDINARY: 0
OPENER: 1
CLOSER: 2
TRIVIA: 3
roles: Map()
for(kind in Kinds.all) {
    role: ORDINARY
    if(closers.containsKey(kind)) { role = OPENER }
    if(isCloser(kind)) { role = CLOSER }
    if(isTrivia(kind)) { role = TRIVIA }
    roles[kind] = role
}
roles.freeze()

isMemberName: (kind) => {''')])
    p = here / "variants" / v / "source/internal/ParserCursor.protos"
    t = p.read_text()
    a = t.index("    tokens: pieces\n    if(!significantOnly)"); b = t.index("    // EOF is always present.")
    t = t[:a] + '''    limit: pieces.size()
    tokens: pieces
    if(!significantOnly) {
        tokens = ArrayBuilder.sized(limit)
    }
    // Only the first `count` elements of these Arrays are used. partners[i] is
    // the matching delimiter of token i, or -1. Both index Arrays are
    // homogeneous Integer Arrays from the start.
    partners: ArrayBuilder.sized(limit, -1)
    pending: ArrayBuilder.sized(limit, 0)
    count: 0
    depth: 0
    scan: 0
    while(scan < limit) {
        piece: pieces[scan]
        role: roles[piece.kind]
        if(role != TRIVIA) {
            if(!significantOnly) {
                tokens[count] = piece
            }
            if(role == OPENER) {
                pending[depth] = count
                depth = depth + 1
            }
            if(role == CLOSER) {
                if((depth > 0) && (closers[tokens[pending[depth - 1]].kind] == piece.kind)) {
                    depth = depth - 1
                    opener: pending[depth]
                    partners[opener] = count
                    partners[count] = opener
                } else {
                    // Every pending opener encloses this mismatched closer and
                    // therefore stays unmatched.
                    depth = 0
                }
            }
            count = count + 1
        }
        scan = scan + 1
    }
    last: count - 1

''' + t[b:]
    p.write_text(t)
    k = here / "variants" / v / "source/internal/TokenKinds.protos"
    t = k.read_text()
    import re
    names = re.findall(r'^([A-Z_0-9]+): "\1"$', t, re.M)
    lines, cur = [], "    "
    for n in names:
        if len(cur) + len(n) > 96: lines.append(cur.rstrip()); cur = "    "
        cur += n + ", "
    lines.append(cur.rstrip(", "))
    m = "// Exactly the six reserved spellings"
    t = t.replace(m, "// Every kind.\nall: [\n" + "\n".join(lines) + "\n]\nall.freeze()\n\n" + m)
    k.write_text(t)

def steps(v):  # every step takes one value; the driver keeps no flag
    p = here / "variants" / v / "source/internal/ParserEngine.protos"
    t = p.read_text()
    a = t.index("    // The pending step is either a zero-argument"); b = t.index("    // Depth is admitted before the child")
    t = t[:a] + '''    // Every step takes one value; an action that needs none ignores it.
    pending: null
    pendingValue: null
    answer: (done, value) => {
        pending = done
        pendingValue = value
        null
    }
    later: (action) => {
        pending = action
        null
    }
''' + t[b:]
    a = t.index("    while(pending !== null) {"); b = t.index("    result\n}", a)
    t = t[:a] + '''    while(pending !== null) {
        step: pending
        pending = null
        step(pendingValue)
    }
''' + t[b:]
    for o, n, c in [("        read: () => {\n", "        read: (ignored) => {\n", 1), ("        more = () => {\n", "        more = (ignored) => {\n", 1),
                    ("        read = () => {\n", "        read = (ignored) => {\n", 2), ("        finish: () => {\n", "        finish: (ignored) => {\n", 1)]:
        assert t.count(o) == c, (o, t.count(o)); t = t.replace(o, n)
    p.write_text(t)

def single(v):  # an expression that is one name or literal needs no grammar levels
    edit(v, "ParserEngine.protos", [
        ("    parseExpression = (done) => {\n        if(cursor.at(", '''    parseExpression = (done) => {
        if(cursor.singleAhead()) {
            // Neither an operator nor a suffix follows: the levels between an
            // expression and its operand would deliver the operand unchanged.
            nodes.descend(0)
            token: cursor.advance()
            if(token.kind == Kinds.IDENTIFIER) {
                answer(done, nodes.name(token))
            } else {
                answer(done, nodes.literal(token))
            }
        } else {
            parseCompound(done)
        }
    }
    parseCompound = (done) => {
        if(cursor.at('''),
        ("    parseBracedBody: null\n", "    parseBracedBody: null\n    parseCompound: null\n")])
    edit(v, "ParserCursor.protos", [
        ("        skipNewlines: () => {", '''        // One name or literal that is a complete expression, because the token
        // after it closes or separates.
        singleAhead: () => {
            singleOperands.containsKey(currentKind) && expressionEnds.containsKey(tokens[index + 1].kind)
        }
        skipNewlines: () => {'''),
        ("isMemberName: (kind) => {", '''// Tokens that are a complete operand, and those that end any expression.
singleOperands: Map()
for(kind in [Kinds.IDENTIFIER, Kinds.NUMBER, Kinds.STRING, Kinds.TRUE, Kinds.FALSE, Kinds.NULL]) {
    singleOperands[kind] = true
}
singleOperands.freeze()
expressionEnds: Map()
for(kind in [Kinds.RPAREN, Kinds.RBRACKET, Kinds.RBRACE, Kinds.COMMA, Kinds.SEMICOLON, Kinds.EOF]) {
    expressionEnds[kind] = true
}
expressionEnds.freeze()

isMemberName: (kind) => {''')])

def slots(v):  # the position of each cursor is read as a slot, not through a call
    import re
    base = here / "variants" / v / "source/internal"
    c = base / "Cursor.protos"; t = c.read_text()
    t = t.replace("    bytePosition: 0\n    scalarPosition: 0\n", "")
    t = t.replace("        byteOffset: () => {\n            bytePosition\n        }\n        scalarOffset: () => {\n            scalarPosition\n        }\n", "        // Position of the current scalar; only the operations below change it.\n        byteOffset: 0\n        scalarOffset: 0\n")
    t = t.replace("    cursor: {\n", "    cursor: null\n    cursor = {\n").replace("bytePosition", "cursor.byteOffset").replace("scalarPosition", "cursor.scalarOffset")
    c.write_text(t)
    for f in ("Scanner", "NumberScanner", "StringScanner"):
        q = base / (f + ".protos"); q.write_text(q.read_text().replace("cursor.byteOffset()", "cursor.byteOffset").replace("cursor.scalarOffset()", "cursor.scalarOffset"))
    s = base / "Scanner.protos"; t = s.read_text()
    a = "    while(!cursor.atEnd()) {\n        startByte: cursor.byteOffset\n        startScalar: cursor.scalarOffset\n        current: cursor.peek()\n"
    assert a in t
    t = t.replace(a, "    startByte: cursor.byteOffset\n    while(startByte < byteLimit) {\n        startScalar: cursor.scalarOffset\n        current: bytes[startByte]\n        if(current >= 128) {\n            current = cursor.peek()\n        }\n")
    a = "        (cursor.byteOffset > startByte).ifFalse(() => {\n            Error().signal()\n        })\n"
    assert a in t
    t = t.replace(a, a + "        startByte = cursor.byteOffset\n")
    s.write_text(t)
    if v.startswith("lexslots"): return
    c = base / "ParserCursor.protos"; t = c.read_text()
    t = t.replace("    currentToken: tokens[0]\n    currentKind: currentToken.kind\n", "    cursor: null\n")
    t = t.replace("        current: () => {\n            currentToken\n        }\n", "        // The current token and its kind; only `advance` and `skipNewlines`\n        // change them, together.\n        token: tokens[0]\n        kind: tokens[0].kind\n")
    t = t.replace("    cursor: {\n", "    cursor = {\n").replace("currentToken", "cursor.token").replace("currentKind", "cursor.kind").replace("cursor.token: ", "cursor.token = ")
    c.write_text(t)
    e = base / "ParserEngine.protos"; t = e.read_text()
    t = t.replace("cursor.current()", "cursor.token").replace("cursor.token.kind", "cursor.kind")
    t = re.sub(r"cursor\.at\((Kinds\.\w+|\w+)\)", r"(cursor.kind == \1)", t)
    t = t.replace("if((cursor.kind == ", "if((cursor.kind == ")
    e.write_text(t)

changes = dict(texts=texts, dispatch=dispatch, index=index, steps=steps, single=single, slots=slots)
def build(name, parts):
    subprocess.run([sys.executable, str(here / "variants.py"), name], check=True)
    for part in parts: changes[part](name)
if __name__ == "__main__":
    for c in changes: build(c, [c])
    build("lexer", ["texts", "dispatch"]); build("engine", ["index", "steps", "single"]); build("all", ["texts", "dispatch", "index", "steps", "single"]); build("most", list(changes))
    for c in ("dispatch", "index", "steps", "single"): build("no-" + c, [x for x in changes if x != c])
    K = ["texts", "dispatch", "index", "slots"]
    build("kept", K); build("lexslots", K); build("lexslots-nodispatch", ["texts", "index", "slots"])
