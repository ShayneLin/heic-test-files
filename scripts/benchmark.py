"""Measure JPEG byte counts on the six photographic fixtures. All encodes stay in memory."""
import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

from PIL import Image
from pillow_heif import register_heif_opener

ROOT = Path(__file__).resolve().parents[1]


def measure():
    register_heif_opener()
    rows = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["files"]
    for row in rows:
        if not row["path"].startswith("samples/"):
            continue
        path = ROOT / row["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Changed input: {path.name}")
        with Image.open(path) as photo:
            photo.load()
            sizes = []
            for quality in (70, 85, 95):
                stream = io.BytesIO()
                photo.save(stream, "JPEG", quality=quality, subsampling=2, optimize=False, progressive=False)
                sizes.append(stream.tell())
                stream.seek(0)
                with Image.open(stream) as result:
                    result.load()
                    if result.size != photo.size:
                        raise ValueError(f"Output size mismatch: {path.name}")
            yield [path.name, row["bytes"], *sizes]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="print results instead of comparing to reference")
    args = parser.parse_args()
    rows = list(measure())
    totals = [sum(column) for column in list(zip(*rows))[1:]]
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["file", "heic_bytes", "jpg_q70_bytes", "jpg_q85_bytes", "jpg_q95_bytes"])
    writer.writerows(rows)
    writer.writerow(["TOTAL", *totals])
    if args.csv:
        sys.stdout.write(output.getvalue())
    elif output.getvalue() != (ROOT / "benchmarks/pillow-q70-q85-q95.csv").read_text(encoding="ascii"):
        raise SystemExit("Byte counts differ. Check codec versions and compare --csv output.")
    else:
        print("All 18 JPEG outputs match reference byte counts and source dimensions.")


if __name__ == "__main__":
    main()
