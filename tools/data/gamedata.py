"""Shared paths and loaders for the JSON tables in assets/extracted_data.

OPENAOK_DATA_ROOT names another folder laid out as the source tree is, to
prepare a second game's data in, and OPENAOK_EDITION that game: "kings" (The
Age of Kings, the default), "conquerors" (The Conquerors) or "clones" (Star
Wars: Galactic Battlegrounds with Clone Campaigns).
"""
import json
import os

ROOT = (os.environ.get('OPENAOK_DATA_ROOT') or
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
EDITION = os.environ.get('OPENAOK_EDITION') or 'kings'
CONQUERORS = EDITION == 'conquerors'
CLONES = EDITION == 'clones'
DATA = os.path.join(ROOT, 'assets', 'extracted_data')


def path(name):
    return os.path.join(DATA, name)


def load(name):
    with open(path(name), encoding='utf-8') as fh:
        return json.load(fh)


def load_annexes():
    """Building composition: annexes.dat.json with annexes.overrides.json on top.

    A building present in the overrides has its piece list replaced outright,
    as in ConfigManager::LoadAnnexes.
    """
    merged = {}
    for name in ('annexes.dat.json', 'annexes.overrides.json'):
        try:
            layer = load(name)
        except FileNotFoundError:
            continue
        for key, pieces in layer.items():
            if key.startswith('_'):   # header comments
                continue
            merged[key] = pieces
    return merged


# Galactic Battlegrounds' workers name strings 5001-5011, one per job, which
# Clone Campaigns gives to buildings of its own; the workers' names are the
# same jobs' strings from 34464 on.
CLONES_WORKER_NAMES = 34464
CLONES_WORKER_STRINGS = range(5001, 5012)


def unit_name(unit, strings):
    """The interface's name for a dat unit: its name string's text."""
    string = unit.get('name_string', -1)
    if (CLONES and string in CLONES_WORKER_STRINGS and
            unit.get('name', '').lstrip('D').startswith('UNIT-WORKER')):
        string = CLONES_WORKER_NAMES + string - CLONES_WORKER_STRINGS.start
    return strings.get(str(string), '')
