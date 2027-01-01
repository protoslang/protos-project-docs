# I280 — HMAC, Argon2id, log events, regular expressions without case and packages in native code

Historical, non-normative evidence for [I280 #2075](https://github.com/protoslang/protos/issues/2075). Programs of `protos-llvm` have `std:crypto/hmac_sha256`, `std:crypto/password`, `std:logging` and the flag `i` of `std:regex/regex`, and the compiler accepts what it still rejected of the public examples of the Issue.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I277) | [`9fa930bf461999e25d8a50a3fcc33a991731cfa4`](https://github.com/protoslang/protos-in-protos/commit/9fa930bf461999e25d8a50a3fcc33a991731cfa4) |
| Log events, the flag `i`, `print` as a value, `module.protos`, unknown names and `self:` | [`2e54b3a09bf4c2b20813e9fe15f31704860570ba`](https://github.com/protoslang/protos-in-protos/commit/2e54b3a09bf4c2b20813e9fe15f31704860570ba) |
| `protos-llvm run <Entry>`, HMAC and Argon2id | [`43cce7ad50511e6abd109c0fd2ac53f28f12b8b0`](https://github.com/protoslang/protos-in-protos/commit/43cce7ad50511e6abd109c0fd2ac53f28f12b8b0) |

LLVM 23.1.7, Linux x86-64. The library, the conformance tests and the examples are those of `protoslang/protos` at `7d26f00cf9b975a98c89729a52d26b04374f66e0`. The reference program is Protos 0.5.62-SNAPSHOT. Commits of I278 and I283 are between the two of this Issue, and the results below include them.

## 2. Results

An agent ran these checks on the files that became `43cce7ad50511e6abd109c0fd2ac53f28f12b8b0`.

- Conformance as native code: **7854 passed**, 0 without support, 0 different, 0 files that do not load.
- `test-native`, `test-native-library`, `test-native-self`, `test-native-launcher`, `test`, `test-library`, `test-files` and `test-parser` pass. The launcher tests failed once, because the restricted `PATH` of the test had no `grep`. They passed after that fix, which changed only the test and the README.
- The public files of the Issue give the same standard output and status as `protos`:

| What was missing | Files |
|---|---|
| HMAC | `examples/crypto/hmac-sha256`, `examples/http/jwt-token-verification`, `tutorials/12-system-resources/03-hmac-sha256`, `tutorials/13-http/05-strict-jwt` |
| Argon2id | `examples/crypto/password-argon2id` |
| Log events | `examples/logging/console-log`, `tutorials/18-application-libraries/03-structured-logging` |
| A program in a `module.protos` | `Main` of `examples/modules/public-module-pricing` and of `tutorials/08-language-interactions/06-package-exports` |
| `print` as a value | `examples/modules/direct-file-import/main` |
| Regular expressions without case | `tutorials/18-application-libraries/02-regular-expressions` |

- The Issue counts two more files, which read slots of the Test Tool, and does not name them. All the public files that import `std:test` were compared instead. Those that need a foreign library, or the package around them, fail in both programs when they run alone, with different messages. All of them give the same standard output and status, except `examples/io/http-minimal-response` and `examples/io/tcp-abort`, which need the network of [I279 #2074](https://github.com/protoslang/protos/issues/2074).
- `CheckPrivate` of the two packages, which has to fail, fails in both programs.
- HMAC gives the values of RFC 4231 for the cases 1 to 4, 6 and 7. Case 5, a truncated tag, was only compared with `protos`.
- Argon2id gives the values of the test vectors of libargon2. Normalization and the errors of a wrong record were compared with `protos`. Its tests with Tasks also run with one processor.
- Filling the memory of Argon2id in Protos took between 4.6 and 4.8 s for each password, and about 295 MB. Other tests were running, so the numbers are approximate. With libargon2, a whole program that uses a password takes about 0.04 s.

## 3. Design

- Each facility is an optional file in Protos, and only the module of the library that owns it receives it. Programs that do not import that module do not have its code.
- HMAC and the normalization of passwords use private instances of `std:crypto/sha256` and `std:collections/array`. With the shared ones, a program could replace an operation and receive the key or the password.
- Argon2id runs in a thread of its own and wakes the program with an `eventfd`, so the other Tasks continue. The Issue has the precedents in Tokio and Mio.
- The executable is linked with libargon2 only when the program uses passwords.
- The flag `i` uses tables of simple case folding made from the files of Unicode 17.
- A name that nothing creates fails when the program reads it, and no longer stops the compilation.

## 4. Decisions of the owner

On 2027-01-01:

- Argon2id uses libargon2, a new dependency.
- HMAC is written in Protos, and imports `std:crypto/sha256` instead of copying it.
- `protos-llvm run <Entry>` runs a module of the package in the current directory. `package.toml` has to exist, and is not validated.

**HMAC and D244-C.** [D244-C](../../decisions/language/D244_HMAC_SHA256_PRIVATE_BACKEND_C_RATIFIED_2026_11_07.md) compared HMAC in Protos over `std:crypto/sha256` and did not choose it: it has many operations on the key, no credible assurance about timing, and a high cost for large messages. The owner chose it for the native programs knowing that `CRYPTO.md` is ambiguous, but this comparison was not shown to the owner then. [I286 #2087](https://github.com/protoslang/protos/issues/2087) asks for the answer.

## 5. Errors found on the way

- HMAC used the shared `std:crypto/sha256`, so a program could receive the key.
- The normalization of passwords had the same problem with `std:collections/array`.
- The modules of a package received `print`, which `protos run` does not give them.

Tests cover the three.

## 6. Limits

- At most 2 derivations of passwords run at once and 16 wait. Another one gives `capacity`.
- A check of a password that nothing waits for or cancels keeps the program alive until it ends.
- The Strings with a decoded password and the internal data of SHA-256 are not erased.
- HMAC with a message of 16 MiB, its limit, was not tested.
- `dep:` imports and the scripts of Unicode in regular expressions are without support.

## 7. Specification and maintained documentation

- Updated: the README of `protos-in-protos`.
- The guides, examples and tutorials describe `protos`, and do not mention `protos-llvm`, so they do not change.
- [I286 #2087](https://github.com/protoslang/protos/issues/2087) has the three questions for the specification: the limit of a password before normalization, HMAC written in Protos, and the contracts of `std:logging` and `std:regex`.
