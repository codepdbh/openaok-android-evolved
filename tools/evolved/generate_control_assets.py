"""Generate original RTS control assets and validate their export."""

import argparse
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont
from resvg_py import svg_to_bytes

from control_catalog import ALIASES, DIGITS, DOTS, GLYPHS, SECTIONS, SEGMENTS

ROOT = Path(__file__).resolve().parents[2] / "assets" / "evolved"
SIZES = (64, 128, 256, 512)
THEMES = {
    "medieval_evolved": {"surface": "#33281F", "ink": "#E7D6B2", "accent": "#B69A62",
                         "valid": "#527343", "ally": "#477DB0", "invalid": "#B34B3F"},
    "high_contrast": {"surface": "#252520", "ink": "#FFFFFF", "accent": "#FFD673",
                      "valid": "#A6DA8E", "ally": "#92CAFF", "invalid": "#FF9D92"},
}
RATIOS = {"16x9": (640, 360), "16x10": (640, 400), "18x9": (720, 360),
          "19_5x9": (780, 360), "20x9": (800, 360), "foldable": (720, 540)}
PROFILES = {
    "classic": {"size": 48, "left": "menu/selection_box/stop/attack", "right": "zoom_in/zoom_out"},
    "evolved": {"size": 52, "left": "menu/idle_villager/town_center/group_1/group_2/group_3",
                "right": "selection_box/stop/attack/confirm/cancel"},
    "tablet": {"size": 54, "left": "menu/group_1/group_2/group_3/group_4/group_5",
               "right": "idle_villager/tech_tree/selection_box/attack"},
}
CONTACT = ("economy", "construction", "military", "formations", "naval", "siege", "monks",
           "groups", "diplomacy", "multiplayer", "campaigns", "scenario_editor")
INSET = 18
GAP = 6
ATLAS_SIZE = 128
PADDING = 2
COLS = 12


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def catalog():
    return [(section, name, drawing) for section, rows in SECTIONS.items()
            for name, drawing in (entry.split(":") for entry in rows.split())]


def glyph(name):
    if name in DOTS:
        return "".join(f'<circle cx="{x}" cy="{y}" r="2.8" fill="currentColor" stroke="none"/>'
                       for x, y in DOTS[name])
    if name.isdigit():
        digits = [(digit, 19) for digit in name] if len(name) == 1 else zip(name, (11, 27))
        return "".join(f'<path transform="translate({x} 15)" d="{SEGMENTS[segment]}"/>'
                       for digit, x in digits for segment in DIGITS[int(digit)])
    return f'<path d="{GLYPHS[name]}"/>'


def make_svg(drawing, theme, state="normal"):
    base, _, badge = drawing.partition("+")
    ink = {"normal": theme["ink"], "pressed": theme["accent"], "disabled": theme["ink"]}[state]
    opacity = ".40" if state == "disabled" else "1"
    content = glyph(base)
    if badge:
        content = (f'<g transform="translate(0 0) scale(.80)">{content}</g>'
                   f'<circle cx="35" cy="35" r="10" fill="{theme["surface"]}" stroke="{theme["accent"]}"/>'
                   f'<g transform="translate(24 24) scale(.46)">{glyph(badge)}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">'
            f'<g color="{ink}" fill="none" stroke="{ink}" stroke-width="2.5" '
            f'stroke-linejoin="round" stroke-linecap="round" opacity="{opacity}">{content}</g></svg>\n')


def write_render(path, svg, size):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(svg_to_bytes(svg_string=svg, width=size, height=size, skip_system_fonts=True))


def build_layout(profile, dims):
    width, height = dims
    spec = PROFILES[profile]
    size = spec["size"]
    locations = []
    row = height - INSET - size
    for index, name in enumerate(spec["left"].split("/")):
        locations.append({"id": "match_menu" if name == "menu" else name,
                          "rect": [INSET + index * (size + GAP), row, size, size]})
    for index, name in enumerate(spec["right"].split("/")):
        locations.append({"id": name, "rect": [width - INSET - size, row - index * (size + GAP),
                                             size, size]})
    for index, name in enumerate(("food", "wood", "gold", "stone", "population")):
        locations.append({"id": name, "rect": [INSET + index * (size + GAP), INSET, size, size]})
    return {"version": 1, "profile": profile, "canvas_dp": [width, height], "safe_inset_dp": INSET,
            "controls": locations}


def font(size):
    return ImageFont.load_default(size=size)


def draw_plate(draw, rect, fill="#33281F", border="#B69A62"):
    draw.rounded_rectangle(rect, radius=7, fill=fill, outline=border, width=1)


def draw_icon(image, icon, box, size):
    x, y, w, h = box
    rendered = icon.resize((size, size), Image.Resampling.LANCZOS)
    image.alpha_composite(rendered, (x + (w - size) // 2, y + (h - size) // 2))


def preview_layout(layout, icons, path):
    width, height = layout["canvas_dp"]
    image = Image.new("RGBA", (width, height), "#252520")
    draw = ImageDraw.Draw(image)
    # Schematic terrain made solely of curves and survey lines.
    draw.rectangle((7, 7, width - 8, height - 8), fill="#384536", outline="#67725A")
    for index in range(10):
        start = 65 + index * 25
        draw.arc((-width // 5, start - 120, width + 70, start + 90), 12, 164, fill="#657357")
    draw.line([(width * .57, 9), (width * .60, height * .3), (width * .49, height * .7),
               (width * .54, height - 10)], fill="#647B81", width=9)
    title = layout["profile"].title() + "  /  concepto"
    draw.text((width - 23, 22), title, anchor="rt", font=font(15), fill="#E7D6B2")
    for entry in layout["controls"]:
        x, y, w, h = entry["rect"]
        draw_plate(draw, (x, y, x + w - 1, y + h - 1))
        draw_icon(image, icons[entry["id"]], entry["rect"], 34)
    image.convert("RGB").save(path)


def contact_sheet(entries, icons, path, title):
    cols, cell_width, cell_height = 6, 172, 83
    rows = (len(entries) + cols - 1) // cols
    image = Image.new("RGBA", (cols * cell_width + 24, rows * cell_height + 64), "#252520")
    draw = ImageDraw.Draw(image)
    draw.text((19, 14), title, fill="#E7D6B2", font=font(22))
    for index, name in enumerate(entries):
        x = 12 + index % cols * cell_width
        y = 51 + index // cols * cell_height
        draw_plate(draw, (x, y, x + cell_width - 7, y + cell_height - 7), border="#7C6B4B")
        draw_icon(image, icons[name], (x + 2, y, cell_width - 10, 51), 34)
        draw.text((x + (cell_width - 7) // 2, y + 59), name.replace("_", " "),
                  anchor="mm", fill="#E7D6B2", font=font(12))
    image.convert("RGB").save(path)


def generate():
    controls = ROOT / "controls"
    default_theme = THEMES["medieval_evolved"]
    sources = catalog()
    icons = {}
    manifest = []
    frames = {}
    stride = ATLAS_SIZE + 2 * PADDING
    atlas = Image.new("RGBA", (COLS * stride, ((len(sources) + COLS - 1) // COLS) * stride))
    for index, (section, name, drawing) in enumerate(sources):
        svg = make_svg(drawing, default_theme)
        source = controls / "source" / "svg" / section / (name + ".svg")
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(svg, encoding="utf-8")
        for size in SIZES:
            write_render(controls / "png" / str(size) / (name + ".png"), svg, size)
        for theme_name, theme in THEMES.items():
            for state in ("normal", "pressed", "disabled"):
                if theme_name == "medieval_evolved" and state == "normal":
                    continue
                write_render(controls / "png" / "variants" / theme_name / state / (name + ".png"),
                             make_svg(drawing, theme, state), ATLAS_SIZE)
        with Image.open(controls / "png" / "128" / (name + ".png")) as icon:
            icons[name] = icon.convert("RGBA")
        x = index % COLS * stride + PADDING
        y = index // COLS * stride + PADDING
        atlas.paste(icons[name], (x, y))
        frames[name] = [x, y, ATLAS_SIZE, ATLAS_SIZE]
        manifest.append({"id": name, "category": section, "source": source.relative_to(ROOT).as_posix(),
                         "png": {str(size): f"controls/png/{size}/{name}.png" for size in SIZES},
                         "editable": True, "mapping_status": "art_only"})
    save_json(controls / "controls_manifest.json", {"version": 1, "controls": manifest, "aliases": ALIASES})
    save_json(controls / "atlas" / "controls.json",
              {"version": 1, "image": "controls.png", "size": atlas.size, "padding": PADDING, "frames": frames})
    atlas.save(controls / "atlas" / "controls.png")
    for name, theme in THEMES.items():
        save_json(controls / "themes" / f"{name}.json", theme)
    previews = controls / "previews"
    previews.mkdir(exist_ok=True)
    for profile in PROFILES:
        for ratio, dimensions in RATIOS.items():
            layout = build_layout(profile, dimensions)
            save_json(controls / "layouts" / f"{profile}_{ratio}.json", layout)
            suffix = "" if ratio == "16x9" else "_" + ratio
            preview_layout(layout, icons, previews / f"{profile}_interface{suffix}.png")
    for section in CONTACT:
        filename = "campaign" if section == "campaigns" else section
        contact_sheet([name for category, name, _ in sources if category == section],
                      icons, previews / f"{filename}.png", section.replace("_", " ").title())
    contact_sheet(list(icons), icons, previews / "contact_sheet.png", "Evolved / catálogo táctil RTS")


def validate():
    controls = ROOT / "controls"
    manifest = read_json(controls / "controls_manifest.json")
    records = manifest["controls"]
    names = {record["id"] for record in records}
    assert len(names) == len(records) and names == {name for _, name, _ in catalog()}
    assert set(manifest["aliases"]).isdisjoint(names)
    assert set(manifest["aliases"].values()) <= names
    atlas_manifest = read_json(controls / "atlas" / "controls.json")
    assert set(atlas_manifest["frames"]) == names
    images = set()
    with Image.open(controls / "atlas" / atlas_manifest["image"]) as atlas:
        assert list(atlas.size) == atlas_manifest["size"]
        stride = ATLAS_SIZE + 2 * PADDING
        for index, record in enumerate(records):
            name = record["id"]
            assert re.fullmatch("[a-z][a-z0-9_]*", name)
            assert record["mapping_status"] == "art_only"
            svg = (ROOT / record["source"]).read_text(encoding="utf-8")
            assert ET.fromstring(svg).attrib["viewBox"] == "0 0 48 48"
            paths = [(ROOT / record["png"][str(size)], size) for size in SIZES]
            paths.extend((controls / "png" / "variants" / theme / state / f"{name}.png", 128)
                         for theme in THEMES for state in ("normal", "pressed", "disabled")
                         if (theme, state) != ("medieval_evolved", "normal"))
            for path, size in paths:
                with Image.open(path) as png:
                    assert png.size == (size, size) and png.mode == "RGBA", path
                    alpha = png.getchannel("A")
                    lo, hi = alpha.getextrema()
                    assert lo == 0 < hi and alpha.getpixel((0, 0)) == 0, path
            frame = atlas_manifest["frames"][name]
            x, y, w, h = frame
            assert w == h == ATLAS_SIZE and 0 <= x < x + w <= atlas.width and 0 <= y < y + h <= atlas.height
            assert (x, y) == (index % COLS * stride + PADDING, index // COLS * stride + PADDING)
            surrounding = atlas.crop((x - PADDING, y - PADDING, x + w + PADDING, y + h + PADDING))
            assert surrounding.getbbox() is not None
            left, top, right, bottom = surrounding.getbbox()
            assert min(left, top, stride - right, stride - bottom) >= PADDING
            with Image.open(ROOT / record["png"]["128"]) as png:
                assert png.tobytes() == atlas.crop((x, y, x + w, y + h)).tobytes(), name
                assert png.tobytes() not in images, f"duplicate artwork: {name}"
                images.add(png.tobytes())
            with Image.open(io.BytesIO(svg_to_bytes(svg_string=svg, width=64, height=64,
                                                   skip_system_fonts=True))) as source:
                with Image.open(ROOT / record["png"]["64"]) as png:
                    assert source.tobytes() == png.tobytes(), name
    for profile in PROFILES:
        for ratio, dims in RATIOS.items():
            layout = read_json(controls / "layouts" / f"{profile}_{ratio}.json")
            assert tuple(layout["canvas_dp"]) == dims
            assert len({entry["id"] for entry in layout["controls"]}) == len(layout["controls"])
            previous = []
            for entry in layout["controls"]:
                x, y, w, h = entry["rect"]
                inset = layout["safe_inset_dp"]
                assert entry["id"] in names and min(w, h) >= 48
                assert inset <= x <= dims[0] - inset - w and inset <= y <= dims[1] - inset - h
                assert all(x + w + GAP <= a or a + c + GAP <= x or y + h + GAP <= b or b + d + GAP <= y
                           for a, b, c, d in previous), (profile, ratio, entry)
                previous.append((x, y, w, h))
            suffix = "" if ratio == "16x9" else "_" + ratio
            with Image.open(controls / "previews" / f"{profile}_interface{suffix}.png") as preview:
                assert preview.size == dims
    for section in (*CONTACT, "contact_sheet"):
        filename = "campaign" if section == "campaigns" else section
        with Image.open(controls / "previews" / f"{filename}.png") as preview:
            preview.verify()
    print(f"Validated {len(names)} controls, {len(PROFILES) * len(RATIOS)} layouts and the atlas.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if not args.validate_only:
        generate()
    validate()
