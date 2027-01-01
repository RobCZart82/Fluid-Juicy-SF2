"""Prepare a local review folder. Does not tag, install, sign or publish anything."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

from build import ROOT
from check_candidate import TARGETS, candidate, digest


def copy_verified(source, destination, expected):
    shutil.copyfile(source, destination)
    if digest(destination) != expected:
        raise ValueError(f'Copy verification failed for {destination.name}')


def stage(root, output, commit):
    if output.exists():
        raise FileExistsError(output)
    report = candidate(root, commit)
    prefix = 'Fluid-Juicy-SF2-v' + report['version']
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        files = Path(temp) / 'assets'
        files.mkdir()
        for target, name in TARGETS.items():
            installer = next(root.glob('*/' + name))
            folder = installer.parent
            hashes = report['sha256'][target]
            package = folder / f'fluid-juicy-sf2-{target}-development.zip'
            with zipfile.ZipFile(package) as archive:
                for lang in ('EN', 'HU'):
                    manual = ROOT / 'docs/install' / f'Fluid-Juicy-SF2-Installation-{lang}.pdf'
                    data = archive.read('Fluid-Juicy-SF2/' + manual.name)
                    if data != manual.read_bytes():
                        raise ValueError(f'{target}: rebuild with current {lang} manual')
                    (files / f'{prefix}-Manual-{lang}.pdf').write_bytes(data)
                # Windows Git checkouts can use CRLF for the plain-text license.
                license_text = archive.read('Fluid-Juicy-SF2/LICENSE.txt').replace(b'\r\n', b'\n')
                if license_text != (ROOT / 'LICENSE.txt').read_bytes().replace(b'\r\n', b'\n'):
                    raise ValueError(f'{target}: project license mismatch')
            copy_verified(installer, files / (prefix + '-' + target + installer.suffix), hashes[name])
            source = folder / 'corresponding-source.tar.gz'
            copy_verified(source, files / f'{prefix}-{target}-source.tar.gz', hashes[source.name])
        for name in ('LICENSE.txt', 'PRIVACY.txt'):
            shutil.copyfile(ROOT / name, files / name)
        (files / 'candidate.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n',
                                               encoding='utf-8')
        checksums = ''.join(f'{digest(path)}  {path.name}\n' for path in sorted(files.iterdir()))
        (files / 'SHA256SUMS.txt').write_bytes(checksums.encode('utf-8'))
        files.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--commit', required=True)
    args = parser.parse_args()
    stage(args.directory, args.output, args.commit)
    print(f'Local review files ready in {args.output}. No release published.')
