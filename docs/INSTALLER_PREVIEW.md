# Installer preparation

The first release is planned to ship Windows EXE and macOS PKG installers.
Neither installer is release-approved yet. No SoundFonts are bundled.

## macOS unsigned preview

On macOS, extract a verified development ZIP, then run:

```sh
python3 scripts/build_macos_installer.py /path/to/Fluid-Juicy-SF2 \
  --version 1.0.0 --output /path/to/Fluid-Juicy-SF2-preview.pkg
```

The requested version must match the input build record and both macOS bundles. Current builds use 1.0.0 for the first
release of this fork. Older development previews inherited version 3.1.1.

The script verifies signatures and matching arm64/x86_64 architecture, stages
both products and builds an unsigned package plus SHA-256 file. It does not
install anything. Component relocation is disabled so installation targets remain
`/Applications/Fluid_Juicy_SF2.app` and
`/Library/Audio/Plug-Ins/VST3/Fluid_Juicy_SF2.vst3`.
Installation requires administrator authorization. Close hosts before upgrading.
Build records and the project license go into
`/Library/Application Support/Fluid Juicy SF2`.

Keep the original development ZIP, corresponding-source.tar.gz and dependency
notices with the installer. Signature checks establish integrity of the signed
bundle, not publisher trust or authenticity of an ad-hoc signature.

For v1.0.0 the PKGs and EXE are unsigned. Developer ID signing and
notarization are optional future work. See the [release checks](DEVELOPMENT_PLAN.md).

## Automated native package checks

Both native macOS workflows now run `check_macos_installer.py` on their verified
ZIP before artifact upload. It extracts the package, reads the app version,
builds the PKG and checks that both executable payload paths and the license
are present. The requested architecture must match both products. The PKG,
SHA-256 sidecar and payload listing are uploaded alongside the ZIP and source
archive. Both workflows use `--install-on-runner` to install and reinstall
the same package on disposable native runners. Launch, older macOS versions,
preview migration and REAPER still need separate testing.

## Windows unsigned preview EXE

The Windows CI now compiles `installers/windows/FluidJuicySF2.iss` using the
runner-installed Inno Setup 6 compiler. The build fails explicitly if ISCC is
unavailable; it does not download an unverified installer compiler. The input
is the verified development ZIP. Both product binaries must be x64 PE32+.
Before ZIP creation and again before Inno Setup runs, Windows PowerShell reads
the fixed numeric file and product versions from the standalone EXE and inner
VST3 binary. Both must match the build version with a zero revision (1.0.0.0
for 1.0.0). See `binary-verification.json` in the ZIP for the recorded values.

The installer includes the standalone under Program Files/Fluid Juicy SF2, the
complete VST3 bundle under Common Files/VST3, both installation PDFs, project
license and build records. It creates Start menu shortcuts and an uninstaller.
No SoundFonts or user settings are removed by an uninstall entry. Close audio
hosts before installing/upgrading. This installer requires administrator rights,
is unsigned and does not bundle or download the Visual C++ runtime. Missing
runtime prerequisites must be installed from Microsoft, as described in the guide.

The EXE and SHA-256 sidecar join the development artifact with corresponding
source. Compilation does not establish clean-machine installation, upgrades,
uninstallation, standalone launch or REAPER compatibility. Those tests remain
release gates, especially on Windows 10 (the hosted build runner is Server 2022).
Builds with 1.0.0 metadata are still development previews until publication.

## Disposable Windows installer lifecycle gate

The Windows workflow runs `check_windows_install.ps1` after compiling the EXE.
It refuses non-GitHub/non-Windows environments and existing product installation
paths. It silently installs, checks both product binaries and language PDFs,
reinstalls the same version, then uninstalls and checks that installed files were
removed. Installer logs and a success record are preserved in the artifact;
failure diagnostics include the installer logs.

This does not test a previous-version upgrade, SmartScreen interaction, clean
Windows 10 runtime dependencies or a live REAPER session. The hosted runner has
development tools and runtimes preinstalled. These remain release acceptance
requirements even when this lifecycle gate passes.

User-reported macOS arm64 acceptance (2026-11-16): the preview PKG installed
successfully and both standalone and plugin worked. This is user feedback, not
an independent Intel/Windows or full 16-part acceptance result. Exact artifact
hash/build attribution still needs to be attached to the acceptance record.

Primary real-bank acceptance priorities: Live HQ Natural SoundFont GM V3.0 and
Tyroland Fixedup10. Timbres of Heaven 4.00 remains a secondary comparison bank.
No bank is redistributed by these installers.

## Transition from the inherited 3.1.1 preview

The new version number is numerically lower. Close REAPER and the standalone
application before switching versions. On Windows, uninstall the old preview
first. On macOS, move the old standalone and VST3 bundles out of their install
locations, including any VST3 copy in the user Library, before installing.
Keep your SoundFonts and project files. This is the manual transition path.
Test it on each platform before release, including reopening a project saved
with the older preview.

## Verify a three-platform candidate

Dispatch both desktop workflows on the same master revision. Wait for successful
runs and check that both run pages show the intended full commit. For each new
candidate use an empty directory. Keep each downloaded artifact in its own
subdirectory because the source archives and checksum lists share filenames.

```sh
gh run download "$ARM_RUN" --dir build/candidate
gh run download "$DESKTOP_RUN" --dir build/candidate
python3 scripts/check_candidate.py build/candidate --commit "$FULL_SHA" > build/candidate.json
```

Set ARM_RUN and DESKTOP_RUN to the respective numeric workflow run IDs and
FULL_SHA to the 40-character master commit. PR builds can record a temporary
merge commit. Use a checkout with the same project version and dependency pins.
Only use the JSON after a successful exit. Save it alongside the two run URLs
and the host acceptance results before the artifacts expire.

The report lists SHA-256 values for the three installers, ZIPs and source
archives. It checks the supplied sums, ZIP build records and source revision
lists including FluidSynth submodules. It assumes intact artifact directories
from trusted workflow runs. An installer swapped together with its checksum
cannot be identified by these checks alone. Keep the CI payload and install
tests, publisher warning instructions and manual REAPER checks in the process.

## Local review folder

After both master workflows pass, use the same checkout and downloaded layout
as the candidate check. Choose an output directory that does not exist.

```sh
python3 scripts/stage_candidate.py build/candidate build/review --commit "$FULL_SHA"
(cd build/review && shasum -a 256 -c SHA256SUMS.txt)
```

This prepares local copies with versioned download names. It preserves the
installer bytes and keeps the original source archive per target. The two
manuals and project license must match the ZIP in every artifact. Review
candidate.json and the [draft release notes](RELEASE_NOTES_1.0.0.md) before
choosing public assets. Staging creates no Git tag or GitHub release.

Manual sources live in docs/install with the editor captures. Retain the
Installation filenames in the repository for installer compatibility.
To regenerate the PDFs, use Python with ReportLab and pass regular and bold
Unicode TrueType fonts to `python3 scripts/render_manuals.py REGULAR.ttf BOLD.ttf`.
Each second-level Markdown heading starts a new page. Check all pages after edits.
