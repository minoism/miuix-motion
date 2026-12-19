"""Write the little-endian, tightly packed texture format read by film.mm."""

import os
import struct
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]


def write_texture(name, array):
    """Write an H × W or H × W × 4 uint8 buffer, atomically."""
    data = memoryview(array)
    if (
        data.ndim not in (2, 3)
        or data.format != "B"
        or not data.c_contiguous
        or (data.ndim == 3 and data.shape[-1] != 4)
    ):
        raise ValueError("Expected contiguous 8-bit grayscale or RGBA data")
    height, width = data.shape[:2]
    channels = 1 if data.ndim == 2 else 4
    path = ROOT / "media" / (name + ".bin")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        try:
            tmp.write(struct.pack("<III", width, height, channels))
            tmp.write(data)
            tmp.close()
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    print(f"{path.relative_to(ROOT)}  {width} × {height} × {channels}")
