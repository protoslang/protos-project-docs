# D329 — Comparison of candidates and source review

Evidence for [D329 #1935](https://github.com/protoslang/protos/issues/1935). Recorded 2026-12-28. It approves nothing; the [ratification](../../decisions/language/D329_EXTRACTED_CLOSURE_SLOTS_AND_FACTORY_RECEIVERS_RATIFIED_2026_12_28.md) does.

The agent read the specification, the implementation, the tests, earlier decisions and external sources. **No program was run.** Protos revision: [`e56bc325`](https://github.com/protoslang/protos/commit/e56bc325d5830cd9145388aa0d02792029660fa3) (`main`).

## Findings

### 1. Three ratified operations need the copy of the slots

`owning` is a slot of a Closure in [`std:http/server`](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/protos/lib/http/server/module.protos#L79), [`std:http/client`](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/protos/lib/http/client/module.protos#L83) and [`std:tls/client`](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/protos/lib/tls/client/module.protos#L120). In `Server.serveOne.owning(...)`, reading `Server.serveOne` is an extraction, so `owning` exists only because the slots are copied. D215, D218 and D220 ratified these operations. The Issue did not mention them.

### 2. Extraction copies the slots and the state

[`bindMethod`](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/src/main/java/com/protoslang/protos/runtime/lexical/ProtosClosureValue.java#L833) creates a Closure, copies the slots only when there are any, and then freezes or closes it as the stored one. A Closure without slots pays only for that check.

### 3. The specification already limits the Array factory in part

`VALUES_AND_COLLECTIONS.md` says that the semantics of the factory apply on `Array` "or an object inheriting that ordinary factory behavior". It does not say what happens with other receivers.

### 4. Six factories check that the receiver delegates to them

[Array](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/src/main/java/com/protoslang/protos/execution/protocols/values/ProtosStandardArrayProtocol.java#L84), [Map](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/src/main/java/com/protoslang/protos/execution/protocols/values/ProtosStandardMapProtocol.java#L465), [IdentityMap](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/src/main/java/com/protoslang/protos/execution/protocols/values/ProtosStandardIdentityMapProtocol.java#L79), [Bytes](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/src/main/java/com/protoslang/protos/execution/protocols/io/ProtosStandardBytesProtocol.java#L210), and [Vector and Matrix](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/src/main/java/com/protoslang/protos/execution/protocols/values/ProtosStandardLinearAlgebraProtocol.java#L490). The Issue did not name the last two. A test, [`map construction syntax rejects a copied canonical construct`](https://github.com/protoslang/protos/blob/e56bc325d5830cd9145388aa0d02792029660fa3/protos/tests/conformance/collections/map-construction-syntax.protos#L110), also requires that a copied `construct` works in an object that delegates to `Map`.

### 5. Protos in Protos differs in both points

At [`ca85157`](https://github.com/protoslang/protos-in-protos/commit/ca8515789e4837b5825bd7fccb4ee767973e58ad), its extraction copies neither the slots nor the state, and its factories admit any object.

## Other systems

| System | Extracted methods | Factories |
|---|---|---|
| JavaScript | [`bind`](https://developer.mozilla.org/en-US/Web/JavaScript/Reference/Global_Objects/Function/bind) does not keep the own properties of the function | [`Array.of`](https://developer.mozilla.org/docs/Web/JavaScript/Reference/Global_Objects/Array/of) admits any `this` |
| Python | A bound method [reads the attributes of the function and cannot set them](https://docs.python.org/3/reference/datamodel.html) | [`tuple.__new__(X)`](https://mail.python.org/archives/list/python-dev@python.org/thread/HRGDEMURCJ5DSNEPMQPQR3R7VVDFA4ZX) fails when `X` is not a subtype |
| Ruby | A `Method` object, separate from the method | [`bind`](https://docs.ruby-lang.org/en/3.4/UnboundMethod.html) requires a compatible receiver |
| Io | [`getSlot`](https://iolanguage.org/docs/Book/Objects/index.html) answers the block without activating it | Not confirmed |
| Lua | [No binding](https://www.lua.org/pil/16.html): the program passes the receiver | Not applicable |
| Dart | [Two extractions of one method are equal](https://dart.googlesource.com/sdk/+/base/tests/language/closure/identity_equality_tearoff_test.dart) with `==` | Not applicable |

There is no common answer to either question. Self is comparable, but no source was found to confirm its behavior. Most of these sources were read as search results, not in full.

## Question 1: the slots of the extracted Closure

- **C1:** shallow copy of the slots and the same state. It is the present behavior.
- **C2:** open and without slots.
- **C3:** copy of the slots, but always open.
- **C4:** a live view of the slots of the stored Closure, similar to Python.

Scores from 1 to 5. Confidence is high except where noted.

| Criterion | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| Correctness | 5: keeps D215, D218 and D220 | 1: breaks them | 4: loses the frozen state | 2: two identities, one state |
| Protos alignment | 4: one copy rule | 4: no extra rule | 3: partial copy | 1: a special object |
| Present need | 5: it exists | 2: public operations must change | 4: small change | 1: new mechanism |
| Incremental growth | 4: admits more slots | 2: closes that use | 4: as C1 | 3: joins two states |
| Future options | 4 (medium): the copy can be deferred | 3 (medium): a copy can be added | 4 (medium): as C1 | 2 (medium): fixes the link |
| Scalability | 4: cost for each slot | 5: fixed cost | 4: as C1 | 3 (low): shared state |
| Simplicity | 4: equal except for the binding | 5: an empty object | 3: two rules | 2: reads and writes differ |
| Portability | 5: no host dependency | 5: same | 5: same | 4: needs a link |
| Runtime cost | 4: only Closures with slots pay | 5: minimum | 4: as C1 | 3 (low): indirection |
| Failure and diagnosis | 4: a frozen Closure rejects changes | 4: a missing slot is an Error | 2: loses changes | 3: effects at a distance |
| Reversibility and migration | 5: none | 1: three public operations | 4: little | 2: new runtime |
| Evidence | 5: in use | 3: as `bind` | 3: not used | 2: partial |

C2 is excluded unless the three operations are designed again.

**Counterexamples to C1:**

- `dog.speak.note = 8` changes a temporary copy. The change is lost if the stored Closure is not frozen.
- If the Closure has its own `call`, `obj.m()` runs the body, but `f: obj.m` followed by `f()` runs the copied `call`. This follows from D013 and `CALLABLES.md` §11. It was not run.

## Question 2: the receivers of a factory

- **R1:** the receiver is the factory or delegates to it. It is the present behavior.
- **R2:** any object.
- **R3:** do not decide.

| Criterion | R1 | R2 | R3 |
|---|---|---|---|
| Correctness | 5: the new Array delegates to `Array` | 3: Arrays without `at` or `size` | 2: ambiguous |
| Protos alignment | 4: fails where the rule is broken | 4: more general | 2: the implementation decides |
| Present need | 5: it exists | 3: no use case | 4: no work |
| Incremental growth | 5: can be extended | 3: hard to restrict | 3: postponed |
| Future options | 5: R2 stays open | 2: closes R1 | 3: may diverge |
| Scalability | 4: walks the parents | 5: no walk | 4: as today |
| Simplicity | 4: one condition | 5: none | 2: hidden rule |
| Portability | 5: only semantics | 5: same | 1: they already differ |
| Runtime cost | 4: a short check | 5: none | 4: as today |
| Failure and diagnosis | 5: immediate Error | 2: fails later | 2: unpredictable |
| Reversibility and migration | 5: none | 2: going back breaks programs | 3: grows with use |
| Evidence | 5: in use, and as Python | 4: as `Array.of` | 2: it caused this Issue |

## Incremental design

- **Smallest sufficient solution:** text and tests. C1 and R1 add no capability.
- **Can it change later?** R1 can become R2 without breaking programs. Leaving C1 would require changing three public operations.
- **Cost of deferral:** each new implementation can differ, as Protos in Protos does.
- **Complexity to regret:** the shared state of C4.
- **Need that would strain C1:** frequent extraction of Closures with many slots. A deferred copy that no program can observe is still allowed.
- **Need that would strain R1:** Arrays with another ancestor. R2 is still available.
- **Concurrency:** Closures do not cross between Actors, so the copies add no shared state between them.

**Strongest argument against C1:** it makes a rule of a copy that can lose changes without an Error, and JavaScript does not copy. The three ratified operations weigh more.

## Not verified

- No program was run: the state of the extraction, the copied `call` and the receivers of the factories other than `Array` and `Map` come from reading the code. I245 adds their tests.
- The cost of copying was not measured.
