"""Check three downloaded desktop artifacts and print a local acceptance manifest."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile
import zipfile

from notices import REQUIRED
from build import ROOT, PINS, project_version

TARGETS = {
    'macos-arm64': 'Fluid-Juicy-SF2-macos-arm64-preview.pkg',
    'macos-x86_64': 'Fluid-Juicy-SF2-macos-x86_64-preview.pkg',
    'windows-x86_64': 'Fluid-Juicy-SF2-windows-x64-preview-setup.exe',
}


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def check_package(directory, target, commit, version):
    installer = directory / TARGETS[target]
    archive = directory / f'fluid-juicy-sf2-{target}-development.zip'
    source = directory / 'corresponding-source.tar.gz'
    hashes = {}
    for path, sums in [(installer, directory / (installer.name + '.sha256')),
                       (archive, directory / 'SHA256SUMS.txt'), (source, directory / 'SHA256SUMS.txt')]:
        actual = digest(path)
        if path.stat().st_size == 0 or f'{actual}  {path.name}' not in sums.read_text().splitlines():
            raise ValueError(f'{target}: checksum mismatch for {path.name}')
        hashes[path.name] = actual

    with zipfile.ZipFile(archive) as package:
        credit = package.read('Fluid-Juicy-SF2/THIRD-PARTY.txt').replace(b'\r\n', b'\n')
        if credit != (ROOT / 'THIRD-PARTY.txt').read_bytes().replace(b'\r\n', b'\n'):
            raise ValueError(f'{target}: attribution text mismatch')
        with zipfile.ZipFile(io.BytesIO(package.read('Fluid-Juicy-SF2/THIRD-PARTY.zip'))) as legal:
            if REQUIRED - set(legal.namelist()) or legal.testzip():
                raise ValueError(f'{target}: missing or corrupt notices')
            notices = {name: legal.read(name) for name in legal.namelist()}
        record = json.loads(package.read('Fluid-Juicy-SF2/build-record.json'))
    system, arch = target.split('-')
    expected = {'source_commit': commit, 'version': version, 'arch': arch,
                'pins': {name: list(pin) for name, pin in PINS.items()}}
    for field, value in expected.items():
        if record.get(field) != value:
            raise ValueError(f'{target}: unexpected {field} in build record')
    if not record['platform'].lower().startswith(system + '-'):
        raise ValueError(f'{target}: unexpected platform')

    with tarfile.open(source, 'r:gz') as bundle:
        if any(m.name.startswith('fluid-juicy-sf2/archives/') for m in bundle):
            raise ValueError(f'{target}: historical build in source archive')
        for name, data in notices.items():
            entry = bundle.getmember('dependencies/' + name)
            if not entry.isfile() or bundle.extractfile(entry).read() != data:
                raise ValueError(f'{target}: notice differs from source: {name}')
        member = bundle.getmember('source-manifest.json')
        if not member.isfile():
            raise ValueError(f'{target}: invalid source manifest')
        repositories = json.load(bundle.extractfile(member))['repositories']
    revisions = {name: repo['revision'] for name, repo in repositories.items()}
    for module in ('gcem', 'signalsmith-audio-basics'):
        if not re.fullmatch('[a-f0-9]{40}', revisions.get('dependencies/fluidsynth/' + module, '')):
            raise ValueError(f'{target}: missing or invalid {module} revision')
    if revisions['fluid-juicy-sf2'] != commit:
        raise ValueError(f'{target}: source archive commit mismatch')
    for name, (_, revision) in PINS.items():
        if revisions[f'dependencies/{name}'] != revision:
            raise ValueError(f'{target}: source archive mismatch for {name}')
    return hashes, revisions


def candidate(root, commit):
    if not re.fullmatch('[a-f0-9]{40}', commit):
        raise ValueError('Expected the full Git commit SHA')
    version = project_version()
    packages = {}
    revisions = None
    for target, installer in TARGETS.items():
        matches = list(root.glob('*/' + installer))
        if len(matches) != 1:
            raise ValueError(f'Expected exactly one {installer}, found {len(matches)}')
        hashes, current = check_package(matches[0].parent, target, commit, version)
        if revisions is not None and current != revisions:
            raise ValueError(f'{target}: inconsistent source revisions')
        revisions = current
        packages[target] = hashes
    return {'version': version, 'commit': commit, 'revisions': revisions, 'sha256': packages}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--commit', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(candidate(args.directory, args.commit), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as error:
        parser.error(str(error))
