"""Check fixture integrity offline. Optional decoding checks geometry, corners and metadata."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTE = {"R": (236, 65, 65), "G": (42, 214, 125), "B": (48, 132, 255), "Y": (249, 205, 53)}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def check_render(image, row):
    check(image.size == (row["width"], row["height"]), f"unexpected size {image.size}")
    if "corners" in row:
        for (x, y), color in zip(((30, 30), (image.width - 30, 30),
                                  (30, image.height - 30), (image.width - 30, image.height - 30)),
                                 row["corners"], strict=True):
            pixel = image.getpixel((x, y))
            check(all(abs(a - b) < 35 for a, b in zip(pixel, PALETTE[color])),
                  f"expected {color} at ({x}, {y}), got {pixel}")


def decode(path, row):
    from PIL import Image

    with Image.open(path) as image:
        check(image.format == "HEIF", "wrong image format")
        image.load()
        check_render(image, row)
        exif = image.getexif()
        check(bool(exif) == row["exif"], "unexpected EXIF presence")
        check(exif.get_ifd(34665).get(36867) == row.get("dateTimeOriginal"), "wrong capture date")
        gps = exif.get_ifd(34853)
        check(bool(gps) == row["gps"], "unexpected GPS presence")
        if gps:
            check(gps == {1: "N", 2: (1, 2, 3), 3: "W", 4: (1, 2, 3)}, "wrong synthetic GPS")
        if "orientation" in row:
            check((image.info.get("original_orientation") or exif.get(274)) == row["orientation"],
                  "wrong input orientation")


def check_jpeg(folder, path, row):
    from PIL import Image, ImageOps

    with Image.open(folder / (path.stem + ".jpg")) as image:
        check(image.format == "JPEG", "expected JPEG output")
        check_render(ImageOps.exif_transpose(image).convert("RGB"), row)
        if "metadata" in row["path"]:
            exif = image.getexif()
            print(f"{path.stem}: date={36867 in exif.get_ifd(34665)}, GPS={bool(exif.get_ifd(34853))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decode", action="store_true", help="fully decode the HEIC inputs")
    parser.add_argument("--jpg-dir", type=Path, help="check 17 converted JPEGs in a flat directory")
    args = parser.parse_args()
    if args.decode:
        from pillow_heif import register_heif_opener
        register_heif_opener()

    rows = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["files"]
    paths = {p.relative_to(ROOT).as_posix() for d in ("samples", "metadata", "orientation")
             for p in (ROOT / d).glob("*.heic")}
    check(len(paths) == len(rows) == 17 and paths == {r["path"] for r in rows}, "fixture list mismatch")
    checksums = []
    for row in rows:
        path = ROOT / row["path"]
        try:
            data = path.read_bytes()
            check(data[4:12] == b"ftypheic", "missing HEIC major brand")
            check(len(data) == row["bytes"], "byte count mismatch")
            digest = hashlib.sha256(data).hexdigest()
            check(digest == row["sha256"], "SHA-256 mismatch")
            checksums.append(f"{digest}  {row['path']}")
            if args.decode:
                decode(path, row)
            if args.jpg_dir:
                check_jpeg(args.jpg_dir, path, row)
        except Exception as err:
            raise SystemExit(f"{row['path']}: {err}") from err
    check(checksums == (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines(),
          "SHA256SUMS differs from manifest")
    print(f"Verified {len(rows)} HEIC files" + (" with decoding" if args.decode else "")
          + (" and 17 JPEG renderings" if args.jpg_dir else ""))


if __name__ == "__main__":
    main()
