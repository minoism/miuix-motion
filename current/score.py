"""Build the release mix, or reconstruct the more percussive On Beat edit."""

import argparse
from pathlib import Path
import subprocess
import sys

import numpy as np
import soundfile as sf
import rise as r


def assemble(archive=False):
    r.perc()
    r.groove()
    r.cloud()
    r.running()
    r.rng = np.random.default_rng(3098)
    r.hooks()
    if archive:
        r.arc()
        for name, x in r.tracks.items():
            ext = (
                ".b.wav"
                if name in ("vox", "arc", "air", "contact", "room", "space", "echo")
                else ".mix.wav"
            )
            sf.write(name + ext, x, r.S, subtype="FLOAT")
        subprocess.run([sys.executable, "accents.py"], check=True)
        subprocess.run([sys.executable, "onbeat.py", "OnBeat.wav"], check=True)
        return
    from motion import mix

    mix("Motion.wav")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--on-beat", action="store_true")
    args = parser.parse_args()
    if not Path("button.wav").is_file():
        parser.error("First run render_core.py and export_foley.py from sound/.")
    assemble(args.on_beat)
