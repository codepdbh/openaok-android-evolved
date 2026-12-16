"""A folder of prepared game data (build/OpenAoK-data, build/OpenAoC-data) and
the manifest.txt that lists its files for the Android app to check."""

from pathlib import Path
import zlib


def update_manifest(folder, paths, drop=""):
    """Lists `paths`, relative to `folder`, as they are now; the lines of
    everything under `drop`, a folder in it, go first."""
    manifest = Path(folder) / "manifest.txt"
    lines = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        name = line.split(" ", 2)[2]
        if not (drop and name.startswith(drop + "/")):
            lines[name] = line
    for name in paths:
        data = (Path(folder) / name).read_bytes()
        lines[name] = f"{zlib.crc32(data):08x} {len(data)} {name}"
    manifest.write_text("\n".join(lines[name] for name in sorted(lines)) + "\n", encoding="utf-8", newline="\n")
