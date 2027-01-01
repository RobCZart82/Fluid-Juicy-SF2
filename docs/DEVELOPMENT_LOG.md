# Development log

## 2027-01-01 · Host verification and runner availability

Recorded the [REAPER test results](RELEASE_AUDIT_1.0.0.md#follow-up--reaper-786-on-apple-silicon)
and a three-platform staging rehearsal. The macOS 26 hosted arm64 jobs failed
to acquire a runner on three attempts. Switched the native job to macOS 15
with the same arm64 assertion, processor, source, packaging and install checks.
The Intel job stays on macos-15-intel.

## 2027-01-01 · Stable release review

[Audit and remaining checks](RELEASE_AUDIT_1.0.0.md) · [Draft notes](RELEASE_NOTES_1.0.0.md)

Rebuilt from the exported sources, tested the packaged VST3 and rechecked three
real banks. Expanded both installation PDFs into illustrated manuals and added
a local review stage that rejects older manuals. Publication remains on hold.

## 2027-01-01 · Candidate verification

Added a [three-platform check](INSTALLER_PREVIEW.md#verify-a-three-platform-candidate).
Validated the tool on the previous PR artifacts at temporary merge commit
`a96d158f1e8ecc26329d1f6f10648820953f3527`. Started separate master runs for
`6a842ebbd77db43b892cf832c434f17af338e192` on
[Apple Silicon](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/53119840624)
and [Intel and Windows](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/53119843357).
Host acceptance and publication remain open.

## 2026-12-29 · Local bank diagnostics

Added [SF2/SF3 inventory, playback comparison and 16-channel timing](../tools/README.md).
The tools use external banks or generated fixtures. No bank audio is included.

## 2026-12-25 · Windows version checks

Added [binary version checks](INSTALLER_PREVIEW.md#windows-unsigned-preview-exe)
at both packaging stages. Regression tests simulate stale, missing and incorrect
revision fields. Real PE resource reads require Windows CI. Also isolated the
source export test fixture so discovery and direct execution use the same pins.

## 2026-12-24 · v1.0.0 readiness review

Reviewed master `a975137` against the desktop workflows, packaging scripts,
Inno Setup definition and user documentation. This was a targeted review.
No new host session or clean-machine test was performed.

- PRs #36–38 added package verification and installation checks. PRs #39–41
  moved to 1.0.0 and tightened build and installer version checks.
  The last PR at `3d38d36` passed on [arm64](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/47342127853)
  and [Intel and Windows](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/47342127861).
- Corrected the README, installer notes and both installation guides. They
  described the EXE as future work or omitted the hosted installation tests.
- Open verification gap. The Windows builder compares the ZIP build record
  with the source version. Installed binary hashes establish byte equality.
  Neither check independently reads the EXE and VST3 PE version resources.
  Inspect both on Windows and add a negative test with mismatched metadata.
- Main release risk. Same-version reinstalls do not cover the numerical
  downgrade from preview 3.1.1. The earlier Apple Silicon user smoke test
  lacks an artifact hash. A working note with 16 routes does not establish
  channel isolation or project recall.

Follow the [ordered plan](DEVELOPMENT_PLAN.md) and record results below.
Keep [earlier reliability findings](BUG_LEDGER.md) as historical evidence.

| Candidate commit / run / installer SHA-256 | OS / CPU / REAPER | Bank / project | Scenario | Expected vs observed | Result / issue |
| --- | --- | --- | --- | --- | --- |
| Unassigned | macOS arm64 | TyRoland Fixedup10 | 16-part save and reopen | Same routing, programs and mix after restart | Pending |

### 1.0.0 distribution review after PR #46

- Removed historical builds from source exports without changing the Git checkout.
- Added upstream notices to both installer formats, byte comparisons during
  candidate review and instructions for relinking modified LGPL libraries.
- Supersede the 9a0260e installer set. Repeat all platform checks before tagging.
