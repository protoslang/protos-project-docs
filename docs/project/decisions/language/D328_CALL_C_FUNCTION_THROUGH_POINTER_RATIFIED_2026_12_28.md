# D328 — Call a C function through a pointer with `FFI.bindPointer`

Owner-selected and ratified design, 2026-12-28. Durable non-normative decision record. Nothing is implemented yet: [I241 #1927](https://github.com/protoslang/protos/issues/1927) owns the normative text, the implementation, the tests and the learning materials.

- Owning decision: [D328 #1924](https://github.com/protoslang/protos/issues/1924), whose description is the decision packet with the comparison and the scores.
- Evidence: [review of the proposal](../../evidence/D328/D328_CONTRACT_REVIEW_2026_12_28.md).
- Product baseline of the decision: [`3e25f01f`](https://github.com/protoslang/protos/commit/3e25f01f900e41232e8eb9780e83412b05ea770c).

## Approval

The review and its corrections were presented in the active interaction of 2026-12-28. The owner was asked to approve change 1 with those corrections and to defer change 2, and answered "si la apruebo". This is [agent-recorded approval provenance](https://github.com/protoslang/protos/issues/1924#issuecomment-8156485244), not an owner-authored comment.

## Selected contract

```protos
enter: FFI.bindPointer(library, pointer, FFI.void, Array(address), anchor)
enter(FFI.addressOf(record))
FFI.release(anchor)
enter(FFI.addressOf(record))            // ordinary Error, before native code
```

> `FFI.bindPointer(library, pointer, returnDescriptor, argumentDescriptors, anchor)` declares a call to the C function at `pointer`. It requires exactly five arguments. It answers a fresh ordinary Closure on every successful declaration.
>
> `library`, `returnDescriptor` and `argumentDescriptors` have the admission of `bind`, including `out` positions, owned results, by-value groups and Native Image signature admission. The Closure has the invocation, result, custody, borrow epoch and failure semantics of a `bind` Closure. No symbol is looked up.
>
> `pointer` must be a live pointer capability of the session, with pointee `FFI.void`, that came from C as a call result, an `out` value or a pointer read from native memory. These are rejected: `null`; an Integer; an opaque handle; a borrowed pointer; a pointer with a known extent, which describes data; and every pointer answered by `FFI.addressOf`.
>
> These rejections catch mistakes; they do not prove origin. A pointer read from native memory can hold any bits the program stored there. Calling it is a trusted declaration.
>
> `anchor` must be a live owned C handle of this MODULE instance. It is a trusted claim that the function exists while that resource lives. The anchor and the pointer may come from different authorized libraries of the session.
>
> The Closure can enter native code only while the session is open, the anchor is live and every condition retained by the pointer holds. Each call checks this before native entry; otherwise it is an ordinary Error and does not advance the borrow epoch. Revocation is permanent, also when a later function has the same address. The Closure neither owns nor extends the life of the anchor.
>
> Every rejected declaration is an ordinary Error, enters no native code and changes nothing.
>
> The pointer, its signature and the anchor are trusted declarations, like any ABI signature. A pointer that is not a function with exactly that signature, or a function that disappears earlier, can corrupt memory or terminate the process. `bindPointer` grants no library authorization.

In "Typed native pointer capabilities", the sentence "A capability's only use is to travel back as an argument" becomes:

> A capability can travel back as an argument, be accredited by `assumeExtent`, be viewed when its extent is known, or be bound by `bindPointer`.

The public Closures of `std:ffi` go from thirty-one to thirty-two. Callbacks from C to Protos and Integer-to-pointer conversion stay excluded.

## Why this option

- It says directly what happens. The alternatives hide the call inside `bsearch` or `pthread_once`.
- The anchor turns a call after the release into an ordinary Error. Adding it later would break programs that already used the operation.
- It needs no new signature on Native for `std:llvm`.

The accepted cost is a permanent public operation with one user today, [D327 #1922](https://github.com/protoslang/protos/issues/1922), which could also work without it.

Rejected: keeping `bsearch`, `pthread_once`, no anchor, `assumeExtent` as the anchor, a function pointer descriptor, passing the pointer on each call, and letting `bind` accept a pointer.

## GITHUB021 invariant and delta audit

| Earlier decision or rule | Result |
|---|---|
| D238 and D259: only the host authorizes libraries | Preserved |
| D261: native calls only from the RootActor | Preserved |
| D261: no conversion of an Integer to a pointer | Preserved. A union can already reinterpret the bits; this decision does not change that |
| D261-R2-P3-S2-C: no callbacks from C to Protos | Preserved |
| D261-R2-P4-C: exact list of public operations | Extended by `bindPointer`, with explicit approval |
| D238 R1: destructors answer `void` or `i32` | Preserved |

```text
DECISION_APPROVAL_PROVENANCE=PASS
DECISION_INVARIANT_CONSISTENCY=PASS
```

## Deferred

- **Destructors that answer an opaque handle.** It would serve only `LLVMOrcDisposeLLJIT`, which always answers success in LLVM 23.1.7. It can be added when a destructor answers real errors.
- The library as an anchor, for static functions.
- Variadic and preserving versions.

Each can be added later without changing this contract.
