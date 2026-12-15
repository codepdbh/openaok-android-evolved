"""Turn a prepared OpenAoK v3 data folder into the v4 folder the Android app reads.

The regular route (upstream/android/package.py) prepares v4 from the CD's
EMPIRES2.CAB, EMPIRES2.DAT, LANGUAGE.DLL and EMPIRES2.EXE. This one serves a
copy that only has the v3 package left (game/ of an OpenAoK distribution).

    python tools/evolved/migrate_game_data.py [--source game] [--out build/OpenAoK-data]

The source is never modified. What v4 adds, and where it comes from here:

  rules.json  obstruction       interface.json, which v3 already read from the dat
  shadows.json                  recomputed from graphics.drs by upstream's extractor
  rules.json  can_be_built_on   by unit name: stumps and rubble (INFERRED)
  rules.json  hawk graphics     846 and 1595, named in upstream's dump_dat.cpp (INFERRED)
  connections.json              empty, as upstream writes without the CD's DIRECTX
"""

import argparse
import json
from pathlib import Path
import shutil
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "upstream" / "tools" / "data"
DATA = "assets/extracted_data"
SOURCE_VERSION, TARGET_VERSION = 3, 4
FLY, SOLID = 10, 2
HAWK_GRAPHICS = {"846": "HAWKX_WN", "1595": "HAWKX_TN"}
TASK_FIELDS_V3 = 9


def crc32(path):
    value = 0
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            value = zlib.crc32(block, value)
    return value


def read_manifest(folder):
    """[(crc, size, relative path)], refusing paths that leave the folder."""
    rows = []
    for line in (folder / "manifest.txt").read_text(encoding="utf-8").splitlines():
        crc, size, name = line.split(" ", 2)
        if name.startswith("/") or ".." in name.split("/") or ":" in name or "\\" in name:
            raise ValueError(f"unsafe path in manifest: {name}")
        rows.append((int(crc, 16), int(size), name))
    return rows


def check_source(source):
    version = int((source / "version.txt").read_text().strip())
    if version != SOURCE_VERSION:
        raise ValueError(f"expected data version {SOURCE_VERSION}, found {version}")
    rows, damaged = read_manifest(source), []
    for crc, size, name in rows:
        path = source / name
        if not path.is_file() or path.stat().st_size != size or crc32(path) != crc:
            damaged.append(name)
    if damaged:
        raise ValueError("missing or damaged files:\n  " + "\n  ".join(damaged))
    return [name for _, _, name in rows]


def upgrade_rules(rules, interface, graphics):
    """Adds v4's fields to `rules` in place; returns counts for the report."""
    counts = {"obstruction_from_dat": 0, "obstruction_default": 0, "can_be_built_on": 0, "fly_tasks": 0}
    hawks = all(graphics.get(key, {}).get("name") == name for key, name in HAWK_GRAPHICS.items())
    for key, unit in rules["units"].items():
        known = interface["units"].get(key, {}).get("obstruction")
        unit["obstruction"] = SOLID if known is None else known
        counts["obstruction_default" if known is None else "obstruction_from_dat"] += 1
        name = unit["name"].upper()
        unit["can_be_built_on"] = int(name in ("STUMP", "STUMB") or name.startswith("RUBL"))
        counts["can_be_built_on"] += unit["can_be_built_on"]
        for task in unit["tasks"]:
            if len(task) != TASK_FIELDS_V3:
                raise ValueError(f"unit {key}: unexpected task format")
            if task[0] == FLY and name == "HAWKX" and hawks:
                task += [846, 1595]
                counts["fly_tasks"] += 1
            else:
                task += [-1, -1]
    return counts


def recompute_shadows(out):
    sys.path.insert(0, str(TOOLS))
    import extract_slp_shadows as extractor
    path = out / DATA / "shadows.json"
    before = json.loads(path.read_text(encoding="utf-8"))
    extractor.GRAPHICS_JSON = str(out / DATA / "graphics.json")
    extractor.SHADOW_MAP = str(path)
    sys.argv = ["extract_slp_shadows.py", str(out / "assets/original/Data/graphics.drs")]
    extractor.main()
    after = json.loads(path.read_text(encoding="utf-8"))
    lost = {key for key in before if after.get(key) != before[key]}
    if lost:
        raise ValueError(f"shadow map lost v3 entries: {sorted(lost)[:5]}")
    return len(after) - len(before)


def migrate(source, out):
    names = check_source(source)
    if out.resolve() == source.resolve():
        raise ValueError("the output must not be the source")
    if out.exists():
        if any(out.iterdir()) and not (out / "version.txt").is_file():
            raise ValueError(f"{out} is not a data folder; refusing to replace it")
        shutil.rmtree(out)
    for name in names:
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, out / name)
    (out / "build").mkdir(exist_ok=True)

    def load(name):
        return json.loads((out / DATA / name).read_text(encoding="utf-8"))

    rules = load("rules.json")
    report = upgrade_rules(rules, load("interface.json"), load("graphics.json"))
    (out / DATA / "rules.json").write_text(
        json.dumps(rules, separators=(",", ":"), sort_keys=True), encoding="utf-8", newline="\n")
    (out / DATA / "connections.json").write_text('{\n "tcp": ""\n}\n', encoding="utf-8", newline="\n")
    report["shadows_added"] = recompute_shadows(out)
    (out / "version.txt").write_text(f"{TARGET_VERSION}\n", encoding="utf-8", newline="\n")

    files = sorted(set(names) | {f"{DATA}/connections.json", "version.txt"})
    lines = [f"{crc32(out / name):08x} {(out / name).stat().st_size} {name}" for name in files]
    (out / "manifest.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    report["files"] = len(files)
    report["bytes"] = sum((out / name).stat().st_size for name in files)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=Path, default=ROOT / "game")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "OpenAoK-data")
    options = parser.parse_args()
    try:
        print(json.dumps(migrate(options.source, options.out), indent=2))
    except (OSError, ValueError) as error:
        sys.exit(f"error: {error}")
