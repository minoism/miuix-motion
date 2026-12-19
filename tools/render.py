"""Render one or all scenes, then mux using FFmpeg. No network access."""

import argparse
import gzip
import hashlib
import os
from pathlib import Path
from subprocess import Popen, run, check_output
import shutil

from timing import timeline, SHOTS, FPS

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)


def materialize():
    for line in Path("media/atlas.sha256").read_text().splitlines():
        sha, name = line.split()
        target = Path(name)
        if target.exists():
            continue
        temp = target.with_suffix(".part")
        with gzip.open(name + ".gz", "rb") as src, temp.open("wb") as out:
            shutil.copyfileobj(src, out)
        if hashlib.sha256(temp.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Invalid atlas {name}")
        temp.replace(target)


def check(path, frames):
    n = check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            str(path),
        ]
    )
    if int(n.strip()) != frames:
        raise ValueError(f"{path}: expected {frames} frames, found {n!r}")


def render(name, width, folder, draft):
    cuts = [entry for entry in timeline() if entry[0] == name]
    total = sum(len(entry[2]) for entry in cuts)
    target = folder / (name + ".mp4")
    temp = target.with_suffix(".part.mp4")
    height = width * 9 // 16
    encoder = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-video_size",
        f"{width}x{height}",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-preset",
        "veryfast",
        "-threads",
        "8",
        "-crf",
        "17" if draft else "13.5",
        "-g",
        "120",
        "-bf",
        "3",
        "-video_track_timescale",
        "60000",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    print("Rendering", name, total, "frames", flush=True)
    ff = Popen(encoder, stdin=-1)
    try:
        for _, samples, times, start, stop in cuts:
            rate = (stop - start) * FPS / len(times)
            shutter = min(0.65, 0.43 * rate)
            env = dict(os.environ)
            env.pop("WIDE", None)
            env.pop("EXTRA", None)
            env.update(
                TILE="2320000",
                TMIN=str(start),
                TMAX=str(stop - 0.0001),
                SHUTTER=str(shutter),
                GRAIN=".0038" if name in ("symbol", "assembly", "device", "player") else ".0055",
            )
            if name in ("player", "assembly", "device"):
                env["EXTRA"] = "media/app.bin"
            spp = max(2, samples // 5) if draft else samples
            cmd = ["./film", name, str(width), str(spp)] + [f"{val:.9f}" for val in times]
            run(cmd, env=env, stdout=ff.stdin, check=True)
    finally:
        ff.stdin.close()
        result = ff.wait()
    if result:
        raise RuntimeError(f"Encoder exited with status {result}")
    check(temp, total)
    temp.replace(target)


def mux(folder, wav, out):
    manifest = folder / "edit.ffconcat"
    manifest.write_text("ffconcat version 1.0\n" + "".join(f"file '{name}.mp4'\n" for name in SHOTS))
    args = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "1", "-i", str(manifest)]
    if wav:
        args += [
            "-i",
            wav,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-ac",
            "2",
        ]
    else:
        args += ["-map", "0:v:0", "-an"]
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = out.with_suffix(".part.mp4")
    args += [
        "-map_metadata",
        "-1",
        "-c:v",
        "copy",
        "-video_track_timescale",
        "60000",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=Miuix | Motion",
        "-metadata",
        "comment=Miuix project film. Credits and sample sources in github.com/minoism/miuix-motion",
        str(temp),
    ]
    run(args, check=True)
    check(temp, 42 * FPS)
    temp.replace(out)
    print("Wrote", out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", action="store_true", help="640x360 low sample count")
    parser.add_argument(
        "--scene", choices=SHOTS, action="append", help="render only this part, repeatable"
    )
    parser.add_argument("--mux-only", action="store_true")
    parser.add_argument("--audio", type=str, help="42-second stereo soundtrack")
    parser.add_argument("--output", type=Path, help="output file relative to the project root")
    args = parser.parse_args()
    folder = Path("build/draft" if args.draft else "build/1080p")
    folder.mkdir(parents=True, exist_ok=True)
    if not args.mux_only:
        materialize()
        run(["bash", "tools/build.sh"], check=True)
        for name in args.scene or SHOTS:
            render(name, 640 if args.draft else 1920, folder, args.draft)
    if not args.scene:
        mux(folder, args.audio, args.output or folder / "Miuix.mp4")


if __name__ == "__main__":
    main()
