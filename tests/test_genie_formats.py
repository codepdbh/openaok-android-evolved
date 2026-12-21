"""The format readers of tools/inspection, on files made here: no game data."""
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools' / 'inspection'))
import genie_formats as gf  # noqa: E402


def deflate(data):
    packer = zlib.compressobj(9, zlib.DEFLATED, -15)
    return packer.compress(data) + packer.flush()


def make_drs(files, copyright_length=40, kind=b'tribe'):
    """A DRS archive: `files` is {extension: [(id, bytes)]}."""
    copyright = b'Synthetic archive for tests\x1a'.ljust(copyright_length, b'\0')
    header = copyright_length + 24
    tables_at = header
    lists_at = tables_at + 12 * len(files)
    lists = sum(12 * len(entries) for entries in files.values())
    data_at = lists_at + lists
    tables, lists_blob, data = b'', b'', b''
    for ext, entries in files.items():
        tables += struct.pack('<4sii', ext.ljust(4, b' ')[::-1], lists_at + len(lists_blob), len(entries))
        for fid, content in entries:
            lists_blob += struct.pack('<iii', fid, data_at + len(data), len(content))
            data += content
    head = copyright + b'1.00' + kind.ljust(12, b'\0') + struct.pack('<ii', len(files), data_at)
    return head + tables + lists_blob + data


def make_slp(rows, width):
    """A one-frame SLP: `rows` is a list of (left, [palette indexes], right)."""
    height = len(rows)
    outline_at = 32 + 32
    commands_at = outline_at + 4 * height
    body_at = commands_at + 4 * height
    outline, starts, body = b'', b'', b''
    for left, pixels, right in rows:
        outline += struct.pack('<HH', left, right)
        starts += struct.pack('<I', body_at + len(body))
        body += bytes([len(pixels) << 2]) + bytes(pixels) + b'\x0f'   # one short copy, then the row's end
    header = b'2.0N' + struct.pack('<Hh', 1, 0) + b'synthetic'.ljust(24, b'\0')
    frame = struct.pack('<IIIIiiii', commands_at, outline_at, 0, 0, width, height, width // 2, height // 2)
    return header + frame + outline + starts + body


def make_wav(samples=b'\0\0' * 8):
    fmt = struct.pack('<HHIIHH', 1, 1, 22050, 44100, 2, 16)
    return (b'RIFF' + struct.pack('<I', 4 + 8 + len(fmt) + 8 + len(samples)) + b'WAVE'
            + b'fmt ' + struct.pack('<I', len(fmt)) + fmt + b'data' + struct.pack('<I', len(samples)) + samples)


def make_scenario(version=b'1.21', player_data=1.22):
    header = struct.pack('<I', 2) + b'\0' * 16
    body = struct.pack('<If', 1234, player_data) + b'\0' * 64
    return version + struct.pack('<I', len(header)) + header + deflate(body)


def make_campaign(scenarios):
    table_at = 8 + 256
    data_at = table_at + 520 * len(scenarios)
    table, data = b'', b''
    for i, blob in enumerate(scenarios):
        name, file = f'mission {i}'.encode(), f'm{i}.scx'.encode()
        table += struct.pack('<ii', len(blob), data_at + len(data)) + name.ljust(255, b'\0') + file.ljust(257, b'\0')
        data += blob
    return b'1.00' + b'Synthetic'.ljust(256, b'\0') + struct.pack('<i', len(scenarios)) + table + data


class DrsTest(unittest.TestCase):
    def test_both_header_layouts(self):
        for length, kind, size in ((40, b'tribe', 64), (60, b'swbg', 84)):
            blob = make_drs({b'wav': [(1, make_wav())], b'slp': [(2, make_slp([(0, [1, 2], 0)], 2))]}, length, kind)
            archive = gf.read_drs(blob)
            self.assertEqual((archive.type, archive.header_size, archive.version), (kind.decode(), size, '1.00'))
            self.assertEqual(sorted(archive.files()), [1, 2])

    def test_truncated_archive(self):
        blob = make_drs({b'wav': [(1, make_wav())]})
        with self.assertRaisesRegex(gf.FormatError, 'outside'):
            gf.read_drs(blob[:-4])

    def test_not_an_archive(self):
        with self.assertRaisesRegex(gf.FormatError, 'no known header layout'):
            gf.read_drs(b'\0' * 200)

    def test_file_listed_twice(self):
        blob = make_drs({b'wav': [(1, make_wav()), (1, make_wav())]})
        with self.assertRaisesRegex(gf.FormatError, 'listed twice'):
            gf.read_drs(blob)


class SlpTest(unittest.TestCase):
    def test_rows_cover_the_frame(self):
        slp = gf.read_slp(make_slp([(1, [5, 6], 1), (0x8000, [], 0x8000), (0, [7, 7, 7, 7], 0)], 4))
        self.assertEqual((slp.frames[0].width, slp.frames[0].height), (4, 3))

    def test_row_short_of_its_width(self):
        with self.assertRaisesRegex(gf.FormatError, 'covers 0\\+2\\+1, not 4'):
            gf.read_slp(make_slp([(0, [5, 6], 1)], 4))

    def test_row_without_its_end(self):
        blob = make_slp([(0, [5, 6], 0)], 2)
        with self.assertRaisesRegex(gf.FormatError, 'past the end'):
            gf.read_slp(blob[:-1])

    def test_unknown_command(self):
        blob = bytearray(make_slp([(0, [5, 6], 0)], 2))
        blob[-4] = 0xFE                       # the row's first command
        with self.assertRaisesRegex(gf.FormatError, 'unknown extended command 0xFE'):
            gf.read_slp(bytes(blob))

    def test_other_versions_are_refused(self):
        with self.assertRaisesRegex(gf.FormatError, "only 2.0N"):
            gf.read_slp(b'3.0\0' + make_slp([(0, [1], 0)], 1)[4:])


class OtherFormatsTest(unittest.TestCase):
    def test_palette(self):
        text = 'JASC-PAL\r\n0100\r\n2\r\n0 0 0\r\n255 128 7\r\n'.encode()
        self.assertEqual(gf.read_jasc_palette(text), [(0, 0, 0), (255, 128, 7)])
        with self.assertRaisesRegex(gf.FormatError, '2 colours announced'):
            gf.read_jasc_palette(text.replace(b'255 128 7', b'255 128'))

    def test_wav(self):
        self.assertEqual(gf.read_wav(make_wav()).rate, 22050)
        with self.assertRaisesRegex(gf.FormatError, 'says'):
            gf.read_wav(make_wav()[:-6])

    def test_dat_version(self):
        self.assertEqual(gf.read_dat_version(deflate(b'VER 5.9\0' + b'\1' * 100)), ('VER 5.9', 108))
        with self.assertRaisesRegex(gf.FormatError, 'damaged'):
            gf.read_dat_version(b'not deflated at all')
        with self.assertRaisesRegex(gf.FormatError, 'is not "VER N.N"'):
            gf.read_dat_version(deflate(b'HELLO!!!' + b'\0' * 8))

    def test_campaign_and_scenarios(self):
        blob = make_campaign([make_scenario(player_data=1.22), make_scenario(player_data=1.30)])
        version, name, scenarios = gf.read_campaign(blob)
        self.assertEqual((version, name, [s.file for s in scenarios]), ('1.00', 'Synthetic', ['m0.scx', 'm1.scx']))
        found = [gf.read_scenario_header(blob[s.offset:s.offset + s.size]).player_data_version for s in scenarios]
        self.assertEqual(found, [1.22, 1.3])
        with self.assertRaisesRegex(gf.FormatError, 'lies outside'):
            gf.read_campaign(blob[:-10])

    def test_hash(self):
        self.assertEqual(gf.sha256(b'abc'), 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')


class InspectToolTest(unittest.TestCase):
    def run_tool(self, folder, *extra):
        return subprocess.run([sys.executable, '-I', str(ROOT / 'tools/inspection/genie_inspect.py'), str(folder), *extra],
                              capture_output=True, text=True)

    def test_folder_report(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'game'
            (folder / 'Data').mkdir(parents=True)
            (folder / 'Data/genie.dat').write_bytes(deflate(b'VER 5.9\0' + b'\0' * 32))
            (folder / 'Data/graphics.drs').write_bytes(
                make_drs({b'slp': [(10, make_slp([(0, [1, 2], 0)], 2))]}, 60, b'swbg'))
            (folder / 'Data/broken.drs').write_bytes(b'\0' * 100)
            (folder / 'Campaign').mkdir()
            (folder / 'Campaign/c.cpx').write_bytes(make_campaign([make_scenario()]))
            result = self.run_tool(folder)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertEqual(report['dat_files'], {'Data/genie.dat': 'VER 5.9'})
            self.assertEqual(report['drs_types'], ['swbg'])
            self.assertEqual(report['damaged'], ['Data/broken.drs'])
            self.assertEqual(report['files']['Campaign/c.cpx']['scenarios'][0]['player_data_version'], 1.22)
            self.assertIn('no known header layout', result.stderr)

    def test_refuses_to_write_inside_the_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = self.run_tool(temporary, '--out', os.path.join(temporary, 'report.json'))
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(os.path.exists(os.path.join(temporary, 'report.json')))


if __name__ == '__main__':
    unittest.main()
