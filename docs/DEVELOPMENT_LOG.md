# Development log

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
