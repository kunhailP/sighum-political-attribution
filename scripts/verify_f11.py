#!/usr/bin/env python3
"""Verify the F.11 research files on a clean clone with Python 3.10+."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def check_manifest(name):
    paths = set()
    for row in (ROOT / name).read_text(encoding="utf-8").splitlines():
        expected, rel = row.split(maxsplit=1)
        path = (ROOT / rel).resolve()
        if not path.is_relative_to(ROOT) or path in paths:
            raise ValueError(f"Unexpected entry in {name} for {rel}")
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Missing or changed file {rel}")
        paths.add(path)
    print(f"Verified {len(paths)} files in {name}.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="Check the F.11 PDF with PyMuPDF.")
    parser.add_argument("--source", action="store_true",
                        help="Also check the separately held local sources with Beautiful Soup.")
    args = parser.parse_args()
    if sys.version_info < (3, 10) or not __debug__:
        parser.error("Use Python 3.10 or later without optimization.")
    for name in ("SHA256SUMS", "SHA256SUMS-F11"):
        check_manifest(name)
    if args.source and not (ROOT / "private/sources").is_dir():
        parser.error("Restore private/sources first or omit --source to replay public results.")
    for name, options in (
        ("check_f6.py", ["--source"] if args.source else []),
        ("check_f11.py", ["--pdf"] if args.pdf else []),
    ):
        subprocess.run([sys.executable, "-B", str(ROOT / name), *options], cwd=ROOT, check=True)
    print("F.11 checks passed.")


if __name__ == "__main__":
    main()
