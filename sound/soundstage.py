"""Soundstage. New physical contacts and material-dependent transitions, locked to picture."""

from engine import *


def diecast(p, seq=1, sz=1.0, gain=0.34, pan=0):
    # ABS cap, stainless flexure, rocker spring, and aluminium underside,
    # radiated into a conference-room-sized recording booth.
    t = T(0.252)
    modes = {
        "frame": [
            (193, 0.24, 0.029),
            (358, 0.43, 0.020),
            (514, 0.23, 0.014),
            (788, 0.18, 0.016),
            (1064, 0.23, 0.013),
            (1789, 0.12, 0.011),
            (2741, 0.11, 0.007),
            (3217, 0.085, 0.011),
            (5670, 0.063, 0.006),
        ],
        "lever": [
            (416, 0.118, 0.009),
            (772, 0.24, 0.008),
            (1410, 0.26, 0.006),
            (1863, 0.224, 0.008),
            (2288, 0.18, 0.00474),
            (2837, 0.11, 0.003),
            (4342, 0.12, 0.0045),
            (7213, 0.045, 0.0034),
        ],
        "steel": [
            (732, 0.098, 0.016),
            (1342, 0.173, 0.008),
            (2064, 0.26, 0.008),
            (3351, 0.221, 0.005),
            (4754, 0.16, 0.0059),
            (7274, 0.135, 0.004),
            (8936, 0.071, 0.0042),
            (12456, 0.058, 0.002),
        ],
        "land": [
            (363, 0.144, 0.018),
            (556, 0.271, 0.014),
            (881, 0.268, 0.012),
            (1356, 0.31, 0.009),
            (1622, 0.163, 0.012),
            (2408, 0.14, 0.008),
            (3783, 0.13, 0.004),
            (5277, 0.102, 0.0036),
            (7141, 0.073, 0.005),
        ],
        "spring": [
            (733, 0.116, 0.024),
            (1521, 0.138, 0.021),
            (2174, 0.164, 0.016),
            (2671, 0.11, 0.008),
            (3763, 0.123, 0.012),
            (5234, 0.084, 0.009),
            (6963, 0.051, 0.006),
            (8313, 0.057, 0.007),
        ],
    }
    if seq == 1:
        parts = [
            (0.003, "frame", 0.34, -0.07),
            (0.005, "lever", 0.25, -0.11),
            (0.014, "steel", 0.43, -0.08),
            (0.016, "spring", 0.115, 0.05),
            (0.019, "lever", 0.75, -0.07),
            (0.021, "steel", 0.96, 0.02),
            (0.024, "frame", 0.72, 0.01),
            (0.0277, "steel", 0.33, 0.04),
            (0.033, "lever", 0.27, -0.04),
            (0.048, "land", 0.86, 0.07),
            (0.050, "frame", 0.66, 0.11),
            (0.051, "steel", 0.52, 0.08),
            (0.0555, "lever", 0.28, 0.03),
            (0.0614, "land", 0.145, 0.11),
            (0.068, "spring", 0.16, 0.11),
            (0.083, "steel", 0.094, 0.06),
        ]
    elif seq == 2:
        parts = [
            (0.001, "frame", 0.26, -0.07),
            (0.007, "lever", 0.43, -0.03),
            (0.009, "steel", 0.29, -0.09),
            (0.021, "frame", 0.78, -0.03),
            (0.0223, "land", 0.84, -0.06),
            (0.024, "steel", 0.91, -0.06),
            (0.029, "lever", 0.4, 0.07),
            (0.043, "steel", 0.096, 0.03),
            (0.056, "lever", 0.79, 0.09),
            (0.058, "land", 0.87, 0.08),
            (0.061, "frame", 0.64, 0.11),
            (0.066, "spring", 0.28, 0.05),
            (0.07, "lever", 0.148, 0.06),
            (0.08, "land", 0.11, 0.04),
        ]
    else:
        parts = [
            (0.004, "frame", 0.21, -0.08),
            (0.008, "steel", 0.25, -0.07),
            (0.017, "lever", 0.6, -0.07),
            (0.019, "steel", 0.57, -0.05),
            (0.023, "frame", 0.35, 0.01),
            (0.027, "spring", 0.28, -0.02),
            (0.028, "steel", 0.19, -0.06),
            (0.05, "lever", 0.29, 0.04),
            (0.056, "steel", 0.38, 0.08),
            (0.057, "frame", 0.88, 0.03),
            (0.06, "land", 0.97, 0.05),
            (0.063, "steel", 0.62, 0.09),
            (0.064, "frame", 0.29, 0.07),
            (0.069, "lever", 0.177, 0.11),
            (0.079, "land", 0.088, 0.08),
        ]
    if seq in (4, 6):
        parts = [
            (0.006, "frame", 0.15, -0.04),
            (0.012, "steel", 0.18, -0.08),
            (0.014, "lever", 0.26, -0.06),
            (0.017, "steel", 0.54, -0.07),
            (0.02, "lever", 0.86, -0.065),
            (0.021, "land", 0.58, -0.04),
            (0.024, "steel", 0.51, -0.041),
            (0.026, "frame", 0.44, 0.02),
            (0.029, "spring", 0.22, 0.056),
            (0.033, "steel", 0.11, -0.02),
            (0.066, "lever", 0.27, 0.08),
            (0.070, "steel", 0.45, 0.09),
            (0.072, "frame", 0.66, 0.05),
            (0.073, "land", 0.97, 0.071),
            (0.075, "steel", 0.74, 0.109),
            (0.079, "lever", 0.33, 0.096),
            (0.081, "frame", 0.26, 0.07),
            (0.086, "spring", 0.29, 0.046),
            (0.091, "land", 0.116, 0.097),
            (0.097, "lever", 0.085, 0.087),
        ]
    if seq == 5:
        parts = [
            (0.002, "frame", 0.182, -0.06),
            (0.009, "lever", 0.30, -0.08),
            (0.016, "spring", 0.26, -0.046),
            (0.017, "steel", 0.56, -0.089),
            (0.019, "lever", 0.983, -0.093),
            (0.02, "steel", 0.71, -0.07),
            (0.023, "frame", 0.61, -0.058),
            (0.027, "land", 0.185, 0.016),
            (0.03, "steel", 0.39, 0.054),
            (0.036, "spring", 0.16, 0.024),
            (0.077, "steel", 0.22, 0.11),
            (0.079, "frame", 0.68, 0.06),
            (0.081, "land", 0.963, 0.128),
            (0.083, "lever", 0.72, 0.096),
            (0.084, "steel", 0.869, 0.11),
            (0.087, "spring", 0.216, 0.17),
            (0.093, "land", 0.11, 0.09),
            (0.102, "steel", 0.083, 0.099),
        ]
    if seq == 6:
        parts = [
            (dt + 0.032 if dt > 0.06 else dt, m, a * (1.16 if dt > 0.06 else 1), s)
            for (dt, m, a, s) in parts
        ]
    y = np.zeros((len(t), 2))
    for start, mat, a, side in parts:
        tau = r(0.94, 1.04)
        tt = t - start / sz
        tp = np.maximum(0, tt)
        impulse = ss(tt / 0.000083)
        x = 0
        for f, vol, dec in modes[mat]:
            freq = sz * f * r(0.992, 1.008)
            x += vol * sin(tp * twopi * freq + r(-pi, pi)) * exp(-tp / (dec * tau))
        # Roughened short impulses, each striking a slightly different material.
        x += blown(t, 960, 6000) * 0.398 * exp(-tp / 0.00192)
        x += blown(t, 4690, 15700) * 0.288 * exp(-tp / 0.00117)
        x += blown(t, 370, 2810) * 0.227 * exp(-tp / 0.00237)
        if mat == "steel":
            x += blown(t, 2840, 13500) * 0.225 * exp(-tp / 0.00214)
        if mat == "frame":
            x = lp(x, 4310)
        if mat == "spring":
            x = hp(x, 1220)
        y += stereo(x * impulse, side) * a
    y += stereo(blown(t, 1590, 7100) * 0.047 * ss((t - 0.010) / 0.004) * ss((0.061 - t) / 0.012), -0.04)
    y = hp(sat(y * 0.932, 1.04), 227)
    z = y.copy()
    for dt, g, lr in [
        (0.0018, 0.115, -0.36),
        (0.0032, -0.089, 0.41),
        (0.0055, 0.081, -0.56),
        (0.0073, 0.061, 0.37),
        (0.0124, 0.048, -0.37),
        (0.022, 0.041, 0.52),
        (0.041, 0.026, -0.33),
    ]:
        z += stereo(shift(lp(y, 5740), dt), lr) * g
    z *= lim(t, 0.00011, 0.06)[:, None]
    put("button", p - 0.021 / sz, z, gain, pan, 0.098, 0.059, 0.017)
    return z


def material(p, d, v=0.131, pan=0.8, dark=0.82, width=1.0, cut=0.74, tones=0.53, echo=0.026):
    # Render each motion through the material that is moving. A directional foley pass,
    # no pitch glissandi. Separate random stream per shot holds the music constant.
    state = R.bit_generator.state
    rng(900701 + round(p * 1000))
    t = T(d)
    u = t / d
    pos = p - d * cut
    if p < 1.2:
        kind = "brush"
    elif p < 2.0:
        kind = "air"
    elif p < 3.5:
        kind = "low"
    elif p < 5.0:
        kind = "veil"
    elif p < 6.05:
        kind = "low"
    elif p < 8.71:
        kind = "slider"
    elif p < 11.48:
        kind = ["clip", "slider", "air", "clip", "veil", "brush"][round(p * 97) % 6]
    elif p < 12.48:
        kind = "edge"
    elif p < 15.75:
        kind = ["low", "coil", "brush", "coil", "air"][round(p * 81) % 5]
    elif p < 19.01:
        kind = "edge"
    elif p < 21.48:
        kind = "veil"
    elif p < 25.49:
        kind = "paper"
    elif p < 29.5:
        kind = ["brush", "clip", "low", "coil"][round(p * 59) % 4]
    elif p < 34.0:
        kind = ["low", "brush", "veil", "air"][round(p * 29) % 4]
    elif p < 36.0:
        kind = ["edge", "low", "brush"][int((p - 34.6) * 2.2) % 3]
    elif p < 37.2:
        kind = "coil"
    elif p < 38.0:
        kind = "air"
    else:
        kind = "veil"
    w = blown(t, 290, 9300)
    tick = blown(t, 3700, 12800)
    body = blown(t, 112, 620)
    gates = ss(u / cut) * ss((1 - u) / (1 - cut))
    q = np.zeros((len(t), 2))
    e = gates ** (r(0.89, 1.16) if kind in ("veil", "brush", "coil") else r(1.74, 2.44))
    centre = ss((u - cut + 0.45) / 0.715)
    if kind == "clip":
        e = e**2 * (0.78 + 0.22 * sin(t * twopi * 11.6))
    # Coupled near and far turns of a spiral.
    for j in (-1, 1):
        fm = blown(t, 740, 2500)
        z1 = blown(t, 151, 587)
        z2 = blown(t, 340, 1050)
        z3 = blown(t, 2024, 7400)
        z4 = blown(t, 4810, 12900)
        drv = drift(t, 30) * 0.18
        if kind == "air":
            x = dark * 0.23 * body + 0.157 * z1 + 0.095 * z2 + 0.098 * fm + 0.073 * z3 + 0.06 * z4
            x *= 0.66 + 0.48 * centre
        elif kind == "low":
            x = blown(t, 63, 230, 3) * 0.319 + 0.151 * z1 + 0.057 * z2 + 0.042 * fm + 0.025 * z3
            x += sin(t * twopi * 92.5 + 0.5 * j) * 0.167 + 0.13 * sin(t * twopi * 140 + 0.39 * j)
        elif kind == "brush":
            wire = res(w, 1800, 6.1) * 2.71 + res(w, 4300, 14.0) * 2.02
            x = 0.121 * body + 0.088 * z1 + 0.089 * fm + 0.073 * z3 + 0.063 * wire + 0.046 * tick
            x *= 0.74 + 0.41 * centre + 0.31 * drv
        elif kind == "slider":
            x = 0.083 * z1 + 0.10 * z2 + 0.097 * fm + 0.037 * z4 + 0.054 * w
            x *= 0.87 + 0.06 * drv + 0.31 * sin(u * 35 * twopi)
        elif kind == "veil":
            x = 0.076 * body + 0.046 * z1 + 0.053 * z2 + 0.055 * fm + 0.032 * z3 + 0.023 * z4
        elif kind == "edge":
            line = 0
            for hz0 in [1831, 2785, 3688, 5873]:
                line += res(w, hz0 + r(-26, 26), r(14, 34))
            x = 0.047 * z1 + 0.04 * z2 + 0.054 * fm + 0.048 * z3 + 0.021 * z4 + 0.271 * line
        elif kind == "paper":
            layer = itp(w, t - (0.00044 + 0.00025 * sin(u * pi + 0.38 * j)))
            x = 0.075 * z1 + 0.055 * z2 + 0.087 * fm + 0.051 * (w + layer) + 0.027 * z4
            x *= 0.826 + 0.18 * drv + 0.14 * sin(t * twopi * r(31, 62))
        elif kind == "clip":
            x = 0.10 * z1 + 0.107 * z2 + 0.10 * fm + 0.054 * z3 + 0.037 * z4
        else:
            wind = blown(t, 321, 2261)
            dopple = itp(wind, t - (0.003 + 0.00097 * sin(6.79 * u + 0.34 * j)))
            x = 0.119 * z1 + 0.135 * z2 + 0.071 * fm + 0.031 * z4 + 0.079 * (wind + dopple)
        x *= e * (0.86 + 0.31 * drv) + 0.047 * lim(t, d * 0.19, d * 0.223)
        q += stereo(x, j * 0.86 * width)
    pan = pan * (2 * centre - 1)
    put("air", pos, q, v, pan, 0.13, 0.218, 0.082, echo)
    R.bit_generator.state = state
    R.standard_normal(14 * len(t) + 2 * max(3, int(9 * t[-1]) + 1))


def suction(p, d, v=0.11, pan=0.77, high=0.74):
    state = R.bit_generator.state
    rng(656233 + round(p * 1000))
    shape = (
        "air"
        if p < 1.0
        else (
            "pulse"
            if p < 3.0
            else (
                "foil"
                if p < 6.0
                else (
                    "latch"
                    if p < 12.0
                    else ("glass" if p < 19.0 else ("steel" if p < 32.0 else "dark"))
                )
            )
        )
    )
    t = T(d)
    u = t / d
    z = np.zeros((len(t), 2))
    e = ss(u) ** 2.46 * ss((1 - u) / 0.092)
    if shape == "latch":
        e = e**1.52
    for j in (-1, 1):
        low = blown(t, 86, 281) * 0.29
        middle = blown(t, 287, 945) * 0.29
        upper = blown(t, 1260, 5120) * 0.16
        air = blown(t, 5500, 12900) * 0.121 * high
        if shape == "air":
            x = 0.88 * low + 1.14 * middle + 0.86 * upper + air
        elif shape == "pulse":
            x = 1.27 * low + 0.76 * middle + 0.61 * upper + 0.38 * air
        elif shape == "foil":
            x = 1.1 * low + 0.59 * middle + 0.76 * upper + 0.56 * air
        elif shape == "latch":
            x = 0.74 * low + 0.71 * middle + 0.58 * upper + 0.48 * air
        elif shape == "glass":
            x = (
                0.84 * low
                + 0.79 * middle
                + 0.77 * upper
                + 0.89 * air
                + 0.086 * sin(t * twopi * 739.98) * u
            )
        elif shape == "steel":
            x = 1.18 * low + 0.66 * middle + 0.76 * upper + 0.61 * air
        else:
            x = 1.24 * low + 0.82 * middle + 0.67 * upper + 0.4 * air + 0.015 * blown(t, 8310, 12800)
        x *= 0.87 + 0.067 * drift(t, 15)
        z += stereo(x, j * 0.84)
    z *= e[:, None]
    put("air", p - d, z, v * 0.89, pan * (2 * u - 1), 0.084, 0.13, 0.074)
    R.bit_generator.state = state
    R.standard_normal(8 * len(t) + 2 * max(3, int(11 * t[-1]) + 1))


def valve(p, d=0.1, v=0.10, pan=0.41, col="air"):
    # Spark half closes around tiny cuts. Suppressed at heavy anchors to keep the air out of them.
    state = R.bit_generator.state
    rng(525323 + round(1000 * p))
    t = T(d)
    k = 0.74 if p < 2 else 0.56
    y = blown(t, 225, 762) * 0.35 + blown(t, 1010, 3480) * 0.25 + blown(t, 5300, 11800) * 0.133
    y *= ss(t / d) ** 2.3 * ss((d - t) / 0.115 / d)
    put(col, p - d, y, v * k, pan * sin(2.91 * t / d), 0.071, 0.129)
    R.bit_generator.state = state
    R.standard_normal(3 * len(t))


def hook():
    # Route locked sessions through each material. Keep the initial random timeline stable
    # by advancing only the original source generators while swapping their audio.
    import black

    black.friction = material
    black.airblade = suction
    black.cut = valve
