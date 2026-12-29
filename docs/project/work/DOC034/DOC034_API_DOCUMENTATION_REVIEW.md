# DOC034 — Review of the Standard Library API documentation

Date: 2026-12-29

- Owning issue: [DOC034 #1863](https://github.com/protoslang/protos/issues/1863), open.
- Published result: [PR #1949](https://github.com/protoslang/protos/pull/1949), [main `9355c790`](https://github.com/protoslang/protos/commit/9355c790ef1fb0733557125d89eba62c97dc7ac0), 0.5.42-SNAPSHOT.
- CI: [FULL](https://github.com/protoslang/protos/actions/runs/52447782126) on `df0274b2` and [acceptance](https://github.com/protoslang/protos/actions/runs/52449973693) on `d55c1d5e`, both success.
- Local: the maintainer reported the extractor test and `make check-all` as passing.

Non-normative evidence. The specifications and public contracts remain authoritative.

## Result

The review covered 89 public modules and 505 public slots. All had documentation. The descriptions of 160 slots in 35 modules were completed; the other 54 modules already said enough. Only comment lines of the modules changed.

The API page shows parameters only for slots whose value is written as a Closure. Descriptions completed for re-exported or wrapped functions therefore give the signature in their text.

## Limits

- The figures come from a text scan of the `module.protos` files. The coverage report of the extractor has not been produced for this revision.
- The new documentation is not on the public page yet. That page still shows revision `14558fd9` of 2026-10-02.
- Descriptions judged sufficient were read, but not all of them were compared again with the code.

## Review by module

**Completed** gives the number of slots whose description was rewritten.

| Module | Slots | Result |
|---|---:|---|
| `std:auth/jwt` | 3 | Completed: 3 |
| `std:cli/command_line` | 5 | Completed: 5 |
| `std:clipboard` | 1 | Already sufficient |
| `std:collections/array` | 26 | Completed: 4 |
| `std:collections/identity_set` | 13 | Completed: 12 |
| `std:collections/range` | 2 | Already sufficient |
| `std:collections/set` | 13 | Completed: 12 |
| `std:crypto/hmac_sha256` | 2 | Completed: 2 |
| `std:crypto/password` | 5 | Completed: 5 |
| `std:crypto/sha256` | 1 | Completed: 1 |
| `std:csv/csv` | 5 | Completed: 1 |
| `std:datetime/date` | 3 | Already sufficient |
| `std:datetime/duration` | 6 | Already sufficient |
| `std:datetime/instant` | 6 | Already sufficient |
| `std:datetime/iso8601` | 10 | Already sufficient |
| `std:datetime/local_date_time` | 3 | Already sufficient |
| `std:datetime/offset` | 3 | Already sufficient |
| `std:datetime/offset_date_time` | 6 | Already sufficient |
| `std:datetime/period` | 7 | Already sufficient |
| `std:datetime/rfc3339` | 2 | Already sufficient |
| `std:datetime/time` | 3 | Already sufficient |
| `std:ffi` | 45 | Completed: 32 |
| `std:html` | 65 | Already sufficient |
| `std:http/client` | 2 | Completed: 1 |
| `std:http/host` | 2 | Completed: 1 |
| `std:http/router` | 1 | Completed: 1 |
| `std:http/server` | 2 | Completed: 1 |
| `std:http/url_client` | 1 | Completed: 1 |
| `std:i18n/catalog` | 1 | Already sufficient |
| `std:i18n/locale` | 1 | Already sufficient |
| `std:i18n/plural` | 3 | Already sufficient |
| `std:i18n/translator` | 1 | Already sufficient |
| `std:inspect` | 4 | Completed: 4 |
| `std:interop` | 4 | Already sufficient |
| `std:io/buffered_reader` | 1 | Completed: 1 |
| `std:io/buffered_writer` | 1 | Completed: 1 |
| `std:io/commands` | 4 | Already sufficient |
| `std:io/files` | 25 | Completed: 1; parameter names corrected in other slots |
| `std:io/host_files` | 5 | Already sufficient |
| `std:io/paths` | 8 | Already sufficient |
| `std:io/process_streams` | 3 | Already sufficient |
| `std:json/json` | 12 | Completed: 6 |
| `std:llvm` | 16 | Already sufficient |
| `std:logging/colored_formatter` | 1 | Already sufficient |
| `std:logging/json_formatter` | 1 | Already sufficient |
| `std:logging/level` | 6 | Already sufficient |
| `std:logging/log_event` | 2 | Already sufficient |
| `std:logging/logger` | 1 | Already sufficient |
| `std:logging/memory_sink` | 1 | Already sufficient |
| `std:logging/text_formatter` | 1 | Already sufficient |
| `std:logging/text_sink` | 1 | Already sufficient |
| `std:markdown` | 2 | Completed: 2 |
| `std:math/integer` | 5 | Completed: 5 |
| `std:math/linear_algebra` | 2 | Already sufficient |
| `std:math/math` | 1 | Already sufficient |
| `std:network/ip_addresses` | 5 | Completed: 2; module introduction corrected |
| `std:network/ip_endpoints` | 3 | Completed: 2 |
| `std:network/resolvers` | 2 | Completed: 2 |
| `std:observable` | 2 | Already sufficient |
| `std:regex/regex` | 4 | Already sufficient |
| `std:runtime` | 1 | Already sufficient |
| `std:semver/sem_ver` | 3 | Already sufficient |
| `std:source/highlight` | 1 | Already sufficient |
| `std:source/lexer` | 3 | Already sufficient |
| `std:source/parser` | 3 | Already sufficient |
| `std:sqlite` | 3 | Completed: 3 |
| `std:terminal/screen` | 2 | Already sufficient |
| `std:test/assertions` | 3 | Already sufficient |
| `std:test/test` | 1 | Already sufficient |
| `std:text/ansi` | 1 | Already sufficient |
| `std:text/base64` | 2 | Already sufficient |
| `std:text/base64url` | 2 | Completed: 2 |
| `std:text/color_mode` | 5 | Already sufficient |
| `std:text/graphemes` | 1 | Already sufficient |
| `std:text/latin1` | 6 | Completed: 6 |
| `std:text` | 13 | Already sufficient |
| `std:text/style` | 2 | Already sufficient |
| `std:text/styled_text` | 3 | Already sufficient |
| `std:text/utf16be` | 6 | Completed: 6 |
| `std:text/utf16le` | 6 | Completed: 6 |
| `std:text/utf8` | 6 | Completed: 6 |
| `std:tls/client` | 3 | Completed: 1 |
| `std:toml/toml` | 13 | Completed: 8 |
| `std:ui/editor` | 2 | Already sufficient |
| `std:ui` | 19 | Already sufficient |
| `std:ui/terminal` | 8 | Already sufficient |
| `std:uri/form` | 1 | Already sufficient |
| `std:uri` | 3 | Completed: 3 |
| `std:xml/xml` | 11 | Completed: 11 |

## Pending

1. Publish the API documentation of a clean revision that contains `9355c790`, and check its coverage report.
2. Correct the old API addresses of the website and select the new publication: [WEB028 #1954](https://github.com/protoslang/protos/issues/1954).
3. Decide when the publication must be repeated.
