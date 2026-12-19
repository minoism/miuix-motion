"""Draw the three music app screens. Dimensions are logical points before scaling."""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageDraw

out = Path(__file__).resolve().parent
covers = out.parent / "covers"
sys.path.insert(0, str(out.parents[1] / "art"))
from brand import drawicon, font  # noqa: E402

icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
paper = "#f5f5f6"
white = "#ffffff"
ink = "#101114"
blue = "#3478ff"
muted = "#73757b"
dim = "#8c8e96"
line = "#eaeaec"


def start(w, h, k, bg):
    global im, dr, s
    s = k
    im = Image.new("RGB", (w * k, h * k), bg)
    dr = ImageDraw.Draw(im)


def sc(t):
    return round(t * s)


def rr(x, y, w, h, r, c):
    dr.rounded_rectangle((sc(x), sc(y), sc(x + w) - 1, sc(y + h) - 1), radius=sc(r), fill=c)


def circle(x, y, r, c):
    rr(x - r, y - r, r * 2, r * 2, r, c)


def txt(x, y, t, z=17, wt=440, c=ink, align="l"):
    ft = font(sc(z), wt)
    t = str(t)
    box = ft.getbbox("Hgj", anchor="ls")
    dr.text((sc(x), round(sc(y) - (box[3] + box[1]) / 2)), t, font=ft, anchor=align + "s", fill=c)


def ico(x, y, name, z, c=ink, wt=395, rot=0):
    a = Image.fromarray(drawicon(name, wt, sc(z / 0.82)))
    if rot:
        a = a.rotate(rot)
    im.paste(
        c,
        (
            round(sc(x) - a.width / 2),
            round(sc(y) - a.height / 2),
            round(sc(x) - a.width / 2) + a.width,
            round(sc(y) - a.height / 2) + a.height,
        ),
        a,
    )


def art(x, y, k, i=0, r=12):
    a = (
        Image.open(covers / (str(i) + ".png"))
        .convert("RGB")
        .resize((sc(k), sc(k)), Image.Resampling.LANCZOS)
    )
    mask = Image.new("L", a.size)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, a.width - 1, a.height - 1), radius=sc(r), fill=255
    )
    im.paste(a, (sc(x), sc(y)), mask)


def switch(x, y, on=True):
    rr(x, y - 14, 49, 28, 14, blue if on else "#e3e4e7")
    circle(x + (35 if on else 14), y, 10, white)


def slider(x, y, w, h, v, b="#ececef", c=blue):
    rr(x, y - h * 0.5, w, h, h * 0.5, b)
    v = max(h, w * v)
    rr(x, y - h * 0.5, v, h, h * 0.5, c)
    circle(x + v - h * 0.5, y, h * 0.36, white)


def seg(x, y, w, h, options, sel):
    rr(x, y, w, h, 12, "#efeff1")
    k = (w - 8) / len(options)
    rr(x + 4 + sel * k, y + 4, k, h - 8, 8, white)
    for n, label in enumerate(options):
        txt(
            x + 4 + (n + 0.5) * k,
            y + h * 0.5 - 1,
            label,
            14,
            515 if n == sel else 380,
            ink if n == sel else "#66686f",
            "m",
        )


def controls(x, y, r, gap, fg=ink):
    ico(x - gap, y, "JumpNext", r * 0.87, fg, 443)
    circle(x, y, r, blue)
    ico(x, y, "Pause", r * 0.87, white, 596)
    ico(x + gap, y, "JumpPrevious", r * 0.87, fg, 443)


def status(width, dark=False):
    c = white if dark else ink
    txt(29, 23, "9:41", 14, 565, c)
    if not dark:
        ico(width - 100, 24, "SignalStrength", 15, c, 426)
    ico(width - 76, 24, "Wlan", 17, c, 410)
    rr(width - 52, 18, 25, 12, 3, c)
    rr(width - 25.5, 21, 1.75, 6, 1, c)
    txt(width - 39.5, 23.7, "96", 9.6, 600, ink if dark else white, "m")


def save(name):
    im.save(out / (name + ".png"), icc_profile=icc, compress_level=2)
    print(f"{name}.png  {im.width} × {im.height}")


def phone():
    start(400, 864, 3, paper)
    status(400)
    ico(28, 66, "ChevronBackward", 21, ink, 385)
    ico(365, 66, "More", 21, ink, 430)
    txt(27, 109, "Sound", 35, 479)
    # These card edges must agree with the cutouts used in assembly.metal.
    for a, b in ((148, 328), (344, 564), (580, 708), (724, 804)):
        rr(16, a, 368, b - a, 22, white)
    art(34, 166, 104, 0, 14)
    txt(157, 184, "Blue Hour", 23, 503)
    txt(157, 211, "Miuix", 16, 390, muted)
    ico(352, 184, "FavoritesFill", 23, blue)
    controls(254, 248, 22, 76)
    txt(34, 296, "0:24", 13, 400, muted)
    slider(76, 297, 246, 19, 24 / 42)
    txt(366, 296, "0:42", 13, 400, muted, "r")
    txt(34, 374, "Equalizer", 18, 464)
    switch(317, 375)
    seg(34, 404, 332, 43, ["Balanced", "Vocal", "Custom"], 2)
    for y, n, v, label in [(481, "Bass", 0.70, "+4 dB"), (529, "Treble", 0.60, "+2 dB")]:
        txt(35, y - 1, n, 16, 416)
        slider(109, y, 196, 24, v)
        txt(366, y - 1, label, 14, 390, muted, "r")
    txt(35, 611, "Spatial audio", 17, 447)
    switch(317, 612)
    rr(35, 644, 330, 0.75, 0.2, line)
    txt(35, 675, "Autoplay", 17, 447)
    switch(317, 676, False)
    circle(57, 764, 22, "#e9f1ff")
    ico(57, 764, "Earphones", 23, blue, 412)
    txt(94, 751, "Audio output", 17, 465)
    txt(94, 775, "Bluetooth headphones", 14, 374, muted)
    ico(355, 764, "ChevronForward", 15, dim, 340)
    rr(140, 844, 120, 5, 2.5, "#25272c")
    save("phone")


def tablet():
    global im, dr
    start(760, 1000, 2, "#07080b")
    yy, xx = np.indices((1000, 760), dtype=np.float32)
    d = np.exp(-(((xx - 330) / 435) ** 2 + ((yy - 255) / 363) ** 2))
    e = np.exp(-(((xx - 591) / 340) ** 2 + ((yy - 476) / 300) ** 2))
    a = (
        np.array([6, 7, 10])
        + np.array([12, 29, 85]) * d[:, :, None]
        + np.array([11, 17, 29]) * e[:, :, None]
    )
    im = Image.fromarray(np.uint8(a)).resize((1520, 2000), Image.Resampling.BICUBIC)
    dr = ImageDraw.Draw(im)
    status(760, True)
    ico(58, 79, "CollapseList", 26, white, 360, 180)
    txt(380, 76, "Now playing", 23, 487, white, "m")
    ico(702, 79, "More", 24, white, 440, 90)
    art(125, 131, 510, 0, 29)
    txt(125, 696, "Blue Hour", 39, 505, white)
    txt(125, 739, "Miuix", 23, 384, "#bec4d0")
    ico(546, 711, "Share", 28, white, 380)
    ico(614, 711, "FavoritesFill", 32, "#478bff")
    slider(125, 792, 510, 23, 24 / 42, "#373a42", "#3478ff")
    txt(125, 823, "0:24", 15, 390, "#bdc1cc")
    txt(635, 823, "0:42", 15, 390, "#bdc1cc", "r")
    controls(380, 892, 40, 116, white)
    ico(151, 892, "Earphones", 27, white, 390)
    ico(609, 892, "Playlist", 27, white, 390)
    rr(272, 980, 216, 5, 2.5, "#f6f6f9")
    save("tablet")


def desktop():
    start(1240, 800, 2, "#f6f6f7")
    rr(0, 0, 244, 800, 0, "#efeff1")
    rr(243.5, 0, 0.5, 800, 0, "#dedfe2")
    for i, c in enumerate(["#ff5f57", "#ffbc2e", "#28c840"]):
        circle(24 + 20 * i, 26, 6.3, c)
    ico(210, 26, "Sidebar", 19, "#606269", 355)
    rr(20, 65, 204, 40, 20, "#e4e4e7")
    ico(42, 85, "Search", 16, "#7d7e84", 365)
    txt(60, 84, "Search", 15, 368, "#85858a")
    txt(29, 148, "Library", 15, 472, "#858c9d")
    rr(16, 171, 212, 46, 14, "#dfe8fa")
    for i, (name, label) in enumerate(
        [
            ("SoundWave", "Now playing"),
            ("Music1", "Songs"),
            ("Favorites", "Favorites"),
            ("Activity", "Recently played"),
            ("Download", "Downloads"),
        ]
    ):
        c = blue if i == 0 else ink
        ico(42, 194 + i * 50, name, 19, c, 405)
        txt(67, 193 + i * 50, label, 17, 454 if not i else 412, c)
    txt(29, 467, "Playlists", 15, 472, "#858c9d")
    ico(207, 468, "Add", 15, "#666975", 350)
    for i, (name, title) in enumerate([("Playlist", "On repeat"), ("Bookmark", "Focus")]):
        ico(42, 515 + i * 50, name, 19, ink, 391)
        txt(67, 514 + i * 50, title, 17, 409)
    for i, (name, title) in enumerate([("Tune", "Sound"), ("Settings", "Settings")]):
        ico(42, 696 + i * 50, name, 19, ink, 393)
        txt(67, 695 + i * 50, title, 17, 419)
    ico(284, 33, "ChevronBackward", 18, ink, 367)
    ico(330, 33, "ChevronForward", 18, "#a5a6ad", 367)
    txt(740, 31, "Music", 15, 458, "#494b51", "m")
    ico(1138, 34, "Share", 19, ink, 374)
    ico(1188, 34, "More", 20, ink, 393, 90)
    txt(280, 92, "Now playing", 37, 486)
    art(280, 144, 438, 0, 26)
    txt(280, 618, "Blue Hour", 31, 506)
    txt(280, 656, "Miuix", 20, 382, muted)
    ico(693, 638, "FavoritesFill", 29, blue)
    rr(748, 144, 456, 346, 24, white)
    txt(772, 181, "Up next", 24, 493)
    ico(1165, 183, "Playlist", 22, muted, 392)
    for i, (name, dur) in enumerate(
        [("Afterglow", "2:56"), ("Canopy", "3:22"), ("Daydream", "3:48")]
    ):
        y = 248 + i * 88
        art(772, y - 31, 62, i + 1, 12)
        txt(853, y - 13, name, 19, 465)
        txt(853, y + 14, "Miuix", 15, 376, muted)
        txt(1127, y - 1, dur, 15, 377, muted, "r")
        ico(1166, y, "More", 17, muted, 407, 90)
        if i < 2:
            rr(853, y + 44, 324, 0.5, 0.1, "#e6e6e9")
    rr(748, 508, 456, 165, 24, white)
    txt(772, 548, "Spatial audio", 19, 461)
    switch(1131, 548)
    rr(772, 589, 408, 0.75, 0.25, line)
    txt(772, 629, "Equalizer", 19, 461)
    txt(1147, 629, "Custom", 16, 375, muted, "r")
    ico(1170, 631, "ChevronForward", 15, dim, 372)
    rr(268, 698, 948, 83, 23, white)
    controls(378, 739, 25, 63)
    txt(497, 738, "0:24", 14, 420, muted)
    slider(545, 739, 368, 18, 24 / 42)
    txt(927, 738, "0:42", 14, 420, muted)
    ico(1023, 739, "VolumeUp", 20, ink, 384)
    slider(1048, 739, 139, 18, 0.74)
    save("desktop")


if __name__ == "__main__":
    screens = {"phone": phone, "desktop": desktop, "tablet": tablet}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="phone, desktop or tablet. Default: all three")
    args = parser.parse_args()
    for name in args.names or screens:
        if name not in screens:
            parser.error(f"Unknown screen {name}")
        screens[name]()
