"""Cold cut. Instrument design for hard light, dark glass, and brushed metal."""

from foley import *


def damp(tt, k):
    return exp(-tt * k)


def feltbass(p, d, n, v=0.257, pulse=0.6, skew=0.0, grow=0.25, pan=0.0, spread=0.85, atk=0.009):
    # A tightly mono fundamental against two stereo, nonlinearly detuned, harmonically locked upper motors.
    t = T(d)
    u = t / d
    freq = hz(n)
    a = ph(freq * (1 + 0.061 * exp(-t / 0.017) + 0.00086 * drift(t, 5)))
    amp = lim(t, atk, min(0.084, 0.27 * d)) * (0.81 + 0.19 * exp(-t / 0.134))
    drive = 0.20 + grow * (0.12 + 0.69 * ss(u)) + 0.41 * pulse * exp(-t / 0.067)
    body = sin(a + 0.111 * sin(0.99 * a)) + 0.327 * sin(2 * a + 0.19) + 0.13 * sin(3 * a - 0.32)
    q = sat(body * 0.92, 0.95)
    out = np.zeros((len(t), 2))
    for j in (-1, 1):
        a0 = a * (1.0 + j * 0.0051)
        mod = 1.9 * drive * sin(3 * a0 + 0.79 * drive * sin(4.02 * a0 + 0.27 * sin(t * 13.1 + j)))
        wet = (
            0.46 * sin(a0 * 2 + 0.43 * j + mod)
            + 0.55 * sin(a0 * 3 + 0.43 * j + mod * 0.79)
            + 0.26 * sin(4 * a0 + mod + 0.48)
        )
        wet += 0.24 * sin(a0 * 7 + mod * 3.1) + 0.14 * sin(a0 * 11 + mod * 2.4)
        wet += 0.11 * drive * blown(t, 128, 620)
        wet = sat(wet * 0.93, 1.36)
        wet = hp(wet, 130)
        wet += 0.42 * drive * hp(wet, 440)
        out += stereo(wet * drive, j * spread)
    out *= 0.52
    out *= amp[:, None]
    put("arp", p, out, v, pan, 0.11, 0.18, 0.054)
    put("bass", p, lp(q * amp, 460), v * 1.06, 0)


def brass(p, d, n, v=0.16, cold=0.55, atk=0.015, rel=0.48, osc=0.44, rev=False, hall=0.2):
    # Soft sidebands over a low, wide, growling section. Clipped preamp followed by 4-pole filtering.
    t = T(d)
    u = t / d
    gate = lim(t, atk, min(d * 0.72, rel))
    y = np.zeros((len(t), 2))
    s = sin
    for i in range(4):
        nf = hz(n if i < 2 else n + 7)
        det = r(-0.013, 0.013)
        a = ph(nf * (1 + det + (0.037 + 0.013 * i) * exp(-t / 0.034) + 0.0037 * drift(t, 4)))
        a += r(0, pi)
        jitter = sin(t * twopi * (2.47 + i * 0.15) + r(-pi, pi))
        bite = 0.08 + osc * (0.9 * exp(-t / 0.077) + 0.23 + 0.235 * jitter)
        x = sin(a + bite * sin(2.0 * a + 0.54 * sin(7 * a)))
        x += 0.53 * sin(2 * a + 0.55 + bite * sin(5 * a))
        x += 0.43 * sin(3 * a + 0.02 + bite * sin(4.013 * a))
        x += 0.28 * sin(4 * a - 0.07 + bite * sin(7.0 * a))
        x += 0.21 * sin(5 * a + 0.38 + bite * sin(8.04 * a))
        x += 0.14 * sin(7 * a - 0.89 + bite * sin(8.06 * a))
        x += 0.10 * sin(10 * a + 0.47 + bite * sin(13.0 * a))
        x += 0.26 * cold * blown(t, 245, 1600) * (0.36 + 0.68 * exp(-t / 0.16))
        x = sat(x * 0.79, 1.72)
        x = lp(x, 1400) + cold * 0.61 * hp(x, 1380) * (0.19 + 0.79 * exp(-t / 0.192))
        y += stereo(x, [-0.66, 0.57, 0.75, -0.59][i]) * (0.68 if i < 2 else 0.43)
    y = hp(y, 92) * gate[:, None]
    if rev:
        y = y[::-1]
    put("pad", p, y, v, 0, 0.16, hall, 0.14)


def motor(p, d, n, v=0.075, spread=0.6, turns=1.35, close=0.066, panic=0.0, rev=False):
    # Lathe. Annular scrape scanned at changing angular speed, with shaped side-band energy.
    t = T(d)
    u = t / d
    phase = twopi * turns * (u + panic * 0.53 * (u * u - u))
    a = ph(hz(n) * (1 + drift(t, 5) * 0.0013 + 0.0062 * sin(phase)))
    y = np.zeros((len(t), 2))
    e = lim(t, 0.51 * d, 0.18 * d) if rev else lim(t, 0.13 * d, 0.41 * d)
    for j in [-1, 1]:
        vib = sin(phase + j * 0.69)
        rot = sin(phase * 4 + j * 0.35)
        w = blown(t, 184, 622) + 0.54 * blown(t, 1220, 3150) + 0.32 * blown(t, 2900, 9400)
        mod = 0.24 + 0.47 * (1.0 + vib) + 0.12 * rot
        b = a * (1 + 0.009 * j) + r(-pi, pi)
        x = sin(b + 0.41 * mod * sin(4 * b + mod * sin(0.91 * b)))
        x += 0.57 * sin(3 * b + 0.12 + mod * sin(7 * b + 0.08 * w))
        x += 0.26 * sin(7 * b + 0.45 + mod * sin(6 * b + 0.1 * w))
        x += 0.25 * w + 0.088 * blown(t, 3410, 14600)
        z = hp(sat(x, 0.92), 164)
        z = (z + hp(z, 2000) * 0.47) * (0.66 + 0.26 * vib + 0.13 * rot) * e
        y += stereo(z, j * 0.8)
    put("fx", p, y, v, spread * sin(phase), 0.17, 0.28, 0.14)


def friction(p, d, v=0.131, pan=0.8, dark=0.82, width=1.0, cut=0.74, tones=0.53, echo=0.026):
    # A sweep changes *texture* rather than pitch. Bank of resonators through a comb delay.
    t = T(d)
    u = t / d
    g = center = ss(u / cut) * ss((1 - u) / (1 - cut))
    g = g**1.94
    y = np.zeros((len(t), 2))
    for j in (-1, 1):
        w = blown(t, 122, 439) + 0.60 * blown(t, 631, 2460) + 0.28 * blown(t, 3100, 12400)
        env1 = sin(pi * ss((u - 0.14 * j) / 0.87))
        body = lp(w, 385) + 0.38 * hp(w, 410)
        scan = blown(t, 380, 2020) * (1 - u) + blown(t, 1100, 6700) * u * 0.68
        shine = blown(t, 3960, 15300) * (0.11 + 0.32 * ss((u - cut + 0.37) / 0.338))
        f = 0.0025 + j * 0.0003 + 0.00081 * sin(4.1 * u) + 0.00069 * sin(t * twopi * 6.5)
        plane = itp(scan + 0.72 * shine, t - f)
        q = 0.37 * dark * body + 0.103 * scan + 0.33 * shine + tones * 0.28 * plane
        q += 0.071 * blown(t, 852, 1370) * env1
        q *= g * (0.59 + 0.147 * drift(t, 9)) + 0.063 * lim(t, d * 0.143, d * 0.238)
        y += stereo(q, j * 0.83 * width)
    pan = pan * (2 * ss((u - cut + 0.49) / 0.67) - 1)
    put("air", p - d * cut, y, v, pan, 0.11, 0.23, 0.1, echo)


def spark(p, v=0.147, n=73, pan=0, dec=0.15, wet=0.3, rev=0, wide=0.16):
    # Inharmonic glass plate impulse. A brief mallet attack excites two coupled sheets.
    t = T(max(0.17, dec * 4.5))
    f = hz(n)
    x = np.zeros((len(t), 2))
    for i, (fr, a, dt) in enumerate(
        [
            (1, 0.77, 1),
            (2.008, 0.36, 0.47),
            (2.91, 0.22, 0.38),
            (4.16, 0.17, 0.29),
            (5.544, 0.15, 0.175),
            (6.91, 0.097, 0.31),
            (9.105, 0.066, 0.25),
            (10.933, 0.085, 0.11),
            (14.17, 0.064, 0.09),
        ]
    ):
        if fr * f > 17100:
            continue
        phi = r(0, twopi)
        a0 = twopi * t * f * fr
        dl = r(0.987, 1.013)
        q = sin(a0 + phi) + 0.67 * sin(a0 * dl + phi + 0.2)
        q *= a * exp(-t / (dec * dt)) * (0.65 + 0.46 * exp(-t / 0.0021))
        x += stereo(q, r(-0.68, 0.68))
    q = blown(t, 2410, 13800) * 0.099 * exp(-t / 0.0047) + blown(t, 920, 3700) * 0.19 * exp(-t / 0.0024)
    x += stereo(q)
    x = hp(x, 307, 1) * lim(t, 0.00042, min(0.07, t[-1] * 0.2))[:, None]
    if rev:
        x = x[::-1]
        p -= t[-1]
    put("button", p, x, v, pan, 0.218, wet, wide, 0.112)


def ice(p, d, notes, v=0.081, pan=0.64, direction=1, pulse=0.0, phase=0.0, wet=0.41):
    # Glass harmonica. A breathing set of close frequency pairs with spectral tilt.
    t = T(d)
    u = t / d
    x = np.zeros((len(t), 2))
    for i, n in enumerate(notes):
        w = blown(t, 3450, 10900)
        grain = blown(t, 900, 3400)
        lc = i / (len(notes) - 1) - 0.5
        a = ph(hz(n) * (1 + 0.0009 * drift(t, 4) + 0.00041 * sin(t * 21.45 + r(0, pi))))
        z = (
            0.52 * sin(a + r(-pi, pi))
            + 0.39 * sin(a * 1.0038 + 0.46 + 0.21 * grain)
            + 0.239 * sin(a * 0.9945 + 0.51)
        )
        z += (
            0.166 * sin(2.009 * a + 0.52)
            + 0.095 * sin(2.997 * a + 0.664 + 0.23 * w)
            + 0.058 * sin(4.193 * a + 0.3)
        )
        c = sin(u * twopi * 1.55 - direction * 1.44 * i)
        z += (0.064 * w + 0.056 * grain) * (0.26 + 0.75 * ss((1 + c) / 2))
        z *= 0.71 + 0.41 * c + 0.12 * drift(t, 3.0)
        x += stereo(z, 0.9 * lc)
    x /= np.sqrt(len(notes))
    e = lim(t, d * 0.26, d * 0.55) * (
        0.96 + 0.18 * sin(t * twopi * 3.79) - pulse * 0.35 * (1 + sin(t * twopi * 5.25 + phase))
    )
    pan = pan * direction * sin(2.04 * pi * u + phase)
    put("pad", p, x * e[:, None], v, pan, 0.031, wet, 0.44, 0.113)


def hinge(p, v=0.135, pan=0.0, sz=0.94, wet=0.19, strike=0.23):
    # Torsion spring, ratchet and a resonant metal backplane.
    t = T(0.188)
    w = blown(t, 640, 4100)
    m = 0
    for a, g, tau in [
        (322, 0.51, 0.021),
        (663, 0.33, 0.009),
        (1551, 0.24, 0.013),
        (2711, 0.24, 0.006),
        (4191, 0.13, 0.008),
        (6824, 0.073, 0.007),
    ]:
        m += sin(a * sz * twopi * t + r(0, twopi)) * g * exp(-t / tau)
    for i, (delay, g) in enumerate(
        [(0, 1), (0.0023, 0.51), (0.0044, 0.31), (0.0088, 0.14), (0.0135, 0.19)]
    ):
        z = t - delay
        m += (
            (w * 0.43 + blown(t, 4600, 11600) * 0.28)
            * ss(z / 0.00013)
            * exp(-np.maximum(z, 0) / 0.0013)
            * g
        )
    m = hp(sat(m * 1.49, 1.16), 230) * lim(t, 0.00012, 0.02)
    put("button", p, m, v, pan, wet, wet * 0.48, 0.057)
    contact(p - 0.0014, v * 0.59, "mag", pan, sz * 0.9, wet * 0.71, wet * 0.32)
    contact(p + 0.021, v * strike, "leaf", np.clip(-pan * 0.6, -0.77, 0.77), sz * 1.49, wet, wet)


def mass(p, v=0.25, n=40, pan=0, wet=0.26, metal=0.54, dur=0.5):
    t = T(dur)
    a = ph(hz(n) * (1 + 0.31 * exp(-t / 0.024) + 5.43 * exp(-t / 0.003)))
    q = (sin(a) + 0.37 * sin(1.52 * a + 0.2) + 0.146 * sin(a * 2.337 + 0.54)) * exp(-t / 0.061)
    q += (blown(t, 270, 1380) * 0.252 + blown(t, 1900, 7400) * 0.159) * exp(-t / 0.029) * metal
    q += 0.12 * blown(t, 720, 3800) * exp(-t / 0.178) * metal
    q = hp(sat(q, 1.16), 60) * lim(t, 0.00054, 0.08)
    put("drum", p, q, v, pan, 0.18, wet, 0.071)


def arc(p, d, v=0.079, pan=0.72, scale=1.0, n=12, skew=0.9, metal=0.47):
    for i in range(n):
        u = i / (n - 1)
        x = p + d * (1 - (1 - u) ** skew) + r(-0.0016, 0.0018)
        s = pan * (2 * u - 1)
        size = scale * (0.9 + 0.2 * u) * r(0.81, 1.19)
        vol = (0.68 + 0.30 * cos(pi * (u - 0.42) * 1.91)) * v * r(0.72, 1.06)
        if r(0, 1) > metal:
            hinge(x, vol, s, size, 0.16)
        else:
            contact(x, vol, "leaf" if i % 2 else "glass", s, size, 0.234, 0.126)


def cloud(p, d, v=0.063, pan=0.72, forward=1.0, sparkle=1.0, tamper=0.46):
    # Fracture modeled as a field of impulse-driven metallic modes, under 1 mm in apparent size.
    t = T(d)
    u = t / d
    x = np.zeros((len(t), 2))
    for i in range(int(440 * d)):
        pos = r(0, 1)
        dt = T(r(0.0027, 0.024))
        f = np.exp(r(np.log(910), np.log(12800)))
        q = sin(dt * twopi * f + r(0, pi)) + 0.34 * sin(dt * twopi * f * 1.314 + r(0.3, 1.5))
        q += 0.16 * W(dt)
        q *= env(dt, 0.00009, 0.21 * dt[-1], 0.22 * dt[-1]) * r(0.18, 0.99) * min(1, 4200 / f) ** 0.43
        s = round(pos * d * S)
        m = min(len(dt), len(t) - s)
        x[s : s + m] += stereo(q[:m], r(-0.89, 0.89))
    e = ss(u / 0.74) ** 1.33 * ss((1 - u) / 0.21)
    if forward < 0:
        e = e[::-1]
    e *= 1 + tamper * sin(t * twopi * 13.742)
    put("air", p, x * e[:, None], v * sparkle, pan * (2 * u - 1), 0.147, 0.369, 0.145, 0.072)


def airblade(p, d, v=0.11, pan=0.77, high=0.74):
    # Spectral jet: decreasing bandwidth without a synthetic glissando.
    t = T(d)
    u = t / d
    z = np.zeros((len(t), 2))
    for j in [-1, 1]:
        x = blown(t, 120, 620) * 0.65 + blown(t, 610, 2200) * 0.31
        x += high * (0.39 * blown(t, 2800, 7600) + 0.29 * blown(t, 6710, 13900)) * u
        x *= 0.86 + 0.14 * drift(t, 11.0)
        z += stereo(x, j * 0.77)
    z *= ((ss(u) ** 2.7) * ss((1 - u) / 0.081))[:, None]
    put("air", p - d, z, v, pan * (2 * u - 1), 0.061, 0.085, 0.039)


def cut(p, d=0.1, v=0.10, pan=0.41, col="air"):
    # Short valve breathing just before a hard cut.
    t = T(d)
    y = blown(t, 340, 1000) * 0.38 + blown(t, 1120, 4320) * 0.34 + blown(t, 5200, 13100) * 0.26
    y *= ss(t / d) ** 2.1 * ss((d - t) / 0.105 / d)
    put(col, p - d, y, v, pan * sin(2.91 * t / d), 0.034, 0.07)


def snap(p, v=0.161, pan=0.13, sharp=0.78):
    t = T(0.173)
    c = blown(t, 760, 2920) + sharp * blown(t, 4730, 11400) * 0.71
    e = env(t, 0.00014, 0.0095, 0.06)
    e += 0.58 * ss((t - 0.006) / 0.00036) * exp(-U(t - 0.006) / 0.017) + 0.64 * ss(
        (t - 0.013) / 0.0007
    ) * exp(-U(t - 0.013) / 0.022)
    c = c * 0.42 * e
    c += sin(ph(263 * (1 + 0.67 * exp(-t / 0.005)))) * 0.56 * env(t, 0.0002, 0.014, 0.02)
    c += hp(W(t), 6500) * 0.071 * env(t, 0.002, 0.047, 0.041)
    put("drum", p, hp(sat(c, 1.25), 186), v, pan, 0.205, 0.225, 0.083)
    hinge(p + 0.004, v * 0.48, -pan, 0.92, 0.16, 0.13)


def clicktrack(p, d, positions, amp=0.086, w=0.65):
    for i, t in enumerate(positions):
        if t > d:
            continue
        pan = 0.69 * sin(i * 2.03)
        vol = amp * r(0.76, 1.08)
        if i % 4 in (1, 2):
            contact(p + t, vol, "leaf", pan, r(0.9, 1.18), 0.125, 0.09, 0.086)
        else:
            hinge(p + t, vol, pan, 1.18, 0.169)


def jet(p, v=0.41, n=30, pan=0, d=0.75, extra=0.7):
    f = hz(n)
    thud(p, v, f, d, 0.89, 1.17, 0.452)
    mass(p + 0.004, v * 0.44, n + 12, pan, 0.22, extra)
    impact(p + 0.011, v * 0.345, d * 0.92, pan, False)
    if extra > 0.66:
        hinge(p + 0.003, v * 0.23, pan, 0.82, 0.227)


def cutspace(p, b, a, atten=0.021, allx=True):
    ks = (
        "near hall lush echo pad key arp bass drum kick top air fx button"
        if allx
        else "near hall lush echo"
    )
    mute(ks, p - b, p - 0.007, p + a, p + a + 0.013, atten)
