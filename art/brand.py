"""Rasterize title cards and variable Miuix symbol outlines into SDF atlases.

The variable-symbol decoder and contour reconstruction are adapted from
miuix-icons-symbol, Copyright 2026 compose-miuix-ui contributors, Apache-2.0.
See art/README.md for the source revision and the external input paths.
"""

import argparse
import functools
import os
import re
from pathlib import Path

import cv2
import numpy as np
import skia
from PIL import Image, ImageDraw, ImageFont
from texture import ROOT, write_texture


def source_path(variable):
    value = os.environ.get(variable)
    if not value:
        raise SystemExit(f"Set {variable} first. See art/README.md.")
    return Path(value).expanduser()


def symbol_path(name):
    return (
        source_path("MIUIX_SOURCE")
        / "miuix-icons-symbol"
        / "src"
        / "commonMain/kotlin/top/yukonga/miuix/kmp/icon/symbol"
        / (name + ".kt")
    )


# The Kotlin data excludes three characters reserved for string syntax.
alphabet = "".join(chr(c) for c in range(33, 127) if c not in (34, 36, 92))


def outline_bytes(a):
    out = bytearray()
    b = 0
    n = 0
    for i in range(0, len(a), 2):
        v = alphabet.index(a[i])
        if i + 1 == len(a):
            out.append((b | (v << n)) & 255)
            break
        v += alphabet.index(a[i + 1]) * 91
        b |= v << n
        n += 13 if v & 8191 > 88 else 14
        while n > 7:
            out.append(b & 255)
            b >>= 8
            n -= 8
    return iter(out)


@functools.cache
def outline(name):
    """Decode contour ends, quadratic control flags, base points and weight deltas."""
    kt = symbol_path(name).read_text(encoding="utf-8")
    data = outline_bytes(re.search(r'encodedData\s*=\s*"([^"]*)"', kt).group(1))

    def uvar():
        x = 0
        n = 0
        while True:
            b = next(data)
            x |= (b & 127) << n
            if b < 128:
                return x
            n += 7

    def signed():
        u = uvar()
        return (u >> 1) ^ -(u & 1)

    nc = uvar()
    n = uvar()
    ends = np.cumsum([uvar() for _ in range(nc)])
    bits = np.unpackbits(
        np.array([next(data) for _ in range((n + 7) // 8)], np.uint8), bitorder="little"
    )
    base, thin, bold = np.array([signed() for _ in range(n * 6)], float).reshape(3, n, 2)
    return ends, bits, np.cumsum(base, axis=0), thin, bold


def path_for(name, wgt):
    """Reconstruct the quadratic curves, inserting implied on-curve midpoints."""
    end, bits, xy, lo, hi = outline(name)
    p = xy + (lo * (330 - wgt) / 180 if wgt < 330 else hi * (wgt - 330) / 370)
    p = p * np.array([1, -1])
    path = skia.Path()
    s = 0
    for e in end:
        pts = list(p[s:e])
        on = list(bits[s:e])
        s = e
        if on[0]:
            start = pts.pop(0)
            on.pop(0)
        elif on[-1]:
            start = pts.pop(-1)
            on.pop(-1)
        else:
            start = (pts[0] + pts[-1]) * 0.5
        path.moveTo(*start)
        ctrl = None
        for a, b in zip(pts, on):
            if b:
                if ctrl is not None:
                    path.quadTo(*ctrl, *a)
                else:
                    path.lineTo(*a)
                ctrl = None
            else:
                if ctrl is not None:
                    path.quadTo(*ctrl, *((ctrl + a) * 0.5))
                ctrl = a
        if ctrl is not None:
            path.quadTo(*ctrl, *start)
        path.close()
    return path


@functools.cache
def extent(name):
    return max(
        max(b.width(), b.height())
        for b in [path_for(name, a).computeTightBounds() for a in (150, 330, 700)]
    )


def drawicon(name, wgt, size):
    path = path_for(name, wgt)
    bound = path.computeTightBounds()
    surf = skia.Surface(size, size)
    c = surf.getCanvas()
    c.clear(skia.ColorBLACK)
    c.translate(size / 2, size / 2)
    sc = size * 0.82 / extent(name)
    c.scale(sc, sc)
    c.translate(-bound.centerX(), -bound.centerY())
    c.drawPath(path, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    return surf.makeImageSnapshot().toarray()[:, :, 0].copy()


def field(a, k=5.5):
    # shader/common.metal decodes the distance using the same 5.5 units per pixel.
    # Subpixel contour coverage retained in the nearest cell.
    m = (a >= 128).astype(np.uint8)
    fi = cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    fo = cv2.distanceTransform(1 - m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    d = (fi - fo - np.where(m, 0.5, -0.5)) + (a.astype(np.float32) / 255 - m)
    return np.clip(np.rint(d * k + 127.5), 0, 255).astype(np.uint8)


names = """Play Pause Music1 Favorites Compass Image Settings Share Download Starred Search Bluetooth
JumpPrevious JumpNext SoundWave VolumeUp Wlan Music2 Album1 Lock Notifications Timer Camera1 Bookmark
CloudFill Mic Cycle LikeSelected Activity DisplayBrightness Folder Link Rocket Phone Speaker Scan
Smile Audio Location Power Edit Computer Calculator HomeScreen FavoritesFill EyeProtection Earphones Theme
Playlist Add Forward Show Save Satellite ZoomOut UploadCloud QuietMode ControlCenter Menu PadDevice
Schedule Print Dialer Key Usb Photos Book Stopwatch RecordingTape Video PrivacyProtectionWatermark DoodlePen
""".split()


def icons():
    # shader/common.metal interpolates the four weight channels in this order.
    tile, cols, rows = 384, 12, 6
    if len(names) != cols * rows:
        raise ValueError("Expected a 12 × 6 symbol grid")
    data = np.zeros((tile * rows, tile * cols, 4), np.uint8)
    for i, name in enumerate(names):
        x, y = (i % cols) * tile, (i // cols) * tile
        for j, weight in enumerate((150, 330, 505, 700)):
            data[y : y + tile, x : x + tile, j] = field(drawicon(name, weight, tile))

    with Image.open(source_path("MIUIX_SOURCE") / "docs/public/Icon.webp") as logo:
        if logo.size != (512, 512):
            raise ValueError("Expected a 512 × 512 Icon.webp")
        write_texture("logo", np.asarray(logo.convert("RGBA")))
    write_texture("icons", data)
    index = ROOT / "shader/icon.idx"
    index.write_text(
        "".join(f"#define IC_{n} {i}\n" for i, n in enumerate(names)), encoding="utf-8"
    )


@functools.lru_cache(maxsize=256)
def font(sz, wt=430, face="mi"):
    path = source_path("JETBRAINS_MONO" if face == "mono" else "MISANS_VF")
    f = ImageFont.truetype(str(path), sz)
    if face == "mi":
        f.set_variation_by_axes([int(wt)])
    return f


def settext(text, sz, wt, sp=0, face="mi"):
    ft = font(sz, wt, face)
    h = int(1.9 * sz)
    w = int(ft.getlength(text) + (len(text) - 1) * sz * sp) + sz
    layer = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(layer)
    x = sz * 0.35
    y = int(sz * 1.35)
    for i, c in enumerate(text):
        dr.text((round(x), y), c, font=ft, anchor="ls", fill=255)
        x += (
            ft.getlength(text[i : i + 2])
            - (ft.getlength(text[i + 1]) if i + 1 < len(text) else 0)
            + sp * sz
        )
    b = layer.getbbox()
    if not b:
        raise ValueError("A title must contain visible characters")
    layer = layer.crop(b)
    return layer


def typography():
    req = []

    def add(n, s, sz=240, w=500, tr=-0.045, f="mi"):
        a = settext(s, sz, w, tr, f)
        req.append((n, a))

    add("Miuix", "Miuix", 1950, 620, -0.026)
    add("Compose", "UI for Compose Multiplatform", 295, 390, -0.025)
    add("Open", "Open source", 190, 360, -0.024)
    add("Repo", "github.com/compose-miuix-ui/miuix", 205, 390, -0.014)
    add("License", "OPEN SOURCE     /     APACHE 2.0", 114, 400, 0.072, "mono")
    add("Built", "Built with Kotlin", 320, 500, -0.027)
    add("Var", "Variable", 585, 530, -0.027)
    add("Symbols", "symbols", 585, 530, -0.027)
    add("VarSymbols", "Variable symbols", 250, 430, -0.025)
    add("Weight", "WEIGHT", 140, 400, 0.075, "mono")
    add("Continuous", "Continuous", 465, 540, -0.027)
    add("Corners", "corners", 465, 540, -0.027)
    add("Squircle", "Squircle", 650, 540, -0.027)
    add("Glass", "Glass", 920, 550, -0.027)
    add("MGlass", "Miuix Glass", 680, 510, -0.027)
    add("Dynamic", "Dynamic color", 430, 510, -0.027)
    add("Light", "Light", 380, 520, -0.027)
    add("Dark", "Dark", 380, 520, -0.027)
    add("Screen", "For every screen.", 436, 520, -0.027)
    add("Every", "Every screen.", 475, 560, -0.027)
    add("One", "One codebase.", 475, 560, -0.027)
    add("Android", "Android", 180, 430, -0.03)
    add("iOS", "iOS", 180, 430, -0.03)
    add("macOS", "macOS", 180, 430, -0.03)
    add("Desktop", "Desktop", 180, 430, -0.03)
    add("Web", "Web", 180, 430, -0.03)
    add("InTune", "In tune.", 570, 540, -0.027)
    for n, s in [
        ("Code1", "Symbol("),
        ("Code2", "MiuixIcons.Symbol."),
        ("Code3", "Play"),
        ("Code4", '"Play"'),
        ("Code5", "weight"),
        ("Code6", "="),
        ("Code7", ")"),
        ("Code8", ","),
        ("Code9", "f"),
        ("Code10", "("),
        ("Code11", "Symbol"),
    ]:
        add(n, s, 225, 400, -0.028, "mono")
    for i in range(10):
        add("N" + str(i), str(i), 265, 430, 0, "mono")
    for n, s in [
        ("Blue", "Blue Hour"),
        ("Ember", "Afterglow"),
        ("Verd", "Canopy"),
        ("Lilac", "Daydream"),
        ("Ultr", "Ultramarine"),
        ("Eclipse", "Eclipse"),
        ("Signal", "Signal"),
        ("Still", "Still Life"),
        ("Tune", "In Tune"),
        ("Miuixfm", "Miuix FM"),
        ("Settings", "Sound"),
        ("Queue", "Up next"),
        ("Now", "Now playing"),
        ("Auto", "Autoplay"),
        ("Audio", "Spatial audio"),
        ("Mix", "Crossfade"),
        ("Lib", "Library"),
        ("Fav", "Favorites"),
        ("Btooth", "Bluetooth"),
        ("Volume", "Volume"),
    ]:
        add(n, s, 225, 485, -0.022)
    for n, s in [
        ("Single", "Miuix"),
        ("Date", "Today"),
        ("Album", "Miuix Originals"),
        ("Time", "0:24"),
        ("Run", "0:42"),
        ("Atmo", "Ambient"),
        ("Sound", "Sound"),
        ("Stereo", "Stereo"),
        ("Live", "Live"),
        ("EQ", "Equalizer"),
        ("Detail", "Sound effects"),
        ("HiFi", "High quality"),
        ("Off", "Off"),
        ("Mono", "Mono"),
        ("Bass", "Bass"),
        ("Treble", "Treble"),
        ("Body", "Balanced"),
        ("Voice", "Vocal"),
        ("Music", "Music"),
        ("Next", "Next"),
        ("Movie", "Movie"),
        ("Save", "Save"),
        ("Play", "Play"),
        ("Repeat", "Repeat"),
    ]:
        add(n, s, 166, 390, -0.02)
    # Pack the tallest rows first. Gutters leave space for distances outside the ink.
    W = 8192
    atlas = np.zeros((8192, W), np.uint8)
    x = y = top = 0
    m = 44
    idx = []
    idx.append("#define TY_W 8192.")
    for key, lay in sorted(req, key=lambda z: z[1].height, reverse=True):
        w, h = lay.size
        if w + 2 * m > W:
            raise ValueError(f"{key} is too wide for the atlas")
        if x + w + 2 * m > W:
            y = top
            x = 0
        if y + h + 2 * m > atlas.shape[0]:
            raise ValueError("Too many title rows for the atlas")
        a = field(np.pad(np.array(lay), m))
        atlas[y : y + h + 2 * m, x : x + w + 2 * m] = a
        idx.append(f"#define T_{key} float4({x + m}.,{y + m}.,{w}.,{h}.)")
        top = max(top, y + h + 2 * m)
        x += w + 2 * m
    write_texture("type", atlas[:top, :])
    idx.append(f"#define TY_H {top}.")
    idx.append(
        "constant float4 figures[] = {" + ", ".join("T_N" + str(i) for i in range(10)) + "};"
    )
    (ROOT / "shader/type.idx").write_text("\n".join(idx) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["text", "icons", "all"])
    args = parser.parse_args()
    if args.target in ("icons", "all"):
        icons()
    if args.target in ("text", "all"):
        typography()
