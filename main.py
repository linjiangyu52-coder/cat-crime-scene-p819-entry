"""Cat Crime Scene: Wordless Comedy.

A plump orange tabby sits proudly beside the flowerpot it just knocked
over, one paw still resting on the pot, a leaf on its head, soil
pawprints trailing back to its clean paws. No caption, no lettering:
the picture carries the joke.

This program writes the illustration to /output/entry.png. The artwork
ships in this repository as artwork.jpg (1024x1024 JPEG); the gate
accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024 at that
path, so after validating the file the bytes are copied through
unchanged to keep the picture exactly as drawn.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG's SOF marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("artwork is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG marker at offset {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height, width = struct.unpack_from(">HH", data, pos + 5)
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2  # standalone markers carry no length
            continue
        length = struct.unpack_from(">H", data, pos + 2)[0]
        pos += 2 + length
    raise ValueError("no JPEG start-of-frame marker found")


def validate(path: str) -> tuple[int, int, int]:
    """Check the artwork against the gate: size cap and dimensions."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"artwork is {size} bytes, gate allows 1..{MAX_BYTES}")
    with open(path, "rb") as fh:
        data = fh.read()
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"artwork is {width}x{height}, gate allows {MAX_SIDE}x{MAX_SIDE}")
    return width, height, size


def main() -> int:
    if not os.path.isfile(ARTWORK):
        print(f"missing artwork: {ARTWORK}", file=sys.stderr)
        return 1
    try:
        width, height, size = validate(ARTWORK)
    except ValueError as exc:
        print(f"invalid artwork: {exc}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(ARTWORK, OUTPUT)
    print(f"wrote {OUTPUT}: {width}x{height} JPEG, {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
