import sys, os, numpy as np, soundfile as sf, glob, time, math
from scipy import signal as sg
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import pedalboard as pd
import pyloudnorm as pyln
from functools import lru_cache

clock = time.time()


def log(*s):
    print(round(time.time() - clock, 2), *s, flush=True)


S = 48000
N = S * 42
rng = np.random.default_rng(3098)


def U(a=0, b=1):
    return rng.uniform(a, b)


def w(d):
    return np.arange(round(S * d)) / S


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def db(d):
    return 10 ** (d / 20)


def rms(x):
    return (np.mean(x**2)) ** 0.5


def uni(x):
    return x / (0.000001 + np.max(abs(x)))


def fix(x, r=0.25):
    return x * (r / (0.00001 + rms(x)))


def st(x):
    return x if x.ndim == 2 else np.column_stack((x, x))


def filt(x, f, k="lowpass", order=2):
    return sg.sosfilt(sg.butter(order, f, k, fs=S, output="sos"), x, axis=0)


def lp(x, f, o=2):
    return filt(x, f, "lowpass", o)


def hp(x, f, o=2):
    return filt(x, f, "highpass", o)


def bp(x, f, g, o=2):
    return filt(x, (f, g), "bandpass", o)


def ctrl(x, *xy):
    return np.interp(x, xy[::2], xy[1::2])


def smooth(x):
    q = np.clip(x, 0, 1)
    return q * q * (3 - 2 * q)


def env(x, a=0.001, r=0.01):
    e = smooth(w(len(x) / S) / a) * smooth(w(len(x) / S)[::-1] / r)
    return x * (e[:, None] if x.ndim == 2 else e)


def vel(p, *a):
    return ctrl(p, *a)


def wid(x, b=1):
    m = x.mean(axis=1, keepdims=True)
    return m + (x - m) * b


def shift(x, d):
    return np.roll(x, round(d * S), axis=0) * ((np.arange(N) >= round(d * S))[:, None])


tau = np.pi * 2
sin = np.sin
ex = np.exp
names = "kick drum hat live sub bass core color wash vox lead arc air contact space echo room"
tracks = {k: np.zeros((N, 2), "f") for k in names.split()}


def put(bus, p, x, v=1, pan=0, verb=0, echo=0, room=0):
    i = round(S * p)
    j = min(N, i + len(x))
    b = max(0, i)
    if j <= b:
        return
    z = st(x[b - i : j - i]) * v * np.sqrt([1 - pan, 1 + pan])
    tracks[bus][b:j] += z
    if verb:
        tracks["space"][b:j] += z * verb
    if echo:
        tracks["echo"][b:j] += z * echo
    if room:
        tracks["room"][b:j] += z * room


import json
from pathlib import Path

manifest = json.loads(Path("samples.json").read_text())


def bank(pack):
    return {v["key"]: str(Path("samples") / pack / v["name"]) for v in manifest if v["pack"] == pack}


loops = bank("drum")
breaks = list(bank("breakbeat-125bpm").values())
vocs = bank("vocal-adlib-samples")


@lru_cache(None)
def read(f):
    x, s = sf.read(f, always_2d=True, dtype="float32")
    if s != S:
        x = sg.resample_poly(x, S, s, axis=0)
    return st(x[:, 0]) if x.shape[1] == 1 else x


def cvt(x, n):
    return sg.resample(x, int(n), axis=0)


def sound(s, rate=1, offset=0, dur=None):
    f = (
        loops[s]
        if type(s) == int
        else (vocs[s] if s in vocs else next(z for z in breaks if z.endswith("/" + s + ".wav")))
    )
    a = read(f)
    x = a[round(offset * S) : round((offset + dur * rate) * S) if dur else None]
    return uni(cvt(x, len(x) / rate)) if rate != 1 else uni(x)


def live(n, bar, t, dur, v, h=250, l=14800, pan=0):
    x = read(loops[n])
    length = len(x) / S
    src = cvt(x, S * round(length / 2) * 2)
    z = np.tile(src, (4, 1))[round(bar * 2 * S) : round((bar * 2 + dur) * S)]
    z = env(bp(z, h, l), 0.001, 0.012)
    z = fix(z, 0.14)
    put("live", t, z, v, pan, 0, 0, 0.18)


def perc():
    # pitched electronic kick under the same room sound throughout the film
    t = w(0.48)
    phase = (
        t * 46.25
        + 114 * 0.026 * (1 - ex(-t / 0.026))
        + 339 * 0.003 * (1 - ex(-t / 0.003))
        + 8.6 * 0.098 * (1 - ex(-t / 0.098))
    )
    k = sin(tau * phase + 0.24) * ex(-t * 7) * smooth((0.427 - t) / 0.16)
    k = env(0.8 * np.tanh(1.77 * k), 0.0003, 0.025)
    tick = hp(sound("Ca Kick01", 1.06).mean(1), 92)
    kick = k.copy()
    kick[: len(tick)] += tick * 0.66
    kick += bp(rng.normal(size=len(k)), 1050, 8000) * ex(-t / 0.0067) * 0.24
    kick = uni(np.tanh(kick * 1.16))
    sn1 = env(hp(sound("Cb Snare02", 0.84, dur=0.36), 140), 0.0005, 0.086)
    sn2 = env(hp(sound("Ca Snare01", 1.09, dur=0.35), 330), 0.0005, 0.088)
    tt = w(0.21)

    def clap():
        y = bp(rng.normal(size=(len(tt), 2)), 970, 8800, 2)
        e = ex(-tt / 0.046) * 0.40
        for f in [0.0, 0.007, 0.013, 0.021]:
            e += 1.46 * ex(-abs(tt - f) / 0.0033)
        return uni(y * e[:, None])

    cl = clap()
    hat = env(hp(sound("Ca OpHat02", 0.978, dur=0.24), 6500), 0.001, 0.033)
    hat2 = env(hp(sound("Cb ClHat02", 0.885, dur=0.15), 6700), 0.001, 0.031)
    tam = env(hp(sound("Ca Tamb02", 1.05), 4400), 0.001, 0.061)
    for i in range(76):
        p = i * 0.5
        v = vel(p, 0, 0.61, 1, 0.91, 7, 0.95, 18, 0.975, 19, 1, 29, 1, 37.5, 0.96)
        put("kick", p, kick, v * (1 if i % 4 == 2 else 0.925), 0, 0, 0, 0.026)
        if i % 2:
            a = vel(p, 0.5, 0.34, 1.5, 0.54, 5.5, 0.68, 11, 0.78, 19, 0.87, 27, 0.91, 37, 0.97)
            put("drum", p + 0.005, sn1, a * 0.51, 0.014, 0.065, 0, 0.21)
            put("drum", p - 0.006, sn2, a * 0.37, -0.05, 0.10, 0, 0.11)
            put("drum", p + 0.002, cl, a * 0.38, 0.02, 0.13, 0, 0.12)
            if i >= 18:
                put("drum", p + 0.014, cl[:, ::-1], 0.144, -0.27, 0.09)
        ht = vel(
            p, 0, 0.05, 1, 0.13, 5, 0.195, 8, 0.28, 13, 0.295, 18.75, 0.31, 19, 0.38, 27, 0.42, 37, 0.42
        )
        put("hat", p + 0.25 + U(0.000, 0.005), hat, ht * (1 if i % 2 else 0.83), -0.22, 0.048, 0, 0.09)
        if i > 4:
            put("hat", p + 0.134, hat2, ht * U(0.17, 0.32), 0.29)
            put("hat", p + 0.386, hat2, ht * U(0.23, 0.43), 0.33)
        if p >= 11:
            put("hat", p + 0.248, tam, ht * (0.37 if i % 2 else 0.23), 0.39, 0.1)
    # Musicians enter one at a time. Each new texture keeps the previous pocket.
    for j in range(9):
        p = 1 + 4 * j
        live(
            18 if j < 3 else 20,
            (j * 2) % 4,
            p,
            4,
            0.31 if j < 2 else (0.42 if j < 4 else 0.52),
            490,
            8800,
            0.086,
        )
        if j >= 1:
            live(6, (j * 2) % 4, p, 4, 0.155 if j < 4 else 0.218, 3700, 14400, -0.28)
        if j >= 2:
            live(3 if j % 2 else 10, 0, p, 4, 0.131 if j < 5 else 0.205, 490, 6700, 0.3)
        if j >= 4:
            live(13, (j * 2) % 4, p, 4, 0.38 if j < 6 else 0.49, 215, 10000, 0.04)
    live(20, 0, 37, 1, 0.51, 430)
    live(13, 0, 37, 1, 0.47)
    for p in [
        10.75,
        11,
        11.25,
        13.5,
        14.5,
        19,
        21.5,
        22.5,
        23.5,
        24.5,
        25.5,
        26.5,
        27.5,
        29.5,
        32,
        34.5,
        35,
        35.5,
        36,
        36.5,
        37,
    ]:
        put("drum", p - 0.001, cl, 0.128 if p < 19 else 0.215, -0.3 if p % 0.5 else 0.3, 0.14)
    for p, n in [(8.5, 40), (14.5, 2), (18, 12), (25.5, 40), (32, 12), (37, 2)]:
        bar = 1 if p in [18, 32, 37] else 0.5
        x = read(loops[n])
        x = cvt(x, 2 * S)
        y = env(hp(x[-round(S * bar) :], 205), 0.01, 0.016)
        put("drum", p, fix(y, 0.102), 0.83 if p >= 18 else 0.61, 0.02, 0.12, 0, 0.13)
    for p, d in [(15, 4), (33, 5)]:
        for i in range(int(d * 8)):
            a = i / (d * 8)
            time = p + i * 0.125
            y = sn2[:5000]
            put(
                "drum",
                time,
                env(y, 0.0004, 0.022),
                (0.018 + 0.135 * a**3) * (0.57 if i % 2 else 1),
                0.51 * sin(i * 0.89),
                0.105,
            )
    log("perc")


# Pitch centre F#; the same two suspension notes pass under each turn.
H = {
    "F": (30, [49, 57, 61, 64, 68]),
    "D": (26, [50, 57, 61, 64, 66]),
    "A": (33, [52, 57, 59, 61, 68]),
    "E": (28, [47, 56, 59, 64, 66]),
    "B": (35, [50, 54, 57, 61, 64]),
    "C": (25, [52, 57, 59, 61, 64]),
}
bars = (
    [(0, "E", 1)]
    + [(i * 2 + 1, c, 2) for i, c in enumerate("FDAEFDBDE" + "FDAEFDAED")]
    + [(37, "E", 1), (38, "F", 4)]
)


def groove():
    for i, (p, c, d) in enumerate(bars):
        n, h = H[c]
        t = w(d + 0.032 if p < 38 else d)
        u = t % 2
        # Wide-banded bass pick, pure sub and running motor locked by a common oscillator.
        pat = [(0, 0), (0.375, 0), (0.75, 0), (0.875, 12), (1.125, 0), (1.375, 0), (1.75, 7), (1.88, 12)]
        if p == 38:
            pat = [(0, 0)]
        if i % 4 == 1 and p != 38:
            pat[-2:] = [(1.625, 7), (1.75, 12)]
        events = np.array([k for k, j in pat])
        ofs = np.array([j for k, j in pat])
        ids = np.searchsorted(events, t, side="right") - 1
        delta = t - events[ids]
        offset = ofs[ids]
        osc = np.cumsum(hz(n) * 2 ** ((offset + 1.85 * ex(-delta / 0.015)) / 12)) / S
        rt = hz(n) * t
        sub = sin(tau * rt) * 0.87 + sin(tau * rt * 2 + 0.23) * 0.215 + sin(tau * rt * 3) * 0.105
        sub *= 0.86 + 0.14 * ex(-delta * 13)
        col = (
            sin(tau * osc + 1.07 * sin(tau * osc + 0.18))
            + 0.41 * sin(tau * osc * 2)
            + 0.17 * sin(tau * osc * 3)
        )
        bass = (
            sin(2 * tau * osc + 0.18)
            + 0.48 * sin(3 * tau * osc)
            + 0.23 * sin(4 * tau * osc + sin(tau * osc * 2) * 0.73)
            + 0.21 * sin(5 * tau * osc + 0.13)
        )
        pick = (np.mod(osc * 2, 1) - 0.5) * 1.43 + sin(osc * tau * 6) * 0.198
        v = ctrl(p, 0, 0.62, 1, 0.92, 7, 0.95, 15, 0.97, 19, 1, 27, 1.06, 38, 1.02)
        y = np.tanh(1.62 * bass + 0.48 * col + 0.69 * lp(pick, 1640) * ex(-delta / 0.055))
        y = 0.51 * hp(y, 72) + 0.49 * bp(y, 92, 1090)
        y *= 0.44 + 0.56 * ex(-delta / 0.142)
        if p == 38:
            y *= ex(-t * 1.86)
            sub *= ex(-t * 1.37)
        put("bass", p, env(y, 0.003, 0.047), v * 0.39)
        put("sub", p, env(sub, 0.005, 0.048), v * 0.405)
    log("engine")


def saw(x):
    u = x - np.floor(x + 0.5)
    return 2 * u - 0.985 * np.sign(u) * np.maximum(abs(u) * 2 - 0.967, 0) ** 2 / (0.033**2)


def supersaw(t, notes, unit=1, det=0.009):
    out = np.zeros((len(t), 2), "f")
    for i, note in enumerate(notes):
        f = hz(note)
        for j in range(unit):
            pan = U(-0.1, 0.1) if j == 0 else (0.78 if j % 2 else -0.78)
            freq = f * (1 + U(-det, det)) if j else f
            a = freq * t + U() + U(0.027, 0.082) * sin(t * U(1.45, 4.4) + U(0, 5))
            z = saw(a) * 0.82 + sin(a * tau) * 0.74
            out += z[:, None] * np.sqrt([1 - pan, 1 + pan])
    return fix(out, 0.42)


def cloud():
    for i, (p, c, d) in enumerate(bars):
        n, h = H[c]
        t = w(d if p >= 38 else d + 0.17)
        u = t[:, None]
        z = supersaw(t, h, 3)
        lpf = ctrl(
            p,
            0,
            710,
            1,
            750,
            5,
            1060,
            11,
            1600,
            15,
            1860,
            17,
            2360,
            19,
            3400,
            23,
            3960,
            27,
            4390,
            33,
            5100,
            37,
            5700,
            38,
            3300,
        )
        slow = lp(z, 490)
        chord = lp(z, lpf, 3)
        # Dotted gate creates a sustained groove separate from the downbeats
        gates = np.array([0, 0.378, 0.755, 1.01, 1.25, 1.63, 1.757])
        if i % 4 in [2, 3]:
            gates = np.array([0, 0.254, 0.631, 0.755, 1, 1.38, 1.752])
        if p == 38:
            gates = np.array([0])
        delta = u - gates[np.searchsorted(gates, u, side="right") - 1]
        step = 0.22 + 0.78 * ex(-delta * 10.5) * smooth(delta / 0.008)
        y = chord * step + 0.34 * slow
        if p == 38:
            y = 0.55 * chord * ex(-u * 1.85) + 0.48 * slow * ex(-u * 1.71)
        v = ctrl(
            p, 0, 0.154, 1, 0.18, 3, 0.231, 9, 0.26, 15, 0.276, 19, 0.336, 27, 0.375, 33, 0.406, 38, 0.45
        )
        put("core", p, env(hp(np.tanh(y * 1.46), 139), 0.011, 0.16), v, 0, 0.175, 0.062)
        # stack of upper harmonics with a continually widening field
        high = supersaw(t, [h[1] + 12, h[2] + 12, h[3] + 12, h[4] + 12], 3, 0.012)
        hi = bp(high, 660, lpf * 1.42)
        hi *= 0.58 + 0.34 * np.sin(tau * u * 2 - 1.22) + 0.21 * step
        if p >= 38:
            hi *= ex(-u * 1.995)
        put(
            "color",
            p,
            env(hi, 0.041, 0.139),
            ctrl(
                p,
                0,
                0.006,
                3,
                0.043,
                9,
                0.063,
                15,
                0.09,
                17,
                0.134,
                19,
                0.191,
                25,
                0.196,
                27,
                0.246,
                31,
                0.27,
                37,
                0.281,
                38,
                0.176,
            ),
            0,
            0.289,
            0.039,
        )
        pad = lp(z, 1770) * 0.57 + lp(high, 1405) * 0.46
        if p == 38:
            pad *= ex(-u * 1.2)
        put("wash", p, env(pad, 0.14, 0.161), 0.154 if p < 19 else 0.191, 0, 0.391)
    log("harmony")


def running():
    # One ascending figure spun from the same chord voicing; articulation opens by degrees
    for i, (p, c, d) in enumerate(bars):
        n, h = H[c]
        if p >= 38:
            break
        for j in range(d * 8):
            k = j % 16
            idx = [0, 2, 3, 4, 2, 3, 4, 1, 0, 2, 3, 4, 2, 3, 1, 4][k]
            pitch = h[idx] + (12 if idx == 0 or (k in [3, 11, 14] and p >= 15) else 0)
            t = w(0.206)
            a = hz(pitch) * t
            peel = saw(a) + 0.49 * sin(tau * a) + 0.24 * sin(tau * 2 * a + 0.22)
            top = ctrl(p + j / 8, 0, 480, 4, 910, 8, 1880, 15, 2420, 19, 3890, 33, 5400)
            dur = 0.058 + 0.022 * (k % 3 == 1) + 0.017 * (p >= 19)
            z = lp(peel, top) * ex(-t / dur)
            amp = ctrl(
                p + j / 8,
                0,
                0.011,
                3,
                0.039,
                6,
                0.084,
                9,
                0.11,
                15,
                0.121,
                19,
                0.132,
                27,
                0.139,
                35,
                0.16,
            )
            put(
                "lead",
                p + j / 8 + 0.008 * (k % 2),
                env(z, 0.004, 0.035),
                amp * [0.73, 1.04, 0.68, 1, 0.91, 0.73, 1, 0.77][k % 8],
                0.49 * sin(tau * k / 8),
                0.21,
                0.24,
            )
    log("sequence")


# Source offset and pitch taken from individual sung vowels, no words
VO = {
    "ou": ("C110BPM2", 0.033, 68.07),
    "mm": ("C110BPM8", 0.129, 67.97),
    "aa": ("C110BPM12", 0.39, 69.95),
    "eh": ("C110BPM3", 0.012, 67),
    "ya": ("C110BPM15", 0.008, 71.34),
    "ah": ("C110BPM13", 0.029, 74.34),
    "i": ("C110BPM19", 0, 59.6),
    "ai": ("C110BPM20", 0.001, 63.69),
    "ay": ("C110BPM17", 0.002, 56.02),
    "oh": ("C110BPM1", 0.29, 67.18),
    "oo": ("C110BPM1", 1.55, 60.02),
    "sh": ("C110BPM5", 0.014, 59.9),
    "ei": ("C110BPM6", 0.002, 62.81),
    "ee": ("C110BPM12", 1.12, 67.24),
    "go": ("F#155BPM10", 0.017, 73.45),
}


def vox(p, key, n, d, v, pan=0, space=0.47, echo=0.33, rev=False, drift=0):
    f, src, pitch = VO[key]
    x = read(vocs[f]).mean(1)
    rate = 2 ** ((n - pitch) / 12)
    t = w(d)
    src += U(0.001, 0.007)
    loc = src + t * rate + drift * (t / d) ** 2
    y = np.interp(S * loc, np.arange(len(x)), x, right=0)
    y = hp(y, 216)
    y = fix(y, 0.29)
    y = bp(np.tanh(y * 1.15), 190, 9940)
    y = env(y, 0.012 if key in ("ou", "mm", "aa", "oh", "oo", "ee") else 0.004, min(d * 0.25, 0.083))
    y *= 0.84 + 0.16 * ex(-t * 5)
    if rev:
        y = y[::-1] * smooth(t / d)
    put("vox", p, y, v, pan, space, echo, 0.066)


def hooks():
    # A short call on the switch, followed by the same four-note figure on a widening orbit.
    vox(-0.04, "aa", 71, 1, 0.424, -0.07, 0.66, 0.29, True)
    vox(1.015, "ou", 73, 0.518, 0.378)
    vox(1.748, "oo", 66, 0.39, 0.369, -0.14)
    vox(2.258, "ou", 69, 0.227, 0.249, 0.23)
    vox(2.462, "oh", 68, 0.50, 0.363, -0.07, 0.65, 0.19, True)
    for p, v in [(3, 0.65), (11, 0.8), (19, 1.07), (27, 1.14)]:
        # Every 8 seconds: statement, breath, answer; changed scale degrees over the bridge
        main = [
            (0.006, "ya", 73, 0.326, 0.91),
            (0.376, "aa", 71, 0.226, 0.72),
            (0.745, "ou", 69, 0.452, 1),
            (1.254, "ai", 66, 0.184, 0.68),
            (1.507, "oo", 66, 0.405, 0.91),
            (2.26, "ei", 66, 0.189, 0.75),
            (2.516, "ou", 69, 0.363, 0.89),
            (2.892, "mm", 69, 0.172, 0.67),
            (3.265, "aa", 71, 0.482, 0.98),
        ]
        if p == 3:
            main = main[:3] + [(1.501, "oo", 66, 0.46, 0.76)] + main[5::2]
        if p == 11:
            main[0] = (0.004, "aa", 73, 0.346, 0.92)
        for i, (off, k, n, d, g) in enumerate(main):
            vox(
                p + off,
                k,
                n,
                d,
                g * v * 0.797,
                0.041 * sin(i * 1.56),
                0.49 if p < 19 else 0.42,
                0.365 if p < 19 else 0.28,
            )
            if p >= 19 and i in (0, 2, 4, 6, 8):
                vox(
                    p + off + 0.014, "oo" if i != 8 else "mm", n - 12, d, g * v * 0.39, -0.13, 0.59, 0.19
                )
                if p >= 27:
                    vox(
                        p + off + 0.019,
                        "oh",
                        n + (0.07 if i % 2 else -0.06),
                        d,
                        g * v * 0.31,
                        0.52,
                        0.53,
                        0.22,
                    )
        if p == 3:
            tail = [
                (4.01, "mm", 68, 0.636, 0.82),
                (4.76, "ou", 66, 0.24, 0.73),
                (5.506, "aa", 71, 0.345, 0.84),
                (6.002, "oh", 69, 0.665, 0.87),
                (6.762, "oo", 66, 0.658, 0.83),
            ]
        elif p == 11:
            tail = [
                (4, "eh", 69, 0.376, 0.94),
                (4.507, "aa", 73, 0.628, 0.93),
                (5.258, "aa", 73, 0.198, 0.84),
                (5.521, "ou", 69, 0.417, 0.89),
                (6.003, "mm", 71, 0.705, 0.97),
                (6.755, "aa", 71, 0.359, 0.91),
                (7.258, "ah", 76, 0.456, 0.92),
            ]
        else:
            tail = [
                (4.007, "ah", 76, 0.354, 0.95),
                (4.393, "aa", 73, 0.206, 0.75),
                (4.757, "ou", 71, 0.443, 0.95),
                (5.246, "aa", 69, 0.151, 0.68),
                (5.50, "eh", 69, 0.398, 0.913),
                (6.007, "ou", 68, 0.461, 0.91),
                (6.76, "mm", 66, 0.19, 0.78),
                (7.005, "ou", 68, 0.233, 0.68),
                (7.36, "aa", 71, 0.422, 0.97),
            ]
            if p == 27:
                tail[4:] = [
                    (5.51, "ah", 73, 0.45, 0.922),
                    (6.003, "mm", 71, 0.586, 0.92),
                    (6.753, "ya", 73, 0.465, 0.88),
                    (7.255, "ah", 76, 0.523, 0.971),
                ]
        for i, (off, k, n, d, g) in enumerate(tail):
            vox(p + off, k, n, d, g * v * 0.779, 0.052 * sin(i * 1.45), 0.435, 0.325)
            if p >= 19 and i % 2 == 0:
                vox(p + off + 0.018, "oo", n - 12, d, 0.296 * v, -0.14, 0.53, 0.28)
    for p, n in [
        (2.47, 69),
        (6.45, 68),
        (10.38, 69),
        (14.45, 73),
        (18.45, 76),
        (22.41, 73),
        (26.42, 73),
        (30.46, 76),
        (34.43, 76),
        (37.35, 73),
    ]:
        vox(p, "mm", n, np.ceil(p) - p, 0.427, -0.35, 0.45, 0.13, True)
    for p, k, n, d, v in [
        (35, "ya", 73, 0.38, 1),
        (35.38, "aa", 71, 0.26, 0.84),
        (35.755, "ou", 69, 0.51, 1),
        (36.5, "oi", 66, 0.39, 0.76),
        (37, "mm", 68, 0.375, 0.91),
        (37.375, "aa", 71, 0.19, 0.74),
        (37.62, "aa", 73, 0.34, 0.95),
        (38, "ou", 66, 0.962, 1),
    ]:
        vox(p, k if k != "oi" else "oo", n, d, v * 0.899, 0, 0.59, 0.253)
    vox(38.018, "aa", 73, 0.721, 0.42, 0.09, 0.68, 0.31)
    for p, n in [
        (15, 69),
        (15.75, 73),
        (16.5, 78),
        (17, 71),
        (17.75, 76),
        (18.5, 80),
        (19, 78),
        (21, 78),
        (23, 76),
        (25, 71),
        (27, 78),
        (29, 81),
        (31, 80),
        (33, 80),
        (35, 81),
        (37, 80),
        (38, 78),
    ]:
        vox(p, "oo", n - 12, 0.75, 0.221 if p < 27 else 0.282, -0.53, 0.673, 0.338)
        vox(p + 0.031, "aa", n, 0.52, 0.141 if p < 27 else 0.183, 0.56, 0.73, 0.351)
    log("lead vocals")


def arc():
    # Draw the listener across cuts with a single upward motion
    for p, d, v in [
        (0, 1, 0.19),
        (2, 1.5, 0.105),
        (5, 1, 0.066),
        (7, 1.75, 0.078),
        (10.1, 1.4, 0.054),
        (12, 1.5, 0.11),
        (14, 1.75, 0.107),
        (15, 4, 0.19),
        (20.5, 1, 0.046),
        (24, 1.5, 0.105),
        (25, 2, 0.136),
        (27, 2.5, 0.114),
        (29.5, 2.5, 0.121),
        (33, 1.5, 0.113),
        (34.5, 3.5, 0.253),
    ]:
        t = w(d + 0.19)
        u = t / d
        z = rng.normal(size=(len(t), 2))
        a = fix(bp(z, 260, 2600), 0.145) * (smooth(u * 1.42) * (1 - smooth((u - 0.84) * 6)))[:, None]
        b = fix(bp(z, 3200, 11400), 0.223) * (smooth(u**3) * smooth((d + 0.178 - t) / 0.197))[:, None]
        put("arc", p, a + b, v, 0.18 * sin(p), 0.24, 0.05)
    for p, v in [
        (1, 0.71),
        (3.5, 0.37),
        (6, 0.25),
        (8.75, 0.4),
        (11.5, 0.29),
        (13.5, 0.41),
        (15.75, 0.32),
        (19, 1),
        (21.5, 0.42),
        (25.5, 0.43),
        (27, 0.79),
        (29.5, 0.66),
        (32, 0.64),
        (34.5, 0.734),
        (38, 1.02),
    ]:
        t = w(2.4)
        a = hp(rng.normal(size=(len(t), 2)), 4600)
        y = fix(a, 0.089) * ex(-t[:, None] * 2.95)
        put("arc", p, env(y, 0.009, 0.13), v, 0.141 * sin(p), 0.32, 0.04)
        pitch = 46.25 if p in (1, 19, 27, 38) else 55
        t = w(0.985)
        if p in [1, 19, 27, 38]:
            a = sin(tau * (t * pitch + 0.71 * (1 - ex(-t * 10)))) * ex(-t * 4.2)
            put("arc", p, env(a, 0.003, 0.002), 0.184 * v, 0, 0.068)
    for j, k in [("button", "contact"), ("air", "air")]:
        z = read(j + ".wav")
        t = w(42)
        v = ctrl(
            t,
            0,
            0.4,
            0.84,
            0.68,
            0.97,
            1.15,
            1.17,
            1.14,
            1.43,
            0.47,
            3,
            0.51,
            4,
            0.4,
            5.95,
            0.75,
            8.38,
            0.69,
            8.78,
            0.42,
            10.6,
            0.7,
            11.47,
            0.55,
            13,
            0.39,
            15.53,
            0.6,
            18.3,
            0.68,
            18.95,
            1.09,
            19.14,
            0.92,
            20.95,
            0.89,
            21.4,
            0.51,
            25.3,
            0.69,
            27.3,
            0.79,
            29.6,
            0.87,
            32,
            0.69,
            36,
            0.89,
            38,
            0.61,
            39,
            0.38,
        )
        put(k, 0, hp(z, 173) * v[:, None], 0.58 if j == "air" else 0.935, 0, 0.19, 0.057, 0.19)
    log("materials")
