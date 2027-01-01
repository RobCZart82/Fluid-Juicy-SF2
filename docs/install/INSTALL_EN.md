# User manual

Fluid Juicy SF2 | English | 1.0.0

## Before you begin

The VST3 plug-in and standalone app use the same sound engine. Have an SF2 or SF3 bank ready for your first session. Close audio applications before installation.

### Downloads and trust

Download only from github.com/RobCZart82/Fluid-Juicy-SF2 Releases (or a development artifact linked by the maintainer). Choose macOS arm64 for Apple Silicon, macOS x86_64 for Intel, or Windows x64. Each installer contains VST3 and standalone. SoundFonts are not included. Keep the matching source archive and license notices.

### Why a warning appears

Installers do not have a verified publisher signature. macOS apps may have an ad-hoc signature, which does not verify the developer; they are not Apple-notarized. Windows builds are unsigned. A checksum can detect changes against the published value but does not prove that a download is safe.

### Moving from preview 3.1.1

Back up projects and close audio applications. The new version number is lower. On Windows uninstall the older preview first. On macOS move the old app and all old VST3 copies outside installation and scan folders. Keep your SoundFonts. Test the transition on a project copy first.

## macOS: allow this installer

1. Close REAPER and other audio hosts. Open the downloaded PKG.
2. If macOS blocks it because the developer cannot be verified, dismiss the warning.
3. Open System Settings > Privacy & Security. Find the blocked item in Security and choose Open Anyway, if offered.
4. Confirm the exact installer name and authorize only if you trust the download. Follow Installer; system-wide installation requires an administrator. On older macOS the panel may be called System Preferences > Security & Privacy > General. Labels vary by version.

### macOS: launch and scan

The installation locations are /Applications/Fluid_Juicy_SF2.app and /Library/Audio/Plug-Ins/VST3/Fluid_Juicy_SF2.vst3. Open the app from Applications. A separate first-launch warning may require its own Privacy & Security exception. Reopen REAPER and rescan VST3 if needed; select Fluid Juicy SF2 (RobCZart82). Avoid a duplicate older VST3 in ~/Library/Audio/Plug-Ins/VST3/.

### If macOS still refuses

A plug-in may be blocked during the host scan; dismiss the warning, inspect Privacy & Security for the named item, then rescan only after an explicit exception is available. If macOS reports malware, damage, or provides no exception, stop and report the exact message. Do not disable Gatekeeper, SIP or antivirus globally. This guide does not require Terminal quarantine-removal commands.

## Windows installation

Windows x64 | EXE

### SmartScreen and UAC

1. Close REAPER and other hosts; open the downloaded installer EXE.
2. If Microsoft Defender SmartScreen says Windows protected your PC, choose More info. If Run anyway is offered, use it only after checking the filename and trusted source.
3. A User Account Control prompt may show Unknown publisher. Approve only for the expected installer if you chose to continue.
4. Complete setup to install both the VST3 plug-in and the standalone app.

### If continuation is unavailable

Smart App Control, an administrator policy, Windows in S mode or malware protection may prevent execution. There may be no Run anyway option. Do not turn off Defender, SmartScreen or Smart App Control to install this product; ask the device administrator or report the block. A malware detection is different from an unknown-publisher warning.

### After installation

The VST3 location is C:\Program Files\Common Files\VST3\Fluid_Juicy_SF2.vst3. Launch the standalone app from the Start menu. Reopen REAPER and rescan VST3. If a Visual C++ runtime is required, use Microsoft’s official x64 redistributable; never obtain missing DLLs from download sites.

### Quick check

Open the standalone app from the Start menu. If REAPER cannot find the VST3, check the installed path and rescan the plug-in folder.

## First sound and SoundFont folders

![Preset browser](images/browser.png)

### Standalone or VST3
In the standalone app, open Options → Audio/MIDI settings and choose your audio output and MIDI input. In REAPER, open the instrument track’s FX window and add Fluid Juicy SF2 (RobCZart82). Start at a low listening level.

### Load a bank
Drop an SF2 or SF3 file on the top field or click the three dots. Select a Part, bank and preset, then click the on-screen keyboard. Example.sf2 in the screenshot is a test file. No SoundFont is bundled.

### Where Banks looks
macOS • ~/Library/Audio/Sounds/Banks/ and /Library/Audio/Sounds/Banks/

Windows • Documents\SoundFonts\ and %ProgramData%\Fluid Juicy SF2\SoundFonts\

Use Add folder... for another location and Refresh after copying files. The list reads the immediate contents of each folder. Add subfolders separately. Remove folder only forgets the reference.

## Legacy omni and sound editing

![Omni routing](images/omni.png)

### One instrument across all MIDI channels
Click 16-part MIDI to switch to Legacy omni. All sixteen channels control Part 1, so volume changes on different channels affect the same instrument. The Part selector and Mixer are disabled in this mode.

### Return to multiple parts
Stop playback and click Legacy omni. Switching modes stops held notes. Older projects without a routing setting open in omni mode. Save a separate project copy after converting.

### Envelope and filter
Envelope shapes the start of the sound (Attack), its decay to the sustained level (Decay and Sustain) and the tail after a key is released (Release). Cut adjusts the filter cutoff and Res changes its resonance. The audible effect depends on the preset.

## REAPER • 16 MIDI tracks, one instrument

### 1   Add the instrument on track 1
Use one VST3 instance on the first track. Select 16-part MIDI and load one shared SoundFont. Replacing the file changes the available sounds for every part.

### 2   Send MIDI from tracks 2–17
Create sixteen more tracks. Open Route on track 2 and add a send to track 1. Set Audio to None and MIDI to All → 1. Increase the destination channel by one for each subsequent track.

Track 2   →   MIDI 1   →   Part 1   •   piano

Track 3   →   MIDI 2   →   Part 2   •   bass

Track 11  →   MIDI 10  →   Part 10   •   drums

Track 17  →   MIDI 16  →   Part 16   •   strings

### 3   Check each part
Select a preset for each part in the Part menu. Channel 10 initially looks for program 0 in bank 128. If it is silent, check that your SoundFont contains a drum kit. Enable input monitoring on the desired track for live playing.

Play two different parts. Mute one MIDI track before its next notes. The other part should continue playing. If both tracks play the same instrument, check the send destinations and routing mode.

## Mixing and output level

![Part mixer](images/mixer.png)

### Mixer
Click Mixer to switch between the preset list and the scrollable mixer. Click a row number to select that part for editing and for the on-screen keyboard.

Vol (CC7) • Basic level for the part. Pan (CC10) • Left to right position, centered at 64. Expr (CC11) • Dynamic changes within the part. These controls let you balance parts while keeping the original note velocities.

### One shared stereo output
MIDI controller messages can move the mixer controls during playback. All parts return to the instrument track together. Output sets the combined level and defaults to −12 dB on new instances.

OVER indicates a peak above full scale. Lower Output or the individual part levels. Click the meter to clear the warning, then replay the loudest section. The meter does not limit the signal.

## Saving and troubleshooting

### Reopen a project
Save the project, close it and reopen it. Check the bank, routing mode, programs, pan and levels. Projects store the file location. Back up your SoundFonts separately.

### A SoundFont has moved
Use Locate... to select the original file at its new location. Check the presets and save the project again. If sharing a project, remember that saved paths can reveal personal folder names.

### No sound
Try the on-screen keyboard first. If it works, check the MIDI input, track monitoring and destination channel. Otherwise check the audio output, loaded preset, Vol, Expr and Output.

### A sound or level changes unexpectedly
Check MIDI items for Bank Select, Program Change, CC7 and CC11, then check host automation. Incoming events may override manual edits. Preset maps can differ between SoundFonts.

### Support and release limits

Report OS version, CPU architecture, REAPER version, exact build/commit and complete warning text at the repository. Do not post passwords or private files. Clean-machine installation, upgrades and older macOS compatibility still require acceptance tests. These instructions do not guarantee all managed devices can run unsigned software.

### Official references

Apple: https://support.apple.com/en-us/102445
Microsoft: https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation
Project: https://github.com/RobCZart82/Fluid-Juicy-SF2
