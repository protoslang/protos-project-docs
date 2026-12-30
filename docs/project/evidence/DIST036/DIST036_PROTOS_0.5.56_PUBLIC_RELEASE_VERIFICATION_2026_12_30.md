# DIST036 — Protos v0.5.56 public JVM + Native prerelease verification (2026-12-30)

Formal owner: [DIST036 #2034](https://github.com/protoslang/protos/issues/2034).
Public release: [v0.5.56](https://github.com/protoslang/protos/releases/tag/v0.5.56). Preceding public release: v0.5.22.
This is a durable evidence snapshot, not live issue or scheduling authority.

## Exact selection and authorization

- Baseline: [b8912179449811ba41ebf31544ebbc52f0277554](https://github.com/protoslang/protos/commit/b8912179449811ba41ebf31544ebbc52f0277554), `0.5.56-SNAPSHOT`, the `merge_commit_sha` of [PR #2032](https://github.com/protoslang/protos/pull/2032) (I267), selected explicitly by the maintainer as the HEAD of `main`.
- Candidate: [bca9991c1edc2ab82554efde7da8bd2d5b965ddf](https://github.com/protoslang/protos/commit/bca9991c1edc2ab82554efde7da8bd2d5b965ddf).
- Core specification `0.1.562`; JVM_PLUS_NATIVE.
- The maintainer [approved the release-notes claims](https://github.com/protoslang/protos/issues/2034#issuecomment-8212944918) and [approved the exact candidate and manifest](https://github.com/protoslang/protos/issues/2034#issuecomment-8212944918) for publication, stating that the human runs the publication command. Selection and publication-authorization records: `DIST036_E4_SELECTION.txt` and `DIST036_PUBLICATION_AUTHORIZATION.txt` in this directory.

## Validation evidence

`tools/merge_metadata/evidence.py pr --pr 2032 --run-id 52694358738 --attempt 1` gave `FULL PASS`:

- FULL run [52692475116](https://github.com/protoslang/protos/actions/runs/52692475116), attempt 1; acceptance run [52694358738](https://github.com/protoslang/protos/actions/runs/52694358738), attempt 1.
- Validated commit `002217ef2da88024b35f539848bd2efc470bfc04`; finalized head `58bdcd8aa125b3219a5868a312314c2ec2e33d88`.
- Validated and integrated tree `26f4b4826f192ca40e3c1aa5073481f4b8a96a50`.

The baseline had no pending changelog fragments. I023 #39 and B007 #220 were closed. No `family:BUG` issue was open when the baseline was selected. No product tests were run during preparation or publication, as release policy requires.

## Preparation

`dist/prepare_release.py`, run by the maintainer with the DIST036 E4 selection record, gave `DIST005_RELEASE_PREPARATION: PASS`, `COMMON_CANDIDATE_IDENTITY=PASS` and `CANDIDATE_FINAL_STATUS=CLEAN`.

Separate read-only inspection confirmed:

- a candidate whose only parent is the baseline and whose only change is the root `pom.xml` version;
- the candidate revision and `source_repository=https://github.com/protoslang/protos` in both archives;
- `LICENSE.TXT` in both archives identical to the candidate's, SHA-256 `ffb25561e15189525a3693f75b5ad1eedfd6feea0f2e7771410f00834c80b1bf`;
- GraalVM `25.6.5.1`, JDK `25.0.5.1`; Native for Linux x86_64 with declared glibc minimum `2.39`, `-march=compatibility`.

## Publication

GitHub Release ID `503545278`, published 2026-12-30T06:58:23Z, prerelease=true, draft=false. `dist/publish_release.py`, run by the maintainer, gave `DIST005_RELEASE_PUBLICATION: PASS`. Independent inspection of the GitHub API and the remote refs confirmed the tag at the candidate, the release body, and exactly these five assets:

| Asset | SHA-256 |
| --- | --- |
| protos-0.5.56-native-linux-x86_64.zip | c579b3a7bd7cc3c92ffb72f3fcbc15d41197dfcd52581d19fa312e3e78243c9f |
| protos-0.5.56-native-linux-x86_64.zip.sha256 | dea25fc985aa91215d3b108a10abca912ffd1bfc7c1ed108640aed37a4370917 |
| protos-0.5.56-posix-jvm.zip | 720c96785b9ad98234b15c7d66667b33c9edbbe6a034a5b3b6a35e70c58b3fe3 |
| protos-0.5.56-posix-jvm.zip.sha256 | 00e8263d1bdae6b4f5af7f90c0bd958f29c539a60101c9fddf3cf8c52443d087 |
| RELEASE_MANIFEST.txt | bd4ac8da024d57ed4897afd387df2ad81adc5836f6ee9dc1d588099b3b19fe74 |

Release notes SHA-256: `8c249f59a2591f615fc37c22591f3ff8750e16c22f382c7d8461dad630b6be16`.

## Installer

The baseline's `dist/install.sh` (SHA-256 `4e025df0531fc21f7c307261e88b09f54872a3bd0981ab70f9ec571a29a7c172`) was run by the maintainer without installing anything:

- `--inspect --tag v0.5.56` selected `v0.5.56` at the exact candidate and Native ZIP digest, `INSPECTION=PASS`;
- `--verify-download --tag v0.5.56` passed Native checksum, archive and layout verification (`NATIVE_CHECKSUM_VERIFIED/NATIVE_ARCHIVE_VERIFIED/NATIVE_LAYOUT_VERIFIED=PASS`);
- `--verify-download --portable --tag v0.5.56` passed the same verification for the Portable JVM ZIP (`PORTABLE_CHECKSUM_VERIFIED/PORTABLE_ARCHIVE_VERIFIED/PORTABLE_LAYOUT_VERIFIED=PASS`).

## Limits

- No installation or execution of the published artifacts is claimed.
- The 0.4.387 notes listed that loop compilation of one large Markdown function failed with "code is too large". Whether it is resolved was not checked, and the 0.5.56 notes say so.
- Standard Library documentation (D064) is not a release asset and was not included in this release.
- Announcements are not an artifact gate; their URLs are recorded in the issue when available.

## Durable coordinates

```text
WORK_ITEM=DIST036
PROTOS_BASELINE_REVISION=b8912179449811ba41ebf31544ebbc52f0277554
PROTOS_REVISION=bca9991c1edc2ab82554efde7da8bd2d5b965ddf
RELEASE_VERSION=0.5.56
RELEASE_MANIFEST_SHA256=bd4ac8da024d57ed4897afd387df2ad81adc5836f6ee9dc1d588099b3b19fe74
OWNER_PUBLICATION_AUTHORIZATION=EXACT_CANDIDATE_APPROVAL_HUMAN_EXECUTION
PUBLIC_TAG_RELEASE_ASSET_METADATA=PASS_GITHUB_API
INSTALLER_VERIFICATION=PASS
D064_PUBLICATION=NOT_INCLUDED
```
