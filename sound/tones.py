"""A small ensemble of made-to-measure physical and electronic instruments."""

from dsp import *


def rng(tag):
    R.bit_generator.state = np.random.default_rng(tag).bit_generator.state


def keysound(note, dur, col="felt", vel=1.0):
    f = hz(note)
    t = T(dur)
    n = len(t)
    if col == "felt":
        # Imperfect unisons and stiff strings coupled through a wooden soundboard
        a = 0.0026
        d = min(1.3, 0.63 * (440 / f) ** 0.39)
        cut = 0.22
        weights = np.array(
            [1, 0.47, 0.32, 0.133, 0.096, 0.076, 0.034, 0.027, 0.022, 0.013, 0.01, 0.006, 0.004]
        )
        weights *= np.exp(np.arange(len(weights)) * min(0, (vel - 1) * 0.27))
        ratios = np.arange(1, len(weights) + 1)
        ratios = ratios * np.sqrt(1 + (0.00012 * f / 440) * ratios**2)
        decays = d * ratios**-0.58
        det = [(-2.7, 0.46, -0.55), (0.3, 0.88, 0.07), (2.25, 0.40, 0.58)]
        dust = 0.018
        strike = 0.060
    elif col == "glass":
        a = 0.0015
        d = 0.44 * (660 / f) ** 0.2
        cut = 0.33
        ratios = np.array([1, 2.006, 2.738, 3.04, 4.141, 5.404, 8.354])
        weights = np.array([1, 0.214, 0.092, 0.040, 0.041, 0.021, 0.008])
        decays = np.array([d, 0.23, 0.125, 0.076, 0.053, 0.046, 0.026])
        det = [(0, 0.84, -0.15), (4.2, 0.37, 0.6), (-6, 0.21, -0.59)]
        dust = 0.013
        strike = 0.063
    elif col == "bar":
        a = 0.001
        d = 0.13
        cut = 0.22
        ratios = np.array([1, 2.01, 3.943, 5.466, 10.34])
        weights = np.array([1, 0.28, 0.17, 0.061, 0.039])
        decays = np.array([d, 0.051, 0.042, 0.024, 0.012])
        det = [(0, 0.86, 0.12), (-5.6, 0.21, -0.46)]
        dust = 0.017
        strike = 0.094
    elif col == "drop":
        a = 0.0014
        d = 0.052
        cut = 0.18
        ratios = np.array([1, 1.99, 3.08, 5.4])
        weights = np.array([1, 0.23, 0.11, 0.06])
        decays = np.array([d, 0.019, 0.008, 0.004])
        det = [(0, 1, 0)]
        dust = 0.01
        strike = 0.065
    elif col == "bell":
        a = 0.0031
        d = 0.77
        cut = 0.38
        ratios = np.array([1, 1.998, 2.983, 4.03, 5.24, 6.142, 8.12])
        weights = np.array([1, 0.33, 0.18, 0.064, 0.047, 0.037, 0.022])
        decays = np.array([d, 0.474, 0.26, 0.154, 0.078, 0.054, 0.037])
        det = [(-4.0, 0.5, -0.7), (0.8, 0.98, 0.07), (3.7, 0.45, 0.77)]
        dust = 0.021
        strike = 0.067
    elif col == "wire":
        a = 0.001
        d = 0.227
        cut = 0.22
        ratios = np.array([1, 1.993, 3.012, 4.019, 5.036, 6.5, 7.014, 8.062, 10.11])
        weights = np.array([1, 0.74, 0.36, 0.30, 0.11, 0.067, 0.032, 0.016, 0.01])
        decays = d * ratios**-0.66
        det = [(-4.9, 0.48, -0.74), (0.4, 1, 0.1), (3.4, 0.43, 0.61)]
        dust = 0.021
        strike = 0.086
    drift0 = drift(t, 8) * 0.00058
    ang = ph(
        f
        * (
            (1 + 0.013 * exp(-t / 0.006) + drift0)
            if col != "drop"
            else (1 + 0.4 * exp(-t / 0.006) - 0.125 * exp(-t / 0.018))
        )
    )
    out = np.zeros((n, 2))
    for zi, (detune, vol, pan) in enumerate(det):
        ph1 = ang * 2 ** ((detune + r(-0.44, 0.44)) / 1200) + r(-0.39, 0.39)
        y = 0
        for h, (ra, amount, dc) in enumerate(zip(ratios, weights, decays)):
            if ra * f > 16000:
                break
            end = min(n, round(dc * S * 6))
            z = (
                amount
                * exp(-t[:end] / dc)
                * sin(
                    ra * ph1[:end]
                    + r(-1.12, 1.12)
                    + (0.13 if col == "glass" else 0.22) * exp(-t[:end] / 0.028) * sin(2.1 * ang[:end])
                )
            )
            out[:end] += stereo(z, pan) * vol
    # Mechanical attack, felts and sympathetic frame
    w = blown(t, 310, min(8600, 1350 + 6 * f), 1)
    h = blown(t, 245, 1800)
    out = out * lim(t, a, min(dur * cut, 0.26))[:, None]
    hit = (
        env(t, 0.0003, 0.006, 0.022) * (w * strike + h * 0.082)
        + env(t, 0.0008, 0.052, 0.022) * h * dust
    )
    out += stereo(hit, r(-0.46, 0.46))
    return out / 1.92


def key(
    p,
    n,
    v=0.15,
    dur=1.12,
    col="felt",
    pan=0,
    rv=0.12,
    hall=0.32,
    wide=0.18,
    echo=0.085,
    k="key",
    rev=False,
):
    if v <= 0:
        return
    a = keysound(n, dur, col, min(1, v * 6 + 0.3))
    if rev:
        a = a[::-1]
    put(k, p, a, v, pan, rv, hall, wide, echo)


def chord(p, ns, v, dur=2.4, col="felt", pan=0, strum=0.012, **kw):
    for i, n in enumerate(ns):
        key(
            p + i * strum + r(-0.002, 0.002),
            n,
            v * r(0.85, 1.04),
            dur,
            col,
            np.clip(pan + (i / (len(ns) - 1) - 0.5) * 0.65, -0.85, 0.85),
            **kw,
        )


def padnote(n, t, det, style):
    f = hz(n)
    # Finite-pole synth source and subtly loose bow pitch/speed
    vib = r(3.8, 5.35)
    pitch = 1 + 0.0039 * drift(t, 2.6) + 0.0027 * ss(t / 0.6) * sin(t * twopi * vib + r(0, twopi))
    a = ph(pitch * f * 2 ** (det / 1200.0)) + r(-pi, pi)
    if style == "swell":
        q = (
            sin(a)
            + 0.52 * sin(2 * a + 0.15)
            + 0.26 * sin(3 * a + 0.21)
            + 0.137 * sin(4 * a + 0.64)
            + 0.12 * sin(5 * a - 0.9)
        )
        q += 0.082 * blown(t, 4200, 9600)
    elif style == "choir":
        # Soft moving vowels in pitched noise
        q = 0
        for i in range(1, 15):
            v = i * f
            q += (
                0.22 / (i**1.4)
                + 0.41 * exp(-(((v - 570) / 115) ** 2))
                + 0.092 * exp(-(((v - 1170) / 222) ** 2))
                + 0.029 * exp(-(((v - 3110) / 600) ** 2))
            ) * sin(a * i + r(-0.26, 0.26))
        q += 0.016 * blown(t, 2600, 8300)
    elif style == "string":
        q = 0
        for i in range(1, 14):
            q += sin(a * i + r(-pi, pi)) * (0.91 / i**0.97)
        q += 0.072 * blown(t, 1750, 5600)
    elif style == "brass":
        q = 0
        for i in range(1, 11):
            q += sin(a * i + r(-0.5, 0.5)) * (0.88 / i**0.71)
        q = sat(q * 0.87, 1.2)
    else:
        q = (
            sin(a + 0.21 * sin(2 * a + 0.6 * sin(a * 0.995)))
            + 0.38 * sin(a * 2)
            + 0.2 * sin(a * 3.0002)
            + 0.055 * sin(a * 4)
        )
    return q * np.clip(1 + 0.18 * drift(t, 3.2), 0.45, 1.35)


def pad(
    p,
    ns,
    v=0.13,
    dur=2.3,
    a=0.29,
    rel=0.6,
    style="silk",
    pan=0,
    rv=0.0,
    hall=0.20,
    wide=0.17,
    k="pad",
    shape=None,
):
    t = T(dur)
    z = np.zeros((len(t), 2))
    dn = 3 if style in ("silk", "choir", "swell") else 4
    for idx, n in enumerate(ns):
        for j in range(dn):
            off = j / (dn - 1) - 0.5
            q = padnote(n, t, off * 16 + r(-3.4, 3.4), style)
            pt = off * 1.36 + (idx / max(1, len(ns) - 1) - 0.5) * 0.42
            z += stereo(q, pt) * r(0.73, 1.04)
    z /= np.sqrt(dn * len(ns))
    if style == "brass":
        z *= 1.21
    if shape is not None:
        z *= ev(t, *shape)[:, None]
    z *= lim(t, a, rel)[:, None]
    put(k, p, hp(z, 62), v, pan, rv, hall, wide)


def pluck(p, n, v=0.075, dur=0.42, pan=0, bright=1.0, echo=0.18, k="arp", release=0.118):
    t = T(dur)
    a = twopi * t * hz(n)
    p0 = 0.032 * sin(a * 0.5 + 1.7) * exp(-t / 0.05) + 0.013 * sin(a * 2.01)
    q = sin(a + (0.3 + 1.04 * bright * exp(-t / 0.037)) * sin(a * 1.998 + 0.05 * sin(0.99 * a)) + p0)
    q += 0.43 * sin(2 * a + 0.13 * sin(0.096 * a) + 0.034) + 0.14 * sin(3 * a + 0.06 * sin(0.096 * a))
    q = 0.663 * q * env(t, 0.00086, release * 0.637, min(0.036, dur * 0.25))
    q += 0.081 * blown(t, 2300, 9200) * env(t, 0.0003, 0.0031, 0.004)
    put(k, p, sat(q, 0.83), v, pan, 0.18, 0.24, 0.067, echo)


def sawstab(p, ns, v=0.12, dur=0.45, pan=0, dec=0.132, pre=False, rev=0.26, bright=0.86, k="arp"):
    # Gated chord with a moving filter, soft spread and a slight reverse swell
    t = T(dur)
    z = np.zeros((len(t), 2))
    for i, n in enumerate(ns):
        for j in [-1, 0, 1]:
            a = twopi * t * hz(n) * 2.0 ** ((j * 8 + r(-2, 2)) / 1200) + r(0, twopi)
            q = (
                sin(a + 0.27 * sin(a + 0.17))
                + 0.41 * sin(2 * a)
                + 0.25 * sin(3 * a + 0.13)
                + 0.18 * sin(4 * a)
                + 0.138 * sin(5 * a)
                + 0.10 * sin(6 * a + 0.35)
            )
            q += 0.089 * sin(7 * a) + 0.068 * sin(9 * a) + 0.036 * sin(12 * a + 0.5)
            z += stereo(q, j * 0.69 + (i / max(1, len(ns) - 1) - 0.5) * 0.27)
    z /= np.sqrt(3 * len(ns))
    z = lp(z, 1570) + 0.48 * bright * hp(z, 1570) * exp(-t[:, None] / 0.076)
    z = hp(z, 181) * env(t, 0.0032, dec * 0.84, min(dur * 0.39, 0.10))[:, None]
    if pre:
        z = z[::-1]
    put(k, p, sat(z * 0.91, 0.82), v, pan, 0.086, rev, 0.05, 0.123)


def bass(p, n, v=0.28, dur=0.45, drop=0.0, fuzz=0.2, pan=0, long=False, glide=None, swim=0.0):
    t = T(dur)
    f = hz(n)
    fq = np.ones(len(t)) * f
    if glide is not None:
        to, t0, t1 = glide
        fq *= 2 ** (((to - n) / 12) * ss((t - t0) / (t1 - t0)))
    fq *= 1 + drop * exp(-t / 0.033) + 0.006 * swim * sin(t * twopi * 3)
    a = ph(fq)
    x = sin(a) + 0.44 * sin(a * 2 + 0.17) + 0.19 * sin(3 * a + 0.05) + 0.086 * sin(4 * a + 0.1)
    grain = 0
    for i in range(2, 15):
        grain += (
            sin(
                a * i
                + 0.24 * sin(a * (0.98 + i * 0.003))
                + swim * 0.29 * sin(t * twopi * (1 + i * 0.1))
            )
            / i**0.82
        )
    q = sat(0.73 * x + grain * fuzz, 0.94)
    q += (0.106 + 0.22 * fuzz) * exp(-t / 0.095) * sin(2 * a + 0.5 * sin(4 * a))
    q += 0.11 * fuzz * blown(t, 165, 730) * exp(-t / 0.17)
    amp = lim(t, 0.014 if long else 0.0028, min(dur * 0.32, 0.121 if long else 0.051)) * (
        0.60 + 0.40 * exp(-t / 0.23)
    )
    put("bass", p, hp(lp(q * amp, 1250), 21, 1), v, pan)


def thud(p, v=0.4, f=49, dur=0.58, snap=1, big=1, duckamt=0.61):
    t = T(dur)
    a = ph(f * (1 + 1.73 * exp(-t / 0.029) + 4.4 * exp(-t / 0.0037) + 9 * exp(-t / 0.00054)))
    kick = (
        sin(a + 0.025 * sin(2 * a))
        + 0.18 * sin(2 * a + 0.75) * exp(-t / 0.112)
        + 0.083 * sin(3 * a) * exp(-t / 0.058)
    )
    q = sat(kick, 1.26) * lim(t, 0.00049, 0.078) * exp(-t / (0.104 * big))
    q += 0.13 * sin(a * 1.68) * env(t, 0.00035, 0.038, 0.036)
    q += 0.35 * sin(a * 2.4 + 0.34) * env(t, 0.0001, 0.0047, 0.01) * snap
    q += 0.156 * blown(t, 480, 3250) * env(t, 0.00013, 0.008, 0.02) * snap
    q += 0.168 * blown(t, 3650, 9400) * env(t, 0.00015, 0.0032, 0.02) * snap
    put("kick", p, hp(q, 19), v, 0, 0.026)
    duck("music", p, duckamt * 0.93, 0.246 * big)
    duck("bass", p, min(0.96, duckamt + 0.29), 0.315 * big)
    duck("fx", p, duckamt * 0.34, 0.17 * big)
    duck("drum", p, duckamt * 0.24, 0.14)


def hat(p, v=0.048, dur=0.066, pan=0, metal=0.44):
    t = T(dur)
    tone = 0
    for f in [436, 601, 715, 855, 1044, 1114]:
        th = twopi * t * f * r(0.98, 1.02) + r(-pi, pi)
        tone += np.sign(sin(th))
    grain = (
        bp(tone, 5200, 14400) * metal + blown(t, 6700, 14700, 3) * 0.47 + blown(t, 3800, 9000) * 0.20
    )
    q = grain * env(t, 0.00064, 0.26 * dur, min(dur * 0.49, 0.045))
    q += 0.19 * blown(t, 2200, 6300) * env(t, 0.00024, 0.004, 0.002)
    put("top", p, q, v, pan, 0.147, 0.064)


def rim(p, v=0.125, pan=0, fr=415, rv=0.23):
    t = T(0.162)
    a = ph(fr * (1 + 0.086 * exp(-t / 0.0021)))
    z = sum(
        g * sin(a * m + r(-pi, pi)) * exp(-t / d)
        for m, g, d in (
            (1, 0.72, 0.021),
            (1.64, 0.66, 0.013),
            (2.85, 0.63, 0.009),
            (5.61, 0.36, 0.005),
            (9.10, 0.27, 0.004),
        )
    )
    z += blown(t, 900, 4100) * 0.34 * exp(-t / 0.0045)
    z *= lim(t, 0.00021, 0.026)
    put("drum", p, sat(z, 0.86), v, pan, rv, 0.116, 0.0, 0.069)


def snare(p, v=0.205, pan=0, strength=1.0):
    t = T(0.335)
    a = ph(179.5 * (1 + 0.53 * exp(-t / 0.021) + 1.2 * exp(-t / 0.0016)))
    z = (
        0.846 * sin(a) * exp(-t / 0.0315)
        + 0.37 * sin(a * 1.598 + 0.64) * exp(-t / 0.029)
        + 0.21 * sin(a * 3.35 + 0.64) * exp(-t / 0.013)
    )
    z += 0.128 * blown(t, 380, 1600) * exp(-t / 0.072)
    z += 0.199 * blown(t, 2200, 7500) * exp(-t / 0.022)
    z += 0.217 * blown(t, 4300, 13250) * exp(-t / 0.047) * strength
    z += 0.14 * blown(t, 910, 7200) * exp(-t / 0.069) * strength
    z = stereo(sat(z, 1.37) * lim(t, 0.00021, 0.065)).copy()
    for i in range(4):
        start = [-0.003, 0.003, 0.011, 0.017][i] + r(-0.0011, 0.002)
        q = blown(t, 940, 3950) * 0.382 + blown(t, 4900, 7800) * 0.12
        dt = t - start
        q *= ss(dt / 0.0013) * exp(-dt / ([0.0075, 0.008, 0.009, 0.047][i]))
        z += stereo(q, [-0.74, 0.71, -0.54, 0.33][i]) * 0.86 * strength
    put("drum", p, hp(z, 119), v, pan, 0.262, 0.148, 0.045)


def tom(p, n, v=0.13, pan=0):
    t = T(0.42)
    a = ph(hz(n) * (1 + 0.41 * exp(-t / 0.032) + 4.27 * exp(-t / 0.0021)))
    q = sin(a) + 0.36 * sin(a * 1.68) * exp(-t / 0.064) + 0.15 * sin(a * 3.71) * exp(-t / 0.024)
    q += blown(t, 500, 3200) * 0.083 * exp(-t / 0.014)
    put("drum", p, sat(q, 0.85) * env(t, 0.00062, 0.108, 0.07), v, pan, 0.24, 0.16, 0.045)
