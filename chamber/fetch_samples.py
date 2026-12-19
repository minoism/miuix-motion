"""Fetch a pinned, checksummed subset of VSCO 2 Community Edition."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.parse import quote
from urllib.request import urlopen

REVISION = "440300901dfe9275fd84e0b7763af1f8443ae62e"
BASE = f"https://raw.githubusercontent.com/sgossner/VSCO-2-CE/{REVISION}/"
MANIFEST = json.loads(Path(__file__).with_name("samples.json").read_text(encoding="utf-8"))
RAW = Path("raw")


def matches(data, row):
    return len(data) == row["bytes"] and sha256(data).hexdigest() == row["sha256"]


def target(row):
    return RAW / Path(row["path"]).name


def valid(row):
    f = target(row)
    return f.is_file() and matches(f.read_bytes(), row)


def verify_all(rows=MANIFEST):
    bad = [target(row).name for row in rows if not valid(row)]
    if bad:
        raise SystemExit(
            f"Missing or corrupt samples ({len(bad)}): {', '.join(bad[:5])}. "
            "Run python fetch_samples.py from chamber/."
        )


def download(row):
    url = BASE + quote(row["path"], safe="/")
    for attempt in range(4):
        try:
            with urlopen(url, timeout=30) as stream:
                data = stream.read(row["bytes"] + 1)
            if not matches(data, row):
                raise ValueError(f"Incorrect size or SHA-256 for {url}")
            return data
        except (OSError, ValueError) as exc:
            if attempt == 3:
                raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc
            sleep(2**attempt)


def fetch(row):
    if valid(row):
        return
    data = download(row)
    output = target(row)
    with NamedTemporaryFile(dir=RAW, delete=False) as tmp:
        temporary = Path(tmp.name)
        tmp.write(data)
    try:
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(output, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--current", action="store_true", help="Only fetch the current edit's percussion."
    )
    parser.add_argument(
        "--verify-only", action="store_true", help="Check local files without network access."
    )
    args = parser.parse_args()
    rows = [row for row in MANIFEST if not args.current or row["current"]]
    if not args.verify_only:
        RAW.mkdir(exist_ok=True)
        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(fetch, rows))
    verify_all(rows)
    print(f"Verified {len(rows)} samples.")


if __name__ == "__main__":
    main()
