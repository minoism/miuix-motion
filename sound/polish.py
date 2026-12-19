"""Final dub. Loads isolated, newly scored takes for shot-by-shot contact corrections."""

from soundstage import *
import black
import dsp


def load():
    with np.load("score.stems.npz") as b:
        for k in buses:
            buses[k][...] = b[k]
        for k in ducks:
            ducks[k][...] = b["ducks__" + k]
    log("Loaded full session")


def spectral(x, f, kind="lowpass", n=2):
    return sg.sosfiltfilt(sos(f, kind, n), x, axis=0)


def stripe(p, d, n=42, v=0.074, pan=0.41):
    # Ephemeral seam: a groove taken by the stylus, rough at first then smooth.
    t = T(d)
    u = t / d
    z = blown(t, 350, 3140) * 0.35 + blown(t, 3600, 8200) * 0.113
    c = sin(t * twopi * hz(n))
    z += 0.26 * sin(t * twopi * (hz(n) * 3.012) + 0.74 * c + 0.174 * z)
    z += res(z, 1320, 3.1) * 0.24
    z *= lim(t, d * 0.088, d * 0.682) * (0.61 + 0.34 * sin(t * twopi * 24.6)) * (1 - u * 0.76)
    put("air", p, z, v, pan * (1 - 2 * u), 0.166, 0.241, 0.063, 0.041)
    for i in range(6):
        tt = T(0.02)
        q = blown(tt, 770, 11400) * env(tt, 0.00011, 0.0027, 0.003)
        put("button", p + d * i / 8, q, v * r(0.16, 0.39), pan * (1 - i * 0.25), 0.17, 0.15)


def skew(p, d, v, w=0.61):
    # Muted slider detents, perceived as regular intervals of physical travel.
    x = np.linspace(0, 1, 16)
    for i, z in enumerate(x):
        tau = np.arccos(1 - 2 * z) / pi
        p0 = p + d * tau
        t = T(0.038)
        a = (
            sin(t * twopi * r(1800, 2300)) * 0.24
            + blown(t, 1710, 6100) * 0.45
            + blown(t, 410, 1340) * 0.37
        )
        a *= env(t, 0.00024, r(0.0023, 0.0038), 0.004)
        put("button", p0, a, v * (0.7 + 0.59 * sin(tau * pi)), w * (2 * z - 1), 0.092, 0.098)


def cuts():
    rng(72044)
    # Main switch. Release and engagement are distinct, with the fall of the kick between them.
    mute("button", 0.911, 0.978, 1.061, 1.112, 0.18)
    mute("kick drum pad fx", 0.965, 0.986, 1.007, 1.065, 0.56)
    mute("kick drum pad fx bass", 1.036, 1.051, 1.071, 1.097, 0.796)
    diecast(0.983, 6, 1.106, 0.581, 0.044)
    contact(1.056, 0.076, "leaf", 0.23, 0.896, 0.148, 0.162)
    # One dry metal settling echo in the middle distance.
    hinge(1.155, 0.041, 0.229, 1.161, 0.18, 0.083)
    # Name and code.
    hinge(3.919, 0.051, -0.13, 0.987, 0.156, 0.116)
    spark(4.49, 0.029, 85, 0.185, 0.086, 0.39)
    contact(6.671, 0.083, "glass", 0.31, 0.92, 0.189, 0.183)
    hinge(6.73, 0.085, 0.29, 1.08, 0.159)
    spark(6.728, 0.037, 78, 0.276, 0.061, 0.279)
    contact(7.198, 0.071, "leaf", 0.12, 1.14, 0.117, 0.118)
    contact(8.303, 0.082, "cap", 0.18, 0.88, 0.151, 0.122)
    # Three hard cuts: embossed outline, headset, play.
    hinge(10.749, 0.115, -0.11, 0.91, 0.139, 0.12)
    mass(10.75, 0.106, 45, -0.036, 0.12, 0.44, 0.33)
    hinge(10.998, 0.117, 0.07, 0.816, 0.17, 0.159)
    spark(11.253, 0.067, 78, 0.03, 0.079, 0.283)
    # Stroke closure, nested rings, glass entrance.
    contact(12.297, 0.087, "glass", 0.33, 1.04, 0.144, 0.193)
    spark(12.419, 0.037, 85, 0.108, 0.072, 0.42)
    hinge(13.498, 0.139, 0.06, 0.835, 0.193)
    spark(13.51, 0.071, 85, -0.219, 0.14, 0.56, 0, 0.41)
    friction(14.493, 0.394, 0.069, 0.78, 0.51, 0.86, 0.627, 0.813)
    spark(14.497, 0.054, 78, 0.304, 0.104, 0.451)
    mass(15.012, 0.087, 42, 0.13, 0.16, 0.56)
    # Optical refraction, large lens crossing from left, play.
    spark(16.758, 0.047, 85, 0.189, 0.143, 0.496, 0, 0.371)
    material(17.502, 0.361, 0.106, 0.82, 0.32, 0.81, 0.446, 0.62)
    contact(17.479, 0.058, "glass", -0.541, 0.96, 0.251, 0.347)
    cut(17.608, 0.246, 0.036, 0.68)
    contact(18.316, 0.075, "glass", 0.04, 0.947, 0.199, 0.359)
    # When the transport opens, it unfolds across the stereo field.
    diecast(18.997, 1, 1.16, 0.124, 0.03)
    skew(19.242, 0.358, 0.072, 0.53)
    hinge(20.054, 0.125, 0.393, 1.174, 0.146)
    spark(20.068, 0.089, 78, 0.381, 0.157, 0.417, 0, 0.263)
    key(20.072, 66, 0.079, 0.628, "felt", 0.315, 0.111, 0.31, 0.287, 0.091)
    material(20.757, 0.314, 0.079, -0.51, 0.44, 0.78, 0.631, 0.72)
    hinge(20.946, 0.126, 0.01, 0.91, 0.199)
    spark(20.952, 0.061, 73, 0.083, 0.119, 0.38)
    # Change of sleeve, change of reflected material.
    stripe(21.501, 0.37, 42, 0.109, 0.52)
    spark(21.537, 0.046, 85, 0.14, 0.145, 0.42, 0, 0.33)
    stripe(22.503, 0.221, 49, 0.074, -0.44)
    contact(22.529, 0.093, "mag", -0.29, 0.933, 0.184, 0.19)
    mass(22.5, 0.092, 45, 0.16, 0.147, 0.61)
    skew(23.411, 0.174, 0.04, 0.47)
    stripe(23.506, 0.296, 45, 0.092, 0.36)
    spark(23.576, 0.033, 81, -0.17, 0.126, 0.461, 0, 0.371)
    stripe(24.502, 0.409, 40, 0.091, -0.55)
    key(24.527, 68, 0.072, 0.776, "bell", 0.216, 0.142, 0.378, 0.362, 0.162)
    # Equalizer: ratchet across the bar and a pair of clipped rail contacts.
    skew(25.481, 0.331, 0.091, 0.81)
    hinge(25.524, 0.092, 0.337, 0.967, 0.16, 0.143)
    diecast(26.006, 1, 0.976, 0.14, -0.31)
    skew(26.202, 0.27, 0.074, -0.63)
    diecast(26.512, 2, 1.093, 0.131, 0.319)
    skew(26.691, 0.283, 0.075, 0.49)
    mass(27.049, 0.083, 45, -0.18, 0.167, 0.48, 0.31)
    hinge(27.423, 0.097, -0.089, 0.871, 0.176)
    # Panel latches, then larger resonating bodies.
    for i, p in enumerate([27.52, 28.003, 28.414, 28.751, 29.239]):
        side = (-1) ** i
        hinge(p, 0.126, side * 0.42, 0.874 - i * 0.033, 0.219)
        contact(p + 0.032, 0.069, "mag", 0.289 * side, 0.83, 0.221, 0.137)
        if i in (1, 3):
            spark(p + 0.018, 0.05, 73, 0.271 * side, 0.109, 0.33)
    diecast(29.496, 2, 0.849, 0.124, 0.021)
    material(32.938, 0.654, 0.113, -0.54, 0.78, 0.89, 0.793, 0.59)
    spark(33.004, 0.064, 85, -0.151, 0.155, 0.533, 0, 0.315)
    hinge(33.011, 0.101, 0.014, 1.04, 0.184)
    spark(37.228, 0.047, 85, -0.21, 0.145, 0.51)
    log("Detail synchronized")


def pre():
    # Transient reflections: tiny hard walls around the switches, larger spaces on wides.
    for key, width in [
        ("pad", 1.312),
        ("key", 1.24),
        ("button", 1.116),
        ("air", 1.073),
        ("drum", 1.143),
        ("arp", 1.19),
    ]:
        x = buses[key]
        x[:] = widen(x, width)
    b = buses["button"]
    coarse = spectral(b, (921, 9710), "bandpass")
    b[:] += (
        stereo(shift(coarse, 0.0124), -0.76) * 0.079
        + stereo(shift(coarse[:, ::-1], 0.0181), 0.79) * 0.069
    )
    b[:] -= spectral(b, 7360, "highpass") * 0.093
    air = buses["air"]
    air[:] -= spectral(air, 4180, "highpass") * 0.126
    # Less full-spectrum air at successive punctuation points.
    for a, b0, c, d, w in [
        (1.31, 1.393, 1.58, 1.74, 0.874),
        (2.19, 2.335, 2.53, 2.697, 0.88),
        (3.19, 3.343, 3.451, 3.481, 0.9),
        (6.92, 7.201, 8.334, 8.694, 0.91),
        (9.0, 9.387, 11.38, 11.51, 0.91),
        (11.56, 11.68, 12.346, 12.56, 0.87),
        (14.87, 15.079, 15.517, 15.62, 0.85),
        (18.52, 18.787, 18.924, 18.98, 0.76),
        (33.66, 33.995, 34.425, 34.491, 0.83),
        (34.531, 34.641, 36.045, 36.215, 0.88),
        (37.61, 37.712, 37.878, 37.992, 0.78),
    ]:
        mute("air", a, b0, c, d, w)
    # Let the resonant plate, not the hiss, carry the edge as it crosses the title.
    mute("air", 16.937, 17.396, 17.712, 17.909, 0.57)
    mute("air", 17.556, 17.74, 18.134, 18.361, 0.25)
    mute("air", 34.472, 34.559, 34.817, 34.964, 0.57)
    mute("air", 35.271, 35.414, 35.707, 35.879, 0.39)
    mute("air", 37.544, 37.732, 37.879, 37.945, 0.86)
    mute("air", 0.0, 0.101, 0.736, 0.844, 0.89)
    mute("button", 0.681, 0.777, 0.843, 0.886, 0.78)
    # Reduce uniform spinning layer while retaining coloured glass and low brass.
    mute("fx", 1.551, 1.61, 2.295, 2.42, 0.847)
    mute("fx", 6.846, 7.04, 8.531, 8.736, 0.81)
    mute("fx", 12.762, 13.255, 15.446, 15.692, 0.796)
    mute("fx", 35.982, 36.226, 36.797, 37.146, 0.893)
    # Slim the opening and closing fundamental under the key signature.
    mute("bass", 3.919, 4.004, 5.268, 5.753, 0.87)
    mute("bass", 37.919, 38.009, 39.433, 39.783, 0.816)
    # Add rear reflections at muted cuts without a repeating delay effect.
    x = buses["pad"]
    z = spectral(x, (490, 7800), "bandpass")
    x[:] += stereo(shift(z, 0.0187), 0.84) * 0.094 + stereo(shift(z[:, ::-1], 0.0275), -0.84) * 0.085
    log("Material trims complete")


def final(x, path, goal):
    # Keep the kick and bass placed in the centre. Open only the air in stereo.
    y = spectral(x, 312, "highpass")
    x += 0.126 * (y - y.mean(axis=1)[:, None])
    x *= db(
        ev(
            target,
            0,
            0.25,
            0.86,
            0.11,
            1.0,
            -0.42,
            1.19,
            -0.1,
            2.48,
            -0.17,
            3.279,
            -0.16,
            4.113,
            -0.21,
            5.86,
            0.04,
            6.014,
            0.59,
            8.636,
            0.51,
            8.784,
            0.314,
            11.375,
            0.04,
            12.42,
            0.27,
            12.564,
            -0.24,
            15.48,
            -0.15,
            15.754,
            -0.1,
            18.937,
            0.05,
            19.036,
            -0.14,
            20.896,
            0.035,
            25.218,
            0.11,
            25.5,
            0.44,
            26.97,
            0.2,
            29.5,
            0.017,
            32.62,
            0.22,
            34.443,
            -0.231,
            34.654,
            0.313,
            37.538,
            0.013,
            38.0,
            -0.61,
            38.891,
            -0.43,
            39.751,
            -0.137,
            42.0,
            0.48,
        )
    )[:, None]
    return dsp.master(x, path, -13.49)


def render():
    load()
    cuts()
    pre()
    black.master = final
    os.environ["MASTER"] = os.environ.get("MASTER", "mix.wav")
    black.mixblack()


if __name__ == "__main__":
    render()
