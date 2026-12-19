import sys
import numpy as np, soundfile as sf
from scipy import signal as sg
from pyloudnorm import Meter

p = sys.argv[1] if len(sys.argv) > 1 else "mix.wav"
x, sr = sf.read(p)
assert x.shape == (42 * 48000, 2) and sr == 48000 and np.isfinite(x).all()
meter = Meter(sr)
db = lambda x: 20 * np.log10(np.maximum(x, 1e-8))
rms = lambda z: np.sqrt((z * z).mean())


def check(x):
    l = meter.integrated_loudness(x)
    c = np.corrcoef(x.T)[0, 1]
    pk = db(np.abs(sg.resample_poly(x, 4, 1, axis=0)).max())
    print(
        "LUFS %.2f  dBTP %.2f  LR corr %.3f  mono penalty %.2f dB"
        % (l, pk, c, db(rms(x.mean(axis=1)) / rms(x)))
    )


check(x)
print("Start", x[0], "End", x[-1], "RMS last 50 ms", db(rms(x[-2400:])))
y = sg.sosfilt(sg.butter(2, [1680, 12800], fs=sr, btype="bandpass", output="sos"), x, axis=0)
vec = np.sqrt(np.mean(y.reshape(-1, 48, 2) ** 2, axis=(1, 2)))
instants = [
    0.018,
    0.8,
    1.0,
    1.5,
    2.5,
    3.5,
    4.0,
    4.5,
    6.0,
    6.67,
    7.20,
    7.66,
    8.31,
    8.75,
    10.75,
    11.0,
    11.25,
    11.50,
    12.50,
    13.50,
    14.50,
    15.0,
    15.75,
    16.76,
    17.47,
    18.31,
    19.0,
    19.25,
    20.06,
    20.95,
    21.50,
    22.50,
    23.50,
    24.50,
    25.50,
    27.0,
    29.50,
    30.50,
    31.0,
    32.0,
    34.65,
    35.0,
    35.5,
    36.0,
    37.2,
    37.50,
    38.0,
    38.25,
    38.50,
]
for p0 in instants:
    i = round(p0 * 1000)
    l0 = vec[max(0, i - 27) : i + 35]
    center = max(0, i - 27) + np.argmax(l0)
    print(f"{p0:06.3f}  {db(np.max(l0)):6.1f}  {center - i:+3d} ms")
