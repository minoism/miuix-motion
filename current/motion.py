"""Main soundtrack: continuous pulse at 120 BPM, five vocal entries, one release."""

from rise import *
from onbeat import echo, fx, lim, verb

u = w(42)[:, None]


def mechanical():
    # Short mechanical movements. Let the room and the beat carry the rest.
    click = read("button.wav")
    for old, position, duration, level in [
        (0.977, 0.993, 0.183, 0.83),
        (6.092, 5.559, 0.414, 0.32),
        (6.655, 6.236, 0.106, 0.41),
        (7.192, 6.971, 0.493, 0.21),
        (18.987, 18.986, 0.086, 0.71),
        (20.044, 19.985, 0.106, 0.375),
        (20.939, 20.977, 0.095, 0.23),
        (27.987, 27.975, 0.106, 0.228),
        (29.491, 28.992, 0.107, 0.335),
    ]:
        x = click[round(old * S) : round((old + duration) * S)]
        put("contact", position, env(hp(x, 192), 0.001, 0.018), level, 0, 0.051, 0, 0.09)


def mix(path):
    mechanical()
    k = tracks
    # A single side chain keys off the continuous kick. No mid-phrase gates.
    beat = u % 0.5
    sc = ((1 - smooth((beat - 0.036) / 0.185)) + smooth((beat - 0.488) / 0.012)) * smooth(
        (38.3 - u) / 0.24
    )
    drum = k["drum"] * 1.15 + k["live"] * 0.679 + k["hat"] * 0.671
    drum = fx(drum, pd.Compressor(threshold_db=-12, ratio=2.3, attack_ms=11, release_ms=72))
    kick = k["kick"].copy()
    kick[38 * S : 38 * S + S // 2] = kick[S : S + S // 2]
    # A phrase starts every sixteen beats. Emphasise the kick itself.
    for p in [1, 3, 11, 19, 27, 35, 38]:
        kick[S * p : S * p + S // 2] *= 1.21
    kick = kick * 0.80 + hp(np.tanh(2.9 * kick), 260) * 0.23
    sub = k["sub"] * (1 - 0.869 * sc) * 0.833
    bass = k["bass"] * (1 - 0.633 * sc) * 0.752
    bass += hp(np.tanh(3.2 * bass), 454) * ctrl(
        u, 0, 0.126, 15, 0.143, 19, 0.165, 26, 0.206, 32, 0.182, 38, 0.172
    )
    rhythm = 1.31 * np.tanh((kick + sub + bass + drum) / 1.28)
    # Widen the refraction on screen into the full chorus.
    lead = k["lead"] * 0.631 * (1 - 0.208 * sc)
    keys = (
        wid(0.949 * k["core"] + 0.927 * k["wash"] + 0.918 * k["color"], 1.27) * (1 - 0.487 * sc) + lead
    )
    keys = fx(
        keys,
        pd.HighShelfFilter(cutoff_frequency_hz=4600, gain_db=1.16),
        pd.PeakFilter(cutoff_frequency_hz=376, gain_db=-1.73, q=0.81),
    )
    vox = fx(
        k["vox"],
        pd.PeakFilter(cutoff_frequency_hz=1020, gain_db=-2.7, q=0.75),
        pd.PeakFilter(cutoff_frequency_hz=3510, gain_db=-2.3, q=0.89),
        pd.Compressor(threshold_db=-18, ratio=3, attack_ms=4, release_ms=68),
    )
    colour = fx(
        vox, pd.Chorus(rate_hz=0.306, depth=0.151, centre_delay_ms=16.5, feedback=0.025, mix=0.56)
    )
    melody = (vox * 0.716 + colour * 0.41) * (1 - 0.25 * sc) * 0.638
    e = echo(k["echo"])
    s = bp(verb(k["space"] + 0.34 * e, 0.73, 0.47, 0.032), 290, 8090)
    r = bp(verb(k["room"], 0.35, 0.64, 0.009), 260, 10200)
    wet = (
        e * 0.479
        + s
        * ctrl(
            u, 0, 0.302, 9, 0.289, 18, 0.261, 24, 0.253, 35, 0.248, 37.89, 0.232, 38.3, 0.414, 41, 0.443
        )
        + r * 0.186
    ) * (1 - 0.39 * sc)
    song = keys + melody + wet
    width = ctrl(
        u,
        0,
        0.60,
        2.94,
        0.78,
        3.1,
        0.936,
        11,
        1.013,
        16,
        0.99,
        18.76,
        0.712,
        19.086,
        1.15,
        26.6,
        1.069,
        27,
        1.156,
        33,
        1.19,
        37.92,
        0.886,
        38.27,
        1.24,
    )
    song = wid(song, width)
    openness = ctrl(
        u,
        0,
        0.4,
        1,
        0.68,
        3,
        0.773,
        8.42,
        0.80,
        8.51,
        0.905,
        15,
        0.951,
        17,
        0.94,
        18.84,
        0.53,
        19.005,
        1.025,
        25,
        1,
        38,
        1,
    )
    song += (lp(song, 1320) - song) * (1 - openness)
    x = (
        rhythm
        * ctrl(u, 0, 0.946, 10, 0.977, 18.992, 0.983, 19.01, 1.041, 27, 1.071, 37, 1.092, 38, 1.135)
        + song
        + k["contact"]
    )
    x = fx(
        x,
        pd.HighpassFilter(cutoff_frequency_hz=23),
        pd.PeakFilter(cutoff_frequency_hz=309, gain_db=-0.63, q=0.92),
        pd.HighShelfFilter(cutoff_frequency_hz=4700, gain_db=1.72),
        pd.LowShelfFilter(cutoff_frequency_hz=81, gain_db=-0.71),
    )
    x = wid(x, 1.11)
    lf = lp(x, 166)
    x -= 0.86 * (lf - lf.mean(1, keepdims=True))
    x *= smooth(u / 0.002) * smooth((42 - u) / 0.76)
    meter = pyln.Meter(S)
    x *= db(-11.67 - meter.integrated_loudness(x) + 0.65)
    x = lim(1.26 * np.tanh(x / 1.26), 0.826)
    print(
        "Integrated LUFS",
        meter.integrated_loudness(x),
        "peak dBTP",
        20 * np.log10(abs(sg.resample_poly(x, 4, 1, axis=0)).max()),
    )
    sf.write(path, x, S, subtype="PCM_24")
