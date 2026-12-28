# D327 — Check of the `LLVM.load` contract with LLVM 23.1.7

Evidence for D327 and [LIB037 #1910](https://github.com/protoslang/protos/issues/1910). Recorded 2026-12-28. It approves nothing.

It continues the [first probe](D327_ORCV2_CALL_FEASIBILITY_2026_12_28.md) and checks what the [revised proposal](https://github.com/protoslang/protos/issues/1922) added. The maintainer ran a throwaway Protos program once, on the JVM, and the agent read the log.

## Environment

- Linux x86-64, LLVM 23.1.7 from conda-forge (`libllvm23`).
- JVM distribution of Protos 0.5.34-SNAPSHOT, built locally from the branch `LIB037` at [`f6945f36`](https://github.com/protoslang/protos/commit/f6945f368).

An earlier run stopped at the start, because the program created the JIT before `std:llvm` had registered the x86 code generator. `LLVM.load` must register it first.

## Results

All the checks passed.

| Question | Result |
|---|---|
| Can `load` report a missing external function? | Yes. One symbol added to the source and looked up links the whole object |
| Does one missing function affect the others? | Yes. A correct function of the same source cannot be used either |
| Can the `std:llvm` builder write the entry functions? | Yes: `i1`, `i8`, `i16`, `i32`, `i64`, `f32`, `f64`, `void`, and no arguments |
| Is `cos` of `libm` found? | Yes, on the JVM |
| Is `labs` found as a function of the loaded code? | No, as intended. Without that check, an entry links to `labs` of the C library |
| Is a function with a `signext` parameter called correctly? | **No.** `narrow(-3)` answered 253 |
| Do global constructors run? | No, and nothing reports it |
| Is a call after the release rejected? | Yes |

## Time

Nanoseconds per call, 20,000 calls per round, with the loop included:

| Operation | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|
| Empty loop | 1,030 | 820 | 650 |
| Ordinary FFI call, `labs` | 10,520 | 2,623 | 2,083 |
| Three accesses to the record | 5,119 | 1,712 | 1,384 |
| `bsearch` and entry | 5,678 | 3,417 | 3,003 |
| Complete call of `add` | 11,640 | 5,210 | 3,797 |

In round 3 a complete call took 1.8 times an ordinary FFI call, or 1.7 µs more. The 36.8 µs of the first probe came from a single round, with warm-up. Times were still falling in round 3.

Loading and releasing a source with one small function took 9.0 ms on average, over 10 repetitions.

## Limits

- One run, on the JVM only. `bsearch` and `libm` have not been checked on Native.
- Candidate B was not measured. An ordinary FFI call only approximates it.
- Memory was not measured.

## Output

```text
== 1. load reports a missing symbol for the whole source
PASS JIT created
JIT session error: Symbols not found: [ absent_function ]
PASS load rejects the source
  Failed to materialize symbols: { (main, { orphan, protos anchor, good }) }
PASS its other function is unusable too
  Failed to materialize symbols: { (main, { good }) }
PASS JIT created
PASS without the anchor nothing is reported at first
JIT session error: Symbols not found: [ absent_function ]
PASS without the anchor a good function fails later
  Failed to materialize symbols: { (main, { orphan, good }) }
== 2. load accepts correct sources
PASS JIT created
PASS load accepts the source
== 3. entries written with std:llvm
PASS found add
PASS entry for add added
PASS entry for add linked
PASS add(40, 2) = 42
PASS add(-50, 2) = -48
PASS found both
PASS entry for both added
PASS entry for both linked
PASS both(true, true)
PASS both(true, false)
PASS both(false, true)
PASS found mix
PASS entry for mix added
PASS entry for mix linked
PASS mix(-3, -300, 1000, 0.5, 0.25) = 697.75
PASS found step
PASS entry for step added
PASS entry for step linked
PASS found steps
PASS entry for steps added
PASS entry for steps linked
PASS a void function without arguments ran twice
== 4. names and process symbols
PASS JIT created
PASS load accepts a source that uses cos
PASS found cosine
PASS entry for cosine added
PASS entry for cosine linked
PASS cos comes from libm
PASS labs is not a function of the loaded code
  Symbols not found: [ labs ]
PASS an entry for labs is accepted
INFO without the check, the entry links to labs of the C library
== 5. facts that the contract states as limits
PASS found narrow
PASS entry for narrow added
PASS entry for narrow linked
INFO narrow(-3) with signext, called without it (right answer: -3):
253
PASS JIT created
PASS load accepts a source with a global constructor
PASS found is_ready
PASS entry for is_ready added
PASS entry for is_ready linked
PASS global constructors do not run
== 6. cost, in nanoseconds per call; use the last round
round 1
TIME empty loop: 1030
TIME ordinary FFI call, labs: 10520
TIME three record accesses: 5119
TIME bsearch and entry, record untouched: 5678
TIME complete call of add: 11640
round 2
TIME empty loop: 820
TIME ordinary FFI call, labs: 2623
TIME three record accesses: 1712
TIME bsearch and entry, record untouched: 3417
TIME complete call of add: 5210
round 3
TIME empty loop: 650
TIME ordinary FFI call, labs: 2083
TIME three record accesses: 1384
TIME bsearch and entry, record untouched: 3003
TIME complete call of add: 3797
PASS the measured entry gives the right result
TIME load and release of a small source: 9023844
== 7. release
PASS a call after release is rejected
FAILURES=0
PROBE=END
```

## Source

```js
// D327 throwaway probe: checks the revised contract of LLVM.load on the JVM.
// Needs a build with std:llvm and --allow-library llvm=.../libLLVM.so.23.1.
// Not part of the repository. The last line must be PROBE=END.
FFI: import("std:ffi")
LLVM: import("std:llvm")
Text: import("std:text")
UTF8: import("std:text/utf8")
llvm: import("ffi:llvm")

failures: { count: 0 }
check: (label, passed) => {
    if(passed) {
        print("PASS " + label)
    } else {
        failures.count = failures.count + 1
        print("FAIL " + label)
    }
}

// ---- native declarations, as in the first D327 probe
address: FFI.pointer(FFI.void)
Jit: FFI.opaque(llvm, "LLVMOrcOpaqueLLJIT")
Dylib: FFI.opaque(llvm, "LLVMOrcOpaqueJITDylib")
Buffer: FFI.opaque(llvm, "LLVMOpaqueMemoryBuffer")
Failure: FFI.opaque(llvm, "LLVMOpaqueError")
ErrorText: FFI.opaque(llvm, "LLVMErrorMessage")
maybeFailure: FFI.nullable(Failure)
ownedJit: FFI.owned(Jit, "LLVMOrcDisposeLLJIT", FFI.void)
createJit: FFI.bind(llvm, "LLVMOrcCreateLLJIT", maybeFailure, Array(FFI.out(ownedJit), FFI.nullable(address)))
mainDylib: FFI.bind(llvm, "LLVMOrcLLJITGetMainJITDylib", Dylib, Array(Jit))
addObject: FFI.bind(llvm, "LLVMOrcLLJITAddObjectFile", maybeFailure, Array(Jit, Dylib, Buffer))
newBuffer: FFI.bind(llvm, "LLVMCreateMemoryBufferWithMemoryRangeCopy", Buffer, Array(address, FFI.sizeT, FFI.utf8z))
lookup: FFI.bind(llvm, "LLVMOrcLLJITLookup", maybeFailure, Array(Jit, FFI.out(FFI.nullable(address)), FFI.utf8z))
errorText: FFI.bind(llvm, "LLVMGetErrorMessage", FFI.owned(ErrorText, "LLVMDisposeErrorMessage", FFI.void), Array(Failure))
errorLength: FFI.bind(llvm, "strlen", FFI.sizeT, Array(ErrorText))
bsearch: FFI.bind(llvm, "bsearch", FFI.nullable(address), Array(address, address, FFI.sizeT, FFI.sizeT, address))
labs: FFI.bind(llvm, "labs", FFI.i64, Array(FFI.i64))

// Answers the text of an LLVM error, which this consumes, or null.
textOf: (failure) => {
    if(failure === null) {
        null
    } else {
        message: errorText(failure)
        size: errorLength(message)
        bytes: UTF8.encode("")
        if(size > 0) {
            region: FFI.view(FFI.assumeExtent(FFI.addressOf(message), size, message, "read"), FFI.array(FFI.u8, size))
            position: 0
            while(position < size) {
                bytes.add(region[position])
                position = position + 1
            }
        }
        FFI.release(message)
        UTF8.decode(bytes)
    }
}
succeeds: (label, problem) => {
    if(problem !== null) { print("  " + problem) }
    check(label, problem === null)
}
fails: (label, problem) => {
    check(label, problem !== null)
    if(problem !== null) { print("  " + problem) }
}

newJit: () => {
    created: createJit(null)
    succeeds("JIT created", textOf(created[0]))
    created[1]
}
// Compiles `source` and gives it to the JIT. Answers the error text or null.
add: (jit, source) => {
    object: LLVM.compileObject(source)
    size: object.size()
    region: FFI.allocate(FFI.array(FFI.u8, size))
    position: 0
    while(position < size) {
        region[position] = object[position]
        position = position + 1
    }
    buffer: newBuffer(FFI.addressOf(region), size, "object")
    FFI.release(region)
    textOf(addObject(jit, mainDylib(jit), buffer))
}
// Answers [error text or null, pointer or null].
find: (jit, name) => {
    found: lookup(jit, name)
    problem: textOf(found[0])
    if(problem === null) {
        Array(null, FFI.assumeExtent(found[1], 1, jit, "read"))
    } else {
        Array(problem, null)
    }
}
anchorName: "protos anchor"
// The candidate's load: one more symbol, whose lookup links the whole object.
anchored: (source) => source + "\n@\"" + anchorName + "\" = constant i8 0\n"
load: (jit, source) => {
    problem: add(jit, anchored(source))
    if(problem === null) { find(jit, anchorName)[0] } else { problem }
}

// ---- entries written with the std:llvm builder
// Each type: LLVM type, type in the record, FFI layout.
types: Map()
types["i1"] = Array(LLVM.i1, LLVM.i8, FFI.u8)
types["i8"] = Array(LLVM.i8, LLVM.i8, FFI.i8)
types["i16"] = Array(LLVM.i16, LLVM.i16, FFI.i16)
types["i32"] = Array(LLVM.i32, LLVM.i32, FFI.i32)
types["i64"] = Array(LLVM.i64, LLVM.i64, FFI.i64)
types["f32"] = Array(LLVM.f32, LLVM.f32, FFI.f32)
types["f64"] = Array(LLVM.f64, LLVM.f64, FFI.f64)

recordOf: (result, parameters) => {
    fields: Array()
    index: 0
    while(index < parameters.size()) {
        fields = Array(...fields, FFI.field(Text.decimal(index), types[parameters[index]][2]))
        index = index + 1
    }
    // A void function without arguments still needs a record of some size.
    layout: FFI.u8
    if(result != "void") { layout = types[result][2] }
    FFI.struct(Array(...fields, FFI.field("result", layout)))
}
entryModule: (name, target, result, parameters, layout) => {
    module: LLVM.module(name)
    signature: Array()
    index: 0
    while(index < parameters.size()) {
        signature = Array(...signature, types[parameters[index]][0])
        index = index + 1
    }
    resultType: LLVM.void
    if(result != "void") { resultType = types[result][0] }
    callee: module.function(target, resultType, signature)
    entry: module.function(name, LLVM.i32, Array(LLVM.pointer, LLVM.pointer))
    body: entry.block("entry")
    at: (field) => body.offset(entry.parameter(0),
        LLVM.constant(LLVM.i64, FFI.offsetOf(layout, Array(field))))
    values: Array()
    index = 0
    while(index < parameters.size()) {
        loaded: body.load(types[parameters[index]][1], at(Text.decimal(index)))
        if(parameters[index] == "i1") {
            values = Array(...values, body.convert("trunc", loaded, LLVM.i1))
        } else {
            values = Array(...values, loaded)
        }
        index = index + 1
    }
    answer: body.call(callee, values)
    if(result != "void") {
        if(result == "i1") {
            body.store(body.convert("zext", answer, LLVM.i8), at("result"))
        } else {
            body.store(answer, at("result"))
        }
    }
    body.ret(LLVM.constant(LLVM.i32, 0))
    module
}
// The candidate's code.function. Answers a Closure that takes an Array.
bindEntry: (jit, target, result, parameters) => {
    present: find(jit, target)
    succeeds("found " + target, present[0])
    layout: recordOf(result, parameters)
    name: "protos entry " + target
    succeeds("entry for " + target + " added", add(jit, entryModule(name, target, result, parameters, layout)))
    entry: find(jit, name)
    succeeds("entry for " + target + " linked", entry[0])
    record: FFI.allocate(layout)
    (arguments) => {
        index: 0
        while(index < arguments.size()) {
            if(parameters[index] == "i1") {
                bit: 0
                if(arguments[index]) { bit = 1 }
                record[Text.decimal(index)] = bit
            } else {
                record[Text.decimal(index)] = arguments[index]
            }
            index = index + 1
        }
        bsearch(FFI.addressOf(record), FFI.addressOf(record), 1, 1, entry[1])
        if(result == "void") {
            null
        } else {
            if(result == "i1") { record["result"] == 1 } else { record["result"] }
        }
    }
}

// Runs an independent case in its own JIT; an Error only fails that case.
isolated: (label, body) => {
    own: newJit()
    Error.handle(() => body(own), (problem) => check(label + " ran to its end", false))
    FFI.release(own)
}

// The first native operation of std:llvm registers the x86 code generator,
// which the JIT needs.
LLVM.verify("define void @nothing() {\n  ret void\n}\n")

print("== 1. load reports a missing symbol for the whole source")
good: "define i32 @good() {\n  ret i32 7\n}\n"
orphan: "declare void @absent_function()\ndefine void @orphan() {\n  call void @absent_function()\n  ret void\n}\n"
broken: newJit()
fails("load rejects the source", load(broken, good + orphan))
fails("its other function is unusable too", find(broken, "good")[0])
FFI.release(broken)
lazy: newJit()
succeeds("without the anchor nothing is reported at first", add(lazy, good + orphan))
fails("without the anchor a good function fails later", find(lazy, "good")[0])
FFI.release(lazy)

print("== 2. load accepts correct sources")
jit: newJit()
source: "define i32 @add(i32 %a, i32 %b) {\n  %c = add i32 %a, %b\n  ret i32 %c\n}\n"
source = source + "define i1 @both(i1 %a, i1 %b) {\n  %c = and i1 %a, %b\n  ret i1 %c\n}\n"
source = source + "define double @mix(i8 %a, i16 %b, i64 %c, float %d, double %e) {\n  %1 = sitofp i8 %a to double\n  %2 = sitofp i16 %b to double\n  %3 = sitofp i64 %c to double\n  %4 = fpext float %d to double\n  %5 = fadd double %1, %2\n  %6 = fadd double %5, %3\n  %7 = fadd double %6, %4\n  %8 = fadd double %7, %e\n  ret double %8\n}\n"
source = source + "@total = internal global i64 0\ndefine void @step() {\n  %1 = load i64, ptr @total\n  %2 = add i64 %1, 1\n  store i64 %2, ptr @total\n  ret void\n}\ndefine i64 @steps() {\n  %1 = load i64, ptr @total\n  ret i64 %1\n}\n"
cosSource: "declare double @cos(double)\ndefine double @cosine(double %a) {\n  %1 = call double @cos(double %a)\n  ret double %1\n}\n"
source = source + "define i32 @narrow(i8 signext %a) {\n  %1 = sext i8 %a to i32\n  ret i32 %1\n}\n"
ctorSource: "@ready = internal global i32 0\ndefine internal void @start() {\n  store i32 1, ptr @ready\n  ret void\n}\n@llvm.global_ctors = appending global [1 x { i32, ptr, ptr }] [{ i32, ptr, ptr } { i32 65535, ptr @start, ptr null }]\ndefine i32 @is_ready() {\n  %1 = load i32, ptr @ready\n  ret i32 %1\n}\n"
// The last line is a comment without an end of line.
succeeds("load accepts the source", load(jit, source + "; end"))

print("== 3. entries written with std:llvm")
addition: bindEntry(jit, "add", "i32", Array("i32", "i32"))
check("add(40, 2) = 42", addition(Array(40, 2)) == 42)
check("add(-50, 2) = -48", addition(Array(-50, 2)) == -48)
both: bindEntry(jit, "both", "i1", Array("i1", "i1"))
check("both(true, true)", both(Array(true, true)) === true)
check("both(true, false)", both(Array(true, false)) === false)
check("both(false, true)", both(Array(false, true)) === false)
mix: bindEntry(jit, "mix", "f64", Array("i8", "i16", "i64", "f32", "f64"))
check("mix(-3, -300, 1000, 0.5, 0.25) = 697.75", mix(Array(-3, -300, 1000, 0.5, 0.25)) == 697.75)
step: bindEntry(jit, "step", "void", Array())
steps: bindEntry(jit, "steps", "i64", Array())
step(Array())
step(Array())
check("a void function without arguments ran twice", steps(Array()) == 2)

print("== 4. names and process symbols")
isolated("libm", (own) => {
    succeeds("load accepts a source that uses cos", load(own, cosSource))
    cosine: bindEntry(own, "cosine", "f64", Array("f64"))
    check("cos comes from libm", cosine(Array(0.0)) == 1.0)
})
fails("labs is not a function of the loaded code", find(jit, "labs")[0])
// Without that check, an entry reaches the C function.
stray: recordOf("i64", Array("i64"))
succeeds("an entry for labs is accepted", add(jit, entryModule("stray entry", "labs", "i64", Array("i64"), stray)))
strayEntry: find(jit, "stray entry")
if(strayEntry[0] === null) {
    print("INFO without the check, the entry links to labs of the C library")
} else {
    print("INFO even without the check, the entry does not link")
}

print("== 5. facts that the contract states as limits")
narrow: bindEntry(jit, "narrow", "i32", Array("i8"))
print("INFO narrow(-3) with signext, called without it (right answer: -3):")
print(narrow(Array(-3)))
isolated("global constructors", (own) => {
    succeeds("load accepts a source with a global constructor", load(own, ctorSource))
    isReady: bindEntry(own, "is_ready", "i32", Array())
    check("global constructors do not run", isReady(Array()) == 0)
})

print("== 6. cost, in nanoseconds per call; use the last round")
measure: (label, turns, action) => {
    begin: clock.epochNanoseconds()
    turn: 0
    while(turn < turns) {
        action(turn)
        turn = turn + 1
    }
    print("TIME " + label + ": " + Text.decimal((clock.epochNanoseconds() - begin).div(turns)))
}
plain: FFI.struct(Array(FFI.field("a", FFI.i32), FFI.field("b", FFI.i32), FFI.field("result", FFI.i32)))
record: FFI.allocate(plain)
pointer: FFI.addressOf(record)
fast: find(jit, "protos entry add")[1]
round: 0
while(round < 3) {
    print("round " + Text.decimal(round + 1))
    measure("empty loop", 20000, (n) => n)
    measure("ordinary FFI call, labs", 20000, (n) => labs(n))
    measure("three record accesses", 20000, (n) => {
        record["a"] = n
        record["b"] = 1
        record["result"]
    })
    measure("bsearch and entry, record untouched", 20000, (n) => bsearch(pointer, pointer, 1, 1, fast))
    measure("complete call of add", 20000, (n) => {
        record["a"] = n
        record["b"] = 1
        bsearch(pointer, pointer, 1, 1, fast)
        record["result"]
    })
    round = round + 1
}
check("the measured entry gives the right result", record["result"] == 20000)
measure("load and release of a small source", 10, (n) => {
    created: createJit(null)
    if(load(created[1], good) !== null) { failures.count = failures.count + 1 }
    FFI.release(created[1])
})

print("== 7. release")
FFI.release(jit)
rejected: Error.handle(() => {
    addition(Array(1, 2))
    false
}, (failure) => true)
check("a call after release is rejected", rejected)
print("FAILURES=" + Text.decimal(failures.count))
print("PROBE=END")
```
