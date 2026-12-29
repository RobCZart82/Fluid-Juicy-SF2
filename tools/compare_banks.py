"""Compare SF2/SF3 inventories and optionally measure playback through the processor."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import tempfile


def chunks(stream, start, end):
    while start < end:
        if end - start < 8:
            raise ValueError("Incomplete chunk header")
        stream.seek(start)
        name, size = struct.unpack("<4sI", stream.read(8))
        data = start + 8
        start = data + size + size % 2
        if start > end:
            raise ValueError("Chunk exceeds its container")
        yield name, data, size


def inventory(path):
    with path.open("rb") as stream:
        tag, size, kind = struct.unpack("<4sI4s", stream.read(12))
        if (tag, kind) != (b"RIFF", b"sfbk") or size + 8 > path.stat().st_size:
            raise ValueError("Invalid or truncated SoundFont")
        for tag, offset, length in chunks(stream, 12, size + 8):
            if tag != b"LIST" or length < 4:
                continue
            stream.seek(offset)
            if stream.read(4) != b"pdta":
                continue
            tables = {k: (pos, n) for k, pos, n in chunks(stream, offset + 4, offset + length)}
            # Each table ends with a sentinel record (EOP, EOI or EOS).
            counts = {}
            for key, width in [(b"phdr", 38), (b"inst", 22), (b"shdr", 46)]:
                length = tables.get(key, (0, 0))[1]
                if length < width or length % width:
                    raise ValueError(f"Missing or malformed {key!r}")
                counts[key] = length // width - 1
            stream.seek(tables[b"phdr"][0])
            programs = set()
            kits = set()
            for _ in range(counts[b"phdr"]):
                program, bank = struct.unpack("<20xHH14x", stream.read(38))
                if bank == 0 and program < 128:
                    programs.add(program)
                if bank == 128:
                    kits.add(program)
            return dict(file=path.name, presets=counts[b"phdr"], instruments=counts[b"inst"],
                        sampleHeaders=counts[b"shdr"], bank0Programs=len(programs),
                        missingBank0=sorted(set(range(128)) - programs), drumKits=sorted(kits))
    raise ValueError("Missing preset data")


def compare(path, processor):
    row = inventory(path)
    if processor:
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.json"
            run = subprocess.run([str(processor.resolve()), "--bank-audit", str(path.resolve()), str(report)],
                           stdout=subprocess.DEVNULL, timeout=300)
            if run.returncode not in (0, 1) or not report.is_file():
                raise ValueError(f"{path.name}: processor exited with {run.returncode}")
            data = json.loads(report.read_text(encoding="utf-8-sig"))
            for key in ("gmAudible", "standardDrumKeysAudible", "ensembleRms", "ensemblePeak",
                        "ensembleSamplesAboveFullScale", "allPartStateRoundTrip", "passed"):
                row[key] = data.get(key)
            row["passed"] = run.returncode == 0 and data["passed"]
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("banks", nargs="+", type=Path)
    parser.add_argument("--processor", type=Path, help="JuicyRegressionTests executable for full GM banks")
    args = parser.parse_args()
    try:
        results = [compare(bank, args.processor) for bank in args.banks]
    except (OSError, ValueError, struct.error, subprocess.SubprocessError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(results, indent=2))
    if any(row.get("passed") is False for row in results):
        raise SystemExit(1)
