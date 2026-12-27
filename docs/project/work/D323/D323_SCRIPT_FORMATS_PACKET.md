# D323 — JSON formats, Base64, URL parameters and file times: decision packet

Non-normative decision packet for [D323 #1833](https://github.com/protoslang/protos/issues/1833), prepared 2026-12-27 under GITHUB010/GITHUB021. **The owner approved candidate B on 2026-12-27**; see the [ratification record](../../decisions/language/D323_B_SCRIPT_FORMATS_RATIFIED_2026_12_27.md) for the exact contract. The rest of this packet keeps its wording from before the approval.

Source revisions: `protos` [`135534779`](https://github.com/protoslang/protos/commit/1355347794db3b24152e84f2792e874a9dcc6799), `protos-project-docs` `584324542`, ports on `origin/i230-legacy-execution-guard`. Findings come from reading source and specification. Nothing was built or run.

## 1. Decision

Which of the four operations of D323 should the Standard Library offer, and with which exact contract?

### Real use in the 33 ports

| Operation | Use found |
|---|---|
| JSON with sorted names | 18 calls in 9 files: 10 compact, 4 in one line with spaces, 4 indented. The I230 list says "one port"; the use is wider |
| Indented JSON | Those 4 calls. All 39 `indent=` arguments in the Python files of the repository are `2` |
| Standard Base64 | 2 programs: HTTP Basic credentials, and file contents for the GitHub API. Only encoding |
| URL parameters | 1 program, the registry client, with `service`, `scope` and `digest`. Only encoding |
| File times | 3 `cp --preserve=mode,timestamps` calls |

### The file times have almost no effect

- `build_portable` and `build_native` stamp **every** archive member with the time of the commit, in Python and in the ports. The preserved times reach only the unpacked directory.
- `build_ffm_provider` does use one: the time of its single service file goes into the JAR. The program can read that time with `Files.metadata` instead of copying it.
- I230 already keeps `cp` for whole trees and for many files at once, because one program is faster than one call for each file. The operation would not remove those calls.

## 2. Constraints and findings

- **`JSON.encode`** writes insertion order, keeps non-ASCII characters, and writes every control character as `\u00xx`. No text under `spec/` owns `std:json/json`; its contract is the module documentation and its tests.
- **D246-C:** `std:text/base64url` has exactly two operations and is not part of a general Base64 framework.
- **LIB008:** `std:uri` exports exactly `parse`, `format` and `resolve`. A query is text, not pairs. It defers the form convention to a separate facility.
- **D276, `FILESYSTEM.md` §20.5:** `setTimes` changes the open File by descriptor and "never by resolving its former pathname".
- **D280-P1** defers "portable descriptor timestamp mutation without proof". The default provider holds a `SeekableByteChannel`, which has no operation for times. So `Files.setTimes` **cannot** work there by its present contract; only an operation by Path could.
- **JDK 25** (`UnixFileAttributeViews`) sets times without following links through a descriptor. But the provider interface sets one attribute per call, a negative time that the system refuses silently becomes zero, and values outside 64-bit nanoseconds saturate. An operation by Path would need two changes and a check afterwards.

## 3. Prior art

| System | JSON | Base64 | URL parameters | Times |
|---|---|---|---|---|
| Python | `sort_keys`, `indent`, `separators`, `ensure_ascii`; sorts by code point | Separate functions; strict and canonical decoding are options | `urlencode` takes pairs; keeps `~`, encodes `*` | `copy2` keeps times and mode |
| Go | Maps always sorted, by bytes; `MarshalIndent` is separate | Separate encodings; `Strict` still ignores line breaks | `Values.Encode`, sorted by name | `Root.Chtimes` by path, with a documented race |
| Rust | `serde_json`: sorted by default, separate pretty printer with 2 spaces | Not in the standard library | Not in the standard library | `File::set_times`; by path only since 1.99 |
| Ruby | Not consulted | Not consulted | `encode_www_form` takes pairs; `%20` has another function | Not consulted |
| Elixir | Not consulted | `encode64` and `url_encode64` are separate; padding is an option | `encode_query`, with form or RFC 3986 rules | Not consulted |
| Node.js | Not consulted | Not consulted | WHATWG rules | `cp` has `preserveTimestamps`; `futimes`, `utimes`, `lutimes` |
| Standards | RFC 8785 sorts by UTF-16 code units and forbids whitespace | RFC 4648 §3.5 permits rejecting nonzero final bits | WHATWG form set: only ASCII letters, digits and `*-._` stay | — |

Sources, development branches read on 2026-12-27: [Python json](https://github.com/python/cpython/blob/main/Doc/library/json.rst), [base64](https://github.com/python/cpython/blob/main/Doc/library/base64.rst), [urllib](https://github.com/python/cpython/blob/main/Lib/urllib/parse.py), [shutil](https://github.com/python/cpython/blob/main/Lib/shutil.py); [Go json](https://github.com/golang/go/blob/master/src/encoding/json/encode.go), [url](https://github.com/golang/go/blob/master/src/net/url/url.go), [Root](https://github.com/golang/go/blob/master/src/os/root.go), [base64](https://pkg.go.dev/encoding/base64); [serde_json](https://github.com/serde-rs/json/blob/master/src/map.rs); [Rust fs](https://github.com/rust-lang/rust/blob/master/library/std/src/fs.rs); [Ruby URI](https://github.com/ruby/ruby/blob/master/lib/uri/common.rb); [Elixir URI](https://github.com/elixir-lang/elixir/blob/main/lib/elixir/lib/uri.ex), [Base](https://github.com/elixir-lang/elixir/blob/main/lib/elixir/lib/base.ex); [Node fs](https://github.com/nodejs/node/blob/main/doc/api/fs.md); [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785), [RFC 4648](https://www.rfc-editor.org/rfc/rfc4648), [WHATWG URL](https://url.spec.whatwg.org/).

**What it shows:** sorting and indentation are options of the encoder, Base64 alphabets are separate, and form encoding takes ordered pairs.

## 4. Candidates

- **A.** No change. Programs keep their own versions.
- **B. Recommended.** JSON options, `std:text/base64` and `std:uri/form`. File times stay deferred.
- **C.** B, plus `keepTimes: false` in `Files.copy` and `Files.copyTree`.
- **D.** Full parity with Python: also ASCII-only text, separators, short escapes, lenient Base64, decoding of parameters and `%20`.

Discarded without scoring:
- **`setTimes` in the default provider.** It would have to find the file again by its name, which its contract forbids.
- **Messages on Core values,** such as `bytes.base64()`. Every program would carry them.
- **Options on `std:text/base64url`, or a fourth operation in `std:uri`.** Both contradict closed decisions without need.

### Exact contract of B

**1. `JSON.encode(root, sortNames: false, indent: null) -> String`**

- With the defaults, the result is exactly the present one.
- `sortNames: true` writes the members of every object in Unicode scalar order of their names, the order of `Text.precedes`. Arrays keep their order. The tree does not change.
- `indent` is `null` or an Integer greater than zero: the number of spaces for each level. Each member or element goes on its own line, separated by U+000A, with `": "` after a name. An empty array or object is `[]` or `{}`. There is no line break at the end.
- The options change only order and whitespace. Strings, escapes and numbers are written as today, so non-ASCII characters are kept.
- Any other option value signals `Error`. Invalid or cyclic nodes signal `Error`, as today.
- The result is **not** a canonical form: `1` and `10e-1` are still written differently. The incremental writer does not change.

**2. New module `std:text/base64`, exactly two functions**

```text
Base64.encode(bytes) -> String
Base64.decode(text) -> Bytes
```

- The rules are those of `std:text/base64url`, with the RFC 4648 §4 alphabet (`+` and `/`) and required `=` padding.
- `decode` accepts only what `encode` writes. Whitespace, line breaks, `-`, `_`, missing or extra padding, and nonzero final bits signal `Error`.

**3. New module `std:uri/form`, exactly one function**

```text
Form.encode(parameters) -> String
```

- `parameters` is an Array of `[name, value]` Arrays of two Strings. Order and repeated names are kept. An empty Array answers `""`.
- It writes `name=value`, joined with `&`, by the WHATWG `application/x-www-form-urlencoded` rules over UTF-8: ASCII letters, digits and `*-._` stay, a space is `+`, and every other byte is `%` with two uppercase hexadecimal digits.
- Anything else signals `Error`; no value is converted to text. The result has no `?` and is a valid `query` for `std:uri`.

No function needs authority, a Clock or a chosen encoding.

```protos
JSON: import("std:json/json")
Base64: import("std:text/base64")
Form: import("std:uri/form")

report: JSON.encode(document, sortNames: true, indent: 2) + "\n"
credentials: "Basic " + Base64.encode(Encoding.UTF8.encode(name + ":" + token))
query: Form.encode([["service", "ghcr.io"], ["scope", "repository:a/b:pull"]])
// service=ghcr.io&scope=repository%3Aa%2Fb%3Apull
```

### Addition of C

`keepTimes: true` gives each new file or directory the access and modification times that its source had before the copy: files after their File is closed, directories after their descendants, and always before the final permissions. The provider changes the entry by Path without following links and then checks both times; any difference fails with `IOError`. There can be a moment with only one time changed. Both providers need Java.

## 5. Scores (1–5)

Confidence is high, except where marked M (medium).

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Correctness | 3 private copies, some partial | 5 one contract each | 4 two steps for times (M) | 3 many option combinations |
| Protos alignment | 3 unchanged | 5 small modules by subject | 4 changes D276 and D280 | 2 copies another library |
| Pay for what you need | 2 need unmet | 5 each part has a use | 3 times have almost none | 1 mostly unused |
| Grow as you need | 4 open | 5 additive | 5 additive | 3 options interact |
| Future options | 5 nothing fixed | 5 no closed surface touched | 4 fixes a copy policy | 3 fixes escape rules |
| Scalability | 3 quadratic helpers | 4 whole text in memory | 4 same | 4 same |
| Simplicity | 3 rules in each program | 4 two options, three functions | 3 a provider rule more | 1 many rules |
| Portability | 3 needs `cp` | 5 Protos source only | 3 depends on the system (M) | 4 mostly source |
| Runtime cost | 3 slow helpers | 4 sorting only if asked (M) | 4 same (M) | 3 more checks |
| Failure behavior | 3 differs by copy | 5 `Error` before any result | 3 times can be half changed | 3 lenient decoding hides errors |
| Reversibility | 5 nothing adopted | 4 additive | 3 harder to withdraw | 2 large surface |
| Evidence | 5 present code | 4 not run yet (M) | 3 no provider test | 3 other libraries |
| Total | 42 | **55** | 43 | 32 |

**Red flags:** D is overengineered. The times in C are close to it. A is underengineered for JSON. The total does not decide; the lack of a real use of the times does.

## 6. Incremental design

- **Smallest sufficient solution:** the JSON options, `Base64.encode` and `Form.encode`. `Base64.decode` goes beyond the measured use: it is included because the encoder alone cannot be checked by a round trip and the rules already exist. It can be removed from the approval without changing the rest.
- **`indent` as an Integer:** only `2` is used. A Boolean would be smaller, but another width would later need a second option.
- **If omitted today:** every part can be added later without changing a contract. The cost is private copies.
- **What must be rewritten later for file times:** nothing. `keepTimes` is an additive option, and `setTimes` keeps its meaning.
- **Complexity to regret:** a time operation in two providers, with a check for each system, that no present result needs.

| Left out | Present alternative |
|---|---|
| File times in the default mode | `cp`; `--filesystem-mode=reinforced`; read the time with `Files.metadata` |
| ASCII-only JSON and short escapes such as `\n` | A private function. The meaning of the JSON is the same |
| JSON in one line with spaces | Compact text |
| RFC 8785 | None. It needs another order and other number and escape rules |
| Decoding parameters, `%20`, path segments | Private function; seen only in scripts that stay in Python |
| Base64 with line breaks | Remove them first |

## 7. Stress and failure

- **Names outside the basic plane:** scalar order agrees with Python and Go, but not with RFC 8785. A digest shared with an RFC 8785 program would differ.
- **Byte parity of the ports:** B gives the bytes of Python only when the text is ASCII without control characters. A port that must keep exact bytes for other text still needs its function.
- **Deep or large trees:** the encoder is already recursive and builds the whole text. This does not change.
- **`~` in a parameter:** B writes `%7E`; Python and Go write `~`. Both decode to the same text.
- **Actors, Tasks, other systems:** no shared state and no effect on the host.
- **What would make us regret B?** A need for signed or shared digests of JSON. **Escape:** a separate canonical function, because B never promises a canonical form.

## 8. Invariant check (GITHUB021)

| Earlier decision | Result |
|---|---|
| D323: no ambient authority, Clock or default encoding | Preserved. Form encoding always uses UTF-8 because its standard fixes it |
| D323: present results of `JSON.encode`, `base64url` and `setTimes` | Preserved |
| D246-C: `base64url` | Preserved; separate module |
| LIB008: three operations and no query pairs in `std:uri` | Preserved; this is the separate facility that it foresaw |
| D276, D280, D321 on files | Preserved by B. **C would reopen** the exclusion of times in copies and the D280 deferral |

## 9. Consequences

- **Implementation:** one Issue, one branch, Protos source only for the three parts. No Java, no PLAT.
- **Startup:** `std:json/json` must not load other modules just to sort; many short scripts import it.
- **Specification:** a new text for Base64 next to `BASE64URL.md`. JSON and URI have no text under `spec/`, so their module documentation stays the contract, unless the owner wants to change that.
- **Also:** guides, one lesson or example, surface tests, and the library lists of the test tool and of `validation_impact.py`. `docs/guide/library/json.md` now says that there is no pretty printer.

**The two small corrections**
- `std:cli/command_line`: add a message to the `Error` of each invalid specification, and state the names in the guide. A long name is an ASCII letter followed by ASCII letters, digits or `-`; a short name is one ASCII letter or digit.
- `XDG_CACHE_HOME`: the warning comes from Truffle (`InternalResourceRoots`) and is avoided with the property `polyglot.engine.userResourceCache`. Changing the variable in `bin/protos` is **not** suitable, because the program would see another environment. This one needs a small Java change and its precedent check, so it can be a separate commit.

## 10. Limits of this research

- The behavior of `setTimes` in the default mode was confirmed by reading, not by a test. Windows and macOS were not checked.
- No Truffle precedent was looked for: B needs none, C and the cache warning would.
- The cells "Not consulted" are gaps. At least three systems were read for each operation.

## 11. Strongest argument against B

It leaves out one of the four requested operations, so a program that must keep the times of a file still starts `cp`, and someone will meet this limit again. B is still preferred: the only present effect is one timestamp that can be read directly, and adding the option later breaks nothing.

## Approval requested

Exact approval of **candidate B**: parts 1 to 3 of section 4, with file times deferred.
