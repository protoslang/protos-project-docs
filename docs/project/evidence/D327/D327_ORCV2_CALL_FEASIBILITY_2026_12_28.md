# D327 — Calling ORCv2 functions from Protos with LLVM 23.1.7

Evidence for D327 and [LIB037 #1910](https://github.com/protoslang/protos/issues/1910). Recorded 2026-12-28. It approves nothing.

A throwaway Protos program compiled functions with `std:llvm`, gave them to an ORCv2 `LLJIT` and called them. The maintainer ran it once on each build and the agent read the logs.

## Environment

- Linux x86-64, glibc 2.39.
- LLVM 23.1.7 from conda-forge (`libllvm23`).
- JVM and Native: Protos 0.5.34-SNAPSHOT, branch `LIB037`, [`f6945f36`](https://github.com/protoslang/protos/commit/f6945f368), without changes.

## How the call works

`FFI.bind` accepts only a symbol of an authorized library, so it cannot call an address. It can pass a pointer that came from C to another C function:

1. `LLVMOrcLLJITLookup` writes a 64-bit address. The program declares that output as `void *`, which has the same size.
2. `FFI.assumeExtent` ties the pointer to the owned JIT handle. After its release, `std:ffi` rejects the pointer.
3. A generated entry function reads the arguments from a record in memory, calls the target and writes the result there.
4. `bsearch(record, record, 1, 1, entry)` calls the entry once, synchronously, on the same thread. The entry answers 0, so `bsearch` answers the record.

`pthread_once` also calls the pointer it receives, but passes no argument. Its signature is already registered in the Native executable, so it was used to test the call there without changing the image.

## Results

| Step | JVM | Native |
|---|---|---|
| Create the JIT and add two object files | Pass | Pass |
| Call through `bsearch`: `i8`, `i32`, `i64`, `f32`, `f64` | Pass | Not possible: `ptr (ptr, ptr, i64, i64, ptr)` is not registered |
| Call through `pthread_once`: `i32` | Pass | Pass |
| Call `labs`, a C function of the process | Pass | Not tested |
| Report an unknown name, a repeated definition and a missing external function | Pass | Pass |
| Reject a call, a memory access and a second release after the release | Pass | Pass |

On the JVM, 20,000 calls through `bsearch` took 36.8 µs each. This is one run, with its warm-up and the loop included.

For a missing external function, the error text does not name it. LLVM writes the name directly to standard error.

From the LLVM 23.1.7 sources: `LLVMOrcDisposeLLJIT` always answers success; `LLVMOrcLLJITAddObjectFile` owns the buffer even when it fails; `LLJIT` resolves symbols of the process by default.

## Limits

- `bsearch` has not been run on Native.
- The entries were written by hand, not by the `std:llvm` builder.
- `i1`, functions without arguments called through `bsearch`, and `void` results were not covered separately.
- Compilation time, memory and Native call time were not measured.
- Faults inside generated code were not provoked.

## Output on the JVM

```text
== 1. declarations
== 2. compile and load
PASS JIT created
PASS functions given to the JIT
PASS entries given to the JIT
== 3. call through bsearch
PASS found enter add
PASS add ran
PASS add(40, 2) = 42
PASS add(-50, 2) = -48
PASS found enter mix
PASS mix(-3, 1000, 0.5, 0.25) = 997.75
PASS found enter distance
PASS a C function of the process is found
PASS found enter count
PASS a global keeps its value between calls
PASS 20000 calls
nanoseconds per call:
36792
== 4. call through pthread_once
PASS found once add
PASS add ran
PASS add(40, 2) = 42
== 5. mistakes
PASS a name that does not exist is reported
Symbols not found: [ nothing ]
PASS a repeated definition is reported
In object, duplicate definition of symbol 'mix'
PASS function with a missing symbol given to the JIT
JIT session error: Symbols not found: [ absent_function ]
PASS a missing external function is reported
Failed to materialize symbols: { (main, { orphan }) }
== 6. release
PASS a call after release is rejected
PASS its memory is rejected
PASS a second release is rejected
PROBE=END
```

## Output on Native

```text
== 1. declarations
REFUSED bsearch
== 2. compile and load
PASS JIT created
PASS functions given to the JIT
PASS entries given to the JIT
== 3. call through bsearch
== 4. call through pthread_once
PASS found once add
PASS add ran
PASS add(40, 2) = 42
== 5. mistakes
PASS a name that does not exist is reported
Symbols not found: [ nothing ]
PASS a repeated definition is reported
In object, duplicate definition of symbol 'count'
PASS function with a missing symbol given to the JIT
JIT session error: Symbols not found: [ absent_function ]
PASS a missing external function is reported
Failed to materialize symbols: { (main, { orphan }) }
== 6. release
PASS a call after release is rejected
PASS its memory is rejected
PASS a second release is rejected
PROBE=END
```

## Source

```js
// LIB037 phase 2 throwaway probe: call functions compiled by ORCv2.
// Needs a build with std:llvm. Not part of the repository.
FFI: import("std:ffi")
LLVM: import("std:llvm")
UTF8: import("std:text/utf8")
llvm: import("ffi:llvm")

check: (label, passed) => {
    if(passed) { print("PASS " + label) } else { print("FAIL " + label) }
}
rejected: (block) => Error.handle(
    () => {
        block()
        false
    },
    (failure) => true
)
bind: (symbol, returns, parameters) => Error.handle(
    () => FFI.bind(llvm, symbol, returns, parameters),
    (failure) => {
        print("REFUSED " + symbol)
        null
    }
)

print("== 1. declarations")
address: FFI.pointer(FFI.void)
Jit: FFI.opaque(llvm, "LLVMOrcOpaqueLLJIT")
Dylib: FFI.opaque(llvm, "LLVMOrcOpaqueJITDylib")
Buffer: FFI.opaque(llvm, "LLVMOpaqueMemoryBuffer")
Failure: FFI.opaque(llvm, "LLVMOpaqueError")
ErrorText: FFI.opaque(llvm, "LLVMErrorMessage")
maybeFailure: FFI.nullable(Failure)
// LLVMOrcDisposeLLJIT always answers a null error, so its result is ignored.
ownedJit: FFI.owned(Jit, "LLVMOrcDisposeLLJIT", FFI.void)
createJit: bind("LLVMOrcCreateLLJIT", maybeFailure, Array(FFI.out(ownedJit), FFI.nullable(address)))
mainDylib: bind("LLVMOrcLLJITGetMainJITDylib", Dylib, Array(Jit))
// The JIT owns the buffer from here on, also when it answers an error.
addObject: bind("LLVMOrcLLJITAddObjectFile", maybeFailure, Array(Jit, Dylib, Buffer))
newBuffer: bind("LLVMCreateMemoryBufferWithMemoryRangeCopy", Buffer, Array(address, FFI.sizeT, FFI.utf8z))
// The C type of the output is a 64-bit address, with the size of a pointer.
lookup: bind("LLVMOrcLLJITLookup", maybeFailure, Array(Jit, FFI.out(FFI.nullable(address)), FFI.utf8z))
errorText: bind("LLVMGetErrorMessage", FFI.owned(ErrorText, "LLVMDisposeErrorMessage", FFI.void), Array(Failure))
errorLength: bind("strlen", FFI.sizeT, Array(ErrorText))
// C functions that call the function pointer they receive, once and at once.
bsearch: bind("bsearch", FFI.nullable(address), Array(address, address, FFI.sizeT, FFI.sizeT, address))
once: bind("pthread_once", FFI.i32, Array(address, address))

textOf: (failure) => {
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
succeed: (label, failure) => {
    if(failure !== null) { print(label + ": " + textOf(failure)) }
    check(label, failure === null)
}
load: (jit, source) => {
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
    addObject(jit, mainDylib(jit), buffer)
}
// The pointer can be used only while the JIT is alive.
find: (jit, name) => {
    found: lookup(jit, name)
    succeed("found " + name, found[0])
    FFI.assumeExtent(found[1], 1, jit, "read")
}

print("== 2. compile and load")
target: "define i32 @add(i32 %a, i32 %b) {\n  %c = add i32 %a, %b\n  ret i32 %c\n}\n"
target = target + "define double @mix(i8 %a, i64 %b, float %c, double %d) {\n  %1 = sitofp i8 %a to double\n  %2 = sitofp i64 %b to double\n  %3 = fpext float %c to double\n  %4 = fadd double %1, %2\n  %5 = fadd double %4, %3\n  %6 = fadd double %5, %d\n  ret double %6\n}\n"
target = target + "declare i64 @labs(i64)\ndefine i64 @distance(i64 %a) {\n  %1 = call i64 @labs(i64 %a)\n  ret i64 %1\n}\n"
target = target + "@total = internal global i64 0\ndefine i64 @count() {\n  %1 = load i64, ptr @total\n  %2 = add i64 %1, 1\n  store i64 %2, ptr @total\n  ret i64 %2\n}\n"

// Each entry reads its arguments from one record and writes the result there.
entries: "declare i32 @add(i32, i32)\ndefine i32 @\"enter add\"(ptr %r, ptr %x) {\n  %1 = load i32, ptr %r\n  %2 = getelementptr i8, ptr %r, i64 4\n  %3 = load i32, ptr %2\n  %4 = call i32 @add(i32 %1, i32 %3)\n  %5 = getelementptr i8, ptr %r, i64 8\n  store i32 %4, ptr %5\n  ret i32 0\n}\n"
entries = entries + "declare double @mix(i8, i64, float, double)\ndefine i32 @\"enter mix\"(ptr %r, ptr %x) {\n  %a = load i8, ptr %r\n  %p1 = getelementptr i8, ptr %r, i64 8\n  %b = load i64, ptr %p1\n  %p2 = getelementptr i8, ptr %r, i64 16\n  %c = load float, ptr %p2\n  %p3 = getelementptr i8, ptr %r, i64 24\n  %d = load double, ptr %p3\n  %v = call double @mix(i8 %a, i64 %b, float %c, double %d)\n  %p4 = getelementptr i8, ptr %r, i64 32\n  store double %v, ptr %p4\n  ret i32 0\n}\n"
entries = entries + "declare i64 @distance(i64)\ndefine i32 @\"enter distance\"(ptr %r, ptr %x) {\n  %1 = load i64, ptr %r\n  %2 = call i64 @distance(i64 %1)\n  %3 = getelementptr i8, ptr %r, i64 8\n  store i64 %2, ptr %3\n  ret i32 0\n}\n"
entries = entries + "declare i64 @count()\ndefine i32 @\"enter count\"(ptr %r, ptr %x) {\n  %1 = call i64 @count()\n  store i64 %1, ptr %r\n  ret i32 0\n}\n"
// The same for pthread_once, which passes nothing: the record is a global.
entries = entries + "@record = global [12 x i8] zeroinitializer, align 8\ndefine void @\"once add\"() {\n  %1 = load i32, ptr @record\n  %2 = getelementptr i8, ptr @record, i64 4\n  %3 = load i32, ptr %2\n  %4 = call i32 @add(i32 %1, i32 %3)\n  %5 = getelementptr i8, ptr @record, i64 8\n  store i32 %4, ptr %5\n  ret void\n}\n"

LLVM.verify(target)
created: createJit(null)
succeed("JIT created", created[0])
jit: created[1]
succeed("functions given to the JIT", load(jit, target))
succeed("entries given to the JIT", load(jit, entries))

print("== 3. call through bsearch")
AddRecord: FFI.struct(Array(FFI.field("a", FFI.i32), FFI.field("b", FFI.i32), FFI.field("result", FFI.i32)))
if(bsearch !== null) {
    enter: (entry, record) => bsearch(FFI.addressOf(record), FFI.addressOf(record), 1, 1, entry) !== null
    addEntry: find(jit, "enter add")
    record: FFI.allocate(AddRecord)
    record["a"] = 40
    record["b"] = 2
    check("add ran", enter(addEntry, record))
    check("add(40, 2) = 42", record["result"] == 42)
    record["a"] = -50
    enter(addEntry, record)
    check("add(-50, 2) = -48", record["result"] == -48)

    mixed: FFI.allocate(FFI.struct(Array(FFI.field("a", FFI.i8), FFI.field("b", FFI.i64), FFI.field("c", FFI.f32), FFI.field("d", FFI.f64), FFI.field("result", FFI.f64))))
    mixed["a"] = -3
    mixed["b"] = 1000
    mixed["c"] = 0.5
    mixed["d"] = 0.25
    enter(find(jit, "enter mix"), mixed)
    check("mix(-3, 1000, 0.5, 0.25) = 997.75", mixed["result"] == 997.75)

    pair: FFI.allocate(FFI.array(FFI.i64, 2))
    pair[0] = -7
    enter(find(jit, "enter distance"), pair)
    check("a C function of the process is found", pair[1] == 7)
    countEntry: find(jit, "enter count")
    enter(countEntry, pair)
    enter(countEntry, pair)
    check("a global keeps its value between calls", pair[0] == 2)

    begin: clock.epochNanoseconds()
    turn: 0
    sum: 0
    while(turn < 20000) {
        record["a"] = turn
        enter(addEntry, record)
        sum = sum + record["result"]
        turn = turn + 1
    }
    check("20000 calls", sum == 200030000)
    print("nanoseconds per call:")
    print((clock.epochNanoseconds() - begin).div(20000))
}

print("== 4. call through pthread_once")
onceEntry: find(jit, "once add")
shared: FFI.view(FFI.assumeExtent(lookup(jit, "record")[1], 12, jit, "readWrite"), AddRecord)
flag: FFI.allocate(FFI.i32)
shared["a"] = 40
shared["b"] = 2
check("add ran", once(FFI.addressOf(flag), onceEntry) == 0)
check("add(40, 2) = 42", shared["result"] == 42)

print("== 5. mistakes")
missing: lookup(jit, "nothing")
check("a name that does not exist is reported", missing[0] !== null)
if(missing[0] !== null) { print(textOf(missing[0])) }
repeated: load(jit, target)
check("a repeated definition is reported", repeated !== null)
if(repeated !== null) { print(textOf(repeated)) }
succeed("function with a missing symbol given to the JIT", load(jit, "declare void @absent_function()\ndefine void @orphan() {\n  call void @absent_function()\n  ret void\n}\n"))
orphan: lookup(jit, "orphan")
check("a missing external function is reported", orphan[0] !== null)
if(orphan[0] !== null) { print(textOf(orphan[0])) }

print("== 6. release")
FFI.release(jit)
flag[0] = 0
check("a call after release is rejected", rejected(() => once(FFI.addressOf(flag), onceEntry)))
check("its memory is rejected", rejected(() => shared["result"]))
check("a second release is rejected", rejected(() => FFI.release(jit)))
print("PROBE=END")
```
