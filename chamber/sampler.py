"""Nightfall. Original score performed with CC0 VSCO-2-CE recordings.
https://versilian-studios.com/vsco-community/
https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e
"""

import sys, re, os
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sound"))
from dsp import *
from soundstage import diecast, hinge, spark, contact, rng
from collections import defaultdict

reg = defaultdict(list)
paths = sorted(Path("raw").glob("*.wav"))
for path in paths:
    n = path.stem
    for prefix, ins in [
        ("UR1_", "p"),
        ("VlnEns_susVib_", "v"),
        ("ViolaEns_susvib_", "a"),
        ("susvib_", "c"),
        ("VlnEns_Spic_", "vs"),
        ("spic_", "cs"),
        ("pizzT_", "cp"),
    ]:
        if not n.startswith(prefix):
            continue
        name = n[len(prefix) :].split("_")
        pitch = name[0]
        midi = (
            {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[pitch[0]]
            + 12 * (int(pitch[-1]) + (1 if ins == "p" else 2))
            + ("#" in pitch)
        )
        loud = 0 if name[1] in ("v1", "pp") else 1
        rr = 2 if n.lower().endswith("rr2") else 1
        reg[ins].append((midi, loud, rr, n))
        break
used = set()


@functools.lru_cache(maxsize=244)
def raw(name, ins):
    used.add(name)
    a, sr = sf.read("raw/" + name + ".wav", always_2d=True, dtype="float32", frames=320000)
    if a.shape[1] == 1:
        a = np.repeat(a, 2, 1)
    a = sg.sosfilt(
        sg.butter(
            2, 30 if ins in ("d", "p", "cs", "cp", "c") else 110, btype="highpass", fs=sr, output="sos"
        ),
        a,
        axis=0,
    )
    rms0 = np.sqrt(uniform_filter1d((a * a).mean(axis=1), int(sr * 0.027)).clip(0.000000000000001))
    onset0 = np.flatnonzero(rms0 > 0.102 * rms0.max())
    first = np.flatnonzero(abs(a).max(axis=1) > 0.047 * abs(a).max())
    ons = (
        (onset0[0] + int(0.006 * sr) if len(onset0) else 0)
        if ins in ("cs", "vs", "a", "c", "v")
        else (int(first[0]) if len(first) else 0)
    )
    if ins in ("v", "a", "c"):
        ons = max(0, int(ons + 0.103 * sr))
        z = np.percentile(rms0[: min(len(a), sr * 4)], 85)
    elif ins in ("cs", "vs", "cp"):
        z = rms0.max() * 0.85 + np.abs(a).max() * 0.046
    elif ins == "p":
        z = 0.76 * rms0.max() + np.abs(a).max() * 0.039
    else:
        z = 0.53 * rms0.max() + np.abs(a).max() * 0.133
    if ins == "p":
        if np.corrcoef(a[:sr].T)[0, 1] < -0.3:
            a[:, 1] *= -1
            a *= 0.89
    return a / z, sr, ons


@functools.lru_cache(maxsize=720)
def sample(name, ins, note, base):
    a, sr, ons = raw(name, ins)
    rate = sr / S * 2 ** ((note - base) / 12.0)
    keep = {"p": 4.39, "c": 4.25, "a": 3.41, "v": 4.27, "d": 3.05, "cp": 1.3, "cs": 0.65, "vs": 0.65}[
        ins
    ]
    x = np.arange(int(min(len(a) / rate, keep * S))) * rate
    lo = x.astype(np.int64).clip(0, len(a) - 2)
    f = (x - lo)[:, None]
    y = (a[lo] * (1 - f) + a[lo + 1] * f).astype("float32")
    return y, round(ons / rate)


def play(ins, t, n, v=0.1, d=1.8, loud=0, pan=0, rr=1, leg=False, rev=False, w=1.0, h=0.28, atk=None):
    midi, vel, ridx, name = min(
        reg[ins], key=lambda x: abs(x[0] - n) + 1.71 * abs(loud - x[1]) + 0.2 * abs(rr - x[2])
    )
    z, on = sample(name, ins, n, midi)
    rngamp = r(0.94, 1.04)
    if ins in ("c", "a", "v"):
        # Slurs switch into the body of the bow. Crossfades carry the phrase.
        offset = max(0, on + round((r(0.217, 0.857) if leg else -0.122) * S))
        off = 0.134 if leg else 0.104
        y = z[offset : offset + round((d + off + 0.144) * S)]
        if len(y) < 0.075 * S:
            return
        ph = T(len(y) / S)
        e = lim(ph, atk or min(d * 0.45, 0.226 if leg else 0.158), min(0.226, 0.43 * d))
        e *= 0.813 + 0.2 * sin(np.pi * ph / ph[-1] + r(-0.46, 0.29))
        if rev:
            y = y[::-1]
        y = y * e[:, None]
        t -= off
        g = "pad"
        rv = 0.047
        wide = 0.116
    else:
        ahead = 0.018 if ins == "p" else 0.050
        a = max(0, on - round(ahead * S))
        lead = (on - a) / S
        y = z[a : a + round((d + lead) * S)]
        if len(y) < 0.01 * S:
            return
        ph = T(len(y) / S)
        e = lim(ph, 0.0005, min(d * 0.415, 0.3 if ins == "p" else 0.101))
        if ins in ("vs", "cs"):
            e *= 0.98 + 0.07 * exp(-ph / 0.068)
        if ins == "p":
            e *= 0.88 + 0.12 * exp(-ph / 0.147)
            if loud == 0:
                y = lp(y, 5300 if n < 75 else 6200)
        y = y * e[:, None]
        t -= lead + (0.022 if ins in ("vs", "cs") else 0)
        if rev:
            y = y[::-1]
            t += lead - len(y) / S
        g = "key" if ins == "p" else "arp"
        rv = 0.10
        wide = 0.143 if ins == "p" else 0.043
    if w != 1:
        y = widen(y, w)
    put(g, t, y, v * rngamp, pan, rv, h, wide)


def piano(t, n, v=0.08, d=1.74, pan=0, hard=False, rev=False):
    play("p", t, n, v, d, int(hard), pan, 1, False, rev, 0.78, 0.32)


def chord(t, ns, v, d=1.6, strum=0.012, hard=False, rev=False):
    for i, n in enumerate(ns):
        piano(
            t + i * strum + r(-0.003, 0.003),
            n,
            v * r(0.83, 1.1),
            d,
            0.179 * (2 * i / (len(ns) - 1) - 1),
            hard,
            rev,
        )


def phrase(t, notes, v=0.074, hard=False):
    for i, (dt, n, d, vel) in enumerate(notes):
        piano(t + dt + r(-0.006, 0.007), n, v * vel, d, 0.09 * sin(i * 1.6), hard)


def bow(t, d, n, v=0.05, p=0.0, vel=0, slur=0, inst=None, atk=None):
    ins = inst or ("c" if n < 53 else "a" if n < 61 else "v")
    play(ins, t + r(-0.011, 0.011), n, v, d, vel, p, leg=slur, w=0.94, h=0.246, atk=atk)


def body(t, d, ns, amount=0.04, v=0, atk=0.33):
    for i, n in enumerate(ns):
        bow(
            t + r(-0.017, 0.017),
            d + r(-0.027, 0.067),
            n,
            amount * (1.02 - 0.079 * i),
            0.36 - 0.72 * i / (len(ns) - 1),
            int(v and (i == 0 or i == len(ns) - 1)),
            i % 2,
            atk=atk,
        )


def sp(t, n, v=0.078, i=0, d=0.302, p=0.17, hard=True):
    ins = "cs" if n < 60 else "vs"
    play(ins, t + r(-0.008, 0.008), n, v, d, int(hard), p, (i % 2) + 1, w=0.882, h=0.221)


def pizz(t, n, v=0.07, d=0.64, p=0.27):
    play("cp", t, n, v, d, 1, p, 1, h=0.212)


kit = {
    "big": "BDrumNewhit_v7_rr2_Sum",
    "deep": "BDrumNewhit_v6_rr1_Sum",
    "short": "bdrum_muted_ff_1",
    "soft": "bdrum_muted_mf_1",
    "kick": "EthnicLargeMallet_hit_ff_1",
    "stick": "EthnicLargeSticks_hit_f_1",
    "snap": "Snare2-HitSN_v7_rr1_Sum",
    "brush": "Snare2-HitSN_v5_rr2_Sum",
    "no": "Snare2-HitNS_v5_rr2_Sum",
    "rim": "snare1_rimshot_mf",
    "shut": "snare1_nosnare_mf_2",
    "roll": "Snare2-rollSN_v3_rr1_Sum",
    "hat": "Tamb1-Hit_v2_rr1_Sum",
    "sh": "Tamb1-Shake_v1_rr1_Sum",
    "cym": "susCymb1-hit_mp_rr1",
    "crash": "susCymb1-hit_f_rr2",
    "rise": "susCymb1-cresc-Short_v1",
    "bell": "susCymb1-hitstick_mp_rr1",
    "low": "tenor_f_1",
    "high": "tenorH_f_1",
    "gong": "gongHit_p",
}


def drum(t, k, v=0.1, d=0.43, pan=0, pit=0, rev=False, h=0.12, tau=0.0):
    z, on = sample(kit.get(k, k), "d", pit, 0)
    a = max(0, on - round(0.014 * S))
    lead = (on - a) / S
    y = z[a : a + round((d + lead) * S)]
    if len(y) < 0.001 * S:
        return
    ph = T(len(y) / S)
    e = lim(ph, 0.00049, min(0.41 * d, 0.315))
    if tau:
        e *= exp(-np.maximum(0, ph - lead) / tau)
    y = y * e[:, None]
    g = "drum"
    if k in ("soft", "kick", "big", "deep", "short"):
        g = "kick"
        y = widen(y, 0.32)
    if k in ("hat", "sh", "cym", "crash", "rise", "bell", "shake1", "shake2", "shake4"):
        g = "top"
        y = hp(y, 480)
    if rev:
        y = y[::-1]
        t += lead - len(y) / S
    put(g, t - lead, y, v, pan, 0.062, h, 0.035)


def boom(t, v=1.0, huge=False, low=46.25):
    # Acoustic drum head and muted second skin, supported by the sub octave.
    drum(t, "short", 0.106 * v, 0.338, 0, -2.0, h=0.075, tau=0.138)
    drum(t + 0.001, "kick", 0.061 * v, 0.42, 0, 1.25, h=0.12, tau=0.147)
    if huge:
        drum(t + 0.006, "big", 0.057 * v, 1.38, 0.02, -0.92, h=0.246, tau=0.49)
        drum(t + 0.003, "stick", 0.045 * v, 0.47, 0.18, -2.5, h=0.23, tau=0.184)
    x = T(0.44)
    a = ph(low * (1 + 1.66 * exp(-x / 0.025) + 3.54 * exp(-x / 0.0019)))
    q = sin(a) + 0.19 * sin(a * 2) * exp(-x / 0.067)
    put("kick", t, sat(q, 1.15) * env(x, 0.0008, 0.113, 0.066), v * 0.267)
    duck("music", t, 0.385 if not huge else 0.51, 0.25)
    duck("bass", t, 0.78, 0.276)


def crack(t, v=1.0, side=0.12):
    drum(t, "shut", 0.071 * v, 0.207, -side * 0.71, -4.3, tau=0.085)
    drum(t + 0.002, "snap", 0.056 * v, 0.31, side, -3.25, h=0.19, tau=0.135)
    drum(t + 0.009, "rim", 0.032 * v, 0.161, -side, -2.13, tau=0.066)
    drum(t + 0.012, "hat", 0.013 * v, 0.169, 0.26, 1.23, tau=0.111)


def bass(t, n, d, v=0.139):
    x = T(d)
    a = twopi * hz(n) * x
    y = sin(a) + 0.291 * sin(2 * a + 0.28) + 0.125 * sin(a * 3 + 0.64)
    y = sat(y * 0.93, 0.91) * lim(x, 0.019, min(0.15, d * 0.32)) * (0.86 + 0.14 * exp(-x / 0.25))
    put("bass", t, y, v)


def rise(p, d, v=0.051):
    drum(p, "crash", v, d, -0.29, -2.1, True, 0.175)
    drum(p, "deep", v * 0.71, min(d, 1.131), 0.19, -1.5, True, 0.135)


def crash(p, v=0.036):
    drum(p, "crash", v, 1.78, 0.31, -1.42, False, 0.27, 0.67)
    drum(p, "cym", v * 0.71, 1.55, -0.36, 0.32, False, 0.25, 0.61)
