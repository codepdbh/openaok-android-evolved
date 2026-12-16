"""The icon of a game, as a PNG, from the player's own copy of it.

    python tools/evolved/game_icon.py FILE FOLDER

FILE is the game's executable (empires2.exe, age2_x1.exe) or an .ico, and
FOLDER its prepared data (build/OpenAoK-data, build/OpenAoC-data), which gets
it as icon.png, with its line in the manifest: the Android app shows it where
the player chooses a game. The largest of the images is taken, the one of most
colours among equals.
"""

from pathlib import Path
import struct
import sys
import zlib

RT_ICON, RT_GROUP_ICON = 3, 14
NAME = "icon.png"
PNG = b"\x89PNG\r\n\x1a\n"


def ico_images(data):
    """[(width, colour depth, image)] of an .ico file."""
    out = []
    for i in range(struct.unpack_from("<H", data, 4)[0]):
        width, _, _, _, _, _, size, at = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
        image = data[at:at + size]
        out.append((width or 256, depth(image), image))
    return out


def exe_images(data):
    """The same of the first icon of a Windows executable, the one shown for it."""
    pe = struct.unpack_from("<I", data, 60)[0]
    count, optional = struct.unpack_from("<H", data, pe + 6)[0], struct.unpack_from("<H", data, pe + 20)[0]
    sections = [struct.unpack_from("<IIII", data, pe + 24 + optional + 40 * i + 8) for i in range(count)]

    def offset(rva):
        for size, at, raw_size, raw in sections:
            if at <= rva < at + max(size, raw_size):
                return raw + rva - at
        raise ValueError("a resource outside the file")

    root = offset(struct.unpack_from("<I", data, pe + 24 + 96 + 16)[0])

    def entries(at):
        named, numbered = struct.unpack_from("<HH", data, root + at + 12)
        return [struct.unpack_from("<II", data, root + at + 16 + 8 * i) for i in range(named + numbered)]

    def resources(kind):
        """The resources of a kind, in order, by name."""
        out = {}
        for found, types in entries(0):
            if found != kind:
                continue
            for name, languages in entries(types & 0x7FFFFFFF):
                leaf = entries(languages & 0x7FFFFFFF)[0][1]
                rva, size = struct.unpack_from("<II", data, root + leaf)
                out[name] = data[offset(rva):offset(rva) + size]
        return out

    images, groups = resources(RT_ICON), resources(RT_GROUP_ICON)
    if not groups:
        raise ValueError("no icon in the file")
    group, out = next(iter(groups.values())), []
    for i in range(struct.unpack_from("<H", group, 4)[0]):
        width = group[6 + 14 * i] or 256
        image = images[struct.unpack_from("<H", group, 6 + 14 * i + 12)[0]]
        out.append((width, depth(image), image))
    return out


def depth(image):
    return 32 if image.startswith(PNG) else struct.unpack_from("<H", image, 14)[0]


def pixels(image):
    """An icon's bitmap as (width, height, RGBA rows from the top)."""
    head, width, height, _, bits = struct.unpack_from("<IiiHH", image)
    height //= 2   # the colours, then the mask
    used = struct.unpack_from("<I", image, 32)[0]
    colours = (used or 1 << bits) if bits <= 8 else 0
    at = head + 4 * colours
    stride, mask_stride = (width * bits + 31) // 32 * 4, (width + 31) // 32 * 4
    mask_at, rows = at + stride * height, []
    if bits not in (1, 4, 8, 24, 32):
        raise ValueError(f"an icon of {bits} bits")
    for y in range(height - 1, -1, -1):
        row = bytearray()
        for x in range(width):
            if bits <= 8:
                byte = image[at + y * stride + x * bits // 8]
                index = byte >> (8 - bits - x * bits % 8) & (1 << bits) - 1
                blue, green, red = image[head + 4 * index:head + 4 * index + 3]
            else:
                pixel = at + y * stride + x * bits // 8
                blue, green, red = image[pixel:pixel + 3]
            if bits == 32:
                alpha = image[at + y * stride + x * 4 + 3]
            else:
                alpha = 0 if image[mask_at + y * mask_stride + x // 8] >> (7 - x % 8) & 1 else 255
            row += bytes((red, green, blue, alpha))
        rows.append(bytes(row))
    return width, height, rows


def png(width, height, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    return (PNG + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + row for row in rows), 9)) + chunk(b"IEND", b""))


def icon_png(path):
    """The icon of an executable or an .ico, as a PNG's bytes."""
    data = Path(path).read_bytes()
    images = exe_images(data) if data[:2] == b"MZ" else ico_images(data)
    image = max(images, key=lambda item: item[:2])[2]
    return image if image.startswith(PNG) else png(*pixels(image))


def add_icon(path, folder):
    """Puts the icon in a folder of prepared data, and in its manifest."""
    image, manifest = icon_png(path), Path(folder) / "manifest.txt"
    lines = [line for line in manifest.read_text(encoding="utf-8").splitlines() if not line.endswith(f" {NAME}")]
    lines.append(f"{zlib.crc32(image):08x} {len(image)} {NAME}")
    lines.sort(key=lambda line: line.split(" ", 2)[2])
    (Path(folder) / NAME).write_bytes(image)
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        add_icon(sys.argv[1], sys.argv[2])
    except (OSError, ValueError, struct.error) as error:
        sys.exit(f"error: {sys.argv[1]}: {error}")
