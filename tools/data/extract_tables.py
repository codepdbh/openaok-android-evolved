"""Writes the dat's graphic and unit tables.

Output:
  assets/extracted_data/graphics.json  {"<graphic id>": {name, filename, slp_id, frame_count, angle_count, layer}}
  assets/extracted_data/units.json     {"<unit id>": {name, id, type, class, hp, idle_graphic0, idle_graphic1,
                                                      dying_graphic, walking_graphic0, construction_graphic,
                                                      alias}}

`alias`, in Galactic Battlegrounds' data only, is The Age of Kings' name for
the unit of the same id and the same part, which the engine asks for by name:
its Command Center is the Town Center ("RTWC"), its workers the villagers.

Usage:  python3 tools/data/extract_tables.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datfile  # noqa: E402
import gamedata  # noqa: E402

ROOT = gamedata.ROOT
OUT = os.path.join(ROOT, 'assets', 'extracted_data')

# Units Galactic Battlegrounds keeps at The Age of Kings' ids, in the same
# part: The Age of Kings' name, and the id both give it.
STAR_WARS_ALIASES = {
    'RTWC': 109, 'HOUS': 70, 'FARM': 50, 'WNDR': 276, 'DOCK': 45, 'BRKS': 12, 'WCTW': 79, 'SMIL': 562,
    'MRKT': 84, 'CSTL': 82, 'CRCH': 104, 'MILL': 68, 'MINE': 584, 'BLAC': 103, 'WALL': 72, 'WALL2': 117,
    'GTAX2': 487, 'GTAA2': 64, 'FTRAP': 199,
    'VMBAS': 83, 'VFBAS': 293, 'VMBLD': 118, 'VMFOR': 120, 'VMHUN': 122, 'VMLUM': 123, 'VMMIN': 124,
    'VMREP': 156, 'VFFAR': 214, 'VMFAR': 259, 'VMGLD': 579, 'VFGLD': 581, 'VFSHE': 590, 'VMSHE': 592,
    'FSHSP': 13, 'KINGX': 434, 'RELIC': 285, 'FORAG': 59, 'STONM': 102, 'GOLDM': 66, 'BOARX': 48,
    'WOLFX': 126, 'SHEEPG': 594, 'FISHS': 69,
}


def main():
    dat = datfile.load()
    os.makedirs(OUT, exist_ok=True)
    if gamedata.CLONES:
        for name, unit_id in STAR_WARS_ALIASES.items():
            if str(unit_id) in dat['unit_table']:
                dat['unit_table'][str(unit_id)]['alias'] = name
    for name, table in (('graphics.json', dat['graphic_table']), ('units.json', dat['unit_table'])):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(table, fh, indent=2)
        print('wrote %s (%d entries)' % (name, len(table)))


if __name__ == '__main__':
    main()
