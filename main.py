"""Write the wordless proud-cat picture to /output/entry.png.

The picture itself is pre-rendered by generate.py and shipped as
entry.png beside this file; the grading sandbox is plain
python:3.13-slim with no Pillow, so this program only copies the
finished PNG out using the standard library.
"""

import shutil
import struct
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024          # the gate: at most 1 MiB
MAX_SIDE = 1024                  # the gate: at most 1024 x 1024


def check_png(path):
    """Fail loudly unless path is a whole PNG inside the gate limits."""
    data = path.read_bytes()
    if not data.startswith(PNG_MAGIC):
        raise SystemExit(f"{path} is not a PNG")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"{path} is {len(data)} bytes, over 1 MiB")
    width, height = struct.unpack(">II", data[16:24])   # IHDR dimensions
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"{path} is {width}x{height}, over 1024x1024")
    return width, height, len(data)


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    width, height, size = check_png(source)
    out = Path("/output")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out / "entry.png")
    print(f"wrote /output/entry.png ({width}x{height}, {size} bytes)")


if __name__ == "__main__":
    main()
