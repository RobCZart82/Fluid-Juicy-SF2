# SoundFont development tools

Use local banks and Python 3.9+. Run from the repository root.

```sh
python3 tools/compare_banks.py first.sf2 second.sf3
python3 tools/compare_banks.py --processor /path/to/JuicyRegressionTests first.sf2 second.sf3
/path/to/JuicyRegressionTests --bank-benchmark first.sf2
```

The first command reads preset, instrument and sample headers without loading audio.
Bank 0 counts distinct programs 0–127. Bank 128 lists drum kit program numbers.
These counts alone cannot establish audibility, sound quality or GM2 support.

The optional processor runs the [GM playback checks](../docs/REAL_BANK_ACCEPTANCE.md)
for each file. JSON output uses basenames. Exit 1 indicates a failed acceptance
check. Exit 2 indicates an input or execution error. Check peak and samples above
full scale separately even when playback passes. Keep reports and banks local.

The benchmark sends one note to each channel, warms up for 100 blocks and times
3,000 blocks at 44.1 kHz / 64 frames. It also measures the first audio block
after each of 20 background reloads. Samples may decay during the run. Compare
Release builds on the same machine and bank. This is a diagnostic without a CI
timing threshold. Exit 2 indicates load failure, 3 a reload error or timeout,
and 4 an engine handoff failure.
