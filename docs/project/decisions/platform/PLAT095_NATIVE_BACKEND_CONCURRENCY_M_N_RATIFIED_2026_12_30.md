# PLAT095 — Native backend concurrency: incremental M:N execution (RATIFIED, 2026-12-30)

Issue: [PLAT095 #2042](https://github.com/protoslang/protos/issues/2042).
Status: **RATIFIED — PLAT095-C**, approved explicitly by the owner on 2026-12-30. [Approval provenance](https://github.com/protoslang/protos/issues/2042#issuecomment-8221626341) records the owner's exact selection in the active conversation. Implementation is not complete and is tracked separately.

This is a non-normative architectural decision for the native backend of [Protos in Protos](https://github.com/protoslang/protos-in-protos), not the existing GraalVM implementation. The closure backend remains unchanged. The only language authority is the specification in [Protos at 042cdfdc5b367eac191e9c5d049cb3b6df3d5b18](https://github.com/protoslang/protos/tree/042cdfdc5b367eac191e9c5d049cb3b6df3d5b18/spec).

## 1. Selected architecture

1. **Execution.** One scheduling model, introduced incrementally: first one carrier (native OS thread), then actual multicore execution over a bounded pool of carriers created on demand, initially limited by available CPUs including the main carrier. No OS thread per Actor, Task or parallel invocation. A runnable domain owns its guest execution exclusively until the next permitted scheduling point; Tasks within the same Actor remain cooperative. Dormant Actors reserve no dedicated stack or OS thread. The scheduler makes progress for nested waits, pending completions and runnable independent domains without blocking a carrier on guest work. Preserve weak fairness at scheduling points; no new preemption or latency guarantee.
2. **Isolation.** An Actor owns its mutable guest state and module instances. A parallel computation is a fresh isolated temporary domain, not an Actor or a new public entity. Snapshot transfer before publication preserves graph identity, aliases, cycles, prototypes, local slots and collection contents. Copy mutable graphs; share only proven safe, semantically invisible immutable representation. Shallow freeze is not proof of transitive immutability. Use an identity-based graph memo without guest callbacks. Each transfer operation obeys its own normative admissibility and failure rules.
3. **Closure projection.** Parallel requires projecting the receiver Closure and reachable transferable Closures without original lexical captures, `this`, method/return homes or handlers, and with a fresh root and return home. Retain transferable user slots. The AOT compiler must provide a correct projected entry (reuse ordinary entry only on proven equivalence), not execute original captured context or recompile at runtime. Missing lexical names signal in the parallel Future, not via a new static admission rule.
4. **Memory.** Retain one physical Boehm heap and the central allocation boundary. Logical ownership, not the physical heap, enforces isolation. Keep GMP's existing one-time allocation configuration. Register carriers and establish all roots, including suspended stacks and saved registers, active domains, queued transfers and completions. Coordinate stack switching with collection so neither inconsistent stack metadata nor dead root regions can be observed. Global GC pauses remain a performance limitation to measure, not a reason to implement a new collector.
5. **Ownership.** Share compiled code, immutable descriptors and semantically safe immutable constants; retain process-level registries and explicit process capabilities. Mutable module instances, lexical cells, prelude state, map transitions, inline caches and invalidation state belong to the relevant domain. Dynamic handler chains, pending transfers, arguments and return homes belong to the execution/Task; the current execution reference is carrier-local. Use a minimal current execution/domain reference (initially thread-local), without locks on ordinary sends, slots and arithmetic or a parallel legacy single-thread implementation. Allocate domain-local state only as needed; do not install speculative abstractions.
6. **Stacks.** Retain I257's independent stacks and native context switching. Allocate at actual execution, not Actor creation or queuing. Keep the existing 8 MiB reservation initially, measure virtual and resident memory separately, reuse idle stacks only within a bounded policy, and retire/unregister stacks and stale saved roots safely from another stack. A live suspended stack remains on its carrier; no cross-thread context switch or live migration. Unstarted work may be assigned to any available carrier. No complex work stealing in the first version.
7. **Transport and termination.** Mailbox admission and delivery, completion processing and lifecycle transitions respect the owning domain. Synchronize at actual cross-domain boundaries; no direct mutation of a remote Future or guest object. Respect bounded backpressure, per-origin/destination ordering, request and monitor races, initialization exclusivity, and Actor/Task/Process termination distinctions. No OS blocking wait for guest work or hidden unbounded admission buffers. Groups are local identity/routing mechanisms as specified; no network or new public scheduler.
8. **Implementation order.** Four independently verifiable I issues, sequential acceptance: (i) domain/execution state and stack lifetimes; (ii) native parallel and transfer/projection on one carrier; (iii) local Actors and Groups on one carrier; (iv) bounded multicore scheduling, coordinated GC/stack handoff and concurrent acceptance. The intermediate serial milestones are not final delivery of real parallelism. The same ownership and scheduling model must support all four stages, without a throwaway serial backend.

## 2. Scope and compatibility

- Preserve [PLAT093](PLAT093_NATIVE_BACKEND_AHEAD_OF_TIME_WITH_LLVM_RATIFIED_2026_12_29.md), [PLAT094](PLAT094_NATIVE_BACKEND_NUMBERS_WITH_GMP_RATIFIED_2026_12_30.md), and [I257 #1996](https://github.com/protoslang/protos/issues/1996).
- Runtime written in Protos and LLVM IR generated by Protos where ordinary Protos cannot express the boundary. No Java, C/Rust runtime, JIT, separate IR or newly approved library dependency. Use native substrate already allowed; verify the thread-enabled libgc and libc/toolchain ABI. If an additional architectural dependency proves necessary, return to the owner rather than assuming approval.
- The one-carrier standalone configuration is not the special no-guest-thread host policy defined by PARALLEL_EXECUTION; do not introduce inline completion as a general rule or reject legitimate suspension merely because only one carrier is available.
- Actor boot must resolve authorized modules as specified, including valid resolved references, with a private instance and the destination's exact own binding. AOT's existing limitations around computed imports/module resolution are not permission to weaken language semantics. Record remaining unsupported cases and coordinate genuine prerequisites; do not silently claim full parity.
- Keep ordinary programs paying only for capability used. Compare focal native benchmarks and self-compilation before/after each milestone; report regressions, do not invent a threshold or claim speedup.
- Review spec, public API documentation, guides, tutorials, examples and native README for each I issue. Reconcile any necessary normative wording inside that I issue, not as a separate reconciliation issue; a substantive new semantic choice requires explicit owner approval before dependent implementation. No specification change identified or approved here.

## 3. GITHUB021 invariant/delta review

| Applicable invariant | Result |
| --- | --- |
| PLAT093: AOT LLVM; no separate IR/JIT; closure backend remains | Preserved. Projected Closure entry is compiled AOT. |
| PLAT093: tagged 63-bit Integer word; other values pointers; zero sentinel | Preserved. |
| PLAT093: maps, inline caches, epoch-based invalidation and standard in-place operations | Preserved; internal mutable optimization state is domain-local. |
| PLAT093: one allocator, Boehm and conservative root visibility | Preserved; add registered carrier and suspended-stack root coordination. |
| PLAT093/I257: independent Task stacks, pending transfer and handler selection before cleanup | Preserved; stack lifetime corrected and live stack pinned. |
| PLAT094: GMP and immutable numbers | Preserved; no change to word or allocation hooks. |
| Existing Actors, Futures and parallel semantics | Preserved; no public contract narrowed. |
| Owner direction: simplest known mechanism, no speculative infrastructure, no Java, incremental scalability | Preserved. Crystal provides a directly comparable LLVM/Boehm precedent. |

No invariant is reopened. Newly approved durable choices are M:N scheduling and its incremental order, domain ownership, one physical shared heap, graph-transfer/projection architecture, and demand-driven, pinned stack management. Exact low-level synchronization/lifetime code and performance remain to be verified; no further substantive design is silently selected.

## 4. Alternatives, costs and deferral

A (defer all concurrency) does not deliver the current INC010 goal. B (permanently one carrier) can satisfy much semantic conformance but cannot deliver multicore, and is a risk if ownership separation is deferred. D (M:N directly) has the same final model but combines semantic, GC and race debugging at once. E (one pthread per Actor plus a separate bounded parallel pool) spends resources proportional to Actor count and still needs cooperative nested waiting. F (collector per Actor) reopens PLAT093 without demonstrated necessity.

C was selected for incremental isolation of faults, proportional cost and a credible multicore path. Its strongest disadvantage is the duplicate single-carrier/multicarrier validation effort; D could deliver multicore earlier. Scores and rationale, counterexamples and exact source review are in the [research evidence](../../evidence/PLAT095/PLAT095_COMPARATIVE_RESEARCH_AND_SOURCE_REVIEW_2026_12_30.md).

Deferred: work stealing, live stack migration, reduced/segmented/moving stacks, new GC or per-Actor heaps, copy-on-write, persistence, distributed transport, further host ports, and public scheduler tuning. Preserve the ownership/scheduling boundary, not speculative mechanisms. Global collector pauses or pinned-carrier imbalance could eventually motivate a new approved design, supported by measurements.

## 5. Evidence and limits

- Normative/reference snapshot: [protos 042cdfdc5b367eac191e9c5d049cb3b6df3d5b18](https://github.com/protoslang/protos/commit/042cdfdc5b367eac191e9c5d049cb3b6df3d5b18).
- Native research snapshot: [protos-in-protos cf0858afd919b40c84d0fe41201baa5f2ef0f8ee](https://github.com/protoslang/protos-in-protos/commit/cf0858afd919b40c84d0fe41201baa5f2ef0f8ee); later [I269 7e877928a57d5f314ec6ef657032f0f14a40b10f](https://github.com/protoslang/protos-in-protos/commit/7e877928a57d5f314ec6ef657032f0f14a40b10f) was checked for overlap during ratification.
- The approval is for the architecture, not for unmeasured performance or a completed implementation. No prototype, builds, tests or benchmarks were performed for this decision.

AI assistance: substantial.
