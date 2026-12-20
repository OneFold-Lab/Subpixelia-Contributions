#!/usr/bin/env python3
"""Checks everything that this repository keeps: tools/check_store.py [folder]

Each contribution has to pass tools/collect_contributions.py and lie where that would put it. Each trained network has to
fit its checksum and to have a page with its origin. Nothing is run or unpacked.
"""

import hashlib
import pathlib
import sys

import collect_contributions as collect

LARGEST = 16 << 20


def problems(root):
    for kind in sorted(collect.KIND):
        for path in sorted((root / kind).rglob("*")):
            name = path.relative_to(root)
            if path.is_dir() and not path.is_symlink():
                yield f"{name}: folders are not expected here"
                continue
            try:
                collect.need(path.is_file() and not path.is_symlink(), "it is not a file")
                collect.need(path.stat().st_size <= LARGEST, "it is too large")
                whole, text = collect.read(path.read_text(encoding="utf-8"))
                collect.need(path.read_text(encoding="utf-8") == text, "there is something around the result")
                collect.need(name.as_posix() == f"{whole['kind']}/{whole['number']}.json", f"it belongs to {whole['kind']}/{whole['number']}.json")
            except UnicodeDecodeError:
                yield f"{name}: this is not a text file"
            except collect.Refused as problem:
                yield f"{name}: {problem}"
    for folder in sorted(path for path in (root / "trained").glob("*") if path.is_dir()):
        name = folder.relative_to(root)
        networks = sorted(folder.glob("*.net8"))
        if not networks:
            yield f"{name}: there is no network"
        if not (folder / "README.md").is_file():
            yield f"{name}: the page with origin and measurements is missing"
        for network in networks:
            listed = folder / f"{network.name}.sha256"
            expected = f"{hashlib.sha256(network.read_bytes()).hexdigest()}  {network.name}"
            if not listed.is_file() or listed.read_text(encoding="utf-8").strip() != expected:
                yield f"{network.relative_to(root)}: the checksum is missing or wrong"


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
    found = list(problems(root))
    print("\n".join(found) or "Everything is as it should be.")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
