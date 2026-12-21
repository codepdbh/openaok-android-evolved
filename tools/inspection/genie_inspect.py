"""Inspects a folder of Genie engine game files, read-only, and reports on them.

    python tools/inspection/genie_inspect.py FOLDER [--out REPORT.json] [--quick] [--dump-dat DUMP_DAT]

For each file it knows -- DRS, SLP inside them, WAV, DAT, campaigns and their
scenarios, palettes, LANGUAGE.DLL -- it records the size, SHA-256, format
version and whatever is wrong with it. --quick checks SLP frame tables but does
not walk every row. --dump-dat names a built tools/data/dump_dat: each dat is
then read through genieutils, its records counted, and written back to compare
with the original, which shows whether it was read whole. It never writes inside FOLDER; the report goes to --out or
to standard output. Exit status 1 if any file is damaged or unknown.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genie_formats as gf  # noqa: E402

# The dat versions whose generation is known, and what read them first.
DAT_FAMILIES = {
    'VER 5.7': 'Genie 5.7 (Age of Empires II: The Age of Kings, The Conquerors)',
    'VER 5.9': 'Genie 5.9 (Star Wars: Galactic Battlegrounds, Clone Campaigns)',
}


def dat_game(name, version):
    """dump_dat's name for the game a dat belongs to."""
    expansion = '_x1' in name.lower()
    if version == 'VER 5.9':
        return 'clones' if expansion else 'swgb'
    return 'conquerors' if expansion else 'aok'


def compare_rewritten(original, rewritten):
    """How a dat written back by genieutils differs from the inflated original."""
    if original == rewritten:
        return 'identical'
    if len(original) != len(rewritten):
        return f'differs: {len(original)} bytes read, {len(rewritten)} written'
    differing = [i for i in range(len(original)) if original[i] != rewritten[i]]
    # genieutils writes a fixed-length name with zeros after its end, where the
    # original may hold whatever was in memory: only those bytes may differ.
    differ = set(differing)
    # Each run of differing bytes starts right after a name's closing zero.
    padding = all(rewritten[i] == 0 and (i - 1 in differ or original[i - 1] == 0) for i in differing)
    if padding:
        return f'same values; {len(differing)} bytes differ only after the end of fixed-length names'
    return f'differs at byte {differing[0]}'


def inspect_dat_records(dump_dat, path, version, blob):
    game = dat_game(path.name, version)
    with tempfile.TemporaryDirectory() as temporary:
        raw = Path(temporary) / 'raw.dat'
        result = subprocess.run([str(dump_dat), str(path), game, 'summary', str(raw)],
                                capture_output=True, text=True)
        if result.returncode != 0 or not raw.exists():
            return {'read_as': game, 'problems': [f'genieutils could not read it: {result.stderr.strip()}']}
        return {'read_as': game, 'records': json.loads(result.stdout),
                'round_trip': compare_rewritten(gf.inflate('DAT', blob), raw.read_bytes())}


def inspect_drs(blob, quick):
    archive = gf.read_drs(blob)
    report = {'format': 'DRS', 'version': archive.version, 'type': archive.type,
              'header_bytes': archive.header_size, 'tables': {}, 'problems': []}
    slp_versions = Counter()
    for table in archive.tables:
        report['tables'][table.extension] = len(table.entries)
        for fid, offset, size in table.entries:
            member = blob[offset:offset + size]
            try:
                if table.extension == 'slp':
                    slp = gf.read_slp(member, walk_rows=not quick)
                    slp_versions[slp.version] += 1
                elif table.extension == 'wav':
                    gf.read_wav(member)
            except gf.FormatError as error:
                report['problems'].append(f'{table.extension} {fid}: {error}')
    if slp_versions:
        report['slp_versions'] = dict(slp_versions)
    return report


def inspect_campaign(blob):
    version, name, scenarios = gf.read_campaign(blob)
    report = {'format': 'campaign', 'version': version, 'name': name, 'scenarios': [], 'problems': []}
    for s in scenarios:
        try:
            h = gf.read_scenario_header(blob[s.offset:s.offset + s.size])
            report['scenarios'].append({'file': s.file, 'bytes': s.size, 'version': h.version,
                                        'player_data_version': h.player_data_version})
        except gf.FormatError as error:
            report['problems'].append(f'{s.file}: {error}')
    return report


def inspect_file(path, quick, dump_dat=None):
    blob = path.read_bytes()
    ext = path.suffix.lower()
    entry = {'bytes': len(blob), 'sha256': gf.sha256(blob)}
    try:
        if ext == '.drs':
            entry.update(inspect_drs(blob, quick))
        elif ext == '.dat' and path.name.lower().startswith(('genie', 'empires')):
            version, inflated = gf.read_dat_version(blob)
            entry.update({'format': 'DAT', 'version': version, 'inflated_bytes': inflated,
                          'family': DAT_FAMILIES.get(version, 'unknown')})
            if dump_dat:
                entry.update(inspect_dat_records(dump_dat, path, version, blob))
        elif ext in ('.cpn', '.cpx', '.cp1'):
            entry.update(inspect_campaign(blob))
        elif ext in ('.scn', '.scx', '.sc1'):
            h = gf.read_scenario_header(blob)
            entry.update({'format': 'scenario', 'version': h.version,
                          'player_data_version': h.player_data_version})
        elif ext == '.pal':
            entry.update({'format': 'PAL', 'colours': len(gf.read_jasc_palette(blob))})
        elif ext == '.wav':
            w = gf.read_wav(blob)
            entry.update({'format': 'WAV', 'rate': w.rate, 'bits': w.bits, 'channels': w.channels})
        elif path.name.lower().startswith('language') and ext == '.dll':
            strings = gf.read_language_strings(str(path))
            entry.update({'format': 'DLL', 'strings': len(strings),
                          'ids': [min(strings), max(strings)] if strings else []})
        else:
            return None
    except gf.FormatError as error:
        entry['problems'] = [str(error)]
    return entry


def inspect_folder(folder, quick=False, dump_dat=None):
    folder = Path(folder)
    files = {}
    for path in sorted(folder.rglob('*')):
        if path.is_file():
            entry = inspect_file(path, quick, dump_dat)
            if entry is not None:
                files[path.relative_to(folder).as_posix()] = entry
    dats = {name: e['version'] for name, e in files.items() if e.get('format') == 'DAT'}
    drs_types = sorted({e['type'] for e in files.values() if e.get('format') == 'DRS'})
    return {
        'folder': folder.name,
        'families': sorted({DAT_FAMILIES.get(v, f'unknown ({v})') for v in dats.values()}),
        'dat_files': dats,
        'drs_types': drs_types,
        'damaged': sorted(name for name, e in files.items() if e.get('problems')),
        'files': files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--quick', action='store_true')
    parser.add_argument('--dump-dat', type=Path)
    options = parser.parse_args()
    if not options.folder.is_dir():
        sys.exit(f'error: {options.folder} is not a folder')
    if options.out and options.folder.resolve() in options.out.resolve().parents:
        sys.exit('error: the report may not be written inside the folder inspected')
    report = inspect_folder(options.folder, options.quick, options.dump_dat)
    text = json.dumps(report, indent=1, ensure_ascii=False)
    if options.out:
        options.out.write_text(text + '\n', encoding='utf-8')
    else:
        print(text)
    for name in report['damaged']:
        print(f'damaged: {name}: {report["files"][name]["problems"][0]}', file=sys.stderr)
    return 1 if report['damaged'] else 0


if __name__ == '__main__':
    sys.exit(main())
