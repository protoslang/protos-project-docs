# I238 — Imports in Protos in Protos, up to running its own source

Historical, non-normative evidence for [I238 #1903](https://github.com/protoslang/protos/issues/1903), which implements [PLAT092 #1902](https://github.com/protoslang/protos/issues/1902).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs its own source, and a program run by that inner compiler gives the same results as directly in Protos.

## 1. Identity

| Step | Revision |
|---|---|
| Relative files, and names of the Standard Library | [`b684fcce4694f365c036f7ba8f07348adce1dd00`](https://github.com/protoslang/protos-in-protos/commit/b684fcce4694f365c036f7ba8f07348adce1dd00) |
| `std:collections/array` and `std:text` from their source | [`1db6f416cc21c4b5668d8c087f659438bba2c5fd`](https://github.com/protoslang/protos-in-protos/commit/1db6f416cc21c4b5668d8c087f659438bba2c5fd) |
| Bytes, `Encoding.UTF8` and `std:source/parser` | [`bc9d29f61986fac3c3430a37d3611852a6c65a36`](https://github.com/protoslang/protos-in-protos/commit/bc9d29f61986fac3c3430a37d3611852a6c65a36) |
| The compiler runs its own source | [`4341d9df83b7bd036e8cf3450849220eec57573f`](https://github.com/protoslang/protos-in-protos/commit/4341d9df83b7bd036e8cf3450849220eec57573f) |

Host and Standard Library: Protos 0.5.27-SNAPSHOT+25dba78448ec, Native, Linux x86-64.

## 2. Validation

| Check | Result |
|---|---|
| `make test` | 51 passed, 0 failed |
| `make test-library`: one program with Arrays, Sets and text | passes directly and with the compiler |
| `make benchmark-parser`: trees of the 13 files of `src` (88 KB) | equal to those of the host parser |
| `make benchmark-self`: one program directly, with the compiler, and with the compiler run by itself | the same results |

The tests cover both kinds of module, shared instances, cycles, a failed module that is imported again, and a path that leaves its owner.

## 3. Times

One process each, without warming up, so they are an indication and not a benchmark.

| | Time |
|---|---:|
| Program of `make benchmark-self`, directly in Protos | 3 ms |
| The same, with the compiler | 32 ms |
| Load the compiler with itself | 4,360 ms |
| The same program, with the compiler run by itself | 1,213 ms |
| Load `std:source/parser` with the compiler | 1,378 ms |
| Parse the 13 files of `src` with it | 35.3 s |

## 4. Limits

- The program that the inner compiler runs has no imports, because a compiled program cannot read files.
- `self:`, `dep:` and `ffi:` imports are not supported, and `Encoding` has only `UTF8`.
- The specification, guides, tutorials and examples of Protos need no change: Protos itself did not change.
