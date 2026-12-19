from sampler import *


def load():
    with np.load("stems.npz") as data:
        for k in buses:
            buses[k][:] = data[k]
        for k in ducks:
            ducks[k][:] = data["ducks__" + k]


def foley():
    for k in buses:
        buses[k].fill(0)
    rng(30221)
    diecast(0.984, 6, 1.106, 0.464, 0.044)
    contact(0.746, 0.092, "cap", 0.171, 0.741, 0.149, 0.091)
    for i, t in enumerate(
        [1.5, 1.752, 1.867, 2.248, 2.5, 2.626, 2.739, 2.868, 3.004, 3.128, 3.252, 3.316, 3.374]
    ):
        hinge(t, 0.086, 0.51 * sin(i * 1.71), r(0.75, 1.31), 0.16, 0.179)
    spark(3.499, 0.093, 81, -0.09, 0.112, 0.29)
    contact(4.0, 0.106, "glass", 0.1, 0.92, 0.17, 0.23)
    for i, t in enumerate(
        [6.044, 6.131, 6.249, 6.338, 6.399, 6.507, 6.617, 6.739, 6.788, 6.903, 7.017]
    ):
        contact(t, 0.114, "key", -0.36 + 0.06 * i, r(0.776, 1.123), 0.153, 0.081)
        contact(t + 0.037, 0.061, "leaf", -0.36 + 0.06 * i, r(0.87, 1.46), 0.17, 0.086)
    for i, t in enumerate(
        [
            7.194,
            7.663,
            8.314,
            8.754,
            10.748,
            11.0,
            11.253,
            11.499,
            12.502,
            13.503,
            14.503,
            15.499,
            15.752,
            16.762,
            17.459,
            18.302,
            20.063,
            20.946,
            21.497,
            22.496,
            23.502,
            24.5,
            25.502,
            26.0,
            26.496,
            27.0,
            27.504,
            28.0,
            28.492,
            29.497,
            30.502,
            31.0,
            31.507,
            33.002,
            35.0,
            35.5,
            36.0,
            37.218,
            37.502,
            38.0,
        ]
    ):
        pan = 0.24 * cos(i * 2.41)
        if 15.6 < t < 19 or t in (20.063, 20.946, 35.0, 35.5, 36.0, 37.502, 38.0):
            spark(t, 0.06, 81 if t < 19 else 74, pan, 0.117, 0.358)
        if t < 15.6 or t > 18.8:
            hinge(t, 0.102, pan, r(0.79, 1.2), 0.146)
    diecast(19.0, 1, 1.11, 0.217, -0.062)
    diecast(25.507, 3, 0.94, 0.128, 0.14)
    dry = buses["button"].copy()
    return (
        dry
        + verb(buses["near"], 0.41, 0.005, 0.034, 10200, 1.11, 0.73)
        + verb(buses["hall"], 1.49, 0.021, 0.061, 8200, 1.03, 0.65)
    )


def zf(x, f, k="lowpass"):
    return sg.sosfiltfilt(sos(f, k, 2), x, axis=0)


def output(music, fx, prefix=""):
    meter = pyln.Meter(S)
    x = music + fx
    x = hp(x, 25)
    x *= ss(target[:, None] / 0.004) * ss((42 - target[:, None]) / 0.68)
    m = meter.integrated_loudness(x)
    print("initial", m)
    g = db(-13.53 - m + 0.46)
    x = 1.31 * np.tanh(x * g / 1.31)
    x = lookahead(x, db(-1.51))
    loud = meter.integrated_loudness(x)
    x *= db(min(-13.47 - loud, 0.07))
    print("LUFS", meter.integrated_loudness(x), "TP", dbv(abs(sg.resample_poly(x, 4, 1, axis=0)).max()))
    sf.write(prefix + "new.wav", x, S, subtype="PCM_24")
    print("half-second RMS", np.round([dbv(rms(q)) for q in np.split(x, 84)], 1))
    y = hp(music, 25)
    y *= ss(target[:, None] / 0.004) * ss((42 - target[:, None]) / 0.68)
    y = lookahead(1.31 * np.tanh(y * g / 1.31), db(-1.51))
    sf.write(prefix + "music.wav", y, S, subtype="PCM_24")
    sf.write(prefix + "fx.wav", fx, S, subtype="PCM_24")


def dub():
    load()
    rng(85441)
    process_fx()
    for n, x in buses.items():
        stat(n, x)
    pad = buses["pad"] * 0.884
    key = buses["key"] * 0.994
    violin = buses["arp"] * 0.908
    rhythm = buses["kick"] * 1.205 + buses["drum"] * 1.397 + buses["top"] * 1.16
    space = buses["near"] * 0.66 + buses["hall"] * 0.59 + buses["lush"] * 0.74
    pitched = (pad + key + violin) * ducks["music"][:, None]
    bassline = buses["bass"] * 0.935 * ducks["bass"][:, None]
    dry = rhythm + pitched + bassline + space
    for k, x in [("strings", pitched), ("beat", rhythm), ("space", space)]:
        stat(k, x)
    # Mild spectral correction of the recorded room and a compensating two-bus curve.
    dry -= zf(dry, (204, 473), "bandpass") * 0.153
    dry += zf(dry, (5400, 12000), "bandpass") * 0.101
    dry += zf(dry, (41, 99), "bandpass") * 0.121
    low = zf(dry, 148)
    dry -= 0.91 * (low - low.mean(axis=1)[:, None])
    gain = ev(
        target,
        0,
        1.7,
        4.0,
        1.48,
        8.0,
        1.15,
        12.0,
        0.70,
        16.0,
        0.45,
        18.9,
        0.26,
        19.0,
        0.18,
        23.0,
        0.07,
        27.0,
        0.03,
        30.0,
        -0.31,
        35.0,
        -0.55,
        37.9,
        -0.70,
        38.0,
        0.22,
        39.5,
        0.64,
        42.0,
        0.79,
    )
    music = dry * db(gain)[:, None]
    fx = foley() * 0.79
    output(music, fx)
    log("Delivered")


if __name__ == "__main__":
    dub()
