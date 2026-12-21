"""Prepares The Conquerors' data from an installed copy of the game.

    python tools/evolved/prepare_conquerors.py [--game aoe] [--fonts DIR]

Reads a folder with Age of Empires II: The Conquerors installed over The Age
of Kings (its 1.0c update is used when there), and never changes it. Writes
build/OpenAoC-data, a folder the engine plays from as it does from The Age of
Kings' (build/OpenAoK-data): the archives of the two games and the update
joined into one of each, and the tables tools/data extracts from them.

The fonts are not part of an installed game: they come from the first game's
data (--fonts, build/OpenAoK-data by default). That data is given its game's
icon, the picture of its menu and the name of its language here when it has
none; nothing else of it changes. Languages added before (add_language.py) are kept.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import zlib

from add_language import mark_language
from data_folder import update_manifest
from game_art import NAME as ART, add_art
from game_icon import add_icon

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools" / "data"
VERSION = 4   # as tools/data/prepare_data.py's STAMP_VERSION
CD = "original_game_1999"

# Archives joined in order, a later one's files in place of an earlier's.
ARCHIVES = {
    "graphics.drs": ["graphics.drs", "gamedata_x1_p1.drs"],
    "interfac.drs": ["interfac.drs"],
    "terrain.drs": ["terrain.drs"],
    "sounds.drs": ["sounds.drs", "sounds_x1.drs"],
    "gamedata.drs": ["gamedata.drs", "gamedata_x1.drs", "gamedata_x1_p1.drs"],
}
# The update's archive holds sprites and a map script together; each goes to
# the archive the engine looks for it in.
KINDS = {"graphics.drs": {b" pls"}, "gamedata.drs": {b"anib"}}
LOOSE = ["blendomatic.dat", "BlkEdge.Dat", "TileEdge.Dat", "FilterMaps.dat", "LoQMaps.dat", "PatternMasks.dat",
         "STemplet.dat", "lightMaps.dat", "view_icm.dat"]
DATS = ["empires2_x1_p1.dat", "empires2_x1.dat"]
LANGUAGES = ["language.dll", "language_x1.dll", "language_x1_p1.dll"]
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


def find(folder, *names):
    """The path of `names` under `folder`, in any case, or None."""
    for name in names:
        match = next((p for p in folder.iterdir() if p.name.lower() == name.lower()), None) if folder.is_dir() else None
        if match is None:
            return None
        folder = match
    return folder


def need(folder, *names):
    path = find(folder, *names)
    if path is None:
        sys.exit(f"error: {folder} has no {'/'.join(names)}: is The Conquerors installed there?")
    return path


def read_archive(path):
    """The archive's header as The Age of Kings lays it out (56 bytes), each
    table's kind, and its files by id. Star Wars: Galactic Battlegrounds'
    archives have a copyright line of 60 bytes, not 40: their tables start at
    byte 84 rather than 64, and their header is given shortened to 56."""
    data = path.read_bytes()
    star_wars = data[64:68] == b"swbg"
    start = 84 if star_wars else 64
    header = data[:40] + data[60:76] if star_wars else data[:56]
    tables = {}
    for t in range(struct.unpack_from("<I", data, start - 8)[0]):
        kind, at, count = struct.unpack_from("<4sII", data, start + t * 12)
        files = tables.setdefault(kind, {})
        for i in range(count):
            file_id, offset, size = struct.unpack_from("<III", data, at + i * 12)
            if offset + size > len(data):
                raise ValueError(f"{path}: file {file_id} runs past the end")
            files[file_id] = data[offset:offset + size]
    return header, tables


def join_archives(paths, out, kinds=None):
    header, joined = None, {}
    for n, path in enumerate(paths):
        head, tables = read_archive(path)
        header = header or head
        for kind, files in tables.items():
            if n and kinds and kind not in kinds:
                continue
            for other in joined.values():
                for file_id in files:
                    other.pop(file_id, None)
            joined.setdefault(kind, {}).update(files)
    at = 64 + 12 * len(joined)
    offset = at + 12 * sum(len(files) for files in joined.values())
    heads, entries, blobs = b"", b"", []
    first = offset
    for kind, files in joined.items():
        heads += struct.pack("<4sII", kind, at, len(files))
        at += 12 * len(files)
        for file_id in sorted(files):
            entries += struct.pack("<III", file_id, offset, len(files[file_id]))
            blobs.append(files[file_id])
            offset += len(files[file_id])
    with open(out, "wb") as fh:
        fh.write(header + struct.pack("<II", len(joined), first) + heads + entries)
        fh.writelines(blobs)
    return sum(len(files) for files in joined.values())


def copy_tree(source, target, upper=False):
    if source is None:
        return
    for path in sorted(source.rglob("*")):
        if path.is_file():
            name = str(path.relative_to(source))
            to = target / (name.upper() if upper else name)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, to)


def lay_out(game, fonts, out):
    original, cd = out / "assets" / "original", out / CD
    (original / "Data").mkdir(parents=True)
    data = need(game, "Data")
    for name, parts in ARCHIVES.items():
        paths = [need(data, parts[0])] + [p for p in (find(data, part) for part in parts[1:]) if p]
        count = join_archives(paths, original / "Data" / name, KINDS.get(name))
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
        # A copy of the game may have a few words in a movie's place.
        if path.suffix.lower() == ".avi" and path.read_bytes()[:4] == b"RIFF":
            (cd / "GAME" / "AVI").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, cd / "GAME" / "AVI" / path.name.upper())
    copy_tree(fonts / CD / "SYSTEM", cd / "SYSTEM", upper=True)
    copy_tree(fonts / "fonts", out / "fonts")
    (out / "build").mkdir()


def extract(game, out):
    work = out / CD / "GAME" / "DATA"
    work.mkdir(parents=True)
    dat = next(p for p in (find(game, "Data", name) for name in DATS) if p)
    shutil.copyfile(dat, work / "EMPIRES2.DAT")
    (out / "assets" / "extracted_data").mkdir()
    (out / "assets" / "sprites" / "terrain").mkdir(parents=True)
    palette = read_archive(out / "assets/original/Data/interfac.drs")[1][b"anib"][50500]
    (out / "assets" / "original" / "interfac_extracted").mkdir()
    (out / "assets" / "original" / "interfac_extracted" / "50500.bina").write_bytes(palette)
    env = dict(os.environ, OPENAOK_DATA_ROOT=str(out), OPENAOK_EDITION="conquerors", PYTHONDONTWRITEBYTECODE="1")
    for name, *args in EXTRACTORS:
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
            sys.exit(f"error: {name} failed")
    shutil.rmtree(work)


def finish(fonts, out):
    tables = out / "assets" / "extracted_data"
    # An installed game's executable is protected, so the default keys are the
    # first game's, which the expansion keeps.
    shutil.copyfile(fonts / "assets/extracted_data/hotkeys.json", tables / "hotkeys.json")
    (out / "version.txt").write_text(f"{VERSION}\n", newline="\n")
    (out / "edition.txt").write_text("conquerors\n", newline="\n")
    lines = []
    for path in sorted(p for p in out.rglob("*") if p.is_file()):
        crc = zlib.crc32(path.read_bytes())
        lines.append(f"{crc:08x} {path.stat().st_size} {path.relative_to(out).as_posix()}")
    (out / "manifest.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(lines)


def add_icons(game, kings, out):
    """Each game's own icon, for the app's question of which to play."""
    icons = [(out, find(game, "age2_x1", "age2_x1.exe") or find(game, "age2_x1.exe") or find(game, "AGE2X.ICO"))]
    if (kings / "manifest.txt").is_file() and not (kings / "icon.png").is_file():
        icons.append((kings, find(game, "empires2.exe")))
    for folder, source in icons:
        try:
            if source is None:
                raise ValueError("its executable is not there")
            add_icon(source, folder)
        except (OSError, ValueError, struct.error) as error:
            print(f"  warning: no icon for {folder.name}: {error}")


def add_pictures(kings, out):
    """The picture of each game's main menu, for the same question."""
    for folder in (out, kings):
        if not (folder / "manifest.txt").is_file() or (folder / ART).is_file():
            continue
        try:
            add_art(folder)
        except (OSError, ValueError, struct.error) as error:
            print(f"  warning: no picture for {folder.name}: {error}")


def mark_languages(game, kings, out):
    """The language each game's data is in. The first game's is taken to be the
    installed one's only when their text is the same."""
    dll = need(game, "language.dll")
    mark_language(out, dll)
    if not (kings / "manifest.txt").is_file() or (kings / "language.txt").is_file():
        return
    ours, theirs = ((folder / "assets/extracted_data/strings.json").read_text(encoding="utf-8")
                    for folder in (out, kings))
    ours, theirs = json.loads(ours), json.loads(theirs)
    same = sum(ours.get(key) == text for key, text in theirs.items())
    if same > len(theirs) * 0.9:
        mark_language(kings, dll)


def keep_languages(old, out):
    if (old / "languages").is_dir():
        shutil.copytree(old / "languages", out / "languages")
        update_manifest(out, [p.relative_to(out).as_posix() for p in (out / "languages").rglob("*") if p.is_file()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game", type=Path, default=ROOT / "aoe")
    parser.add_argument("--fonts", type=Path, default=ROOT / "build" / "OpenAoK-data")
    options = parser.parse_args()
    target = ROOT / "build" / "OpenAoC-data"
    partial = target.with_suffix(".partial")
    shutil.rmtree(partial, ignore_errors=True)
    partial.mkdir(parents=True)
    print(f"Preparing The Conquerors from {options.game} ...")
    lay_out(options.game, options.fonts, partial)
    extract(options.game, partial)
    count = finish(options.fonts, partial)
    add_icons(options.game, options.fonts, partial)
    add_pictures(options.fonts, partial)
    mark_languages(options.game, options.fonts, partial)
    keep_languages(target, partial)
    shutil.rmtree(target, ignore_errors=True)
    partial.rename(target)
    print(f"{target}: {count} files")
