# DIST034 — Protos v0.5.7 public JVM + Native prerelease verification (2026-12-27)

Formal owner: [DIST034 #1810](https://github.com/protoslang/protos/issues/1810).
Public release: [v0.5.7](https://github.com/protoslang/protos/releases/tag/v0.5.7). Preceding public release: v0.4.387.
This is a durable evidence snapshot, not live issue or scheduling authority.

## Exact selection and authorization

- Baseline: [c11b96c871e1853044f4d70c99f474387f17ef97](https://github.com/protoslang/protos/commit/c11b96c871e1853044f4d70c99f474387f17ef97), `0.5.7-SNAPSHOT`, the `merge_commit_sha` of [PR #1808](https://github.com/protoslang/protos/pull/1808).
- Candidate: [f112e311ae55a5a2cc15c7c8e750e7dade773b72](https://github.com/protoslang/protos/commit/f112e311ae55a5a2cc15c7c8e750e7dade773b72).
- Core specification `0.1.548`; JVM_PLUS_NATIVE.
- The maintainer selected the [baseline](https://github.com/protoslang/protos/issues/1810#issuecomment-8109708539) and, separately, explicitly authorized the [exact publication](https://github.com/protoslang/protos/issues/1810#issuecomment-8109815320) of the candidate and manifest.

## Validation evidence

The log of the maintainer's `tools/merge_metadata/evidence.py pr --pr 1808 --run-id 51998243140 --attempt 1` run records `FULL PASS`:

- FULL run [51996309017](https://github.com/protoslang/protos/actions/runs/51996309017), attempt 1; acceptance run [51998243140](https://github.com/protoslang/protos/actions/runs/51998243140), attempt 1.
- Validated commit `1fd7b42f590698af9d7f1973624b7e85d03fd2dc`; finalized head `5645cb6727bbb967d76f38116e029f194f447ab2`.
- Validated and integrated tree `cc1a28229938764d7a7a7dd72697c3d33950d4e7`.

The baseline had no pending changelog fragments. I023 #39 and B007 #220 were closed. No `family:BUG` issue was open when the baseline was selected. No product tests were run during preparation or publication, as release policy requires.

## Preparation

The log of the maintainer's `dist/prepare_release.py` run records `DIST005_RELEASE_PREPARATION: PASS`, `COMMON_CANDIDATE_IDENTITY=PASS` and `CANDIDATE_FINAL_STATUS=CLEAN`.

Separate read-only inspection confirmed:

- a candidate whose only parent is the baseline and whose only change is the root `pom.xml` version;
- the candidate revision and `source_repository=https://github.com/protoslang/protos` in both archives;
- `LICENSE.TXT` in both archives identical to the candidate's, SHA-256 `ffb25561e15189525a3693f75b5ad1eedfd6feea0f2e7771410f00834c80b1bf`;
- GraalVM `25.6.5.1`, JDK `25.0.5.1`; Native for Linux x86_64 with declared glibc minimum `2.39`.

## Publication

GitHub Release ID `499095886`, published 2026-12-27T02:29:22Z, prerelease=true, draft=false. The log of the maintainer's `dist/publish_release.py` run records `DIST005_RELEASE_PUBLICATION: PASS`. Independent GitHub API inspection confirmed the tag at the candidate, the release body, and exactly these five assets:

| Asset | SHA-256 |
| --- | --- |
| protos-0.5.7-native-linux-x86_64.zip | 8035ef8371427a6046e8f330547ab3148a065b399f4d472413ed42ac6e64ab34 |
| protos-0.5.7-native-linux-x86_64.zip.sha256 | 141d68e14cd6c52002cd459b71dc5e06720582032821d9e4e44291285aeb0ebb |
| protos-0.5.7-posix-jvm.zip | bc39a6877cb74a9e44f5156d85b9df060eb14883a69eea7b0d857432570eae19 |
| protos-0.5.7-posix-jvm.zip.sha256 | f0dfad2cf9d9902431642988de797ad322795fd03917ef1a783d09174def4294 |
| RELEASE_MANIFEST.txt | 9d7e58b5d98d0862bbe70d681d2ca8599258d9773bc4cf47a71993c24778212a |

Release notes SHA-256: `7e7298b48d9e2e8807741cc24b28653a65cb30cb87b8dc4b38aaf605f48daecc`. The API inspection compared metadata digests and did not repeat the downloads.

## Installer

The maintainer ran the baseline's `dist/install.sh` (SHA-256 `4e025df0531fc21f7c307261e88b09f54872a3bd0981ab70f9ec571a29a7c172`) without installing anything. The log records exit status 0 for every command:

- `--inspect` selected `v0.5.7` at the exact candidate and Native ZIP digest;
- `--verify-download --tag v0.5.7` passed Native checksum, archive and layout verification;
- `--verify-download --portable --tag v0.5.7` passed the same verification for the Portable JVM ZIP.

## Limits

- No installation or execution of the published artifacts is claimed.
- The 0.4.387 notes listed that loop compilation of one large Markdown function failed with "code is too large". The 0.5.7 notes omit it, and whether it is resolved was not checked.
- Standard Library documentation (D064) is not a release asset and was not included in this release.
- Announcements are not an artifact gate; their URLs are recorded in the issue when available.

## Durable coordinates

```text
WORK_ITEM=DIST034
PROTOS_BASELINE_REVISION=c11b96c871e1853044f4d70c99f474387f17ef97
PROTOS_REVISION=f112e311ae55a5a2cc15c7c8e750e7dade773b72
RELEASE_VERSION=0.5.7
RELEASE_MANIFEST_SHA256=9d7e58b5d98d0862bbe70d681d2ca8599258d9773bc4cf47a71993c24778212a
OWNER_EXACT_PUBLICATION_AUTHORIZATION=PASS
PUBLIC_TAG_RELEASE_ASSET_METADATA=PASS_GITHUB_API
INSTALLER_VERIFICATION=PASS_LOGGED
D064_PUBLICATION=NOT_INCLUDED
```
