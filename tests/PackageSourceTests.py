"""Source packaging completes Git output before reading tar members."""
import io
import hashlib
import json
from contextlib import contextmanager
from pathlib import Path
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from package_desktop import git_source_archive, archive_sources
from check_source_bundle import extract_sources
import build


class CandidateTests(unittest.TestCase):
    def setUp(self):
        import check_candidate as checker
        self.checker = checker
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.commit = 'a' * 40
        for target in checker.TARGETS:
            self.package(target)

    def package(self, target, revision=None, source_revision=None, submodule=None):
        import zipfile
        directory = self.root / target
        directory.mkdir(exist_ok=True)
        installer = directory / self.checker.TARGETS[target]
        installer.write_bytes(b'preview')
        archive = directory / f'fluid-juicy-sf2-{target}-development.zip'
        system, arch = target.split('-')
        record = dict(platform=system + '-test', arch=arch, pins=build.PINS,
                      version=build.project_version(), source_commit=revision or self.commit)
        with zipfile.ZipFile(archive, 'w') as package:
            package.writestr('Fluid-Juicy-SF2/build-record.json', json.dumps(record))
            license_text = (build.ROOT / 'LICENSE.txt').read_text(encoding='utf-8')
            if system == 'windows':
                license_text = license_text.replace('\n', '\r\n')
            package.writestr('Fluid-Juicy-SF2/LICENSE.txt', license_text)
            from notices import REQUIRED
            texts = io.BytesIO()
            with zipfile.ZipFile(texts, 'w') as legal:
                for name in REQUIRED:
                    legal.writestr(name, b'notice')
            package.writestr('Fluid-Juicy-SF2/THIRD-PARTY.zip', texts.getvalue())
            package.write(build.ROOT / 'THIRD-PARTY.txt', 'Fluid-Juicy-SF2/THIRD-PARTY.txt')
            for manual in (build.ROOT / 'docs/install').glob('*.pdf'):
                package.write(manual, 'Fluid-Juicy-SF2/' + manual.name)
        source = directory / 'corresponding-source.tar.gz'
        repos = {'fluid-juicy-sf2': {'revision': source_revision or self.commit}}
        for name, (_, sha) in build.PINS.items():
            repos['dependencies/' + name] = {'revision': sha}
        for name in ('gcem', 'signalsmith-audio-basics'):
            repos['dependencies/fluidsynth/' + name] = {'revision': submodule or self.commit}
        with tarfile.open(source, 'w:gz') as bundle:
            for name in REQUIRED:
                entry = tarfile.TarInfo('dependencies/' + name)
                entry.size = 6
                bundle.addfile(entry, io.BytesIO(b'notice'))
            content = json.dumps({'repositories': repos}).encode()
            member = tarfile.TarInfo('source-manifest.json')
            member.size = len(content)
            bundle.addfile(member, io.BytesIO(content))

        def line(path):
            return hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + path.name + '\n'

        (directory / 'SHA256SUMS.txt').write_text(line(archive) + line(source))
        (directory / (installer.name + '.sha256')).write_text(line(installer))
        return installer

    def test_stage_review_folder(self):
        from stage_candidate import stage
        output = self.root / 'review'
        stage(self.root, output, self.commit)
        self.assertEqual(len(list(output.glob('*.pkg'))), 2)
        self.assertEqual(len(list(output.glob('*.exe'))), 1)
        self.assertEqual(len(list(output.glob('*.tar.gz'))), 3)
        self.assertEqual(len(list(output.glob('*.pdf'))), 2)
        for line in (output / 'SHA256SUMS.txt').read_text().splitlines():
            sha, name = line.split('  ')
            self.assertEqual(sha, hashlib.sha256((output / name).read_bytes()).hexdigest())
        with self.assertRaises(FileExistsError):
            stage(self.root, output, self.commit)

    def test_stale_manual_never_leaves_a_review_folder(self):
        from stage_candidate import stage
        output = self.root / 'review'
        with patch('stage_candidate.ROOT', self.root):
            manuals = self.root / 'docs/install'
            manuals.mkdir(parents=True)
            (manuals / 'Fluid-Juicy-SF2-Installation-EN.pdf').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'current EN manual'):
                stage(self.root, output, self.commit)
        self.assertFalse(output.exists())

    def test_candidate(self):
        result = self.checker.candidate(self.root, self.commit)
        self.assertEqual(set(result['sha256']), set(self.checker.TARGETS))

    def test_wrong_commit_or_submodule(self):
        for field in ('revision', 'source_revision', 'submodule'):
            with self.subTest(field=field):
                self.package('windows-x86_64', **{field: 'b' * 40})
                with self.assertRaises(ValueError):
                    self.checker.candidate(self.root, self.commit)

    def test_corrupt_missing_and_duplicate(self):
        installer = self.package('macos-arm64')
        installer.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            self.checker.candidate(self.root, self.commit)
        installer.unlink()
        with self.assertRaisesRegex(ValueError, 'found 0'):
            self.checker.candidate(self.root, self.commit)
        self.package('macos-arm64')
        (self.root / 'windows-x86_64' / installer.name).touch()
        with self.assertRaisesRegex(ValueError, 'found 2'):
            self.checker.candidate(self.root, self.commit)


class WindowsBinaryVersion(unittest.TestCase):
    def test_numeric_versions_must_both_match(self):
        from package_desktop import verify_pe

        header = bytearray(160)
        header[:2] = b'MZ'
        struct.pack_into('<I', header, 0x3c, 128)
        struct.pack_into('<4sH', header, 128, b'PE\0\0', 0x8664)
        struct.pack_into('<H', header, 152, 0x20b)
        with tempfile.TemporaryDirectory() as directory, patch('package_desktop.windows_versions') as read:
            binary = Path(directory) / 'Fluid Juicy SF2.vst3'
            binary.write_bytes(header)
            valid = {'fileVersion': '1.0.0.0', 'productVersion': '1.0.0.0'}
            read.return_value = valid
            evidence = verify_pe(binary, '1.0.0')
            read.assert_called_once_with(binary)
            for field in valid:
                self.assertEqual(evidence[field], valid[field])
                for wrong in ('3.1.1.0', '1.0.0.1', '0.0.0.0', None):
                    with self.subTest(field=field, wrong=wrong):
                        read.return_value = {**valid, field: wrong}
                        with self.assertRaisesRegex(RuntimeError, field):
                            verify_pe(binary, '1.0.0')


class MacInstallerVersion(unittest.TestCase):
    def test_direct_builder_checks_record_and_bundle_versions(self):
        import plistlib
        from build_macos_installer import main

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            products = ('Fluid_Juicy_SF2.app', 'Fluid_Juicy_SF2.vst3')
            (root / 'build-record.json').write_text('{"version":"1.0.0"}', encoding='utf-8')
            (root / 'binary-verification.json').write_text(
                json.dumps({name: {'architecture': 'arm64'} for name in products}))
            for name in ('LICENSE.txt', 'THIRD-PARTY.txt', 'THIRD-PARTY.zip'):
                (root / name).touch()
            for name in products:
                info = root / name / 'Contents/Info.plist'
                info.parent.mkdir(parents=True)
                info.write_bytes(plistlib.dumps({'CFBundleShortVersionString': '1.0.0'}))
            output = root / 'preview.pkg'
            argv = ['builder', str(root), '--version', '9.0.0', '--output', str(output)]
            def package(command, **kwargs):
                if command[:2] == ['pkgbuild', '--analyze']:
                    Path(command[-1]).write_bytes(plistlib.dumps([]))
                elif command[0] == 'pkgbuild':
                    self.assertEqual(command[command.index('--version') + 1], '1.0.0')
                    output.write_bytes(b'fixture')

            with patch.object(sys, 'argv', argv), \
                 patch('build_macos_installer.subprocess.check_output', return_value='arm64'), \
                 patch('build_macos_installer.subprocess.run', side_effect=package) as run:
                with self.assertRaisesRegex(RuntimeError, 'build record'):
                    main()
                run.assert_not_called()
                argv[3] = '1.0.0'
                info = root / products[0] / 'Contents/Info.plist'
                info.write_bytes(plistlib.dumps({'CFBundleShortVersionString': '0.9.0'}))
                with self.assertRaisesRegex(RuntimeError, 'Bundle version'):
                    main()
                run.assert_not_called()
                info.write_bytes(plistlib.dumps({'CFBundleShortVersionString': '1.0.0'}))
                main()
                self.assertTrue(output.with_suffix('.pkg.sha256').is_file())


class SourcePackaging(unittest.TestCase):
    def test_exported_alias_hash_verifies_after_portable_extraction(self):
        @contextmanager
        def fixture_archive(_repository, _revision):
            data = io.BytesIO()
            with tarfile.open(fileobj=data, mode='w') as archive:
                source = tarfile.TarInfo('source.txt')
                source.size = 7
                archive.addfile(source, io.BytesIO(b'fixture'))
                alias = tarfile.TarInfo('alias.txt')
                alias.type = tarfile.SYMTYPE
                alias.linkname = 'source.txt'
                archive.addfile(alias)
            data.seek(0)
            with tarfile.open(fileobj=data, mode='r:') as archive:
                yield archive

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            revision = 'a' * 40
            target = root / 'sources.tar.gz'
            with patch('package_desktop.PINS', {}), patch('package_desktop.ROOT', root / 'plugin'), \
                 patch('package_desktop.subprocess.check_output', return_value=revision), \
                 patch('package_desktop.clean_revision', return_value=revision), \
                 patch('package_desktop.git_source_archive', side_effect=fixture_archive):
                archive_sources(target, root / 'dependencies', revision)
            extracted = root / 'extracted'
            extracted.mkdir()
            with tarfile.open(target, 'r:gz') as archive:
                extract_sources(archive, extracted, materialize_links=True)
            manifest = json.loads((extracted / 'source-manifest.json').read_text())
            alias = manifest['repositories']['fluid-juicy-sf2']['files']['alias.txt']
            self.assertEqual(alias['sha256'], hashlib.sha256(b'fixture').hexdigest())
            with patch.object(build, 'ROOT', extracted / 'fluid-juicy-sf2'):
                self.assertEqual(build.exported_revision(build.ROOT), revision)

    def test_git_archive_content_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.run(['git', '-C', directory, *args], check=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            git('init')
            # Keep this byte-preservation fixture independent of Windows/global EOL policy.
            git('config', 'core.autocrlf', 'false')
            git('config', 'core.eol', 'lf')
            (root / 'source.txt').write_bytes(b'exact source\n')
            git('add', 'source.txt')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                'commit', '-m', 'fixture')
            with git_source_archive(root, 'HEAD') as archive:
                self.assertEqual(archive.extractfile('source.txt').read(), b'exact source\n')

    def test_delayed_trailing_output_does_not_break_writer(self):
        # The tar iterator finishes before this producer writes its last 2 MiB.
        # A live pipe closed at that point gives the old exporter BrokenPipe.
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode='w') as archive:
            entry = tarfile.TarInfo('source.txt')
            entry.size = 7
            archive.addfile(entry, io.BytesIO(b'fixture'))
        writer = ('import sys,time; from pathlib import Path; '
                  'sys.stdout.buffer.write(Path(sys.argv[1]).read_bytes()); '
                  'sys.stdout.buffer.flush(); time.sleep(0.1); '
                  'sys.stdout.buffer.write(bytes(2 * 1024 * 1024)); sys.stdout.buffer.flush()')
        real_run = subprocess.run
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / 'fixture.tar'
            fixture.write_bytes(data.getvalue())
            def produce(_command, **kwargs):
                return real_run([sys.executable, '-c', writer, str(fixture)], **kwargs)
            with patch('package_desktop.subprocess.run', side_effect=produce):
                with git_source_archive(Path('fixture'), 'HEAD') as archive:
                    self.assertEqual(archive.extractfile('source.txt').read(), b'fixture')

    def test_git_failure_keeps_exit_code_and_diagnostic(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, r'Source archive failed:.*exit [1-9].*fatal:'):
                with git_source_archive(Path(directory), 'HEAD'):
                    self.fail('failed producer must not return an archive')


class NoticeTests(unittest.TestCase):
    def test_exact_license_bytes_and_missing_or_legacy_inputs(self):
        import notices
        import zipfile
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'source.tar.gz'
            target = Path(directory) / 'notices.zip'
            def make(names):
                with tarfile.open(source, 'w:gz') as archive:
                    for name in names:
                        data = name.encode() + b'\r\n'
                        member = tarfile.TarInfo(name)
                        member.size = len(data)
                        archive.addfile(member, io.BytesIO(data))
            files = ['dependencies/' + name for name in sorted(notices.REQUIRED)]
            make(files)
            notices.collect_notices(source, target)
            with zipfile.ZipFile(target) as package:
                for name in notices.REQUIRED:
                    self.assertEqual(package.read(name), b'dependencies/' + name.encode() + b'\r\n')
            make(files[:-1])
            with self.assertRaisesRegex(ValueError, 'Missing dependency'):
                notices.collect_notices(source, target)
            make(files + ['fluid-juicy-sf2/archives/legacy/old.dll'])
            with self.assertRaisesRegex(ValueError, 'Historical files'):
                notices.collect_notices(source, target)


if __name__ == '__main__':
    unittest.main()
