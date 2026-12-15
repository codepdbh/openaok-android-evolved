"""Inventory recognizable game media without extracting, opening or modifying it."""

import argparse
import json
import os
from pathlib import Path
import re
import stat

MEDIA = {".dat", ".drs", ".cab", ".iso", ".bin", ".cue", ".cpn", ".cpx", ".scn", ".scx"}
EXCLUDED = {"upstream", ".git", ".deps", "assets", "dist"}


def linked(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0)
                                    & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def inventory(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Inventory root must be a directory")
    candidates, media, prepared = [], [], []
    for directory, dirs, files in os.walk(root, followlinks=False):
        current = Path(directory)
        dirs[:] = sorted(name for name in dirs
                         if name.casefold() not in EXCLUDED and not linked(current / name))
        relative = current.relative_to(root).as_posix()
        normalized = re.sub(r"[^a-z0-9]+", " ", current.name.casefold()).strip()
        if normalized in {"aoe2", "aok", "aoc", "game", "original game 1999", "original game 2000",
                          "the conquerors", "age of empires 2"}:
            candidates.append(relative)
        present = {name.casefold(): name for name in files if not linked(current / name)}
        if {"manifest.txt", "version.txt"} <= present.keys():
            version_path = current / present["version.txt"]
            if version_path.stat().st_size <= 64:
                version = version_path.read_text(encoding="ascii", errors="replace").strip()
                prepared.append({"folder": relative, "version": int(version) if version.isdecimal() else None})
        for name in sorted(present.values(), key=str.casefold):
            file = current / name
            if file.suffix.casefold() in MEDIA:
                media.append({"path": file.relative_to(root).as_posix(), "bytes": file.stat().st_size})
    return {"candidate_folders": candidates, "prepared_data_markers": prepared, "media_files": media}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps(inventory(args.root), ensure_ascii=True, indent=2))
