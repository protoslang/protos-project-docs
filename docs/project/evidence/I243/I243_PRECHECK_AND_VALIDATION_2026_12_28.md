# I243 / D327 — `LLVM.load`: publication, validation and cost

Historical, non-normative evidence for [I243 #1932](https://github.com/protoslang/protos/issues/1932), which implements [D327](../../decisions/language/D327_B_RUN_COMPILED_CODE_WITH_LLVM_LOAD_RATIFIED_2026_12_28.md). Recorded 2026-12-28. The sections from "Checked first" to "Cost" were written before publication; "Publication" and "Checks on the integrated revision" were added after it.

- Base: [`e56bc325`](https://github.com/protoslang/protos/commit/e56bc325d5830cd9145388aa0d02792029660fa3), 0.5.37-SNAPSHOT, built locally for the JVM and Native.
- Linux x86-64, LLVM 23.1.7 from conda-forge (`libllvm23`).
- The agent ran everything, with the maintainer's permission for this task.

## Publication

| | |
|---|---|
| Pull Request | [#1940](https://github.com/protoslang/protos/pull/1940), merged 2026-12-28 18:33:19 UTC |
| Integrated revision | [`af32f93f3376cb4a42dba25d770ea6fffc3fcefe`](https://github.com/protoslang/protos/commit/af32f93f3376cb4a42dba25d770ea6fffc3fcefe), 0.5.39-SNAPSHOT, specification revision 0.1.556 |
| Base of the change | `887ee735c9f5db97c99a2933c0fbf45d9fa8c905` |
| Substantive head | `fd12988ffccf911fac662f87934da64a1ce1711d` |
| FULL validation of that head | [CI 52354402967](https://github.com/protoslang/protos/actions/runs/52354402967), attempt 1: 34 of 34 jobs |
| Finalized head | `6667581c975013a100b3878902f204035c5d5e22` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52358979380](https://github.com/protoslang/protos/actions/runs/52358979380), attempt 1: success |
| Tree, equal in the finalized and integrated revisions | `684047a9b6e16610f5c7da7d92b5b63ac6e4bb13` |

## Checks on the integrated revision

The `protos/` tree of the integrated revision was exported and its programs were run by hand. The executables are those of the local 0.5.37 build, and the library is the integrated one: its `std:llvm` files are identical to the ones validated before publication.

| Check | JVM | Native |
|---|---|---|
| `foreign-provider/llvm/load.protos` | Pass | Pass |
| `foreign-provider/llvm/object-files.protos` | Not repeated | Pass |
| A library that reports LLVM 22.1.0: `verify`, `compileObject` and `load` signal `LLVMError` with `"version"` | Pass | Pass |
| An object file linked by a C compiler: `add(40, 2)` answers 42 | Pass | Pass |

The library with another version was a small C file with only `LLVMGetVersion`. The last two rows are also acceptance criteria of [LIB037 #1910](https://github.com/protoslang/protos/issues/1910).

## Checked first

| Question of the Issue | JVM | Native |
|---|---|---|
| Union output of `LLVMOrcLLJITLookup` | Pass | Pass |
| One entry `void (ptr)` through `FFI.bindPointer` | Pass | Pass |
| `cos` of `libm` | Pass | Pass |
| `thread_local` variables, defined and only declared | Detected | Detected |

`bsearch` was not needed.

## Found while implementing

- **Native signatures.** Native does not admit `void (ptr, ptr)`, which `LLVMSetInitializer` needs. Its list of signatures is in Java, and the Issue excludes new Java. The symbol that `load` adds is now a small IR module merged with `LLVMLinkModules2`, whose signature is admitted. No signature was added.
- **Names of LLJIT.** LLJIT 23.1.7 defines five names in the loaded code: `atexit`, `__dso_handle`, `__lljit_run_atexits`, `__lljit.atexit_helper` and `__lljit.run_atexits_helper`. A lookup answers at least the first three as if the source defined them. `code.function` rejects the five by name. A source that defines `atexit` or `__dso_handle` is rejected by LLVM as `"load"`. The list comes from [`LLJIT.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/ExecutionEngine/Orc/LLJIT.cpp) and must be checked again for another LLVM version.
- **Names of the library.** They start with a text that does not appear in the module as LLVM prints it, so escaped spellings in the source are covered.

## Validation

| Check | Result |
|---|---|
| `foreign-provider/llvm/load.protos`, by hand | Pass on JVM (3 to 7 s) and Native (at most 2 s) |
| `foreign-provider/llvm/object-files.protos`, by hand | Pass on both |
| `foreign-provider/llvm/denied.protos`, without the grant | Pass on both |
| The new lesson and example, by hand | Expected output on both |
| IR with its own data layout and metadata, module assembly, nine arguments | Pass on both; throwaway program |
| `ProtosCliLearningMaterialsTest`, `ProtosStandardLibraryModuleResolverTest` | 178 passed |
| `std:llvm` corpus; `std:ffi` corpus | 22 and 12 passed |
| `make check-all` | Passed: 40 Java smoke tests and 1,649 Protos tests |

CI has no LLVM, so it covers only the denial and what needs no library.

## Cost

Nanoseconds, final code, one process for each distribution. 20,000 calls or 20 loads per round; the table has the lowest and highest of rounds 3 to 5. The machine was in use (load average about 9 of 16 processors), so small differences mean nothing.

| Operation | JVM | Native |
|---|---:|---:|
| `labs` through `FFI.bind` | 1,069 to 1,359 | 8,725 to 9,287 |
| Loaded `void` function without arguments | 1,366 to 1,961 | 7,155 to 8,482 |
| Loaded `add(i32, i32)` | 2,486 to 2,873 | 10,148 to 11,676 |
| `load` and `close` of two small functions | 4.4 to 6.1 ms | 3.2 to 3.9 ms |
| `code.function` | 5.5 to 7.2 ms | 3.0 to 3.5 ms |

A Native call is slower than a JVM call here also for the ordinary `FFI.bind`, so `load` does not cause it. JVM times were still falling. Each `code.function` compiles an entry, so it costs about as much as a small `load`. Memory was not measured.

## Probe

```js
// I243 throwaway probe: what #1932 asks to check first. Not part of the repository.
// The last line must be PROBE=END.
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
bind: (symbol, returns, parameters) => FFI.bind(llvm, symbol, returns, parameters)

address: FFI.pointer(FFI.void)
Address: FFI.union(Array(FFI.field("bits", FFI.u64), FFI.field("pointer", FFI.nullable(address))))
Jit: FFI.opaque(llvm, "LLVMOrcOpaqueLLJIT")
Dylib: FFI.opaque(llvm, "LLVMOrcOpaqueJITDylib")
Buffer: FFI.opaque(llvm, "LLVMOpaqueMemoryBuffer")
Failure: FFI.opaque(llvm, "LLVMOpaqueError")
Message: FFI.opaque(llvm, "LLVMMessage")
Context: FFI.opaque(llvm, "LLVMOpaqueContext")
Module: FFI.opaque(llvm, "LLVMOpaqueModule")
Value: FFI.opaque(llvm, "LLVMOpaqueValue")
Type: FFI.opaque(llvm, "LLVMOpaqueType")
maybeFailure: FFI.nullable(Failure)
createJit: bind("LLVMOrcCreateLLJIT", maybeFailure,
    Array(FFI.out(FFI.owned(Jit, "LLVMOrcDisposeLLJIT", FFI.void)), FFI.nullable(address)))
mainDylib: bind("LLVMOrcLLJITGetMainJITDylib", Dylib, Array(Jit))
addObject: bind("LLVMOrcLLJITAddObjectFile", maybeFailure, Array(Jit, Dylib, Buffer))
newBuffer: bind("LLVMCreateMemoryBufferWithMemoryRangeCopy", Buffer, Array(address, FFI.sizeT, FFI.utf8z))
lookup: bind("LLVMOrcLLJITLookup", maybeFailure, Array(Jit, FFI.out(Address), FFI.utf8z))
errorText: bind("LLVMGetErrorMessage", FFI.owned(Message, "LLVMDisposeErrorMessage", FFI.void), Array(Failure))
textSize: bind("strlen", FFI.sizeT, Array(Message))

textOf: (failure) => {
    if(failure === null) {
        null
    } else {
        message: errorText(failure)
        size: textSize(message)
        bytes: UTF8.encode("")
        region: FFI.view(FFI.assumeExtent(FFI.addressOf(message), size, message, "read"), FFI.array(FFI.u8, size))
        position: 0
        while(position < size) {
            bytes.add(region[position])
            position = position + 1
        }
        FFI.release(message)
        UTF8.decode(bytes)
    }
}
newJit: () => {
    created: createJit(null)
    check("JIT created", textOf(created[0]) === null)
    created[1]
}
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

LLVM.verify("")

print("== 1. union output, bindPointer and libm")
jit: newJit()
source: "define i32 @add(i32 %a, i32 %b) {\n  %c = add i32 %a, %b\n  ret i32 %c\n}\n"
source = source + "define void @enter(ptr %r) {\n  %1 = load i32, ptr %r\n  %2 = getelementptr i8, ptr %r, i64 4\n  %3 = load i32, ptr %2\n  %4 = call i32 @add(i32 %1, i32 %3)\n  %5 = getelementptr i8, ptr %r, i64 8\n  store i32 %4, ptr %5\n  ret void\n}\n"
source = source + "declare double @cos(double)\ndefine void @cosine(ptr %r) {\n  %1 = load double, ptr %r\n  %2 = call double @cos(double %1)\n  store double %2, ptr %r\n  ret void\n}\n"
check("objects accepted", add(jit, source) === null)
found: lookup(jit, "enter")
check("lookup with a union output", textOf(found[0]) === null)
check("the address is not zero", found[1]["bits"] > 0)
enter: FFI.bindPointer(llvm, found[1]["pointer"], FFI.void, Array(address), jit)
Record: FFI.struct(Array(FFI.field("a", FFI.i32), FFI.field("b", FFI.i32), FFI.field("result", FFI.i32)))
record: FFI.allocate(Record)
record["a"] = -50
record["b"] = 8
check("void result is null", enter(FFI.addressOf(record)) === null)
check("the entry ran", record["result"] == -42)
foundCosine: lookup(jit, "cosine")
check("libm links", textOf(foundCosine[0]) === null)
cosine: FFI.bindPointer(llvm, foundCosine[1]["pointer"], FFI.void, Array(address), jit)
number: FFI.allocate(FFI.f64)
number[0] = 0.0
cosine(FFI.addressOf(number))
check("cos(0.0) = 1.0", number[0] == 1.0)
missing: lookup(jit, "nothing")
check("a missing name is an error", textOf(missing[0]) !== null)
check("and its output can be released", FFI.release(missing[1]) === null)

print("== 2. thread_local detection")
scope: bind("LLVMContextCreate", FFI.owned(Context, "LLVMContextDispose", FFI.void), Array())()
textBuffer: bind("LLVMCreateMemoryBufferWithMemoryRangeCopy", FFI.owned(Buffer, "LLVMDisposeMemoryBuffer", FFI.void),
    Array(FFI.utf8z, FFI.sizeT, FFI.utf8z))
parse: bind("LLVMParseIRInContext2", FFI.i32, Array(Context, Buffer,
    FFI.out(FFI.owned(Module, "LLVMDisposeModule", FFI.void)),
    FFI.out(FFI.owned(Message, "LLVMDisposeMessage", FFI.void))))
firstGlobal: bind("LLVMGetFirstGlobal", FFI.nullable(Value), Array(Module))
nextGlobal: bind("LLVMGetNextGlobal", FFI.nullable(Value), Array(Value))
isThreadLocal: bind("LLVMIsThreadLocal", FFI.i32, Array(Value))
hasThreadLocal: (text) => {
    module: parse(scope, textBuffer(text, UTF8.encode(text).size(), "ir"))[1]
    answer: false
    global: firstGlobal(module)
    while(global !== null) {
        if(isThreadLocal(global) != 0) { answer = true }
        global = nextGlobal(global)
    }
    FFI.release(module)
    answer
}
check("defined", hasThreadLocal("@a = global i32 0\n@b = thread_local global i32 0\n"))
check("declared", hasThreadLocal("@errno_like = external thread_local(initialexec) global i32\n"))
check("ordinary globals", !hasThreadLocal("@a = global i32 0\n@b = external global i32\n"))

print("== 3. the symbol that load adds")
module: parse(scope, textBuffer("@\"\\70robe.0.\" = global i32 0\n", 28, "ir"))[1]
printModule: bind("LLVMPrintModuleToString", FFI.owned(Message, "LLVMDisposeMessage", FFI.void), Array(Module))
search: bind("strstr", FFI.nullable(address), Array(Message, FFI.utf8z))
printed: printModule(module)
check("an escaped name is found in the printed module", search(printed, "probe.0.") !== null)
check("an absent name is not", search(printed, "probe.1.") === null)
looseParse: bind("LLVMParseIRInContext2", FFI.i32, Array(Context, Buffer,
    FFI.out(FFI.nullable(Module)), FFI.out(FFI.owned(Message, "LLVMDisposeMessage", FFI.void))))
constant: "@\"probe.1.\" = constant i8 0\n"
contextOf: bind("LLVMGetModuleContext", Context, Array(Module))
one: looseParse(contextOf(module), textBuffer(constant, constant.size(), "ir"))[1]
check("the symbol is merged", bind("LLVMLinkModules2", FFI.i32, Array(Module, Module))(module, one) == 0)
again: printModule(module)
check("the symbol was added", search(again, "probe.1.") !== null)
FFI.release(printed)
FFI.release(again)
FFI.release(module)
FFI.release(scope)

print("== 4. release")
FFI.release(jit)
rejected: Error.handle(() => {
    enter(FFI.addressOf(record))
    false
}, (failure) => true)
check("a call after release is rejected", rejected)
print("FAILURES=" + Text.decimal(failures.count))
print("PROBE=END")
```

## Measurement program

```js
// I243 measurement: cost of a call and of a load.
LLVM: import("std:llvm")
Text: import("std:text")
FFI: import("std:ffi")
llvm: import("ffi:llvm")
module: LLVM.module("m")
add: module.function("add", LLVM.i32, Array(LLVM.i32, LLVM.i32))
entry: add.block("entry")
entry.ret(entry.add(add.parameter(0), add.parameter(1)))
nothing: module.function("nothing", LLVM.void, Array())
nothing.block("entry").ret()
labs: FFI.bind(llvm, "labs", FFI.i64, Array(FFI.i64))
measure: (label, turns, action) => {
    begin: clock.epochNanoseconds()
    turn: 0
    while(turn < turns) {
        action(turn)
        turn = turn + 1
    }
    print(label + ": " + Text.decimal((clock.epochNanoseconds() - begin).div(turns)))
}
code: LLVM.load(module)
sum: code.function(add)
empty: code.function(nothing)
for(round in Array(1, 2, 3, 4, 5)) {
    print("round " + Text.decimal(round))
    measure("empty loop", 20000, (n) => n)
    measure("FFI.bind labs", 20000, (n) => labs(n))
    measure("nothing()", 20000, (n) => empty())
    measure("add(n, 1)", 20000, (n) => sum(n, 1))
    measure("load and close", 20, (n) => LLVM.load(module).close())
    measure("code.function", 20, (n) => code.function(add))
}
code.close()
```
