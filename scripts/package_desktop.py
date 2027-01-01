#!/usr/bin/env python3
"""Package verified desktop builds and their pinned corresponding sources."""
import argparse
import copy
from contextlib import contextmanager
import hashlib
import json
import io
from pathlib import Path
import os
import platform
import plistlib
import shutil
import struct
import subprocess
import tarfile
import tempfile

from notices import collect_notices
from build import ROOT, PINS, clean_revision, desktop_products, product_manifest, project_version, run


def windows_versions(path):
    # Read fixed numeric fields without loading the plug-in or parsing localized text.
    command = """
    $ErrorActionPreference = 'Stop'
    $v = [System.Diagnostics.FileVersionInfo]::GetVersionInfo($env:FJ_BINARY_PATH)
    @{
        fileVersion = @($v.FileMajorPart, $v.FileMinorPart, $v.FileBuildPart, $v.FilePrivatePart) -join '.'
        productVersion = @($v.ProductMajorPart, $v.ProductMinorPart, $v.ProductBuildPart, $v.ProductPrivatePart) -join '.'
    } | ConvertTo-Json -Compress
    """
    output = subprocess.check_output(
        ['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', command],
        env={**os.environ, 'FJ_BINARY_PATH': str(path.resolve())}, text=True)
    return json.loads(output)


def verify_pe(path, version):
    with path.open('rb') as stream:
        if stream.read(2) != b'MZ':
            raise RuntimeError(f'Not a PE executable: {path}')
        stream.seek(0x3c)
        offset = struct.unpack('<I', stream.read(4))[0]
        stream.seek(offset)
        signature, machine = struct.unpack('<4sH', stream.read(6))
        stream.seek(offset + 24)
        magic = struct.unpack('<H', stream.read(2))[0]
    if signature != b'PE\0\0' or machine != 0x8664 or magic != 0x20b:
        raise RuntimeError(f'Expected Windows x64 PE32+ binary: {path}')
    versions = windows_versions(path)
    # JUCE pads the three-component CMake version with a zero revision.
    for field in ('fileVersion', 'productVersion'):
        actual = versions.get(field)
        if actual != f'{version}.0':
            raise RuntimeError(f'{path}: expected {field} {version}.0, got {actual!r}')
    return {'architecture': 'x86_64', 'format': 'PE32+', **versions}


@contextmanager
def git_source_archive(repository, revision):
    # tar readers stop at end-of-archive markers, before git necessarily finishes
    # writing padding. Closing a live stdout pipe can fail git on Windows.
    # Spool to disk and wait for git first: bounded memory, no pipe-close race.
    with tempfile.TemporaryFile() as stream:
        result = subprocess.run(['git', '-C', str(repository), 'archive', revision],
                                stdout=stream, stderr=subprocess.PIPE)
        if result.returncode:
            detail = result.stderr.decode('utf-8', errors='replace').strip()
            raise RuntimeError(f'Source archive failed: {repository} (exit {result.returncode}): {detail}')
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode='r:') as archive:
            yield archive


def archive_sources(target, sources, source_commit):
    repositories = [('fluid-juicy-sf2', ROOT, source_commit)]
    for name, (_, expected) in PINS.items():
        repository = sources / name
        actual = subprocess.check_output(['git', '-C', str(repository), 'rev-parse', 'HEAD'], text=True).strip()
        if actual != expected:
            raise RuntimeError(f'Wrong source revision for {name}: {actual}')
        repositories.append((f'dependencies/{name}', repository, expected))
    for name in ['gcem', 'signalsmith-audio-basics']:
        parent = sources / 'fluidsynth'
        expected = subprocess.check_output(['git', '-C', str(parent), 'rev-parse', f'HEAD:{name}'], text=True).strip()
        repository = parent / name
        actual = subprocess.check_output(['git', '-C', str(repository), 'rev-parse', 'HEAD'], text=True).strip()
        if actual != expected:
            raise RuntimeError(f'Wrong submodule revision for {name}')
        repositories.append((f'dependencies/fluidsynth/{name}', repository, expected))
    for _, repository, revision in repositories:
        if clean_revision(repository) != revision:
            raise RuntimeError(f'Source checkout differs from the build revision: {repository}')
    manifest = {'format': 1, 'repositories': {}}
    with tarfile.open(target, 'w:gz') as destination:
        for prefix, repository, revision in repositories:
            files = {}
            manifest['repositories'][prefix] = {'revision': revision, 'files': files}
            with git_source_archive(repository, revision) as archive:
                for entry in archive:
                    member = copy.copy(entry)
                    member.name = prefix + '/' + entry.name
                    data = archive.extractfile(entry).read() if entry.isfile() else None
                    if data is not None:
                        files[entry.name] = {'sha256': hashlib.sha256(data).hexdigest()}
                    elif entry.issym():
                        # Windows can safely materialize a file alias without
                        # symlink privileges; retain a digest to verify its bytes.
                        linked_data = archive.extractfile(entry).read()
                        files[entry.name] = {'symlink': entry.linkname,
                                             'sha256': hashlib.sha256(linked_data).hexdigest()}
                    destination.addfile(member, io.BytesIO(data) if data is not None else None)
        data = json.dumps(manifest, indent=2).encode('utf-8')
        member = tarfile.TarInfo('source-manifest.json')
        member.size = len(data)
        destination.addfile(member, io.BytesIO(data))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--arch', choices=['arm64', 'x86_64'], default='arm64')
    parser.add_argument('--build-dir', type=Path, default=ROOT / 'build')
    parser.add_argument('--source-dir', type=Path)
    args = parser.parse_args()
    system = platform.system()
    if system not in ('Darwin', 'Windows') or (system == 'Windows' and args.arch != 'x86_64'):
        parser.error('Supported packages: macOS arm64/x86_64 and Windows x86_64')
    build = args.build_dir.resolve() / args.arch
    sources = (args.source_dir or args.build_dir.resolve() / 'sources').resolve()
    if not (ROOT / '.git').exists():
        raise RuntimeError('Packaging requires Git checkouts; exported bundles support rebuilding only')
    record_path = build / 'build-record.json'
    if not record_path.is_file():
        raise RuntimeError('No successful build record. Build from a clean commit before packaging.')
    record = json.loads(record_path.read_text(encoding='utf-8'))
    if record['arch'] != args.arch or record['pins'] != {k: list(v) for k, v in PINS.items()}:
        raise RuntimeError('Build record does not match the requested architecture/source pins')
    if record.get('version') != project_version():
        raise RuntimeError('Build version differs from the source version. Rebuild before packaging.')
    source_commit = record.get('source_commit')
    if not source_commit or clean_revision(ROOT) != source_commit:
        raise RuntimeError('Plugin source differs from the successful build. Rebuild before packaging.')
    products = desktop_products(build, system)
    expected_products = record.get('products', {})
    if {p.name: product_manifest(p) for p in products} != expected_products:
        raise RuntimeError('Build products differ from the successful build. Rebuild before packaging.')
    distribution = build / 'distribution'
    distribution.mkdir(parents=True, exist_ok=True)
    os_name = 'macos' if system == 'Darwin' else 'windows'
    package_name = f'fluid-juicy-sf2-{os_name}-{args.arch}-development'
    with tempfile.TemporaryDirectory(prefix='package-', dir=build) as temporary:
        stage = Path(temporary) / 'Fluid-Juicy-SF2'
        stage.mkdir()
        evidence = {}
        for bundle in products:
            target = stage / bundle.name
            if bundle.is_dir():
                shutil.copytree(bundle, target, symlinks=True)
            else:
                shutil.copy2(bundle, target)
            if product_manifest(target) != expected_products[bundle.name]:
                raise RuntimeError(f'Build product changed while copying: {bundle}')
            if system == 'Darwin':
                with (target / 'Contents/Info.plist').open('rb') as stream:
                    if plistlib.load(stream).get('CFBundleShortVersionString') != record['version']:
                        raise RuntimeError(f'Bundle version differs from build record: {bundle}')
                binary = target / 'Contents/MacOS/Fluid_Juicy_SF2'
                arch = subprocess.check_output(['lipo', '-archs', str(binary)], text=True).strip()
                if arch != args.arch:
                    raise RuntimeError(f'Unexpected architecture: {binary}: {arch}')
                dependencies = subprocess.check_output(['otool', '-L', str(binary)], text=True)
                for line in dependencies.splitlines()[1:]:
                    dependency = line.strip().split(' (', 1)[0]
                    if not dependency.startswith(('/usr/lib/', '/System/Library/')):
                        raise RuntimeError(f'Non-system dependency: {dependency}')
                run('codesign', '--force', '--sign', '-', '--timestamp=none', target)
                run('codesign', '--verify', '--strict', target)
                evidence[bundle.name] = {'architecture': arch, 'dependencies': dependencies}
            else:
                binary = target / 'Contents/x86_64-win/Fluid_Juicy_SF2.vst3' if target.suffix == '.vst3' else target
                evidence[bundle.name] = verify_pe(binary, record['version'])
        (stage / 'build-record.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
        shutil.copy2(ROOT / 'LICENSE.txt', stage)
        for guide in (ROOT / 'docs/install').glob('*.pdf'):
            shutil.copy2(guide, stage)
        (stage / 'binary-verification.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
        (stage / 'README.txt').write_text(
            f'Fluid Juicy SF2 by RobCZart82 - development preview ({os_name}, {args.arch}).\n'
            'VST3: copy the complete Fluid_Juicy_SF2.vst3 bundle to your host plugin folder.\n'
            'macOS: ad-hoc signed, not Developer ID signed or notarized. Windows: unsigned.\n'
            'Windows may require the Microsoft Visual C++ 2015-2022 x64 runtime.\n'
            'DAW, minimum-OS and clean-machine acceptance remain separate from CI.\n'
            'No SoundFonts included. Keep corresponding-source.tar.gz with this package;\n'
            'it contains complete pinned build sources and dependency license notices.\n', encoding='utf-8')
        archive_sources(distribution / 'corresponding-source.tar.gz', sources, source_commit)
        shutil.copy2(ROOT / 'THIRD-PARTY.txt', stage)
        collect_notices(distribution / 'corresponding-source.tar.gz', stage / 'THIRD-PARTY.zip')
        zip_path = distribution / (package_name + '.zip')
        if system == 'Darwin':
            run('ditto', '-c', '-k', '--sequesterRsrc', '--keepParent', stage, zip_path)
        else:
            shutil.make_archive(str(zip_path.with_suffix('')), 'zip', stage.parent, stage.name)
        files = [zip_path, distribution / 'corresponding-source.tar.gz']
        (distribution / 'SHA256SUMS.txt').write_text(''.join(
            hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.name + '\n' for p in files), encoding='utf-8')
    print(f'Development package ready: {zip_path}')


if __name__ == '__main__':
    main()
