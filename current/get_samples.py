"""Read selected one-shots from the publisher's original ZIPs; cache only those used."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

BASE = "https://cdn.mos.musicradar.com/"
SOURCES = {
    "drum": BASE + "sampleradar/sampleradar-retro-drum-loops-florian-gouello.zip",
    "breakbeat-125bpm": BASE + "audio/samples/musicradar-breakbeat-125bpm.zip",
    "vocal-adlib-samples": BASE + "audio/samples/musicradar-vocal-adlib-samples.zip",
}
MANIFEST = json.loads(Path(__file__).with_name("samples.json").read_text(encoding="utf-8"))


def path_for(row):
    return Path("samples", row["pack"], Path(row["name"]).name)


def verified(row):
    dest = path_for(row)
    return dest.is_file() and hashlib.sha256(dest.read_bytes()).hexdigest() == row["sha256"]


def unpack(archive, rows):
    with ZipFile(archive) as pack:
        for item in rows:
            for member in pack.infolist():
                if Path(member.filename).name != item["name"] or member.file_size > 40 * 1024**2:
                    continue
                content = pack.read(member)
                if hashlib.sha256(content).hexdigest() == item["sha256"]:
                    dest = path_for(item)
                    dest.parent.mkdir(exist_ok=True, parents=True)
                    dest.write_bytes(content)
                    break
            else:
                raise ValueError("Original WAV missing or changed: " + item["name"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--packs", default="packs", type=Path, help="folder of original downloads")
    args = parser.parse_args()
    for name, url in SOURCES.items():
        todo = [x for x in MANIFEST if x["pack"] == name and not verified(x)]
        if not todo:
            continue
        if args.verify_only:
            raise SystemExit(f"{name}: {len(todo)} samples missing or changed")
        src = args.packs / Path(url).name
        if src.is_file():
            unpack(src, todo)
        else:
            print("Getting", url, flush=True)
            with tempfile.TemporaryFile() as archive:
                with urlopen(url, timeout=120) as response:
                    shutil.copyfileobj(response, archive)
                archive.seek(0)
                unpack(archive, todo)
    print("Verified", len(MANIFEST), "samples")


if __name__ == "__main__":
    main()
