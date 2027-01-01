# Fluid Juicy SF2 v1.0.0 · release review

**Decision on 2027-01-01: hold publication.** This review covers the product
at master `6a842ebbd77db43b892cf832c434f17af338e192`. The updated manuals and
staging tool require a fresh package set. Do not tag earlier preview downloads.

## Evidence

- The active rule targets the default branch. It blocks deletion and force pushes,
  has no bypass actors and requires a PR with current Apple Silicon, macOS Intel
  and Windows x64 checks. No independent review approval is required.
- The [Apple Silicon](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/52548362482)
  and [Intel and Windows](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/52548362532)
  PR #44 packages recorded temporary merge commit
  `a96d158f1e8ecc26329d1f6f10648820953f3527`. All 1,709 project files from the
  arm64 export matched the master Git blobs. Rebuilt standalone, VST3 and tests
  on Apple Silicon from that export without a Git checkout. All nine CTest cases
  passed. The two macOS logs confirmed installation and reinstallation. The
  Windows log confirmed installation, byte checks, reinstallation and removal.
- A local minimal VST3 host loaded the arm64 ZIP module, enabled audio and event
  buses and sent notes on all 16 channels. A second instance restored saved
  component state. Both produced finite, audible stereo output at 44.1 and
  48 kHz respectively with generated SF2 and SF3 files and three real SF2 banks.
  A second pass sent one channel at a time for both synthetic formats.
  All 64 combinations (16 channels × 2 formats × 2 rates) produced finite
  nonzero output. REAPER send isolation and project recall remain unverified.
- Reviewed the processor's state import, MIDI dispatch, engine handoff, output
  meter and mixer against processor tests. The saved file reference can contain
  a local path and bookmark. No sample audio is saved in project state.
- The two macOS source manifests matched. All 5,011 differing Windows file
  entries matched after CRLF normalization. Keep each original archive intact.
- Both nine-page manuals were rendered and visually inspected. The browser,
  omni and mixer images come from the compiled editor with a synthetic preset.
  The previous packages contained installation-only PDFs. A staging rehearsal
  rejected those packages and left no output directory. With the original
  matching documentation, all 11 staged file hashes verified. The Windows
  project license also required CRLF normalization for text comparison.

## Package rehearsal

The [master Intel and Windows run](https://github.com/RobCZart82/Fluid-Juicy-SF2/actions/runs/53119843357)
passed. For these two downloads, local verification confirmed the master
revision, dependency pins, source manifest, platform, version and checksums.
These hashes identify earlier test installers with the old guides.

| Target | Installer SHA-256 |
| --- | --- |
| macOS Intel | `937cd2eaad470ecedbf11c345c168e014a950578bc1a2af99f2ea0f905416c09` |
| Windows x64 | `ac7c3021f5fdf4eb34198d1e8551e3ca357997b3164598b40fdc89861b5ebc74` |

A separate local arm64 packaging smoke test paired the PR #44 binaries with
the new manuals. The expanded PKG matched the input bundles and both PDFs,
and both ad-hoc signatures verified. This temporary package was never installed
or designated for release. All 28 Python tests passed on macOS.

## Audio results

Local processor audit at 44.1 kHz, 64 samples, default Output, 16 simultaneous
parts. Counts measure audible slots, not instrument identity or GM2 compliance.

| Bank | GM | Drum keys | State recall | Peak dBFS | Samples over unity |
| --- | ---: | ---: | --- | ---: | ---: |
| TyRoland Fixedup10 | 128 | 47 | Pass | −8.5 | 0 |
| Live HQ Natural GM V3.0 | 128 | 47 | Pass | −4.4 | 0 |
| Timbres of Heaven 4.00(G) | 128 | 47 | Pass | +9.2 | 35,247 |

The third bank exceeded full scale. Lower Output by at least 10.2 dB from
−12 dB for 1 dB of headroom in this specific scene. Recheck other material.
No automatic gain changes were applied to existing sessions.

## Before a stable tag

1. Build on a single final master commit containing the reviewed manuals.
   Check the [review folder](INSTALLER_PREVIEW.md#local-review-folder), record
   both run URLs, commit, OS and installer hashes. Rebuild the exported source.
2. On Apple Silicon verify standalone launch and REAPER scan, 16 independent
   sends, drum routing, live part switching, automation, offline tails, bank
   relocation, save, quit and reopen. Repeat the old 3.1.1 migration on a copy.
   Check the minimum 600 × 370 editor and scaled displays.
3. Record clean Windows 10 x64 runtime and host results. Confirm Intel macOS
   host behavior and the oldest OS actually supported. Hosted installs do not
   exercise these user workflows. Document remaining limits before approval.
4. Review the project and dependency notices including JUCE, FluidSynth and
   the 45 inherited binary library files under archives. The supported build
   does not use them, but the source exports still include them.
5. Verify the final downloads and release text. Obtain explicit publication
   approval before tagging or publishing. No signing account is assumed.

## Follow-up · REAPER 7.86 on Apple Silicon

The local macOS 26.7.5 arm64 build at `f53e66f` passed 9 CTest cases,
28 Python tests, source verification and expanded PKG checks. The standalone
opened and toggled between Legacy omni and 16-part mode. The Mixer controls
were available only in 16-part mode.

REAPER used an isolated profile, one VST3 and 16 MIDI-only sends. The copied
bundle had a distinct filename so the installed 3.1.1 preview could remain
in place. The inner executable matched the local packaged binary (SHA-256
`eb173cb7d57a0e077351f8312e773d3bca659cde00ff7b5fdae3771ee0fc155f`).

- After project save and reopen the expected 440/880 Hz fixture assignments
  rendered on all 16 channels at both 44.1 and 48 kHz. Channel 10 used the
  synthetic drum preset. Alternating CC7 and CC11 values silenced only the
  targeted parts. CC10 alternated the dominant output channel as expected.
- A project saved with the installed 3.1.1 preview was copied with just the
  VST3 filename and render destination changed. The 16-second, 24-bit stereo
  PCM at 44.1 kHz matched exactly across versions. This covers a controlled
  project copy. In-place installer migration is still open.
- TyRoland Fixedup10 and Live HQ Natural V3.0 each rendered all 16 successive
  note windows including a drum hit. An independent build from the same
  source tree at temporary merge commit `44e9999` matched all seven synthetic
  renders. One pair of real-bank renders varied slightly (left-channel
  correlations 0.99982 and 0.99966). The next repeat matched both original
  PCM streams exactly. The cause of the variation remains open.
- With two copies available REAPER initially resolved the installed preview
  after a rescan. Reopening and checking the loaded path confirmed the test
  version before rendering. Keep only one copy in normal scan paths.

The three-platform rehearsal used local arm64 and hosted Intel/Windows
artifacts at `44e9999`. All 11 staged checksums verified. Repeat on the final
master build. Live performance, full installer replacement, long sessions,
minimum OS and non-Apple-Silicon host acceptance remain outstanding.

## Distribution review following 9a0260e

Hold the previous candidate. Its source archives include 45 unused historical
libraries and its installers omit the separate dependency notices. Rebuild all
three targets. Git archive now omits /archives while preserving the checkout.
This change does not address distribution of historical files in Git history.

Check THIRD-PARTY.txt and THIRD-PARTY.zip alongside LICENSE.txt in the Windows
application folder and /Library/Application Support/Fluid Juicy SF2 on Mac.
The ZIP collects upstream texts from the corresponding source tarball,
including JUCE's SPDX inventory. It is an inventory of available notices,
not a claim that every optional library was linked. Review any embedded
header-only notices and installer runtime terms before publication.

Keep each matching source archive beside its installer at the same download
location, with clear links and no extra charge. Verify a modified LGPL library
can be rebuilt and relinked in a separate development tree. The release build
checks exact hashes and is not itself a modified-library workflow.
