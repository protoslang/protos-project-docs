# PLAT092 — How Protos in Protos loads modules (RATIFIED, 2026-12-28)

Issue: [PLAT092 #1902](https://github.com/protoslang/protos/issues/1902), whose body is the decision packet. Status: RATIFIED — candidates S1, R1 and C1, with private pieces supplied one by one, explicitly approved by the owner on 2026-12-28 ([approval record](https://github.com/protoslang/protos/issues/1902#issuecomment-8147033405)). Not implemented.

## 1. Decision

This applies to the compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos).

1. **Standard Library.** `std:` modules are compiled from their source, as the program is. Their directory is given when the compiler starts.
2. **Access to source.** The compiler receives a function that reads the text of one exact file. It resolves specifiers itself and does not access files.
3. **Importing module.** `import` resolves from the module where the call is written, also when `import` is passed as a value.
4. **Private pieces.** Some modules receive a hidden slot from production Protos before they run. The compiler defines its own version of each one that it needs. The first is `_textRangeFacility`, for `std:text`.

The first version covers `std:` modules, and relative `./` and `../` files inside the same owner. `self:`, `dep:`, `ffi:`, `import.resolve` and references signal an `Error`.

Identity, cache, cycles, partial instances and failures follow `spec/semantics/MODULES.md` and are not part of this decision.

## 2. Reasons

- Host modules have host objects. Using them would need a translation of every value and Closure in both directions, with its identity.
- With one function to read source, a program does not get access to files because the compiler has it, and tests can keep sources in memory.
- `import` stays one object for all modules, as part of the shared prelude.

## 3. Invariant check (GITHUB021)

| Invariant | Result |
|---|---|
| PLAT091: own object model, with host Numbers, Strings, Booleans and `null` | Preserved. Bytes are guest objects that keep host Bytes inside, as Arrays do |
| Owner direction of 2026-12-28: the backend is Protos, and the design is kept simple | Preserved |
| Owner direction of 2026-12-28: no dependency on a checkout of `protoslang/protos` next to the repository | Preserved: the directory is given at the start, and the installed distribution contains it |
| `spec/` in `protoslang/protos` is the only language authority | Preserved. The reading in point 3 of the decision is not stated there and needs its own Issue |

## 4. Alternatives

- **Keep a copy of the modules in the repository.** Viable. The copy would age and duplicate more than 7000 lines.
- **Import the host modules.** Rejected for the translation of objects.
- **Let the compiler read files.** Viable, but every use of the compiler would need `hostPaths`.
- **A different `import` in each module.** Rejected: programs could see that it is not the same object.

The packet has the prior art and the scores. Its sources were documentation, source fragments and search summaries. Espresso, Sulong and SimpleLanguage were not surveyed.

## 5. Consequences and limits

- A program compiles the library modules that it imports on every run. The parser and what it needs are 25 files and about 7000 lines. The time has not been measured.
- A function that only reads text cannot detect every path that differs in case or escapes through links, which the specification rejects.

Deferred: `self:`, `dep:` and `ffi:`; `import.resolve` and references; Actors; stored compilation; modules that need other private pieces.
