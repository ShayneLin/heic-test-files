"""Generate the synthetic HEIC controls. The six CC0 photographs are fixed inputs."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
from PIL.TiffImagePlugin import IFDRational
from pillow_heif import register_heif_opener

ROOT = Path(__file__).resolve().parents[1]
register_heif_opener()


def chart():
    """Four distinct corners and an asymmetric arrow make a double transform visible."""
    image = Image.new("RGB", (480, 320), "#202c3e")
    draw = ImageDraw.Draw(image)
    for x, y, color in [(0, 0, "#ec4141"), (392, 0, "#2ad67d"),
                        (0, 232, "#3084ff"), (392, 232, "#f9cd35")]:
        draw.rectangle((x, y, x + 87, y + 87), fill=color)
    draw.polygon([(240, 36), (305, 116), (261, 116), (261, 210),
                  (219, 210), (219, 116), (175, 116)], fill="white")
    draw.rectangle((219, 224, 261, 241), fill="#92a9c4")
    return image


def controls():
    image = chart()
    for orientation in range(1, 9):
        exif = Image.Exif()
        exif[274] = orientation
        yield f"orientation/orientation-{orientation}.heic", image, exif
    for name in ("clean", "date", "date-gps"):
        exif = Image.Exif()
        if name != "clean":
            exif[34665] = {36867: "2001:02:03 04:05:06"}
        if name == "date-gps":
            dms = (IFDRational(1), IFDRational(2), IFDRational(3))
            exif[34853] = {1: "N", 2: dms, 3: "W", 4: dms}
        yield f"metadata/{name}.heic", image, exif


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New or empty directory for generated controls")
    root = parser.parse_args().destination
    if root.exists() and any(root.iterdir()):
        parser.error("choose a new or empty directory to protect existing fixtures")
    for name, image, exif in controls():
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        buf = BytesIO()
        image.save(buf, "HEIF", quality=90, exif=exif.tobytes() if exif else None)
        with dest.open("xb") as out:
            out.write(buf.getvalue())
        print(name)


if __name__ == "__main__":
    main()
