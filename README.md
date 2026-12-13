# HEIC test files

17 small-to-large HEIC fixtures for testing image viewers, upload forms and converters. Check whether a decoder mirrors a photograph, whether a JPEG export leaks GPS tags, or whether a 48 MP input fits in memory.

**[Download one HEIC (120 KB)](https://raw.githubusercontent.com/ShayneLin/heic-test-files/main/samples/falls-640x480.heic)** · [Download the full repository ZIP](https://github.com/ShayneLin/heic-test-files/archive/refs/heads/main.zip) · [Preview the six photos in a browser](https://heictojpg.photos/sample-heic-files/) · [Machine-readable manifest](manifest.json)

All fixtures are CC0. The six photographs are converted from JPEG. The other 11 files are synthetic controls. These files do not exercise native iPhone HDR, Live Photos or portrait depth maps.

## Pick a photograph

| File | Display pixels | HEIC bytes | What to test |
| --- | ---: | ---: | --- |
| [Falls](samples/falls-640x480.heic) | 640 × 480 | 120,237 | Fast smoke test |
| [Mist](samples/mist-1280x720.heic) | 1280 × 720 | 286,377 | Smooth gradients |
| [Mountains](samples/mountains-1920x1080.heic) | 1920 × 1080 | 618,508 | Detail and edge artifacts |
| [Forest](samples/forest-3024x4032.heic) | 3024 × 4032 | 4,894,164 | Portrait layout and fine texture |
| [Alpine](samples/alpine-4032x3024.heic) | 4032 × 3024 | 694,618 | Same pixel count as Forest, much smaller input |
| [Rio](samples/rio-8064x6048.heic) | 8064 × 6048 | 5,087,380 | Upscaled 48 MP input, about 186 MiB for one RGBA buffer |

For a quick manual test, open [orientation 6](orientation/orientation-6.heic) in your app or the [browser HEIC viewer](https://heictojpg.photos/heic-viewer/). Expect a portrait canvas, a right-pointing arrow and a blue top-left corner. An upright arrow indicates a missed rotation. A downward arrow suggests two rotations.

## Rotation and reflection

Each input starts with a 480 × 320 chart. The encoder writes the orientation tag and the corresponding HEIF transforms where applicable. Apply the intended display transform once. A decoder may normalize the EXIF tag when opening the file.

Read the four corner colors **left to right across the top, then left to right across the bottom**. R = red, G = green, B = blue, Y = yellow. Mirroring can leave the arrow unchanged, so check the corners too.

| Input orientation | Display pixels | Arrow | Corners |
| --- | ---: | :---: | :---: |
| [1 · identity](orientation/orientation-1.heic) | 480 × 320 | ↑ | RGBY |
| [2 · horizontal flip](orientation/orientation-2.heic) | 480 × 320 | ↑ | GRYB |
| [3 · 180°](orientation/orientation-3.heic) | 480 × 320 | ↓ | YBGR |
| [4 · vertical flip](orientation/orientation-4.heic) | 480 × 320 | ↓ | BYRG |
| [5 · transpose](orientation/orientation-5.heic) | 320 × 480 | ← | RBGY |
| [6 · 90° clockwise](orientation/orientation-6.heic) | 320 × 480 | → | BRYG |
| [7 · transverse](orientation/orientation-7.heic) | 320 × 480 | → | YGBR |
| [8 · 90° counterclockwise](orientation/orientation-8.heic) | 320 × 480 | ← | GYRB |

## Metadata controls

These three files show the same chart. The date and coordinates are invented. Check the downloaded output itself, since photo libraries can display metadata stored outside the file.

| File | DateTimeOriginal | EXIF GPS |
| --- | --- | --- |
| [clean.heic](metadata/clean.heic) | absent | absent |
| [date.heic](metadata/date.heic) | 2001:02:03 04:05:06 | absent |
| [date-gps.heic](metadata/date-gps.heic) | 2001:02:03 04:05:06 | 1°02′03″ N, 1°02′03″ W |

A privacy test needs a positive control. First confirm the GPS fields in the third input. After a strip-metadata export, check that the output no longer contains them. A clean input alone cannot demonstrate removal.

## Run the checks

From the repository root, check the file list, sizes, HEIC brand and SHA-256 digests with Python 3.10+ and no packages:

```sh
python scripts/verify.py
```

On systems with GNU coreutils, `sha256sum -c SHA256SUMS` also works. [manifest.json](manifest.json) includes the expected display dimensions, input metadata flags and corner order for use in your own tests.

For full decoding, use a virtual environment with Python 3.14 and the pinned dependencies:

```sh
python -m pip install -r requirements.txt
python scripts/verify.py --decode
python scripts/benchmark.py
```

To test your own converter, export all 17 images to one directory using their original stems with a lowercase `.jpg` extension. Keep their original resolution.

```sh
python scripts/verify.py --jpg-dir ../my-jpegs
```

The JPEG check validates format, display dimensions and chart corners after EXIF normalization. It reports capture date and GPS tag presence for the three metadata controls. Decide whether those tags should survive according to your product's policy. It does not compare photographic pixels or certify privacy.

Regenerate just the 11 charts with `python scripts/generate.py ../new-controls`. Supply an empty or new directory. Encoder versions can change the bytes. Checksums refer to the committed files.

## JPEG size experiment

At quality 85, **four of six images shrank, yet the total grew by 8.6%**. The Rio export alone grew by 1,585,561 bytes. A per-file upload limit and an overall storage budget answer different questions.

| Six photos | Total bytes |
| --- | ---: |
| HEIC inputs | 11,701,284 |
| JPEG quality 70 | 8,258,642 |
| JPEG quality 85 | 12,711,470 |
| JPEG quality 95 | 23,299,004 |

[Per-file CSV](benchmarks/pillow-q70-q85-q95.csv) · [Measurement script](scripts/benchmark.py)

Reference environment: Windows, Python 3.14.5, Pillow 13.0.0, pillow-heif 1.9.0, libheif 1.23.7, libjpeg-turbo 3.2.0. The script decodes each input, encodes baseline JPEG with 4:2:0 subsampling, reopens the results and verifies dimensions. Use `python scripts/benchmark.py --csv` for local measurements. Codec builds can affect byte counts. These numbers describe this set and encoder only. Browser encoders may produce different results at a similar quality setting.

## Sources and reuse

[CC0 1.0 Universal](LICENSE) applies to the fixtures, scripts and documentation. The source photographs were released under CC0 on Wikimedia Commons. They were cropped, resized, stripped of EXIF and encoded as HEIC for [heictojpg.photos](https://heictojpg.photos/). Rio was enlarged for stress testing.

- Falls — [WXchaser](https://commons.wikimedia.org/wiki/File:Long_shot_of_a_waterfall.jpg)
- Mist and Rio — [Wilfredor](https://commons.wikimedia.org/wiki/File:Fog-covered_mountain_in_Rio_de_Janeiro,_Brazil.jpg)
- Mountains and Alpine — [Gb89.2](https://commons.wikimedia.org/wiki/File:20190831_Montagne.jpg)
- Forest — [Anonymous0006](https://commons.wikimedia.org/wiki/File:Waterfalls_in_forest_-_Bidar.jpg)

If you find a difference between decoders, include the fixture name, decoder version and observed result in an issue. Please keep personal photos and identifying metadata out of reports.
