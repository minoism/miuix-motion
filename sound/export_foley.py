"""Export the isolated mechanical and air layers used by the current score."""

from pathlib import Path

import numpy as np
import soundfile as sf

import polish as a


def export(directory=Path("../current")):
    if not Path("score.stems.npz").is_file():
        raise SystemExit("Run python render_core.py in sound/ before exporting.")
    a.load()
    a.cuts()
    a.pre()
    directory.mkdir(parents=True, exist_ok=True)
    for key in ("button", "air"):
        samples = a.buses[key][: 42 * 48000]
        if samples.shape != (2016000, 2) or not np.isfinite(samples).all():
            raise ValueError(f"Invalid audio in {key}")
        output = directory / f"{key}.wav"
        sf.write(output, samples, 48000, subtype="FLOAT")
        print(output)


if __name__ == "__main__":
    export()
