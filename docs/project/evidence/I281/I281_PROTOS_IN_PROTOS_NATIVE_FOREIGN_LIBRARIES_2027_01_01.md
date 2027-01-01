# I281 — Native libraries and the terminal in native code

Historical, non-normative evidence for [I281 #2078](https://github.com/protoslang/protos/issues/2078). Programs of `protos-llvm` call the C libraries that the user authorizes, so `std:ffi`, `std:terminal/screen`, `std:clipboard`, `std:sqlite` and `std:llvm` work.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I280) | [`43cce7a`](https://github.com/protoslang/protos-in-protos/commit/43cce7a) |
| Native libraries | [`428e960b45259c1b30038327f8fe301b0e4cd45d`](https://github.com/protoslang/protos-in-protos/commit/428e960b45259c1b30038327f8fe301b0e4cd45d) |
| README, Ctrl+C | [`10ac83a0a51201b679fc38a91c1f383a37787596`](https://github.com/protoslang/protos-in-protos/commit/10ac83a0a51201b679fc38a91c1f383a37787596) |

LLVM 23.1, Linux x86-64. The library, the conformance tests and the examples are those of `protoslang/protos` at `7d26f00cf`, whose program is also the reference.

## 2. Results

An agent ran these checks with the code of the first commit, before committing it. The second one only changes the README.

- Conformance as native code: **7854 passed**, 0 without support, 0 different, 0 files that do not load.
- `test`, `test-library`, `test-files`, `test-native`, `test-native-library`, `test-native-self` and `test-native-launcher` pass.
- **Terminal.** 27 examples and tutorials ran with `protos` and as native programs in a pseudoterminal of 24x80, with the same keys and a change to 30x100. All end with the status 0 and restore the terminal. 24 write the same octets. The two file choosers write the same after removing a notice of the command `protos`. `14-managed-caret` paints every 500 ms, so its octets depend on the time: its text and the place of its caret are the same after each key.
- **Clipboard.** The four programs of the repository of Protos for its scripted compositor pass with both. The three examples give the same with that compositor, with and without a text, and two of them also when it disconnects, lacks the extension or sends wrong data.
- **SQLite, `std:llvm` and `std:ffi`.** 25 examples and tutorials give the same output and status.
- **New native tests.** Every scalar; arguments in registers and on the stack; groups of 1 to 40 octets; unions; variadic calls; memory; released and expired values; a library without authorization, a missing one and a missing symbol; the order of release, also after an Error; and Actors that work while the program waits in C, also with one processor.
- **Programs without native libraries.** The LLVM IR is identical to that of the baseline for eight of the ten compared, which include the compiler. The other two compute names of modules. They grow 0.6 %, because such a name can be `ffi:name`. None of them links `libffi`.

## 3. Time to compile

`examples/terminal/desktop.protos`, alone on an AMD Ryzen 7 3700X, twice: 71.8 and 70.9 seconds. The compiler takes 11.5, `opt` 28.9, `llc` 31.0 and `cc` 0.1. Its IR has 76 MB, of which 73 MB were there before this Issue, and the executable 11.5 MB. A program that prints one line takes 3.1 seconds.

## 4. Design

[PLAT096](../../decisions/platform/PLAT096_NATIVE_BACKEND_FOREIGN_LIBRARIES_WITH_LIBFFI_RATIFIED_2027_01_01.md) decides it. Three optional files of the prelude, in Protos, have the names, the memory and the calls, and two of LLVM IR have what they need of the system and of `libffi`. The Issue has the precedent of each function in Crystal, Julia, LLVM or LuaJIT.

The executable is linked with `libm` too, so that code that LLVM generates finds its functions.

## 5. Decisions of the owner

On 2027-01-01:

- `FFI.allocate` works also without `--allow-library`.
- `--allow-library` is accepted before and after `run`.
- The changes of the specification and of the documents of Protos are in [I285 #2086](https://github.com/protoslang/protos/issues/2086).

## 6. Limits

- Not tried with a real Wayland compositor: `sway` is not in the machine, and the session of the owner was not used.
- Without any library, `import("ffi:name")` signals `unauthorized-library`, as the Issue asks, where `protos` signals an ordinary Error. So the case `provider-off` of `clipboard-denied.protos` fails.
- While a `Screen` is open, Ctrl+C ends the program with 1 and the terminal restored, by the handler of ncurses. `protos` ends with 130 and did not restore it.
- Each read of a function of a library answers another Closure.
- A signature that the executable of `protos` does not have works.

## 7. Specification and maintained documentation

- Updated: the README of `protos-in-protos`.
