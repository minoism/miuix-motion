from rise import *

# Film-driven rhythmic events. All timing in seconds, the movie is locked at 60fps.
T = w(42)
mask = np.ones(N, "f")
room = np.ones(N, "f")
for a in ["body", "snap", "rake", "weight", "tone", "ring"]:
    tracks[a] = np.zeros((N, 2), "f")


def dip(p, before=0.068, amount=0.69, after=0.115):
    a = max(0, round((p - before - 0.04) * S))
    b = min(N, round((p + after + 0.02) * S))
    u = T[a:b] - p
    # Make room for a true accent without interrupting the low pulse
    z = ctrl(
        u,
        -before - 0.03,
        1,
        -before,
        0.99,
        -0.023,
        1 - amount,
        -0.002,
        1 - amount,
        0.014,
        1 - amount * 0.77,
        after,
        1,
    )
    mask[a:b] = np.minimum(mask[a:b], z)
    room[a:b] = np.minimum(
        room[a:b],
        ctrl(u, -before, 1, -0.009, 1 - 0.44 * amount, 0.075, 1 - 0.48 * amount, after + 0.011, 1),
    )


@lru_cache(None)
def trim(f):
    y = read("../chamber/raw/" + f + ".wav")
    ix = np.flatnonzero(np.max(np.abs(y), axis=1) > 0.066 * np.abs(y).max())[0]
    return y[max(0, ix - 45) :]


def hit(p, f, v, r=1, d=0.36, h=80, pan=0, rev=0.055):
    y = trim(f)[: round(d * r * S)]
    y = bp(y, h, 12700)
    if r != 1:
        y = cvt(y, len(y) / r)
    y = uni(env(y, 0.00045, min(0.14, d * 0.33)))
    put("body", p, y, v, pan, rev, 0, 0.151)


def snap(p, v, r=1, pan=0, k=0):
    f = ["snare1_rimshot_mf", "snare1_click", "Snare2-HitNS_v5_rr2_Sum", "snare1_nosnare_mf_2"][k % 4]
    hit(p, f, v * 0.806, r, 0.184, 396, pan, 0.054)
    t = w(0.139)
    click = bp(rng.normal(size=len(t)), 1160 * r, 10240, 2) * ex(-t / 0.0061) * 0.56
    a = sin(tau * (614 * r * t + 1.95 * (1 - ex(-t / 0.0028)))) * ex(-t / 0.013)
    frame = bp(rng.normal(size=len(t)), 760, 7600, 2) * ex(-abs(t - 0.012) / 0.010)
    y = uni(env(0.37 * a + click + 0.331 * frame, 0.0003, 0.016))
    put("snap", p, y, v * 0.811, pan, 0.072, 0, 0.28)


def thump(p, v=1, n=42, r=0.097):
    t = w(0.62)
    q = (
        t * hz(n)
        + 0.82 * (1 - ex(-t / 0.013))
        + 0.79 * (1 - ex(-t / 0.002))
        + 0.84 * (1 - ex(-t / 0.067))
    )
    z = (0.78 * sin(tau * q) + 0.48 * sin(tau * 2 * q + 0.51) + 0.16 * sin(tau * 3.01 * q)) * ex(-t / r)
    z += 0.27 * sin(tau * (hz(n) * 0.5 * t + 0.23)) * ex(-t / 0.18)
    y = env(np.tanh(z * 1.92), 0.00054, 0.044)
    put("weight", p, y, v * 0.502, 0, 0.071)


def punch(p, n, v, pan=0, r=1, space=0.74):
    dip(p, 0.084, space, 0.14)
    snap(p, v * 0.821, r, pan, 0)
    thump(p, v * 0.877, n)
    hit(p, "EthnicLargeSticks_hit_f_1", v * 0.582, r, 0.445, 82, pan * 0.45, 0.113)
    hit(p + 0.005, "Snare2-HitSN_v7_rr1_Sum", v * 0.368, r * 0.853, 0.244, 410, -pan, 0.11)


def chord(p, notes, d, v, br=0.446, spread=1):
    t = w(d)
    zz = np.zeros((len(t), 2))
    for j, n in enumerate(notes):
        for g in [-1, 0, 1]:
            ph = hz(n) * (1 + g * 0.009) * (t + 0.00049 * (1 - ex(-t / 0.015))) + U()
            z = saw(ph) + sin(tau * ph) * 0.872 + 0.329 * sin(tau * ph * 2 - 0.31)
            zz += z[:, None] * np.sqrt([1 + 0.76 * g * spread, 1 - 0.76 * g * spread])
    y = hp(fix(zz, 0.57), 140)
    z = lp(y, 5900) * (0.41 + 0.59 * ex(-t[:, None] / 0.122)) * br + lp(y, 1410) * (1 - br)
    z = np.tanh(z * 1.9) * (0.79 + 0.21 * ex(-t[:, None] * 15))
    put("tone", p, env(z, 0.002, min(0.135, d * 0.346)), v, 0, 0.158, 0.106, 0.076)


def ring(p, n, v, d=0.57, pan=0):
    t = w(d)
    y = 0
    for i, (k, g, r) in enumerate(
        [
            (1, 0.67, 0.276),
            (2.008, 0.33, 0.165),
            (2.74, 0.178, 0.079),
            (4.15, 0.178, 0.069),
            (5.394, 0.087, 0.017),
        ]
    ):
        y += sin(tau * (hz(n) * k * t + 0.032 * sin(tau * t * 4.6)) + 0.27 * i) * ex(-t / r) * g
    y = env(y, 0.0019, 0.028)
    put("ring", p, y, v, pan, 0.331, 0.217, 0.093)


def sweep(p, d, v, r=1, pan=0.62, delta=0):
    t = w(d + 0.08)
    s = np.minimum(1, t / d)
    u = t / d
    # brushed, short zipper curve, spatial travel toward the action
    z = rng.normal(size=len(t))
    y = (
        fix(bp(z, 292 * r, 1650 * r), 0.265) * (1 - s * 0.7)
        + fix(bp(z, 2500 * r, 8650 * r), 0.233) * s**2
    )
    y += 0.176 * sin(tau * (121 * r * t + 316 * r * t * s)) * (1 - s) * 0.69
    if delta:
        y *= 0.26 + 0.74 * np.maximum(0, sin(tau * delta * (t + t * t / d))) ** 0.94
    y = y * s**1.94 * ex(-np.maximum(t - d, 0) * 76)
    y = env(y, 0.009, 0.022)
    put(
        "rake",
        p - d,
        y[:, None] * np.sqrt(np.column_stack((1 - pan * (s * 2 - 1), 1 + pan * (s * 2 - 1)))),
        v,
        0,
        0.091,
        0.022,
    )


def reel(p, v):
    # Vinyl flick at the front of the colour wipe; lock as the sleeve turns edge-on.
    t = w(0.358)
    motion = t / 0.358
    q = 1810 * t - 1449 * t * motion + 0.43 * sin(tau * 51 * t)
    u = sin(tau * q + 0.46 * sin(tau * q * 2.51))
    vel = ex(-(((t - 0.122) / 0.054) ** 2)) + 0.498 * ex(-(((t - 0.225) / 0.047) ** 2))
    raw = bp(rng.normal(size=len(t)), 440, 3700)
    y = env((0.122 * u + 0.615 * raw) * vel, 0.016, 0.056)
    put("rake", p - 0.220, y, 0.497 * v, 0.11, 0.062)


def crossing():
    # on, rail of toggles, name
    thump(0.002, 0.78, 40)
    sweep(0.973, 0.78, 0.79, 1, 0.69, 14)
    snap(0.983, 0.73, 1.17, 0.01, 1)
    punch(1.033, 42, 0.791, 0.086, 1.24, 0.493)
    chord(1, [42, 49, 57, 61, 68], 0.341, 0.256)
    for i, p in enumerate([1.5, 2.5]):
        sweep(p, 0.196, 0.51, 0.86, (-1) ** i * 0.73)
        punch(p, 42, 0.847 + i * 0.074, 0.11 * (-1) ** i, 1.05 - i * 0.207, 0.72)
        chord(p, [42, 49, 57 + i * 4, 61 + i * 3], 0.284, 0.221)
        for j in range(7):
            put(
                "snap",
                p + 0.081 + j * 0.054,
                uni(trim("snare1_click")[:1123]) * 0.087 * (1 - 0.07 * j),
                1,
                (j - 3) * 0.216,
            )
    sweep(3.406, 0.585, 0.741, 0.916, -0.64, 22)
    thump(3.504, 0.696, 38)
    snap(3.63, 0.371, 1.21, 0.1, 1)
    for j, p in enumerate([3.752, 3.804, 3.857, 3.919, 3.967]):
        snap(p, 0.189 + j * 0.028, 0.91 + j * 0.098, -0.47 + 0.235 * j, 1)
    dip(3.956, 0.088, 0.46, 0.107)
    chord(3.925, [50, 57, 61, 64, 66], 0.498, 0.273)
    ring(3.938, 78, 0.141, 0.71)
    ring(4.494, 81, 0.083, 0.36, 0.24)
    # typesetting and icon contrast
    sweep(5.983, 0.328, 0.69, 1, 0.52)
    punch(6, 45, 0.724, 0.07, 1.13, 0.698)
    for i in range(14):
        p = 6.112 + i * 0.0453
        snap(p, U(0.092, 0.20), U(1.02, 1.39), U(-0.36, 0.32), 1)
    dip(6.672, 0.055, 0.465, 0.099)
    snap(6.672, 0.555, 1.1, 0.12)
    ring(6.70, 80, 0.137, 0.42, 0.226)
    snap(7.195, 0.319, 0.98, 0.18, 1)
    for i in range(13):
        p = 7.294 + i * 0.0731
        snap(p, 0.136, 0.935 + 0.022 * i, 0.329, 1)
    sweep(8.728, 0.344, 0.589, 0.965, -0.76)
    punch(8.75, 40, 1.144, 0.03, 0.908, 0.903)
    chord(8.75, [40, 47, 52, 56, 64, 71], 0.41, 0.395, 0.701)
    hit(8.75, "BDrumNewhit_v6_rr1_Sum", 0.567, 0.89, 0.72, 53, 0, 0.09)
    # orange cream blue, exactly 15 frames apiece
    for j, (p, n, ns) in enumerate(
        [
            (10.75, 45, [45, 52, 57, 64, 69]),
            (11, 42, [42, 49, 57, 61, 66]),
            (11.25, 38, [38, 45, 54, 61, 64]),
        ]
    ):
        dip(p, 0.064, 0.924, 0.113)
        thump(p, 0.936, n, 0.063)
        hit(
            p,
            ["tenorH_f_1", "tenor_f_1", "EthnicLargeSticks_hit_f_1"][j],
            0.614,
            0.943,
            0.22,
            115,
            (-1 + j) * 0.129,
            0.064,
        )
        snap(p, 0.871, 1.27 - j * 0.214, (-1 + j) * 0.168, j * 2)
        chord(p, ns, 0.187, 0.465, 0.834)
    snap(11.503, 0.365, 0.904, 0.04, 1)
    sweep(12.366, 0.29, 0.439, 1.139, 0.637, 27)
    snap(12.337, 0.408, 1.05, 0.15, 3)
    ring(12.425, 78, 0.157)
    # extrude the stack
    for j, (p, n) in enumerate([(13.5, 47), (14.5, 42), (15, 38)]):
        sweep(p, 0.182, 0.419, 1.014, -0.579 if j == 1 else 0.358)
        punch(p, n, [0.947, 0.862, 0.983][j], [-0.04, 0.099, -0.062][j], 1.125 - j * 0.138, 0.798)
        chord(p, [[47, 54, 57, 62], [42, 50, 54, 59, 61], [38, 45, 57, 61, 66]][j], 0.213, 0.252)
    sweep(15.717, 0.659, 0.849, 1, 0.77, 14)
    punch(15.75, 50, 1.06, -0.171, 1.325, 0.89)
    ring(15.75, 85, 0.241, 0.778, -0.28)
    ring(15.779, 90, 0.146, 0.735, 0.35)
    sweep(16.48, 0.387, 0.375, 1.192, 0.722, 19)
    ring(16.442, 81, 0.196, 0.57, 0.29)
    sweep(17.824, 0.397, 0.47, 0.82, -0.62)
    snap(17.762, 0.343, 1.226, 0.03, 1)
    ring(17.784, 83, 0.173, 0.588, -0.154)
    snap(18.314, 0.455, 1.054, 0.032, 3)
    ring(18.344, 80, 0.169, 0.5, 0.23)
    log("opening cues")


def onward():
    sweep(18.979, 0.381, 0.713, 0.927, -0.51)
    # depression, icon rack opens, pressure travels along rack
    snap(18.992, 0.873, 1.143, 0.01, 1)
    punch(19, 42, 1.15, 0.026, 0.884, 0.913)
    hit(19, "BDrumNewhit_v7_rr2_Sum", 0.515, 0.985, 0.6, 70)
    chord(19, [42, 49, 57, 61, 64, 73], 0.418, 0.326, 0.777)
    for j, p in enumerate([19.253, 19.383, 19.497]):
        snap(p, 0.402, 1.326 - j * 0.115, -0.53 + j * 0.55, 3)
        ring(p, [85, 81, 78][j], 0.102, 0.23, -0.5 + 0.5 * j)
    dip(20.044, 0.06, 0.47, 0.094)
    snap(20.046, 0.676, 1.19, 0.26, 1)
    ring(20.064, 85, 0.23, 0.293, 0.298)
    dip(20.951, 0.077, 0.582, 0.088)
    snap(20.947, 0.621, 1.124, 0, 3)
    ring(20.948, 81, 0.166, 0.33)
    # sleeves anticipate beat by six frames; each chord has its own colour
    sweep(21.778, 0.287, 0.628, 1.025, 0.6)
    snap(21.784, 0.605, 0.954, 0.095, 1)
    for j, (p, n, ns) in enumerate(
        [
            (21.5, 38, [38, 45, 54, 61, 66]),
            (22.5, 42, [42, 50, 57, 61, 69]),
            (23.5, 45, [45, 52, 59, 61, 71]),
            (24.5, 40, [40, 49, 57, 64, 73]),
        ]
    ):
        if j:
            reel(p, 1.19)
            sweep(p - 0.104, 0.127, 0.497, 1 + j * 0.062, (-1) ** j * 0.702)
            snap(p - 0.1, 0.483, 1.14 - 0.067 * j, (-1) ** j * 0.28, 1)
            dip(p - 0.1, 0.052, 0.593, 0.08)
        punch(p, n, 0.802 + 0.022 * j, 0.11 * (-1) ** j, 1.18 - 0.109 * j, 0.806)
        chord(p, ns, 0.268, 0.31, 0.647)
    # travel into faders, faders to phone, phone to family
    sweep(25.486, 0.296, 0.772, 1, -0.743, 22)
    punch(25.51, 40, 0.788, 0.01, 0.995, 0.744)
    snap(25.752, 0.673, 0.913, 0.15, 3)
    for j, p in enumerate([26.004, 26.251, 26.501, 26.751]):
        snap(p, 0.522, 1.218 - j * 0.149, 0.365 * sin(tau * j * 0.25), 0 if j % 2 else 2)
        chord(p, [[47, 56, 64], [52, 59, 68], [56, 64, 71], [59, 68, 76]][j], 0.146, 0.195, 0.588)
    sweep(27.032, 0.262, 0.657, 1, 0.757, 20)
    punch(27.231, 42, 0.944, 0.08, 1.07, 0.762)
    chord(27.231, [42, 49, 57, 61, 73], 0.285, 0.25)
    for j, p in enumerate([27.606, 27.873, 28.008, 28.349, 28.751, 29.23]):
        dip(p, 0.056, 0.466, 0.093)
        snap(p, 0.511 + 0.137 * (j % 2), 1.24 - 0.088 * j, 0.34 * (-1) ** j, j % 4)
        thump(p, 0.539, 42 if j < 5 else 38, 0.054)
    sweep(29.454, 0.43, 0.593, 0.835, -0.655)
    punch(29.5, 38, 0.87, 0.085, 0.973, 0.757)
    sweep(30.487, 0.721, 0.737, 0.815, 0.792)
    snap(30.51, 0.725, 1.05, 0.23, 0)
    for p, n, ns in [(30.997, 45, [45, 52, 59, 61, 68, 73]), (31.997, 40, [40, 49, 57, 61, 64, 76])]:
        punch(p, n, 0.877, -0.085, 0.874, 0.726)
        chord(p, ns, 0.292, 0.291, 0.676)
    # accelerated push through the display
    sweep(34.401, 0.578, 0.825, 0.791, -0.747, 0)
    snap(34.206, 0.425, 0.938, -0.19, 3)
    for j, (p, n, ns) in enumerate(
        [
            (34.5, 40, [40, 47, 56, 64, 68]),
            (35, 38, [38, 45, 54, 61, 66]),
            (35.5, 42, [42, 50, 57, 64, 69]),
            (36, 45, [45, 50, 57, 61, 73]),
        ]
    ):
        punch(p, n, 1.03 + 0.052 * j, [-0.122, 0.153, -0.091, 0][j], 1.14 - 0.106 * j, 0.874)
        hit(p, "EthnicLargeMallet_hit_ff_1", 0.46, 0.994 - j * 0.076, 0.381, 84)
        chord(p, ns, 0.266 if j < 3 else 0.48, 0.365, 0.745)
        ring(p + 0.007, [80, 78, 81, 85][j], 0.147 + j * 0.013, 0.531, 0.241 * (-1) ** j)
        if j > 0:
            sweep(p - 0.019, 0.142, 0.53, 1, (-1) ** j * 0.647)
    for j, p in enumerate([36.754, 36.88, 37.003, 37.127, 37.244]):
        snap(p, 0.407 + 0.051 * j, 1.312 - 0.109 * j, (j - 2) * 0.177, 3)
    dip(37.49, 0.101, 0.761, 0.117)
    snap(37.495, 0.79, 1.245, 0, 0)
    ring(37.491, 88, 0.277, 0.86, -0.24)
    ring(37.504, 95, 0.17, 0.654, 0.227)
    sweep(37.958, 0.361, 0.637, 1, 0.645)
    punch(38, 42, 1.11, 0.021, 0.897, 0.932)
    hit(38, "BDrumNewhit_v7_rr2_Sum", 0.722, 0.964, 1.9, 43, 0.021, 0.213)
    chord(38, [42, 49, 57, 61, 66, 73], 0.786, 0.375, 0.526)
    ring(38.007, 85, 0.225, 1.42, 0.039)
    ring(38.192, 90, 0.123, 1.489, 0.18)
    log("end cues")


def make():
    crossing()
    onward()


if __name__ == "__main__":
    make()
    for k in ["body", "snap", "rake", "weight", "tone", "ring", "space", "echo", "room"]:
        sf.write(k + ".cue.wav", tracks[k], S, subtype="FLOAT")
    np.save("masks.npy", np.column_stack((mask, room)))
