"""Collect unmodified notices from the exact exported dependency revisions."""
from pathlib import PurePosixPath
import tarfile
import zipfile

REQUIRED = {
    'JUCE/LICENSE.md', 'JUCE/JUCE.spdx.json',
    'JUCE/modules/juce_gui_extra/native/typescript/webview-interop/LICENSE-AGPL.md',
    'JUCE/modules/juce_audio_processors_headless/format_types/VST3_SDK/LICENSE.txt',
    'JUCE/modules/juce_graphics/image_formats/jpglib/README',
    'fluidsynth/LICENSE', 'fluidsynth/gcem/LICENSE',
    'fluidsynth/signalsmith-audio-basics/LICENSE.txt',
    'ogg/COPYING', 'vorbis/COPYING', 'flac/COPYING.Xiph', 'opus/COPYING',
    'sndfile/COPYING', 'signalsmith-dsp/LICENSE.txt',
    'signalsmith-linear/LICENSE.txt', 'signalsmith-hilbert/LICENSE.txt',
}


def collect_notices(source, destination):
    found = set()
    with tarfile.open(source, 'r|gz') as archive, zipfile.ZipFile(
            destination, 'w', zipfile.ZIP_DEFLATED) as output:
        for entry in archive:
            if entry.name.startswith('fluid-juicy-sf2/archives/'):
                raise ValueError('Historical files in source package')
            if not entry.isfile() or not entry.name.startswith('dependencies/'):
                continue
            path = entry.name[len('dependencies/'):]
            name = PurePosixPath(path).name.lower()
            if path in REQUIRED or name.startswith((
                    'license', 'licence', 'copying', 'copyright', 'notice', 'authors', 'patents')):
                output.writestr(path, archive.extractfile(entry).read())
                found.add(path)
        if REQUIRED - found:
            raise ValueError(f'Missing dependency notices: {sorted(REQUIRED - found)}')
