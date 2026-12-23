"""The picture of a game's main menu, as a PNG, from its prepared data.

    python tools/evolved/game_art.py FOLDER

FOLDER is build/OpenAoK-data or build/OpenAoC-data, which gets it as art.png,
with its line in the manifest: the Android app shows it where the player chooses
a game.
"""

from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "data"))

from data_folder import update_manifest   # noqa: E402
import slp   # noqa: E402

NAME = "art.png"
# The town of the main menu in interfac.drs, and its palette; Galactic
# Battlegrounds' main menu.
KINGS, CONQUERORS, CLONES = (50231, 50521), (50189, 50589), (53233, 53237)


def art_png(folder):
    edition = folder / "edition.txt"
    clones = edition.is_file() and edition.read_text().strip() == "clones"
    art, palette = CLONES if clones else CONQUERORS if edition.is_file() else KINGS
    blob, files = slp.read_drs(str(folder / "assets/original/Data/interfac.drs"))
    if art not in files or palette not in files:
        raise ValueError("no picture of the menu in interfac.drs")
    at, size = files[palette]
    # A JASC palette: three lines, then 256 colours.
    colours = [bytes(map(int, line.split())) + b"\xff"
               for line in blob[at:at + size].decode("latin1").splitlines()[3:259]]
    base = files[art][0]
    head = slp.slp_frame_headers(blob, base)[2][0]
    indexes = slp.decode_frame(blob, base, head)[0]
    return slp.png_bytes(head["width"], head["height"], b"".join(colours[i] for i in bytes(indexes)))


def add_art(folder):
    """Puts the picture in a folder of prepared data, and in its manifest."""
    folder = Path(folder)
    (folder / NAME).write_bytes(art_png(folder))
    update_manifest(folder, [NAME])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        add_art(sys.argv[1])
    except (OSError, ValueError, struct.error, slp.SlpDecodeError) as error:
        sys.exit(f"error: {error}")
