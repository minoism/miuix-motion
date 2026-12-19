"""Spot sound design. These transients are composed to picture, with no stock effects."""

from tones import *


def contact(p, v=0.14, kind="cap", pan=0, pitch=1, rv=0.18, hall=0.10, echo=0):
    table = {
        "cap": [
            (335, 0.59, 0.022),
            (647, 0.38, 0.017),
            (1081, 0.32, 0.009),
            (1845, 0.32, 0.0053),
            (2659, 0.17, 0.004),
            (5362, 0.119, 0.003),
            (7235, 0.087, 0.0068),
        ],
        "glass": [
            (976, 0.11, 0.037),
            (1980, 0.36, 0.044),
            (2891, 0.33, 0.025),
            (3877, 0.18, 0.033),
            (5129, 0.09, 0.024),
            (6738, 0.095, 0.008),
            (11409, 0.066, 0.0063),
        ],
        "tile": [
            (482, 0.47, 0.028),
            (724, 0.29, 0.013),
            (1329, 0.41, 0.016),
            (1940, 0.25, 0.023),
            (2191, 0.19, 0.009),
            (4174, 0.128, 0.008),
            (5330, 0.13, 0.0043),
        ],
        "key": [
            (269, 0.62, 0.023),
            (535, 0.40, 0.013),
            (986, 0.45, 0.007),
            (1454, 0.26, 0.013),
            (2759, 0.142, 0.011),
            (3837, 0.138, 0.007),
            (6871, 0.069, 0.004),
        ],
        "leaf": [
            (977, 0.26, 0.012),
            (1442, 0.37, 0.009),
            (2100, 0.23, 0.004),
            (2650, 0.31, 0.01),
            (3640, 0.093, 0.013),
            (5007, 0.108, 0.007),
            (7931, 0.16, 0.006),
        ],
        "mag": [
            (112, 0.66, 0.032),
            (189, 0.42, 0.02),
            (372, 0.32, 0.01),
            (636, 0.248, 0.009),
            (1140, 0.21, 0.009),
            (2658, 0.17, 0.003),
            (7182, 0.088, 0.003),
        ],
    }
    t = T(0.24)
    q = 0
    for f, g, tau in table[kind]:
        if f * pitch > 16300:
            continue
        a = twopi * (f * pitch) * t * r(0.992, 1.008) + r(-pi, pi)
        q += g * sin(a) * exp(-t / (tau * r(0.81, 1.1)))
    q = hp(q, 610, 1) * 0.89 + lp(q, 610, 1) * 0.36 if kind != "mag" else q
    q += 0.27 * blown(t, 935, 7400, 2) * exp(-t / 0.0037)
    q += 0.29 * blown(t, 3610, 12500, 2) * exp(-t / 0.00196)
    q += 0.078 * blown(t, 2010, 5620, 2) * exp(-t / 0.0095)
    q += 0.206 * blown(t, 690, 2920, 2) * exp(-t / 0.0041)
    q += 0.192 * sin(ph(pitch * 1990 * (1 + 2.82 * exp(-t / 0.00022)))) * exp(-t / 0.001)
    q = sat(q, 0.86) * lim(t, 0.00011, 0.05)
    put("button", p, q, v, pan, rv, hall, 0, echo)


def switch(p, v=0.22, pan=0, hard=1):
    sign = 1 if pan >= 0 else -1
    contact(p - 0.012, 0.49 * v, "mag", pan + 0.06 * sign, 0.89 * hard, 0.23, 0.05)
    contact(p, 1.08 * v, "cap", pan, 1.02 * hard, 0.24, 0.21)
    contact(p + 0.0037, 0.72 * v, "tile", np.clip(pan - 0.28 * sign, -1, 1), 1.37 * hard, 0.24, 0.11)
    contact(p + 0.025, 0.42 * v, "leaf", np.clip(pan + 0.31 * sign, -1, 1), 1.03 * hard, 0.26, 0.15)
    contact(p + 0.043, 0.18 * v, "cap", pan, 1.69 * hard, 0.39, 0.17)
    t = T(0.107)
    q = blown(t, 1200, 7450) * (0.058 * ev(t, 0, 0, 0.043, 0.72, 0.048, 1, 0.060, 0.07, 0.067, 0))
    q += sin(ph(225 * hard * (1 + 0.88 * ss(t / 0.06)))) * ev(
        t, 0, 0, 0.013, 0.08, 0.046, 0.205, 0.049, 0.025, 0.071, 0
    )
    put("button", p - 0.045, q, v, pan, 0.14, 0.18)


def typekey(p, v=0.145, pan=0, hard=1):
    r0 = r(0.87, 1.18)
    contact(p - 0.004, v * 0.35, "leaf", pan, 1.15 * r0, 0.19, 0.072)
    contact(p, v * 0.89, "key", pan, 0.96 * r0 * hard, 0.17, 0.062)
    contact(p + 0.011, v * 0.25, "mag", pan, 1.5 * r0, 0.19, 0.038)
    contact(p + r(0.045, 0.075), v * 0.35, "cap", pan, 1.25 * r0, 0.154, 0.051)


def gleam(p, n=83, v=0.105, pan=0):
    contact(p, v * 0.59, "glass", pan, hz(n) / 1000, 0.25, 0.32, 0.071)
    key(p + 0.002, n, v, 0.65, "glass", pan, 0.21, 0.45, 0.43, 0.13, "button")
    key(p + 0.073, n + 12, v * 0.25, 0.54, "glass", -pan, 0.32, 0.52, 0.46, 0.20, "button")


def embolus(p, n, v=0.11, pan=0):
    t = T(0.176)
    f = hz(n)
    a = ph(f * (0.71 + 0.50 * ss(t / 0.044)))
    q = (sin(a) * 0.81 + 0.26 * sin(2.002 * a) + 0.12 * sin(3.1 * a)) * env(t, 0.001, 0.021, 0.032)
    put("button", p, q, v, pan, 0.18, 0.095)


def rush(
    p, v=0.145, d=0.36, tail=0.21, lo=98, hi=9000, pan=0.45, body=0.47, sheen=0.75, send=0.18, mode=0
):
    # Synthesized movement: a lobed wind front and resonant wake.
    t = T(d + tail)
    z = t - d
    atk = ss(t / d) ** 1.5
    dec = ss((t[-1] - t) / tail) ** 1.6
    main = atk * dec
    sw = ss((t - 0.45 * d) / (0.62 * d + 0.15 * tail))
    lw = blown(t, max(35, lo), max(240, lo * 2.5), 2)
    mw = blown(t, max(205, 2 * lo), max(715, 4.5 * lo), 2)
    wind = []
    for j in range(2):
        hiss = blown(t, min(hi * 0.43, 2350), hi, 2)
        mm = blown(t, 395, 1890, 1)
        x = 0.39 * lw * body + 0.18 * mw * (0.39 + sw) + 0.114 * hiss * (0.19 + sw) * sheen + 0.159 * mm
        x *= main * (0.86 + 0.12 * drift(t, 12)) + r(0.02, 0.05) * lim(t, d, tail)
        x += (
            0.18
            * blown(t, 1540, hi, 1)
            * sheen
            * np.exp(-U(z + 0.012) / (min(0.09, d * 0.17)))
            * lim(t, d * 0.18, 0.82 * tail)
        )
        wind.append(x)
    q = np.stack(wind, -1)
    if mode:
        freq = (790 if mode > 0 else 145) * ((0.22 if mode > 0 else 5.65) ** sw)
        carrier = sin(ph(freq) + r(-pi, pi)) + 0.54 * sin(ph(freq * 1.44))
        q += stereo(carrier * main * 0.043)
    put("air", p - d, q, v * 0.767, pan * (2 * sw - 1), 0.09, send * 0.78, 0.04)


def riser(st, d, v, n0, n1, pan=0.5, metal=False):
    t = T(d)
    u = t / d
    pulse = ss(u + 0.046) ** 1.31 * ss((d - t) / 0.023)
    freq = hz(n0 - 8) * np.exp2((n1 - n0) / 12 * (u * 0.34 + u**2 * 0.66) * 0.65)
    a = ph(freq)
    z = np.zeros((len(t), 2))
    for i, rat in enumerate([1, 2, 3, 4.002, 5, 6.002, 7.006, 8.02, 12.03, 16.02]):
        off = r(-0.022, 0.022)
        level = np.clip((11500 - freq * rat) / 5100, 0, 1)
        y = sin(a * rat * (1 + off) + r(-pi, pi)) * level
        y += 0.7 * sin(a * rat + r(-pi, pi)) * level
        z += stereo(y / (1 + i) ** 0.75, r(-0.61, 0.61))
    z = sat(z * 0.52, 0.7)
    if metal:
        z += stereo(blown(t, 3100, 11500) * 0.083, pan * sin(u * twopi * 3))
    z *= pulse[:, None]
    put("fx", st, z, v * 0.36, pan * sin(u * twopi * 1.39), 0.04, 0.153, 0.115)


def whist(p, d, n0, n1, v=0.10, pan=0.66, delay=0.065, grain=0.04):
    t = T(d)
    u = t / d
    a = ph(hz(n0) * (hz(n1) / hz(n0)) ** ss(u))
    y = sin(a) + 0.15 * sin(2 * a + 0.34 * sin(3 * a)) + 0.07 * sin(3 * a + sin(2.1 * a))
    y += grain * blown(t, 510, 4100)
    y *= lim(t, d * 0.37, 0.54 * d)
    put("air", p, y, v, pan * (2 * u - 1), 0.14, 0.29, 0.13, delay)


def subp(p, v=0.33, n=30, d=1.2):
    t = T(d)
    a = ph(hz(n) * (0.9 + 0.22 * exp(-t / 0.26) + 2.61 * exp(-t / 0.017)))
    z = sin(a) + 0.33 * sin(a * 2 + 0.43) + 0.19 * sin(3 * a - 0.94) + 0.119 * blown(t, 35, 157)
    z += 0.084 * blown(t, 71, 610) * exp(-t / 0.146)
    put("fx", p, sat(z * 0.93, 1.11) * env(t, 0.003, d * 0.305, d * 0.38), v, 0, 0.075, 0.25, 0.16)


def impact(p, v=0.187, d=1.0, pan=0, deep=True):
    t = T(d)
    q = 0
    for lo, hi, g, f in [
        (38, 193, 0.61, 1),
        (161, 750, 0.35, 0.82),
        (440, 1050, 0.26, 0.60),
        (1230, 6220, 0.187, 0.34),
        (4880, 14250, 0.133, 0.25),
    ]:
        if lo < 150 and not deep:
            continue
        q += blown(t, lo, hi) * g * exp(-t / (d * f * 0.26))
    q = sat(q * 0.85, 1.21) * lim(t, 0.002, 0.15 * d)
    put("fx", p, q, v, pan, 0.29, 0.49, 0.29)


def breeze(p, d, v=0.046, brightness=0.75, rel=0.54):
    t = T(d)
    q = []
    for i in range(2):
        z = blown(t, 4800, 11600) * 0.18 * brightness + blown(t, 2300, 5600) * 0.26 * brightness
        z += blown(t, 650, 2200) * 0.52 * brightness + blown(t, 250, 660) * 0.59
        z += blown(t, 154, 265) * 0.33
        q.append(z * (0.92 + drift(t, 2.9) * 0.169) * lim(t, d * (1 - rel) * 0.89, d * rel))
    put("air", p, np.stack(q, -1), v, 0, 0.05, 0.2, 0.075)


def burst(p, d, v=0.058, pan=0.81, bright=1):
    t = T(d)
    q = []
    for i in range(2):
        z = blown(t, 2200, 15100) * 0.47 * bright + blown(t, 1260, 5700) * 0.43 * bright
        z += 0.44 * blown(t, 510, 3100)
        z *= env(t, 0.003, d * 0.261, 0.35 * d)
        q.append(z)
    put("air", p, np.stack(q, -1), v, pan * sin(t * twopi / d), 0.15, 0.32, 0.26)


def reversebell(p, d, ns, v=0.085):
    for i, n in enumerate(ns):
        tt = p - 0.016 * i
        key(tt - d, n, v * r(0.6, 1.0), d, "bell", r(-0.52, 0.52), 0.04, 0.21, 0.12, 0.0, "air", True)


def spray(st, period, notes, count, v=0.05, pan=0.76, curve=1.0, k="arp", rv=0.23, mag=False):
    for i in range(count):
        u = i / (count - 1)
        t = st + period * (1 - (1 - u) ** curve)
        n = notes[i % len(notes)]
        p = pan * sin(2 * pi * (u * 0.92 - 0.23))
        amount = v * r(0.57, 1.02) * (0.46 + 0.51 * sin(u * pi))
        if mag:
            contact(t, amount * 1.37, "tile" if i % 5 else "leaf", p, hz(n) / 620, 0.19, rv, 0.042)
        else:
            key(t, n, amount, 0.29, "bar", p, 0.168, rv, 0.14, 0.112, k)


def crackle(st, d, num, amp=0.049, direction=1, kind="leaf"):
    # Distant secondary reflections on many switches
    for i in range(num):
        x = r(0, 1)
        p = st + d * x
        pos = r(-0.44, 0.44) + direction * (x - 0.5)
        pos = np.clip(pos, -0.93, 0.93)
        contact(p, amp * r(0.34, 0.92) * sin(x * pi) ** 0.7, kind, pos, r(0.62, 1.74), 0.16, 0.27)


def surf(p, d, v=0.036):
    t = T(d)
    table = []
    for i in range(2):
        x = (
            blown(t, 120, 580) * 0.60
            + blown(t, 660, 1450) * 0.35
            + blown(t, 1800, 6400) * 0.23
            + blown(t, 7100, 11800) * 0.13
        )
        x *= 0.58 + 0.26 * drift(t, 2.4) + 0.054 * drift(t, 7.6)
        table.append(x)
    q = np.stack(table, -1) * lim(t, d * 0.24, d * 0.52)[:, None]
    put("air", p, q, v, 0, 0.19, 0.2, 0.05)
    for j in range(64):
        t = T(r(0.028, 0.12))
        freq = r(740, 8500)
        a = ph(freq * (1 + r(-0.18, 0.24) * ss(t / 0.024)))
        y = (sin(a) + 0.14 * sin(a * 1.454)) * env(t, 0.002, r(0.006, 0.017), 0.014)
        offset = r(0.07, 0.94)
        put(
            "air",
            p + offset * d,
            y,
            v * r(0.028, 0.153) * sin(offset * pi),
            r(-0.89, 0.89),
            0.15,
            0.26,
            0.14,
        )
