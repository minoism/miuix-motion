from rise import *
from pathlib import Path

t = w(42)
u = t[:, None]


def fx(x, *fxs):
    return np.ascontiguousarray(
        pd.Pedalboard(list(fxs))(np.ascontiguousarray(x.T, dtype="float32"), S).T
    )


def verb(x, size=0.52, damp=0.51, predelay=0.012):
    return fx(
        shift(x, predelay),
        pd.Reverb(room_size=size, damping=damp, wet_level=1, dry_level=0, width=1, freeze_mode=0),
    )


def echo(x):
    k = bp(x, 490, 5700)
    return (
        shift(k, 0.375) * [0.94, 0.53]
        + shift(k, 0.75) * [0.28, 0.56]
        + shift(k, 1.125) * [0.29, 0.17]
        + shift(k, 0.1875) * [0.073, 0.32]
        + shift(k, 1.5) * [0.093, 0.18]
    )


def lim(x, peak=0.858):
    a = sg.resample_poly(x, 2, 1, axis=0)
    high = np.max(abs(a.reshape(-1, 4)), axis=1)
    yy = maximum_filter1d(high, 661, origin=-130)
    cv = np.minimum(1.0, peak / np.maximum(yy, 1.0e-6))
    step = 16
    g = cv.reshape(-1, step).min(axis=1)
    k = math.exp(-step / (0.055 * S))
    for i in range(1, len(g)):
        g[i] = min(g[i], 1 + (g[i - 1] - 1) * k)
    gain = uniform_filter1d(np.repeat(g, step), 185)
    print("limit", 20 * np.log10(np.percentile(gain, [0.1, 1, 10, 50])))
    return x * gain[:, None]


def load():
    for n in tracks:
        for ext in [".b.wav", ".mix.wav"]:
            if os.path.isfile(n + ext):
                tracks[n][:] = read(n + ext)
                break
    for n in "body snap rake weight tone ring space echo room".split():
        y = read(n + ".cue.wav")
        if n in ["space", "echo", "room"]:
            tracks[n] += y
        else:
            tracks[n] = y
    log("loaded")


def mix(path):
    k = tracks
    m = np.load("masks.npy")
    gate = m[:, 0, None]
    roomgate = m[:, 1, None]
    frac = u % 0.5
    throb = (1 - smooth((frac - 0.034) / 0.206)) * smooth((38.23 - u) / 0.242)
    throb += smooth((frac - 0.484) / 0.016) * smooth((37.97 - u) / 0.011)
    kick = k["kick"] * 0.779
    kick[38 * S : 38 * S + S // 2] = kick[S : S + S // 2] * 1.129
    sub = k["sub"] * (1 - 0.91 * throb) * 0.835
    bass = k["bass"] * (1 - 0.68 * throb) * 0.798
    bass += hp(np.tanh(3.65 * bass), 441) * 0.148
    d = k["drum"] * 1.17 + k["live"] * 0.794 + k["hat"] * 0.704
    d = fx(d, pd.Compressor(threshold_db=-12.0, ratio=2.5, attack_ms=9.0, release_ms=73.0))
    group = kick + sub + bass * (0.58 + 0.42 * gate) + d * (0.27 + 0.73 * gate)
    group = 1.27 * np.tanh(group / 1.24)
    keys = wid(k["core"] * 0.926 + k["wash"] * 0.953 + k["color"] * 0.944, 1.29) * (
        1 - 0.548 * throb
    ) + k["lead"] * 0.748 * (1 - 0.25 * throb)
    keys = fx(
        keys,
        pd.HighShelfFilter(cutoff_frequency_hz=4600, gain_db=1.28),
        pd.PeakFilter(cutoff_frequency_hz=372, gain_db=-1.6, q=0.82),
    )
    keys *= 0.26 + 0.74 * gate
    vox = k["vox"]
    vox = fx(
        vox,
        pd.PeakFilter(cutoff_frequency_hz=1020, gain_db=-2.7, q=0.75),
        pd.PeakFilter(cutoff_frequency_hz=3510, gain_db=-2.3, q=0.89),
        pd.Compressor(threshold_db=-18, ratio=3, attack_ms=4, release_ms=68),
    )
    chorused = fx(
        vox, pd.Chorus(rate_hz=0.306, depth=0.151, centre_delay_ms=16.5, feedback=0.025, mix=0.56)
    )
    vox = vox * 0.716 + chorused * 0.41
    # delays limited to the clean part of the spectrum
    e = echo(k["echo"])
    s = bp(verb(k["space"] + 0.34 * e, 0.74, 0.47, 0.032), 280, 8450)
    r = bp(verb(k["room"], 0.35, 0.64, 0.009), 240, 10400)
    wet = (e * 0.428 + s * 0.258 + r * 0.181) * (1 - 0.45 * throb) * roomgate
    fxsum = k["arc"] * 0.669 + k["air"] * 0.479 + k["contact"] * 0.824
    melody = vox * (1 - 0.29 * throb) * 0.699 * gate
    lock = (
        k["weight"] * 0.753
        + k["body"] * 0.832
        + k["snap"] * 0.833
        + k["tone"] * 1.018
        + k["ring"] * 0.706
        + k["rake"] * 0.712
    )
    lock = 1.22 * np.tanh(lock / 1.16)
    from contour import pov

    x = pov(k, group, keys, wet, fxsum, melody, lock, gate, throb)
    for n, z in [
        ("beat", group),
        ("kick", kick),
        ("sub", sub),
        ("d", d),
        ("bass", bass),
        ("keys", keys),
        ("fx", fxsum),
        ("vox", melody),
        ("wet", wet),
        ("cues", lock),
        ("all", x),
    ]:
        print(n, np.round(20 * np.log10([rms(i) for i in np.split(z, 6)]), 1))
    x = fx(
        x,
        pd.HighpassFilter(cutoff_frequency_hz=23),
        pd.PeakFilter(cutoff_frequency_hz=309, gain_db=-0.63, q=0.92),
        pd.HighShelfFilter(cutoff_frequency_hz=4700, gain_db=1.45),
        pd.LowShelfFilter(cutoff_frequency_hz=81, gain_db=-0.77),
    )
    x += 0.119 * (x - x.mean(1, keepdims=True))
    lf = lp(x, 166)
    x -= 0.86 * (lf - lf.mean(1, keepdims=True))
    x *= smooth(u / 0.002) * smooth((42 - u) / 0.76)
    meter = pyln.Meter(S)
    init = meter.integrated_loudness(x)
    print("init", init)
    x *= db(-11.81 - init + 0.65)
    x = 1.22 * np.tanh(x / 1.22)
    x = lim(x, 0.825)
    print(
        "master",
        meter.integrated_loudness(x),
        "TP",
        20 * np.log10(abs(sg.resample_poly(x, 4, 1, axis=0)).max()),
    )
    print("2s", np.round(20 * np.log10([rms(i) for i in np.split(x, 21)]), 2))
    sf.write(path, x, S, subtype="PCM_24")
    log("printed")


if __name__ == "__main__":
    load()
    mix(sys.argv[1])
