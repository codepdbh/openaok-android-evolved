"""Adds another language to the games' prepared data, from a copy of the game in
that language.

    python tools/evolved/add_language.py FOLDER [--code CODE]

FOLDER is the installed game, or a folder with only its language.dll (and
language_x1.dll and language_x1_p1.dll, for The Conquerors). It is never
changed. Every game prepared in build/ (OpenAoK-data, OpenAoC-data) gets
languages/CODE in its folder:

  strings.json   the game's text, by id
  labels.json    the same for what the data names by text: units, technologies
  history/ taunt/ scenario/ campaign/ media/ avi/
                 the spoken and written files FOLDER has in another version:
                 the History screen's texts, the taunts, a scenario's voices,
                 the campaigns' narration and slides, and the movies

Nothing of it is a rule of the game: a language changes what is read and heard,
never how the game plays. CODE ("en", "fr") is found in the DLL; give it when it
is found wrong.
"""

import argparse
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "data"))

from data_folder import update_manifest   # noqa: E402
import extract_language   # noqa: E402

DLLS = ["language.dll", "language_x1.dll", "language_x1_p1.dll"]
# Windows' primary language ids.
CODES = {0x04: "zh", 0x05: "cs", 0x07: "de", 0x08: "el", 0x09: "en", 0x0A: "es", 0x0C: "fr", 0x0E: "hu", 0x10: "it",
         0x11: "ja", 0x12: "ko", 0x13: "nl", 0x15: "pl", 0x16: "pt", 0x19: "ru", 0x1D: "sv", 0x1F: "tr"}
# Each kind of file: its folder in the pack, where a copy of the game has it
# and where the prepared data does.
CD = "original_game_1999/GAME"
FILES = [
    ("history", ["History"], ["assets/original/History"]),
    ("taunt", ["Taunt"], ["assets/original/Taunt"]),
    ("scenario", ["Sound/scenario"], ["assets/original/Sound/Scenario"]),
    ("campaign", ["Sound/campaign"], ["assets/original/Sound/campaign", CD + "/SOUND/CAMPAIGN"]),
    ("media", ["Campaign/Media"], ["assets/original/Campaign/media", CD + "/CAMPAIGN/MEDIA"]),
    ("avi", ["Avi"], ["assets/original/avi", CD + "/AVI"]),
]
NAME_IDS = range(5000, 10000)
HELP_OFFSETS = (21000, 12000, 11000)   # a name's id to its help's


def find(folder, path):
    """`path` under `folder`, in any case, or None."""
    for name in path.split("/"):
        inside = folder.iterdir() if folder.is_dir() else []
        folder = next((p for p in inside if p.name.lower() == name.lower()), None)
        if folder is None:
            return None
    return folder


def language_of(dll):
    """The code of the language a DLL's strings are in, or None."""
    blob = Path(dll).read_bytes()
    rva, sections = extract_language._sections(blob)
    base = extract_language._to_offset(rva, sections)

    def entries(at):
        count = sum(int.from_bytes(blob[base + at + i:base + at + i + 2], "little") for i in (12, 14))
        return [(int.from_bytes(blob[base + at + 16 + 8 * i:base + at + 20 + 8 * i], "little"),
                 int.from_bytes(blob[base + at + 20 + 8 * i:base + at + 24 + 8 * i], "little") & 0x7FFFFFFF)
                for i in range(count)]

    for kind, names in entries(0):
        if kind == extract_language.RT_STRING:
            for _, languages in entries(names):
                for language, _ in entries(languages):
                    return CODES.get(language & 0x3FF)
    return None


def mark_language(folder, dll):
    """Writes down which language the data itself is in (language.txt)."""
    code = language_of(dll)
    if code:
        (folder / "language.txt").write_text(code + "\n", newline="\n")
        update_manifest(folder, ["language.txt"])


def load(folder, name):
    return json.loads((folder / "assets/extracted_data" / name).read_text(encoding="utf-8"))


def labels(folder, old, new):
    """What the data names by text, in the new language. The text's id is the
    one whose string it is; of several, the one whose help is the thing's."""
    ids = {}
    for key, text in old.items():
        ids.setdefault(text, []).append(key)

    def renamed(name, help_text=""):
        names = [i for i in ids.get(name, []) if i in NAME_IDS] or ids.get(name, [])
        helps = ids.get(help_text, []) if help_text else []
        pair = next(((n, n + off) for n in names for off in HELP_OFFSETS if n + off in helps), None)
        name_id, help_id = pair or (names[0] if names else None, helps[0] if helps else None)
        return [new.get(name_id, name), new.get(help_id, help_text)]

    rules, interface = load(folder, "rules.json"), load(folder, "interface.json")
    return {
        "units": {k: renamed(v.get("label", ""))[0] for k, v in rules["units"].items() if v.get("label")},
        "techs": {k: renamed(v.get("label", ""), v.get("help", ""))[0] for k, v in rules["techs"].items()
                  if v.get("label")},
        "interface": {k: renamed(v.get("name", ""), v.get("help", "")) for k, v in interface["units"].items()
                      if v.get("name") or v.get("help")},
        "labels": {k: new.get(next(iter(ids.get(v, [])), None), v) for k, v in interface["labels"].items()},
        "resources": [new.get(next((i for i in ids.get(v, []) if 4301 <= i <= 4304), None), v)
                      for v in interface["resource_names"]],
    }


def add_media(game, folder, pack):
    """The files of the copy that the data has in another version. The data
    says which there are: a file it lacks is of no use to it."""
    count = 0
    for kind, sources, homes in FILES:
        source = next((p for p in (find(game, s) for s in sources) if p), None)
        home = next((p for p in (find(folder, h) for h in homes) if p), None)
        if source is None or home is None:
            continue
        # A taunt is known by its number, not by the words after it.
        key = (lambda p: p.name[:2]) if kind == "taunt" else (lambda p: p.name.lower())
        ours = {key(p): p for p in home.iterdir() if p.is_file()}
        for path in sorted(source.iterdir()):
            other = ours.get(key(path)) if path.is_file() else None
            if other is None or (kind == "avi" and path.read_bytes()[:4] != b"RIFF"):
                continue
            if path.stat().st_size == other.stat().st_size and path.read_bytes() == other.read_bytes():
                continue
            (pack / kind).mkdir(exist_ok=True)
            shutil.copyfile(path, pack / kind / path.name.lower())
            count += 1
    return count


def add(game, folder, dlls, code):
    old = {int(k): v for k, v in load(folder, "strings.json").items()}
    new = {}
    for dll in dlls:
        new.update(extract_language.extract(str(dll)))
    pack = folder / "languages" / code
    shutil.rmtree(pack, ignore_errors=True)
    pack.mkdir(parents=True)

    def write(name, value):
        (pack / name).write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
                                 encoding="utf-8", newline="\n")

    write("strings.json", {str(k): v for k, v in new.items()})
    write("labels.json", labels(folder, old, new))
    media = add_media(game, folder, pack)
    update_manifest(folder, [p.relative_to(folder).as_posix() for p in pack.rglob("*") if p.is_file()],
                    f"languages/{code}")
    missing = sum(1 for key in old if key not in new)
    print(f"{folder.name}: {code}, {len(new)} strings, {media} files of sound, text and pictures")
    if missing:
        print(f"  {missing} strings are not in that copy, and stay as they were")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--code", help="the language's two-letter code")
    options = parser.parse_args()
    game = options.folder
    if find(game, DLLS[0]) is None and find(game, "GAME/" + DLLS[0]):
        game = find(game, "GAME")   # a CD
    dlls = [p for p in (find(game, name) for name in DLLS) if p]
    if not dlls or dlls[0].name.lower() != DLLS[0]:
        sys.exit(f"error: no language.dll in {options.folder}")
    code = options.code or language_of(dlls[0])
    if not code or not (code.isascii() and code.isalpha() and code.islower() and len(code) in (2, 3)):
        sys.exit("error: the language was not recognised: name it with --code, two lower-case letters (en, fr, de)")
    done = False
    for name, parts in (("OpenAoK-data", dlls[:1]), ("OpenAoC-data", dlls)):
        folder = ROOT / "build" / name
        if not (folder / "manifest.txt").is_file():
            continue
        done = True
        own = folder / "language.txt"
        if own.is_file() and own.read_text().strip() == code:
            print(f"{name}: is in that language already ({code})")
            continue
        add(game, folder, parts, code)
        if name == "OpenAoC-data" and len(dlls) == 1:
            print("  that copy has no language_x1.dll: what only The Conquerors has stays as it was")
    if not done:
        sys.exit("error: no game prepared in build/ yet; see the README")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, extract_language.PeError) as error:
        sys.exit(f"error: {error}")
