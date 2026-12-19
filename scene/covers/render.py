"""Render the four procedural album sleeves on the CPU with a C++17 compiler."""

import argparse
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
from PIL import Image, ImageCms

HERE = Path(__file__).resolve().parent
# (shape and lighting family, geometry variation, twist angle in radians)
THEMES = [
    (0, 2, 0.03),  # Blue Hour
    (1, 1, 0.30),  # Afterglow
    (2, 0, 0.30),  # Canopy
    (3, 2, 1.50),  # Daydream
]
cv.setNumThreads(3)
srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def show(studio, size, m, v, p, sup=2, grain=0.012):
    """Combine two bloom radii, compress highlights and add deterministic fine grain."""
    n = size * sup
    c = (
        np.frombuffer(
            subprocess.check_output([studio, str(n), str(m), str(v), str(p)]), dtype=np.float32
        )
        .reshape(n, n, 3)
        .copy()
    )
    c = np.maximum(c, 0)
    b = np.minimum(np.maximum(c - 0.84, 0), 0.72)
    for w, g in [(n * 0.004, 0.16), (n * 0.023, 0.22)]:
        t = cv.resize(b, (size // 3, size // 3), interpolation=cv.INTER_AREA)
        t = cv.GaussianBlur(t, (0, 0), max(0.52, w / (3 * sup)))
        c += cv.resize(t, (n, n), interpolation=cv.INTER_LINEAR) * g
    c = np.minimum(0.87, c) + 0.13 * (1.0 - np.exp(-np.maximum(0.0, c - 0.87) / 0.14))
    if sup > 1:
        c = cv.resize(c, (size, size), interpolation=cv.INTER_AREA)
    r = np.random.default_rng(540 + m)
    noise = r.standard_normal((size, size, 1), np.float32) * grain
    c += noise * (0.34 + 0.66 * np.minimum(1, c * 7))
    return Image.fromarray(np.clip(np.rint(c * 255), 0, 255).astype(np.uint8))


def render(indices):
    with TemporaryDirectory() as tmp:
        studio = Path(tmp) / "studio"
        subprocess.run(
            [
                os.environ.get("CXX", "c++"),
                "-std=c++17",
                "-O3",
                "-ffast-math",
                "-pthread",
                str(HERE / "studio.cpp"),
                "-o",
                str(studio),
            ],
            check=True,
        )
        for i in indices:
            image = show(studio, 1400, *THEMES[i])
            image.save(HERE / f"{i}.png", compress_level=4, icc_profile=srgb)
            print(f"{i}.png  {image.width} × {image.height}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("indices", type=int, nargs="*", help="0, 1, 2 or 3. Default: all four")
    args = parser.parse_args()
    if any(i not in range(len(THEMES)) for i in args.indices):
        parser.error("Expected indices from 0 to 3")
    render(args.indices or range(len(THEMES)))
