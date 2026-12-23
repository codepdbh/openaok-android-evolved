"""Prepares Star Wars: Galactic Battlegrounds' data from an installed copy.

    python tools/evolved/prepare_swgb.py [--game "Star Wars Galactic Battlegrounds/Game"] [--fonts DIR]

Reads a folder with Galactic Battlegrounds installed (with Clone Campaigns
over it when there), and never changes it. Writes build/OpenSWGB-data, a
folder laid out as The Age of Kings' (build/OpenAoK-data): each archive of the
game and its expansion joined into one, in The Age of Kings' layout, and the
tables tools/data extracts from them. The fonts come from the first game's
data (--fonts, build/OpenAoK-data by default), as for The Conquerors.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

from add_language import language_of, mark_language
from game_art import add_art
from game_icon import add_icon
from prepare_conquerors import CD, TOOLS, VERSION, copy_tree, find, join_archives, need, read_archive

ROOT = Path(__file__).resolve().parents[2]

# Archives joined in order, the expansion's files in place of the game's.
ARCHIVES = {
    "graphics.drs": ["graphics.drs", "graphics_x1.drs"],
    "interfac.drs": ["interfac.drs", "interfac_x1.drs"],
    "terrain.drs": ["terrain.drs", "terrain_x1.drs"],
    "sounds.drs": ["sounds.drs", "sounds_x1.drs"],
    "gamedata.drs": ["gamedata.drs", "gamedata_x1.drs"],
}
LOOSE = ["blendomatic.dat", "BlkEdge.Dat", "TileEdge.Dat", "FilterMaps.dat", "LoQMaps.dat", "PatternMasks.dat",
         "STemplet.dat", "lightMaps.dat", "view_icm.dat"]
# Clone Campaigns' rules, else the first game's.
DATS = ["genie_x1.dat", "genie.dat"]
LANGUAGES = ["language.dll", "language_x1.dll"]
EDITION = "clones"
EXTRACTORS = [
    ["extract_tables.py"],
    ["extract_language.py", *LANGUAGES],
    ["extract_rules.py"],
    ["extract_terrain_data.py"],
    ["extract_interface_data.py"],
    ["extract_animation_data.py"],
    ["extract_slp_shadows.py", "graphics.drs"],
    ["extract_annexes.py"],
    ["generate_annex_overrides.py", "--write"],
    ["extract_building_art.py"],
    ["extract_blendmasks.py"],
    ["extract_ai.py"],
    ["extract_techtree.py"],
    ["extract_connections.py"],
]


def lay_out(game, fonts, out):
    original, cd = out / "assets" / "original", out / CD
    (original / "Data").mkdir(parents=True)
    data = need(game, "Data")
    for name, parts in ARCHIVES.items():
        paths = [need(data, parts[0])] + [p for p in (find(data, part) for part in parts[1:]) if p]
        count = join_archives(paths, original / "Data" / name)
        print(f"  {name}: {count} files from {len(paths)} archives")
    for name in LOOSE:
        path = find(data, name)
        if path:
            shutil.copyfile(path, original / "Data" / name)
    for name in ("Campaign", "History", "Taunt", "Scenario", "AI", "Random"):
        source = find(game, name)
        for path in sorted(source.iterdir()) if source else []:
            if path.is_file():
                (original / name).mkdir(exist_ok=True)
                shutil.copyfile(path, original / name / path.name)
    copy_tree(find(game, "Sound", "scenario"), original / "Sound" / "Scenario")
    copy_tree(find(game, "Sound", "terrain"), original / "Sound" / "terrain")
    copy_tree(find(game, "Sound", "stream"), cd / "GAME" / "SOUND" / "STREAM", upper=True)
    copy_tree(find(game, "Sound", "campaign"), cd / "GAME" / "SOUND" / "CAMPAIGN", upper=True)
    copy_tree(find(game, "Campaign", "Media"), cd / "GAME" / "CAMPAIGN" / "MEDIA", upper=True)
    movies = find(game, "Avi")
    for path in sorted(movies.iterdir()) if movies else []:
        if path.suffix.lower() == ".avi" and path.read_bytes()[:4] == b"RIFF":
            (cd / "GAME" / "AVI").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, cd / "GAME" / "AVI" / path.name.upper())
    copy_tree(fonts / CD / "SYSTEM", cd / "SYSTEM", upper=True)
    copy_tree(fonts / "fonts", out / "fonts")
    (out / "build").mkdir()


def extract(game, out, only=None):
    work = out / CD / "GAME" / "DATA"
    work.mkdir(parents=True, exist_ok=True)
    dat = next(p for p in (find(game, "Data", name) for name in DATS) if p)
    shutil.copyfile(dat, work / "EMPIRES2.DAT")
    (out / "assets" / "extracted_data").mkdir(exist_ok=True)
    (out / "assets" / "sprites" / "terrain").mkdir(parents=True, exist_ok=True)
    palette = read_archive(out / "assets/original/Data/interfac.drs")[1][b"anib"][50500]
    (out / "assets" / "original" / "interfac_extracted").mkdir(exist_ok=True)
    (out / "assets" / "original" / "interfac_extracted" / "50500.bina").write_bytes(palette)
    env = dict(os.environ, OPENAOK_DATA_ROOT=str(out), OPENAOK_EDITION=EDITION, PYTHONDONTWRITEBYTECODE="1")
    failed = []
    for name, *args in EXTRACTORS:
        if only and name not in only:
            continue
        print(f"  {name}")
        if args == LANGUAGES:
            args = [str(p) for p in (find(game, dll) for dll in LANGUAGES) if p]
        elif args == ["graphics.drs"]:
            args = [str(out / "assets/original/Data/graphics.drs")]
        result = subprocess.run([sys.executable, str(TOOLS / name), *args], env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        for line in result.stdout.splitlines():
            if "warning" in line or result.returncode:
                print("    " + line)
        if result.returncode:
            failed.append(name)
    return failed


def finish(fonts, out):
    tables = out / "assets" / "extracted_data"
    if not (tables / "hotkeys.json").is_file():
        shutil.copyfile(fonts / "assets/extracted_data/hotkeys.json", tables / "hotkeys.json")
    (out / "version.txt").write_text(f"{VERSION}\n", newline="\n")
    (out / "edition.txt").write_text(f"{EDITION}\n", newline="\n")
    lines = []
    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name != "manifest.txt"):
        crc = zlib.crc32(path.read_bytes())
        lines.append(f"{crc:08x} {path.stat().st_size} {path.relative_to(out).as_posix()}")
    (out / "manifest.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game", type=Path, default=ROOT / "Star Wars Galactic Battlegrounds" / "Game")
    parser.add_argument("--fonts", type=Path, default=ROOT / "build" / "OpenAoK-data")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "OpenSWGB-data")
    parser.add_argument("--only", nargs="*", help="run only these extractors, over a folder already laid out")
    options = parser.parse_args()
    target = options.out
    if options.only:
        failed = extract(options.game, target, set(options.only))
        sys.exit(f"error: {', '.join(failed)} failed" if failed else 0)
    partial = target.with_suffix(".partial")
    shutil.rmtree(partial, ignore_errors=True)
    partial.mkdir(parents=True)
    print(f"Preparing Star Wars: Galactic Battlegrounds from {options.game} ...")
    lay_out(options.game, options.fonts, partial)
    failed = extract(options.game, partial)
    count = finish(options.fonts, partial)
    try:
        add_icon(find(options.game, "battlegrounds_x1.exe") or need(options.game, "Battlegrounds.exe"), partial)
    except (OSError, ValueError) as error:
        print(f"  warning: no icon: {error}")
    try:
        add_art(partial)
    except (OSError, ValueError) as error:
        print(f"  warning: no picture of the menu: {error}")
    # Its DLLs' string tables are not always tagged with the language their
    # text is in: the language is written down only when both name the same.
    dlls = [need(options.game, name) for name in LANGUAGES]
    if len({language_of(dll) for dll in dlls}) == 1:
        mark_language(partial, dlls[0])
    shutil.rmtree(target, ignore_errors=True)
    partial.rename(target)
    print(f"{target}: {count} files")
    if failed:
        sys.exit(f"error: {', '.join(failed)} failed")
