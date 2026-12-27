# DIST035 — Protos v0.5.22 public JVM + Native prerelease verification (2026-12-27)

Formal owner: [DIST035 #1847](https://github.com/protoslang/protos/issues/1847).
Public release: [v0.5.22](https://github.com/protoslang/protos/releases/tag/v0.5.22). Preceding public release: v0.5.7.
This is a durable evidence snapshot, not live issue or scheduling authority.

## Exact selection and authorization

- Baseline: [b3017522c2e18113923f90f6007ebecdf65f4858](https://github.com/protoslang/protos/commit/b3017522c2e18113923f90f6007ebecdf65f4858), `0.5.22-SNAPSHOT`, the `merge_commit_sha` of [PR #1846](https://github.com/protoslang/protos/pull/1846).
- Candidate: [30b1962ebe3036132f4124c331e59b71af3bc73d](https://github.com/protoslang/protos/commit/30b1962ebe3036132f4124c331e59b71af3bc73d).
- Core specification `0.1.551`; JVM_PLUS_NATIVE.
- The maintainer decided to [wait for #1846](https://github.com/protoslang/protos/issues/1847#issuecomment-8120419475), [approved the release in advance and delegated its execution](https://github.com/protoslang/protos/issues/1847#issuecomment-8120459865) to Claude Code, and then [extended the delegation to the publication](https://github.com/protoslang/protos/issues/1847#issuecomment-8120475019).
- That approval preceded the exact candidate and manifest. Their [identities were recorded](https://github.com/protoslang/protos/issues/1847#issuecomment-8120780531) before publication; the maintainer did not approve them separately.

## Validation evidence

`tools/merge_metadata/evidence.py pr --pr 1846 --run-id 52110740179 --attempt 1` gave `FULL PASS`:

- FULL run [52108805509](https://github.com/protoslang/protos/actions/runs/52108805509), attempt 1; acceptance run [52110740179](https://github.com/protoslang/protos/actions/runs/52110740179), attempt 1.
- Validated commit `5958d4f225969da046672bf14df8abf3ee584e78`; finalized head `48e43ff9d458724f851192b68cfab28d2fb3914b`.
- Validated and integrated tree `33076c39531111913e690dfa7404335b9ff1ac56`.

The baseline had no pending changelog fragments. I023 #39 and B007 #220 were closed. No `family:BUG` issue was open when the baseline was selected. No product tests were run during preparation or publication, as release policy requires.

## Preparation

`dist/prepare_release.py`, run by Claude Code, gave `DIST005_RELEASE_PREPARATION: PASS`, `COMMON_CANDIDATE_IDENTITY=PASS` and `CANDIDATE_FINAL_STATUS=CLEAN`.

Separate inspection confirmed:

- a candidate whose only parent is the baseline and whose only change is the root `pom.xml` version;
- the candidate revision and `source_repository=https://github.com/protoslang/protos` in both archives;
- `LICENSE.TXT` in both archives identical to the candidate's, SHA-256 `ffb25561e15189525a3693f75b5ad1eedfd6feea0f2e7771410f00834c80b1bf`;
- GraalVM `25.6.5.1`, JDK `25.0.5.1`; Native for Linux x86_64 with declared glibc minimum `2.39`.

## Publication

GitHub Release ID `499550853`, published 2026-12-27T12:53:42Z, prerelease=true, draft=false. `dist/publish_release.py`, run by Claude Code, gave `DIST005_RELEASE_PUBLICATION: PASS`. Independent inspection of the GitHub API and the remote refs confirmed the tag at the candidate, the release body, and exactly these five assets:

| Asset | SHA-256 |
| --- | --- |
| protos-0.5.22-native-linux-x86_64.zip | b92b2eece9d60d812178c4976488e252845247958732f280da1fefde13d7593d |
| protos-0.5.22-native-linux-x86_64.zip.sha256 | 20353077bc1d76a601573ff184bd002ba990e675905538093aa108413afd7806 |
| protos-0.5.22-posix-jvm.zip | f253bc5747a80ed8d18fd3a06f815dae5c7a3b433d29faf339af62d9f532eaab |
| protos-0.5.22-posix-jvm.zip.sha256 | ad35eace5936c84409606440c9eaf01338bdef360efb8c0aba92d1d1a72c7449 |
| RELEASE_MANIFEST.txt | 493a43d122d1c7917835ff014d536da1dceabf8493881940dee17006bb097e6c |

Release notes SHA-256: `e79ee507cd108d460d632cb956fd44abf0b6929d43d0703bc9ed340d602b5c9f`.

## Installer

The baseline's `dist/install.sh` (SHA-256 `4e025df0531fc21f7c307261e88b09f54872a3bd0981ab70f9ec571a29a7c172`) was run without installing anything. Every command ended with exit status 0:

- `--inspect` selected `v0.5.22` at the exact candidate and Native ZIP digest;
- `--verify-download --tag v0.5.22` passed Native checksum, archive and layout verification;
- `--verify-download --portable --tag v0.5.22` passed the same verification for the Portable JVM ZIP.

## Limits

- No installation or execution of the published artifacts is claimed.
- The 0.4.387 notes listed that loop compilation of one large Markdown function failed with "code is too large". Whether it is resolved was not checked, and the 0.5.22 notes do not mention it.
- Standard Library documentation (D064) is not a release asset and was not included in this release.
- Announcements are not an artifact gate; their URLs are recorded in the issue when available.

## Durable coordinates

```text
WORK_ITEM=DIST035
PROTOS_BASELINE_REVISION=b3017522c2e18113923f90f6007ebecdf65f4858
PROTOS_REVISION=30b1962ebe3036132f4124c331e59b71af3bc73d
RELEASE_VERSION=0.5.22
RELEASE_MANIFEST_SHA256=493a43d122d1c7917835ff014d536da1dceabf8493881940dee17006bb097e6c
OWNER_PUBLICATION_AUTHORIZATION=ADVANCE_APPROVAL_AND_DELEGATION
PUBLIC_TAG_RELEASE_ASSET_METADATA=PASS_GITHUB_API
INSTALLER_VERIFICATION=PASS
D064_PUBLICATION=NOT_INCLUDED
```
