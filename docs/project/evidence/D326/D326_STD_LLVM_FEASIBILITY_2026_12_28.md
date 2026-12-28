# D326 — Feasibility of `std:llvm` with LLVM 23.1.7

Evidence for [D326-A](../../decisions/language/D326_A_STD_LLVM_IR_AND_OBJECT_FILES_RATIFIED_2026_12_28.md) and [LIB037 #1910](https://github.com/protoslang/protos/issues/1910). Recorded 2026-12-28.

Two throwaway Protos programs called the LLVM C API through `std:ffi`. The maintainer ran them and the agent read the logs. The final version of each program ran once on each build. Two earlier attempts of the first program stopped on mistakes of the program itself.

## Environment

- Linux x86-64, Oracle Linux 10.3 container.
- LLVM 23.1.7, shared library only: conda-forge package `libllvm23-23.1.7-h1f54d52_0`.
- JVM: Protos 0.5.31-SNAPSHOT, [`2cab0f18`](https://github.com/protoslang/protos/commit/2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d), with the external FFM provider.
- Native: Protos 0.5.30-SNAPSHOT, [`214b7dee`](https://github.com/protoslang/protos/commit/214b7dee635b83929e1941725279ac115ba46cef).

## Results

| Step | JVM | Native |
|---|---|---|
| Build IR with one native call per instruction | Pass | Not possible: signatures missing |
| Parse IR text, verify it and generate an object | Pass | Pass, with the text read from a file |
| Report four kinds of mistakes in the text | Pass | Pass |
| ORCv2: compile `add` and obtain its address | Pass | Pass |

The object of the first program was linked with C, and `add(40, 2)` returned 42. The object of the second program was not linked.

## Signatures missing in the Native executable

| Signature | Functions |
|---|---|
| `void (ptr, ptr, ptr)` | `LLVMGetVersion` |
| `ptr (ptr, i64, ptr)` | `LLVMCreateMemoryBufferWithMemoryRangeCopy` |
| `void (ptr, ptr)` | `LLVMPositionBuilderAtEnd`, `LLVMSetTarget`, `LLVMSetModuleDataLayout` |
| `ptr (ptr, ptr, i32, i32)` | `LLVMFunctionType` |
| `ptr (ptr, ptr, ptr, ptr)` | `LLVMBuildAdd` |
| `ptr (ptr, ptr, ptr, ptr, i32, i32, i32)` | `LLVMCreateTargetMachine` |
| `i32 (ptr, ptr, ptr, i32, ptr)` | `LLVMTargetMachineEmitToFile` |

D326-A needs only the first two.

## Limits

- The generated function was not called from Protos: `std:ffi` cannot call an address.
- The builder of D326-A does not exist yet, so it was not tested.
- Time and memory were not measured.
- Fatal errors inside LLVM were not provoked.

## Output of the text program

JVM:

```text
== 1. declarations
== 2. text to object
PASS text parsed
PASS module verifies
PASS object generated in memory
752
== 3. mistakes in the text
ir:1:17: error: expected type
define i32 @f( {
                ^

PASS syntax error is reported
ir:2:20: error: '%b' defined with type 'i64' but expected 'i32'
  %c = add i32 %a, %b
                   ^

PASS operands of different types are reported
ir:2:12: error: invalid operand type for instruction
  %c = add float %a, %a
           ^

PASS integer operation on a float is reported
ir:2:11: error: use of undefined value '%missing'
  ret i32 %missing
          ^

PASS unknown value is reported
== 4. ORCv2, up to the address
PASS JIT created
PASS module given to the JIT
PASS function compiled and found
PASS address is not zero
PASS JIT disposed
PROBE=END
```

Native:

```text
== 1. declarations
REFUSED LLVMCreateMemoryBufferWithMemoryRangeCopy
== 2. text to object
PASS text parsed
PASS module verifies
PASS object generated in memory
760
== 3. mistakes in the text
<probe>/out/input.ll:1:17: error: expected type
define i32 @f( {
                ^

PASS syntax error is reported
<probe>/out/input.ll:2:20: error: '%b' defined with type 'i64' but expected 'i32'
  %c = add i32 %a, %b
                   ^

PASS operands of different types are reported
<probe>/out/input.ll:2:12: error: invalid operand type for instruction
  %c = add float %a, %a
           ^

PASS integer operation on a float is reported
<probe>/out/input.ll:2:11: error: use of undefined value '%missing'
  ret i32 %missing
          ^

PASS unknown value is reported
== 4. ORCv2, up to the address
PASS JIT created
PASS module given to the JIT
PASS function compiled and found
PASS address is not zero
PASS JIT disposed
PROBE=END
```

## Output of the first program

JVM:

```text
== 1. declarations
== 2. version
[null, 23, 1, 7]
== 3. IR
PASS valid module verifies
; ModuleID = 'probe'
source_filename = "probe"

define i32 @add(i32 %0, i32 %1) {
entry:
  %sum = add i32 %0, %1
  ret i32 %sum
}

LLVM says: Basic Block in function 'broken' does not have terminator!
label %entry

PASS invalid module is reported
PASS use after release is rejected
PASS second release is rejected
== 4. object file
x86_64-conda-linux-gnu
PASS host target found
PASS object generated in memory
752
object written
== 5. ORCv2, up to the address
PASS JIT created
PASS module given to the JIT
PASS function compiled and found
PASS address is not zero
PASS JIT disposed
PROBE=END
```

Native:

```text
== 1. declarations
REFUSED LLVMGetVersion
REFUSED LLVMFunctionType
REFUSED LLVMPositionBuilderAtEnd
REFUSED LLVMBuildAdd
REFUSED LLVMCreateTargetMachine
REFUSED LLVMSetTarget
REFUSED LLVMSetModuleDataLayout
REFUSED LLVMTargetMachineEmitToFile
== 2. version
Error: Object {}
  at <probe>/probe.protos:144:7
```

## Source of the text program

```js
// LIB037 throwaway probe of the text route. Not part of the repository.
FFI: import("std:ffi")
Files: import("std:io/files")
Paths: import("std:io/paths")
UTF8: import("std:text/utf8")
llvm: import("ffi:llvm")

// 1. Declarations. A refused one is reported and answers null.
bind: (symbol, returns, parameters) => Error.handle(
    () => FFI.bind(llvm, symbol, returns, parameters),
    (failure) => {
        print("REFUSED " + symbol)
        null
    }
)

// Handles kept in native arrays must be typed pointers; owned ones, opaque.
tag: () => FFI.struct(Array(FFI.field("private", FFI.u8)))
Type: FFI.pointer(tag())
Value: FFI.pointer(tag())
Block: FFI.pointer(tag())
Target: FFI.pointer(tag())
anyPointer: FFI.pointer(FFI.void)
int: FFI.i32
text: FFI.utf8z

Context: FFI.opaque(llvm, "LLVMOpaqueContext")
Module: FFI.opaque(llvm, "LLVMOpaqueModule")
Builder: FFI.opaque(llvm, "LLVMOpaqueBuilder")
Machine: FFI.opaque(llvm, "LLVMOpaqueTargetMachine")
Layout: FFI.opaque(llvm, "LLVMOpaqueTargetData")
Buffer: FFI.opaque(llvm, "LLVMOpaqueMemoryBuffer")
Message: FFI.opaque(llvm, "LLVMMessage")
ownedContext: FFI.owned(Context, "LLVMContextDispose", FFI.void)
ownedModule: FFI.owned(Module, "LLVMDisposeModule", FFI.void)
ownedBuilder: FFI.owned(Builder, "LLVMDisposeBuilder", FFI.void)
ownedMachine: FFI.owned(Machine, "LLVMDisposeTargetMachine", FFI.void)
ownedLayout: FFI.owned(Layout, "LLVMDisposeTargetData", FFI.void)
ownedBuffer: FFI.owned(Buffer, "LLVMDisposeMemoryBuffer", FFI.void)
ownedMessage: FFI.owned(Message, "LLVMDisposeMessage", FFI.void)

Options: FFI.opaque(llvm, "LLVMOpaqueTargetMachineOptions")
ownedOptions: FFI.owned(Options, "LLVMDisposeTargetMachineOptions", FFI.void)

print("== 1. declarations")
strlen: bind("strlen", FFI.sizeT, Array(Message))
createContext: bind("LLVMContextCreate", ownedContext, Array())
printModule: bind("LLVMPrintModuleToString", ownedMessage, Array(Module))
verifyModule: bind("LLVMVerifyModule", int, Array(Module, int, FFI.out(ownedMessage)))
defaultTriple: bind("LLVMGetDefaultTargetTriple", ownedMessage, Array())
targetFromTriple: bind("LLVMGetTargetFromTriple", int, Array(text, FFI.out(FFI.nullable(Target)), FFI.out(ownedMessage)))
machineLayout: bind("LLVMCreateTargetDataLayout", ownedLayout, Array(Machine))
emitToBuffer: bind("LLVMTargetMachineEmitToMemoryBuffer", int, Array(Machine, Module, int, FFI.out(ownedMessage), FFI.out(ownedBuffer)))
bufferStart: bind("LLVMGetBufferStart", anyPointer, Array(Buffer))
bufferSize: bind("LLVMGetBufferSize", FFI.sizeT, Array(Buffer))
initializer: (part) => bind("LLVMInitializeX86" + part, FFI.void, Array())
initializers: Array(initializer("TargetInfo"), initializer("Target"), initializer("TargetMC"), initializer("AsmPrinter"))
bufferFromText: bind("LLVMCreateMemoryBufferWithMemoryRangeCopy", ownedBuffer, Array(text, FFI.sizeT, text))
bufferFromFile: bind("LLVMCreateMemoryBufferWithContentsOfFile", int, Array(text, FFI.out(ownedBuffer), FFI.out(ownedMessage)))
parse: bind("LLVMParseIRInContext2", int, Array(Context, Buffer, FFI.out(ownedModule), FFI.out(ownedMessage)))
parsePlain: bind("LLVMParseIRInContext2", int, Array(Context, Buffer, FFI.out(FFI.nullable(Module)), FFI.out(ownedMessage)))
createOptions: bind("LLVMCreateTargetMachineOptions", ownedOptions, Array())
setReloc: bind("LLVMTargetMachineOptionsSetRelocMode", FFI.void, Array(Options, int))
createMachine: bind("LLVMCreateTargetMachineWithOptions", ownedMachine, Array(Target, text, Options))

// ORCv2. Values whose ownership LLVM takes are declared without a destructor.
Jit: FFI.opaque(llvm, "LLVMOrcOpaqueLLJIT")
JitBuilder: FFI.opaque(llvm, "LLVMOrcOpaqueLLJITBuilder")
Dylib: FFI.opaque(llvm, "LLVMOrcOpaqueJITDylib")
SafeContext: FFI.opaque(llvm, "LLVMOrcOpaqueThreadSafeContext")
SafeModule: FFI.opaque(llvm, "LLVMOrcOpaqueThreadSafeModule")
Failure: FFI.opaque(llvm, "LLVMOpaqueError")
ErrorText: FFI.opaque(llvm, "LLVMErrorMessage")
maybeFailure: FFI.nullable(Failure)
plainContext: bind("LLVMContextCreate", Context, Array())
errorText: bind("LLVMGetErrorMessage", FFI.owned(ErrorText, "LLVMDisposeErrorMessage", FFI.void), Array(Failure))
errorLength: bind("strlen", FFI.sizeT, Array(ErrorText))
createJit: bind("LLVMOrcCreateLLJIT", maybeFailure, Array(FFI.out(FFI.nullable(Jit)), FFI.nullable(JitBuilder)))
disposeJit: bind("LLVMOrcDisposeLLJIT", maybeFailure, Array(Jit))
mainDylib: bind("LLVMOrcLLJITGetMainJITDylib", Dylib, Array(Jit))
safeContext: bind("LLVMOrcCreateNewThreadSafeContextFromLLVMContext", SafeContext, Array(Context))
disposeSafeContext: bind("LLVMOrcDisposeThreadSafeContext", FFI.void, Array(SafeContext))
safeModule: bind("LLVMOrcCreateNewThreadSafeModule", SafeModule, Array(Module, SafeContext))
addToJit: bind("LLVMOrcLLJITAddLLVMIRModule", maybeFailure, Array(Jit, Dylib, SafeModule))
lookup: bind("LLVMOrcLLJITLookup", maybeFailure, Array(Jit, FFI.out(FFI.u64), text))

// 2. Helpers.
copyBytes: (pointer, count, owner) => {
    bytes: UTF8.encode("")
    if(count > 0) {
        region: FFI.view(FFI.assumeExtent(pointer, count, owner, "read"), FFI.array(FFI.u8, count))
        position: 0
        while(position < count) {
            bytes.add(region[position])
            position = position + 1
        }
    }
    bytes
}
takeText: (message, length) => {
    result: UTF8.decode(copyBytes(FFI.addressOf(message), length(message), message))
    FFI.release(message)
    result
}
takeMessage: (message) => {
    if(message === null) { "" } else { takeText(message, strlen) }
}
check: (label, passed) => {
    if(passed) { print("PASS " + label) } else { print("FAIL " + label) }
}
requireNoFailure: (label, failure) => {
    if(failure !== null) { print(label + ": " + takeText(errorText(failure), errorLength)) }
    check(label, failure === null)
}

// Native has no signature for the in-memory buffer: it goes through a file.
bufferOf: (source, hostDirectory) => {
    if(bufferFromText !== null) {
        bufferFromText(source, UTF8.encode(source).size(), "ir")
    } else {
        Files.writeAllBytes(filesystem, Paths.parse("input.ll"), UTF8.encode(source)).value()
        read: bufferFromFile(hostDirectory + "/input.ll")
        takeMessage(read[2])
        read[1]
    }
}
directory: process.args()[0]

print("== 2. text to object")
for(initialize in initializers) { initialize() }
triple: takeMessage(defaultTriple())
found: targetFromTriple(triple)
takeMessage(found[2])
options: createOptions()
setReloc(options, 2)
machine: createMachine(found[1], triple, options)
FFI.release(options)
addText: "define i32 @add(i32 %a, i32 %b) {\nentry:\n  %sum = add i32 %a, %b\n  ret i32 %sum\n}\n"
fullText: "target triple = \"" + triple + "\"\n" + addText
scope: createContext()
buffer: bufferOf(fullText, directory)
parsed: parse(scope, buffer)
FFI.release(buffer)
takeMessage(parsed[2])
check("text parsed", parsed[0] == 0)
module: parsed[1]
verified: verifyModule(module, 2)
takeMessage(verified[1])
check("module verifies", verified[0] == 0)
emitted: emitToBuffer(machine, module, 1)
takeMessage(emitted[1])
check("object generated in memory", emitted[0] == 0)
object: copyBytes(bufferStart(emitted[2]), bufferSize(emitted[2]), emitted[2])
FFI.release(emitted[2])
Files.writeAllBytes(filesystem, Paths.parse("text-add.o"), object).value()
print(object.size())

print("== 3. mistakes in the text")
reject: (label, source) => {
    input: bufferOf(source, directory)
    answer: parse(scope, input)
    FFI.release(input)
    print(takeMessage(answer[2]))
    check(label, answer[0] == 1)
}
reject("syntax error is reported", "define i32 @f( {")
reject("operands of different types are reported", "define i32 @f(i32 %a, i64 %b) {\n  %c = add i32 %a, %b\n  ret i32 %c\n}\n")
reject("integer operation on a float is reported", "define float @f(float %a) {\n  %c = add float %a, %a\n  ret float %c\n}\n")
reject("unknown value is reported", "define i32 @f() {\n  ret i32 %missing\n}\n")
FFI.release(module)
FFI.release(machine)
FFI.release(scope)

print("== 4. ORCv2, up to the address")
created: createJit(null)
requireNoFailure("JIT created", created[0])
jit: created[1]
jitContext: plainContext()
jitBuffer: bufferOf(addText, directory)
jitParsed: parsePlain(jitContext, jitBuffer)
FFI.release(jitBuffer)
takeMessage(jitParsed[2])
shared: safeContext(jitContext)
owned: safeModule(jitParsed[1], shared)
disposeSafeContext(shared)
requireNoFailure("module given to the JIT", addToJit(jit, mainDylib(jit), owned))
address: lookup(jit, "add")
requireNoFailure("function compiled and found", address[0])
check("address is not zero", address[1] != 0)
requireNoFailure("JIT disposed", disposeJit(jit))
print("PROBE=END")
```

## Source of the first program

```js
// LIB037 throwaway feasibility probe. Not part of the repository.
FFI: import("std:ffi")
Files: import("std:io/files")
Paths: import("std:io/paths")
UTF8: import("std:text/utf8")
llvm: import("ffi:llvm")

// 1. Declarations. A refused one is reported and answers null.
bind: (symbol, returns, parameters) => Error.handle(
    () => FFI.bind(llvm, symbol, returns, parameters),
    (failure) => {
        print("REFUSED " + symbol)
        null
    }
)

// Handles kept in native arrays must be typed pointers; owned ones, opaque.
tag: () => FFI.struct(Array(FFI.field("private", FFI.u8)))
Type: FFI.pointer(tag())
Value: FFI.pointer(tag())
Block: FFI.pointer(tag())
Target: FFI.pointer(tag())
anyPointer: FFI.pointer(FFI.void)
int: FFI.i32
text: FFI.utf8z

Context: FFI.opaque(llvm, "LLVMOpaqueContext")
Module: FFI.opaque(llvm, "LLVMOpaqueModule")
Builder: FFI.opaque(llvm, "LLVMOpaqueBuilder")
Machine: FFI.opaque(llvm, "LLVMOpaqueTargetMachine")
Layout: FFI.opaque(llvm, "LLVMOpaqueTargetData")
Buffer: FFI.opaque(llvm, "LLVMOpaqueMemoryBuffer")
Message: FFI.opaque(llvm, "LLVMMessage")
ownedContext: FFI.owned(Context, "LLVMContextDispose", FFI.void)
ownedModule: FFI.owned(Module, "LLVMDisposeModule", FFI.void)
ownedBuilder: FFI.owned(Builder, "LLVMDisposeBuilder", FFI.void)
ownedMachine: FFI.owned(Machine, "LLVMDisposeTargetMachine", FFI.void)
ownedLayout: FFI.owned(Layout, "LLVMDisposeTargetData", FFI.void)
ownedBuffer: FFI.owned(Buffer, "LLVMDisposeMemoryBuffer", FFI.void)
ownedMessage: FFI.owned(Message, "LLVMDisposeMessage", FFI.void)

print("== 1. declarations")
getVersion: bind("LLVMGetVersion", FFI.void, Array(FFI.out(FFI.u32), FFI.out(FFI.u32), FFI.out(FFI.u32)))
strlen: bind("strlen", FFI.sizeT, Array(Message))
createContext: bind("LLVMContextCreate", ownedContext, Array())
createModule: bind("LLVMModuleCreateWithNameInContext", ownedModule, Array(text, Context))
int32Type: bind("LLVMInt32TypeInContext", Type, Array(Context))
functionType: bind("LLVMFunctionType", Type, Array(Type, anyPointer, FFI.u32, int))
addFunction: bind("LLVMAddFunction", Value, Array(Module, text, Type))
getParam: bind("LLVMGetParam", Value, Array(Value, FFI.u32))
appendBlock: bind("LLVMAppendBasicBlockInContext", Block, Array(Context, Value, text))
createBuilder: bind("LLVMCreateBuilderInContext", ownedBuilder, Array(Context))
positionAtEnd: bind("LLVMPositionBuilderAtEnd", FFI.void, Array(Builder, Block))
buildAdd: bind("LLVMBuildAdd", Value, Array(Builder, Value, Value, text))
buildRet: bind("LLVMBuildRet", Value, Array(Builder, Value))
printModule: bind("LLVMPrintModuleToString", ownedMessage, Array(Module))
verifyModule: bind("LLVMVerifyModule", int, Array(Module, int, FFI.out(ownedMessage)))
defaultTriple: bind("LLVMGetDefaultTargetTriple", ownedMessage, Array())
targetFromTriple: bind("LLVMGetTargetFromTriple", int, Array(text, FFI.out(FFI.nullable(Target)), FFI.out(ownedMessage)))
createMachine: bind("LLVMCreateTargetMachine", ownedMachine, Array(Target, text, text, text, int, int, int))
setTarget: bind("LLVMSetTarget", FFI.void, Array(Module, text))
machineLayout: bind("LLVMCreateTargetDataLayout", ownedLayout, Array(Machine))
setLayout: bind("LLVMSetModuleDataLayout", FFI.void, Array(Module, Layout))
emitToFile: bind("LLVMTargetMachineEmitToFile", int, Array(Machine, Module, text, int, FFI.out(ownedMessage)))
emitToBuffer: bind("LLVMTargetMachineEmitToMemoryBuffer", int, Array(Machine, Module, int, FFI.out(ownedMessage), FFI.out(ownedBuffer)))
bufferStart: bind("LLVMGetBufferStart", anyPointer, Array(Buffer))
bufferSize: bind("LLVMGetBufferSize", FFI.sizeT, Array(Buffer))
initializer: (part) => bind("LLVMInitializeX86" + part, FFI.void, Array())
initializers: Array(initializer("TargetInfo"), initializer("Target"), initializer("TargetMC"), initializer("AsmPrinter"))

// ORCv2. Values whose ownership LLVM takes are declared without a destructor.
Jit: FFI.opaque(llvm, "LLVMOrcOpaqueLLJIT")
JitBuilder: FFI.opaque(llvm, "LLVMOrcOpaqueLLJITBuilder")
Dylib: FFI.opaque(llvm, "LLVMOrcOpaqueJITDylib")
SafeContext: FFI.opaque(llvm, "LLVMOrcOpaqueThreadSafeContext")
SafeModule: FFI.opaque(llvm, "LLVMOrcOpaqueThreadSafeModule")
Failure: FFI.opaque(llvm, "LLVMOpaqueError")
ErrorText: FFI.opaque(llvm, "LLVMErrorMessage")
maybeFailure: FFI.nullable(Failure)
plainContext: bind("LLVMContextCreate", Context, Array())
plainModule: bind("LLVMModuleCreateWithNameInContext", Module, Array(text, Context))
errorText: bind("LLVMGetErrorMessage", FFI.owned(ErrorText, "LLVMDisposeErrorMessage", FFI.void), Array(Failure))
errorLength: bind("strlen", FFI.sizeT, Array(ErrorText))
createJit: bind("LLVMOrcCreateLLJIT", maybeFailure, Array(FFI.out(FFI.nullable(Jit)), FFI.nullable(JitBuilder)))
disposeJit: bind("LLVMOrcDisposeLLJIT", maybeFailure, Array(Jit))
mainDylib: bind("LLVMOrcLLJITGetMainJITDylib", Dylib, Array(Jit))
safeContext: bind("LLVMOrcCreateNewThreadSafeContextFromLLVMContext", SafeContext, Array(Context))
disposeSafeContext: bind("LLVMOrcDisposeThreadSafeContext", FFI.void, Array(SafeContext))
safeModule: bind("LLVMOrcCreateNewThreadSafeModule", SafeModule, Array(Module, SafeContext))
addToJit: bind("LLVMOrcLLJITAddLLVMIRModule", maybeFailure, Array(Jit, Dylib, SafeModule))
lookup: bind("LLVMOrcLLJITLookup", maybeFailure, Array(Jit, FFI.out(FFI.u64), text))

// 2. Helpers.
copyBytes: (pointer, count, owner) => {
    bytes: UTF8.encode("")
    if(count > 0) {
        region: FFI.view(FFI.assumeExtent(pointer, count, owner, "read"), FFI.array(FFI.u8, count))
        position: 0
        while(position < count) {
            bytes.add(region[position])
            position = position + 1
        }
    }
    bytes
}
takeText: (message, length) => {
    result: UTF8.decode(copyBytes(FFI.addressOf(message), length(message), message))
    FFI.release(message)
    result
}
takeMessage: (message) => {
    if(message === null) { "" } else { takeText(message, strlen) }
}
check: (label, passed) => {
    if(passed) { print("PASS " + label) } else { print("FAIL " + label) }
}
requireNoFailure: (label, failure) => {
    if(failure !== null) { print(label + ": " + takeText(errorText(failure), errorLength)) }
    check(label, failure === null)
}
rejected: (block) => Error.handle(
    () => {
        block()
        false
    },
    (failure) => true
)

defineAdd: (scope, module) => {
    int32: int32Type(scope)
    parameters: FFI.allocate(FFI.array(Type, 2))
    parameters[0] = int32
    parameters[1] = int32
    signature: functionType(int32, FFI.addressOf(parameters), 2, 0)
    FFI.release(parameters)
    function: addFunction(module, "add", signature)
    builder: createBuilder(scope)
    positionAtEnd(builder, appendBlock(scope, function, "entry"))
    buildRet(builder, buildAdd(builder, getParam(function, 0), getParam(function, 1), "sum"))
    FFI.release(builder)
}

print("== 2. version")
print(getVersion())

print("== 3. IR")
scope: createContext()
module: createModule("probe", scope)
defineAdd(scope, module)
verified: verifyModule(module, 2)
takeMessage(verified[1])
check("valid module verifies", verified[0] == 0)
print(takeMessage(printModule(module)))

broken: createModule("broken", scope)
int32: int32Type(scope)
one: FFI.allocate(FFI.array(Type, 1))
one[0] = int32
appendBlock(scope, addFunction(broken, "broken", functionType(int32, FFI.addressOf(one), 1, 0)), "entry")
FFI.release(one)
invalid: verifyModule(broken, 2)
print("LLVM says: " + takeMessage(invalid[1]))
check("invalid module is reported", invalid[0] == 1)
FFI.release(broken)
check("use after release is rejected", rejected(() => printModule(broken)))
check("second release is rejected", rejected(() => FFI.release(broken)))

print("== 4. object file")
for(initialize in initializers) { initialize() }
triple: takeMessage(defaultTriple())
print(triple)
found: targetFromTriple(triple)
takeMessage(found[2])
check("host target found", found[0] == 0)
machine: createMachine(found[1], triple, "generic", "", 2, 2, 0)
setTarget(module, triple)
dataLayout: machineLayout(machine)
setLayout(module, dataLayout)
FFI.release(dataLayout)
emitted: emitToBuffer(machine, module, 1)
takeMessage(emitted[1])
check("object generated in memory", emitted[0] == 0)
buffer: emitted[2]
object: copyBytes(bufferStart(buffer), bufferSize(buffer), buffer)
FFI.release(buffer)
print(object.size())
Files.writeAllBytes(filesystem, Paths.parse("add.o"), object).value()
print("object written")
FFI.release(machine)
FFI.release(module)
FFI.release(scope)

print("== 5. ORCv2, up to the address")
created: createJit(null)
requireNoFailure("JIT created", created[0])
jit: created[1]
jitContext: plainContext()
jitModule: plainModule("jit", jitContext)
defineAdd(jitContext, jitModule)
shared: safeContext(jitContext)
owned: safeModule(jitModule, shared)
disposeSafeContext(shared)
requireNoFailure("module given to the JIT", addToJit(jit, mainDylib(jit), owned))
address: lookup(jit, "add")
requireNoFailure("function compiled and found", address[0])
check("address is not zero", address[1] != 0)
requireNoFailure("JIT disposed", disposeJit(jit))
print("PROBE=END")
```
