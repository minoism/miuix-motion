"""In Tune. Musical, mechanical, and acoustic models for a 42-second motion picture.
All audio, including voice-like textures, environmental details, and percussion is generated here.
"""

import os, time, math, functools
import numpy as np
from scipy import signal as sg
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.interpolate import CubicSpline
import soundfile as sf
import pyloudnorm as pyln

S = 48000
N = S * 42
pi = np.pi
twopi = 2 * pi
sin = np.sin
cos = np.cos
exp = np.exp
U = np.abs
start = time.time()


def log(*args):
    print(f"{time.time() - start:4.1f}", *args, flush=True)


R = np.random.default_rng(302437)
r = R.uniform


def seed(n):
    global R, r
    R = np.random.default_rng(n)
    r = R.uniform


def db(d):
    return 10 ** (d * 0.05)


def dbv(a):
    return 20 * np.log10(np.maximum(a, 1.0e-12))


def rms(a):
    return np.sqrt(np.mean(a * a) + 1.0e-12)


def norm(x):
    return x / (np.max(U(x)) + 1.0e-9)


def sat(x, k=1.4):
    return np.tanh(x * k) / np.tanh(k)


def eqp(x):
    return np.sin(np.clip(x, 0, 1) * pi * 0.5)


def ramp(x):
    return np.clip(x, 0, 1)


def ss(x):
    q = ramp(x)
    return q * q * (3 - 2 * q)


def ph(x, rate=S):
    return np.cumsum(x, dtype=np.float64) * (twopi / rate)


def cyc(x):
    return sin(ph(x))


def hz(note):
    return 440 * 2.0 ** ((note - 69) / 12.0)


def T(d):
    return np.arange(round(S * d), dtype=np.float64) / S


def W(t):
    return R.standard_normal(t.shape)


def lim(t, atk=0.0015, rel=0.015):
    return ss(t / atk) * ss((t[-1] - t) / rel)


def ev(t, *kv):
    return np.interp(t, kv[::2], kv[1::2])


def b(p, d=0):
    return p * np.exp2(d / 1200)


def env(t, a=0.003, d=0.7, r=0.06):
    return lim(t, a, r) * exp(-t / d)


def drift(t, hz=4):
    x = np.linspace(0, t[-1], max(3, int(hz * t[-1]) + 1))
    return CubicSpline(x, R.normal(size=len(x)))(t)


@functools.lru_cache(maxsize=256)
def sos(f, kind, order):
    return sg.butter(order, f, btype=kind, fs=S, output="sos")


def fil(x, f, kind, order=2):
    return sg.sosfilt(sos(f, kind, order), x, axis=0)


def hp(x, f, o=2):
    return fil(x, f, "highpass", o)


def lp(x, f, o=2):
    return fil(x, f, "lowpass", o)


def bp(x, a, c, o=2):
    return fil(x, (a, c), "bandpass", o)


def res(x, f, q=3):
    return sg.lfilter(*sg.iirpeak(f, q, fs=S), x, axis=0)


def blown(t, lo, hi, o=2):
    z = bp(W(t), lo, hi, o)
    return z / rms(z)


def stereo(a, p=0):
    a = np.asarray(a)
    if a.ndim == 1:
        a = a[:, None]
    p = np.asarray(p)
    if p.ndim == 0:
        if p == 0:
            if a.shape[1] == 1:
                return np.broadcast_to(a, (len(a), 2))
            return a
        return a * np.sqrt(np.array([1 - p, 1 + p]))
    return a * np.sqrt(np.stack([1 - p, 1 + p], axis=-1))


def widen(a, side):
    mid = a.mean(axis=1)[:, None]
    return (a - mid) * side + mid


def stretch(a, m):
    return np.interp(np.arange(round(len(a) * m)) / m, np.arange(len(a)), a)


def shift(x, dt):
    return np.roll(x, round(dt * S), axis=0)


def itp(x, t):
    return np.interp(t, np.arange(len(x)) / S, x, left=0, right=0)


def rotary(x, rate, delay=0.004, depth=0.002, wide=0.4):
    t = np.arange(len(x)) / S
    d = delay + depth * sin(t * twopi * rate + r(0, twopi))
    return np.stack(
        (x * (1 - wide) + wide * itp(x, t - d), x * (1 - wide) + wide * itp(x, t - (2 * delay - d))),
        axis=-1,
    )


def fm(t, frq, pitch, mod=0.6, ratio=1.996):
    return sin(ph(frq * pitch) + mod * sin(ph(ratio * frq * pitch)))


def chirp(t, lo, hi, curve=1):
    return cyc(lo * (hi / lo) ** ((t / t[-1]) ** curve))


# buses in linear floating amplitude
buses = {
    n: np.zeros((N, 2), np.float32)
    for n in (
        "kick",
        "drum",
        "top",
        "bass",
        "pad",
        "key",
        "arp",
        "fx",
        "air",
        "button",
        "near",
        "hall",
        "lush",
        "echo",
    )
}
target = np.arange(N, dtype=np.float64) / S
ducks = {name: np.ones(N, dtype=np.float32) for name in ("music", "bass", "fx", "drum", "all")}


def put(k, p, x, v=1.0, pan=0, rv=0, hall=0, wide=0, echo=0):
    st = round(p * S)
    lo = max(0, -st)
    hi = min(len(x), N - st)
    if hi <= lo:
        return
    if not np.isscalar(pan):
        pan = pan[lo:hi]
    q = (stereo(x[lo:hi], pan) * v).astype(np.float32, copy=False)
    sl = slice(st + lo, st + hi)
    buses[k][sl] += q
    if rv:
        buses["near"][sl] += q * rv
    if hall:
        buses["hall"][sl] += q * hall
    if wide:
        buses["lush"][sl] += q * wide
    if echo:
        buses["echo"][sl] += q * echo


def duck(k, p, amount, dur=0.2, a=0.006, delay=0.025):
    t = T(dur + a + delay)
    k0 = round((p - a) * S)
    lo = max(0, -k0)
    hi = min(len(t), N - k0)
    if hi <= lo:
        return
    x = t[lo:hi]
    m = 1 - amount * ss(x / a) * np.exp(-5 * ramp((x - (a + delay)) / dur) ** 1.3)
    ducks[k][k0 + lo : k0 + hi] *= m


def mute(k, a, b, c, d, g=0.03):
    st = round(a * S)
    ed = round(d * S)
    t = target[st:ed]
    factor = (1.0 - (1.0 - g) * ss((t - a) / (b - a)) * ss((d - t) / (d - c)))[:, None]
    for n in k.split():
        buses[n][st:ed] *= factor


def impulse(dec, pre, early, colour, w, scale=1.0):
    # Binaural reflections, diffuse tail with frequency-dependent loss.
    t = T(dec * 1.2)
    modes = np.zeros((len(t), 2))
    for _ in range(42):
        a = r(0.001, early)
        pan = r(-0.86, 0.86)
        amp = r(0.45, 1.0) * (1 if r(0, 1) > 0.5 else -1) * np.exp(-a / (early * 0.45))
        for ch in range(2):
            idx = round((pre + a + pan * (ch - 0.5) * 0.0006) * S)
            modes[idx, ch] += amp * np.sqrt(1 + (2 * ch - 1) * pan)
    dt = np.maximum(0, t - pre)
    atm = ss((t - pre) / (0.6 * early))
    tail = []
    for k in range(2):
        x = W(t)
        a = lp(x, 900, 1) * exp(-6.91 * dt / (dec * 1.12))
        a += bp(x, 900, 3600, 1) * exp(-6.91 * dt / (dec * 0.78)) * 0.84
        a += hp(x, 3600, 1) * exp(-6.91 * dt / (dec * 0.47)) * 0.64
        tail.append(lp(a * atm, colour))
    tail = np.stack(tail, axis=-1)
    v = tail / np.sqrt((tail**2).sum() * 0.5) + 0.34 * modes / np.sqrt((modes**2).sum() * 0.5)
    return widen(hp(v, 95), w) * scale


def verb(src, dec, pre, early, colour, width, scale):
    ir = impulse(dec, pre, early, colour, width, scale)
    # Preserving some left-right information while decorrelating.
    q = sg.oaconvolve(widen(src, 0.42), ir, axes=0)[: len(src)]
    return hp(q, 245)


def process_fx():
    src = buses["echo"].copy()
    e = np.zeros_like(src)
    for i, (tm, g) in enumerate(
        ((0.1875, 0.69), (0.375, 0.56), (0.5625, 0.23), (0.75, 0.165), (1.125, 0.082), (1.5, 0.051))
    ):
        q = bp(src, 420 + i * 45, 8000 / (1 + i * 0.4))
        off = round(tm * S)
        if i % 2 == 0:
            q = q[:, ::-1]
        e[off:] += q[:-off] * np.sqrt([0.48, 1.52] if i % 2 == 0 else [1.52, 0.48]) * g
    buses["echo"] = e
    buses["near"] = verb(buses["near"], 0.41, 0.005, 0.034, 10500, 1.04, 0.77).astype(np.float32)
    buses["hall"] = verb(buses["hall"] + 0.48 * e, 1.7, 0.018, 0.074, 8700, 1.10, 0.94).astype(
        np.float32
    )
    buses["lush"] = verb(buses["lush"] + 0.13 * e, 4.9, 0.035, 0.115, 6750, 1.18, 1.04).astype(
        np.float32
    )


def stat(name, a):
    print(
        f"{name:10}   peak {dbv(np.max(U(a))):5.1f}   stereo rms {dbv(rms(a)):5.1f}   side {dbv(rms(0.5 * (a[:, 0] - a[:, 1]))):5.1f}"
    )


def buss(takes):
    return sum(buses[key] * db(g) for key, g in takes.items())


def lookahead(x, p=0.93, window=0.004, release=0.050):
    # Fast attack and capped exponential release. Overestimate stereo intersample peaks.
    comp = sg.resample_poly(x, 2, 1, axis=0)
    pe = np.max(abs(comp.reshape(len(x), 4)), axis=-1)
    a = round(window * S)
    mx = maximum_filter1d(pe, a * 3, origin=-(a // 2))
    cv = np.minimum(1.0, p / np.maximum(mx, 1.0e-6))
    # a compressed peak list permits vectorized release smoothing
    step = 12
    g = cv.reshape(-1, step).min(axis=1)
    k = math.exp(-step / (release * S))
    for i in range(1, len(g)):
        g[i] = min(g[i], 1 + (g[i - 1] - 1) * k)
    gl = uniform_filter1d(np.repeat(g, step), a)
    print("limiter: max", dbv(gl.min()), "1pct", dbv(np.percentile(gl, 1)))
    return x * gl[:, None]


def master(x, path="mix.wav", goal=-13.4):
    x = hp(x, 24, 2)
    x = lp(x, 19900, 2)

    # Mild fixed contour without nonlinear phase smear.
    def zero(y, f, kind="lowpass", order=2):
        return sg.sosfiltfilt(sos(f, kind, order), y, axis=0)

    x -= zero(x, (218, 490), "bandpass") * 0.15
    x += zero(x, 4300, "highpass") * 0.16
    x += zero(x, (34, 82), "bandpass") * 0.074
    x -= zero(x, 16700, "highpass") * 0.38
    low = zero(x, 188)
    x = x - 0.89 * (low - low.mean(axis=1)[:, None])
    # first zero and natural tail
    x *= ss(target[:, None] / 0.006) * ss((42 - target[:, None]) / 0.5)
    stat("premaster", x)
    meter = pyln.Meter(S, block_size=0.4)
    loud = meter.integrated_loudness(x)
    print("Initial LUFS", round(loud, 2))
    x *= db(goal - loud + 0.36)
    x = 1.28 * np.tanh(x / 1.28)
    x = lookahead(x, db(-1.45))
    loud = meter.integrated_loudness(x)
    print("Post LUFS", round(loud, 2))
    x *= db(min(goal - loud, 0.08))
    stat("master", x)
    print(
        "LUFS and dBTP", meter.integrated_loudness(x), dbv(abs(sg.resample_poly(x, 4, 1, axis=0)).max())
    )
    # dither at the 24-bit word boundary
    x += (R.random(x.shape) - R.random(x.shape)) / 2**23
    sf.write(path, x, S, subtype="PCM_24")
    log("written", path)
    audio_rms = np.array([dbv(rms(a)) for a in np.split(x, 84)])
    print("RMS per half-second:")
    for i in range(0, len(audio_rms), 12):
        print(f"{i / 2:4.1f} " + " ".join(f"{a:5.1f}" for a in audio_rms[i : i + 12]))
    return x
