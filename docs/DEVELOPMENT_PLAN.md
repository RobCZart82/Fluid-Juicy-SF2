# Development gates

## v1.0.0 release order

See the [release review](RELEASE_AUDIT_1.0.0.md) for verified results and open checks.

[Development log and evidence](DEVELOPMENT_LOG.md) · [Bug ledger](BUG_LEDGER.md)

1. **Verify one candidate.** Check Windows EXE and VST3 version resources
   against the build record. Build all three unsigned installers from one
   revision. Run the [candidate check](INSTALLER_PREVIEW.md#verify-a-three-platform-candidate)
   and record the actual build SHA, workflow links and installer hashes.
   Keep the corresponding sources, notices and checksums with each artifact.
2. **Start in REAPER on Apple Silicon.** Back up a 3.1.1 project and follow
   the [manual transition](INSTALLER_PREVIEW.md#transition-from-the-inherited-311-preview).
   Confirm a single scanned instrument, standalone launch and Legacy omni recall.
   In a new project route tracks 2–17 to channels 1–16 on track 1. Change
   one part's program, volume, pan and expression and check the other parts
   remain unchanged. Check drums on channel 10. Save, quit, reopen and compare.
   Repeat with TyRoland Fixedup10 and Live HQ Natural V3.0.
3. **Repeat on Intel macOS and clean Windows 10 x64.** Include minimum OS
   checks, missing runtime behavior and duplicate plug-in detection. Record
   unavailable hardware as untested. Hosted installation checks alone cannot
   establish DAW compatibility.
4. **Stress the candidate.** Test SF3, moved and corrupt banks, switching
   during sustained notes, multiple instances, sample-rate changes, offline
   tails and [headroom](REAL_BANK_ACCEPTANCE.md). Check 600 × 370 and scaled
   displays. Fix reproducible failures and rerun affected cases on the new build.
5. **Prepare publication.** Verify packaged English and Hungarian PDF manuals
   with color screenshots, matching contents, headings kept with their text,
   unsigned installation, omni and 16-part routing. Recheck final packages,
   source rebuilds and licenses. Publish only after explicit approval.

Developer signing and notarization are future options. Full GM2/GS conformance
is deferred beyond v1.0.0. The sections below retain design and test history.

## SoundFont drop folders

The first chooser implementation discovers `.sf2` and `.sf3` files, with case-insensitive
extensions. The plugin and installer will ship without SoundFont banks.

| Scope | Windows 10 and 11 | macOS |
| --- | --- | --- |
| Current user | `<Documents>\SoundFonts\` | `~/Library/Audio/Sounds/Banks/` |
| Shared on this machine | `%ProgramData%\Fluid Juicy SF2\SoundFonts\` | `/Library/Audio/Sounds/Banks/` |

On Windows, resolve Documents and ProgramData using the OS known folders.
Documents can be redirected, including to OneDrive. The ProgramData subfolder
is specific to Fluid Juicy SF2. Apple documents the macOS locations for
DLSMusicDevice. Discovery in other software depends on that software.
[Windows known folders](https://learn.microsoft.com/windows/win32/shell/knownfolderid) ·
[Apple DLSMusicDevice](https://developer.apple.com/library/archive/documentation/MusicAudio/Conceptual/CoreAudioOverview/SystemAudioUnits/SystemAudioUnits.html)

### Discovery and loading

- Scan the configured folders in the background when the SoundFont chooser
  opens. Provide a Refresh action for banks copied in while it is open.
- List readable files without loading their sample data. Show the path when
  filenames collide. Load a bank only when selected or when recalling a project.
- Keep Browse and drag-and-drop available for any accessible location. Allow
  users to add and remember their own library folders.
- Handle missing and unreadable folders gracefully. The plugin must be able to
  read accessible shared folders without elevation. Folder creation is explicit.
- Keep scanning and loading off the real-time audio thread. Define traversal
  limits and symlink handling before implementation.
- Give the saved SoundFont reference priority during project recall. If it has
  moved, offer relocation. Report load failures and preserve the working bank.

### Acceptance and user manual

On Windows and macOS, verify both default folders, custom folders, case-insensitive
SF2/SF3 discovery, duplicate filenames, missing folders, permissions, Refresh,
project recall and moved-bank recovery in REAPER. Confirm that discovery does
not interrupt audio playback.

Document where to copy files, how to open and refresh the chooser, and how to
relocate a missing bank. Explain that SoundFonts stay external to projects.
Publish the user instructions when the feature is available.


### Chooser implementation and remaining gates

The Banks button next to the file picker scans the two default folders and
remembered custom folders on a background worker whenever it opens. Refresh rescans them. Selecting an entry
uses the existing background SoundFont loader and failed-load recovery.
The menu includes each file's parent path to distinguish duplicate filenames.
An unopened library never changes the saved bank or triggers a scan on recall.

The chooser scans only the immediate files in the configured folders. It
skips symbolic links and inaccessible files, accepts case-insensitive SF2/SF3
extensions, and stops at 10,000 directory entries or 256 results. It reports
a reached limit and leaves Browse available for other banks. It creates no
folders and bundles no banks. Editor destruction invalidates the scan generation and releases its callback
without joining the processor-owned worker. Refresh queues only the newest
request. A filesystem operation already in progress can delay that new request
and full processor teardown, which still joins the worker before module unload.

Use Add folder to choose up to 16 additional folders. Remove folder forgets a
remembered location and leaves its bank files intact. The folder list is a
per-user preference shared by instances using the same settings location.
Folder changes reread the latest file under an interprocess lock and replace
it through a temporary file. Reads and edits run on the library worker. Lock
acquisition checks cancellation every 5 ms and returns a busy error after 250 ms,
leaving the saved file intact. Invalid settings are reported and preserved.
Cancellation cannot interrupt an OS filesystem call already in progress.

Settings are stored at the OS user application-data location:
- Windows: %APPDATA%/Fluid Juicy SF2/SoundFontFolders.xml
- macOS: ~/Library/Application Support/Fluid Juicy SF2/SoundFontFolders.xml

A sandboxed host can isolate the settings location. On macOS, Add folder saves
a read-only security-scoped bookmark from the native folder chooser. Scans retain
resolved scopes through menu selection so a selected bank can obtain its own
file bookmark. If access expires, select the folder again with Add folder.
Browse is available when folder access cannot be saved.

Native Windows build and both CTest suites passed locally, including persistence,
duplicate-folder updates, concurrent edits, removal without deleting files,
corrupt-settings preservation and invalid bookmark-size rejection.
Windows reparse-tag checks distinguish redirected links from OneDrive placeholders.
macOS bookmark restart/permission acceptance, OneDrive-only files and manual REAPER/large-bank tests
remain separate from compilation and automated directory tests.

### Missing-bank relocation

The editor now gives an unavailable project bank a persistent status row and a
Locate action. The native chooser selects a replacement explicitly; cancellation
leaves state untouched. Loading uses the existing background worker. Failed GUI
recovery retains the original missing reference, and success commits the new
path/bookmark while retaining parameters and compatible bank/program selection.
The host project must be saved again. See the [user guide](USER_GUIDE.md).

Regressions cover missing-media UI on opening, invalid replacement preservation,
background recovery of bank 8/program 1, unchanged parameters, cleared status and
reopening saved recovered state. Native chooser cancellation/permissions, SF3
banks and manual REAPER relocation on both OS families remain acceptance gates.

### Host save notification

Successful GUI bank-reference changes (including relocation and clearing) now
request host state saving through a processor message-thread timer. Delivery
works with the editor closed and coalesces multiple changes. Synchronous project
recall suppresses an obsolete pending GUI notification. Unchanged references,
failed working-bank replacements and sample-rate preparation do not report edits.
Tests attach a host listener, query saved state reentrantly from the notification,
and verify missing-media recovery and absence of worker/audio-thread delivery.
Verify the actual modified-project indicator and close/save prompt in REAPER on
each target platform before release.

### 16-part development

See [multitimbral architecture, user setup and acceptance](MULTITIMBRAL.md).
A shared engine/bank now has independent channel state for all sixteen MIDI parts,
with a part selector and CC7/CC10/CC11 mixer. Historical projects import in Legacy
omni mode; existing parameter indices/IDs remain stable. Channel 10 defaults to
bank 128 without inventing a kit when none exists. The first release still needs
real-bank/host acceptance and installation/distribution work; this branch does
not publish v1.0.0 or claim complete GM2/GS conformance.

### Real-bank acceptance and metering

The selected Tyroland Fixedup10, LiveHQ V3.0 and Timbres 4.00 banks have now been
exercised through the plugin processor, with GM audibility, a 16-part scene and
fresh-instance state recall. A reusable opt-in CLI audit and synthetic CI smoke
suite are documented in [real-bank acceptance](REAL_BANK_ACCEPTANCE.md).
A post-Output peak meter with a latched OVER indication exposes measured headroom
problems without changing bank gain, adding a limiter or rewriting existing state.
A bank-recall regression also prevents raw MIDI bank-select history from undoing
a later GUI bank choice. Manual REAPER and long-session acceptance remain open.

### Compressed SF3 regression gate

The regular CTest suite now builds an original 440 Hz Ogg/Vorbis sample with the
pinned libsndfile encoder and wraps it in a small SF3 bank. No external SoundFont
is downloaded or bundled. The same 16-part audio assertions used for SF2 exercise
SF3 channel isolation, bank/program selection, drum assignment, controllers,
project recall, sample-rate rebuild and asynchronous bank handover. Output-meter
checks also run against decoded SF3 audio. A truncated SF3 replacement must
report an error while preserving the current bank and playing voice.

Build `JuicyRegressionTests`, then run
`ctest --test-dir <build> -R sf3 --output-on-failure`. CTest automatically
generates both fixture stages. The
normal platform workflows run these tests as part of the complete suite.
This synthetic mono sample does not establish arbitrary third-party SF3 bank
compatibility or replace manual REAPER checks on each target platform.

### Implemented: minimum editor size of 600 × 370

User request recorded on 2026-11-14; implemented on the part-switch repair branch.
Set the plugin editor's new minimum base size to **600 × 370 logical pixels**
(width × height), replacing the current `GuiConstants` minimum of 575 × 345.

When implementing, apply the limits consistently to host resizing and restored
editor sizes, including projects that saved a smaller window. Verify readable,
unclipped controls at the new minimum in both the normal and 16-part mixer
views, with missing-bank status visible, and check macOS/Windows display scaling
and REAPER close/reopen behavior. Automated editor-size and smaller-state clamping checks pass locally; manual
REAPER/scaling acceptance remains pending.
