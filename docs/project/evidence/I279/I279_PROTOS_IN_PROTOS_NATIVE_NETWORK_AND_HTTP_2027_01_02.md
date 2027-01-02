# I279 — TCP, name resolution and HTTP in native code

Historical, non-normative evidence for [I279 #2074](https://github.com/protoslang/protos/issues/2074). Programs of `protos-llvm` have `network` and `resolver`, and `std:http` works over them.

## 1. Identity

| Part | Commit |
|---|---|
| protos-in-protos, baseline | [`31414d3964c0df0549e8da718b7b975a10ad4040`](https://github.com/protoslang/protos-in-protos/commit/31414d3964c0df0549e8da718b7b975a10ad4040) |
| protos-in-protos, this Issue | [`cea1c0a39063fc396fca3de18dee27531e4b7269`](https://github.com/protoslang/protos-in-protos/commit/cea1c0a39063fc396fca3de18dee27531e4b7269) |
| protos, library, conformance tests and examples | [`c76fb211e794b604e264c9c41191ca5203ca4493`](https://github.com/protoslang/protos/commit/c76fb211e794b604e264c9c41191ca5203ca4493) |

LLVM 23.1.7, Linux x86-64, 16 threads. When this record was written, the commits of protos-in-protos after `a973251` were local, until the owner pushes them. The command `protos` of the comparisons was the installed 0.5.62-SNAPSHOT+0741cfaf22b4.

## 2. Results

An agent ran these checks with the files of the commit. Only two sentences of the README changed after them.

- Conformance as native code: **7854 passed**, 0 without support, 0 different, 0 files that do not load.
- `test-native`, `test-native-library`, `test-native-self`, `test-native-launcher`, `test` (142), `test-library` and `test-files` pass.
- The 13 files of the Issue give the same output and status as `protos`, and finish as their text says: `http-get`, `http-minimal-response`, `http-router`, `tcp-abort`, `hostname-resolution`, `resolver-only`, `root-service-handler`, `root-service-host`, `NetworkTest`, `ResolverTest`, and the tutorials of `13-http`, which are compared from 01 to 05. The names were asked from the same machine.
- All of them end with 0, except the tutorial 03. It and `http-loopback-hosting` end with 1 with both commands, because they need an embedding that installs their module `app:`. The native test `Hosting` covers that path with a module of its own.
- The tests of `std:http` and `std:network` in the library of Protos pass as native programs, except `url-client-admission`, which needs TLS, and `tcp-abort`, which needs values that only the tests in Java give.
- New native tests cover partial reads and writes, closing each direction, `abort`, cancellation, errors, listeners given to Actors, many connections, lookups, HTTP exchanges and a host with Workers. An imported module and another Actor do not receive `network` or `resolver`. Those of sockets, exchanges, lookups and the host also run with one processor.
- The classes of characters for names agree with those of Perl for the 159866 assigned characters of Unicode 17.0.0.
- 400 connections with 25 exchanges each took 472 ms as a native program and 809 ms with `protos`, one run each.

## 3. Design

- The sockets, their state, the addresses, the cancellations, the lookups and what `std:http` receives are Protos, in optional files of the prelude. Only the programs that can use them have their code.
- The sockets do not block. An operation that cannot continue waits in the `poll` of the scheduler that I278 made, and the other Tasks run.
- The thread of the program does every operation of the network. The other domains send it theirs.
- `getaddrinfo` runs in a thread of its own, and the result returns to the scheduler.
- The new LLVM IR calls the system with a number and its words, starts the thread of a lookup, copies memory and frees the list. The [Issue](https://github.com/protoslang/protos/issues/2074#issuecomment-8306924116) has the precedent of each change in Zig, Crystal, Tokio, mio, socket2 or Rust.
- While there are ready Tasks, the scheduler looks at the open files once every 61 turns.

## 4. Limits of the implementation

The first two are those of `protos`.

- The writes of a connection that have not ended can have 1 MiB. Another one gives `IOCapacityExhausted`.
- At most 4 lookups run at once and 64 more wait. Another one fails with the kind `limit`.
- The program does not wait, when it ends, for what its connections still have to send.
- `std:http/url_client` needs TLS, also for the URLs that do not use it. TLS is out of the scope of the Issue.

## 5. Errors found on the way

- Streams were polled at each change of Task, so many connections were slow: 3994 ms instead of 472 ms in the measurement above.

No defect of the language or of its library was found.

## 6. Specification and maintained documentation

- Updated: the README of `protos-in-protos`.
- The specification does not change.
- Some guides, examples and tutorials of `protos` say that the command line does not grant Network, which is no longer true for `protos` either. That is [DOC036 #2100](https://github.com/protoslang/protos/issues/2100).
