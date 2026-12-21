"""Read-only readers for the Genie engine's file formats, for inspection.

Each reader takes bytes, checks every size and offset against them, and either
returns what it found or raises FormatError naming the offset and what was
wrong. None writes anything. They cover the variants seen across the engine's
generations:

  DRS     archive: a header whose copyright text is 40 bytes (Ensemble's,
          type "tribe") or 60 bytes (LucasArts', type "swbg"), told apart by
          which layout gives a version "N.NN" and tables that fit the file
  SLP     sprite, version 2.0N: frame table, outline and command tables, and
          each row's commands walked to its end
  PAL     JASC-PAL text palette
  WAV     RIFF WAVE: its chunks and PCM format
  DAT     raw-deflated rules file: its version string ("VER 5.7", "VER 5.9")
  CPN/CPX/CP1  campaign: the table of scenarios inside
  SCN/SCX scenario: the outer version, and the version of the player data at
          the start of its deflated body
  DLL     LANGUAGE.DLL: its string resources (through tools/data's reader)
"""
from dataclasses import dataclass, field
import hashlib
import os
import re
import struct
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))


class FormatError(Exception):
    """A file that is not the format expected, or is damaged: says where."""

    def __init__(self, kind, offset, problem):
        super().__init__(f'{kind}: {problem} (at byte {offset})')
        self.kind, self.offset, self.problem = kind, offset, problem


def _unpack(kind, fmt, blob, offset):
    size = struct.calcsize(fmt)
    if offset < 0 or offset + size > len(blob):
        raise FormatError(kind, offset, f'needs {size} bytes, the file has {max(0, len(blob) - offset)} there')
    return struct.unpack_from(fmt, blob, offset)


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


# --- DRS ----------------------------------------------------------------------

# The copyright text's lengths known to come first in a DRS header.
DRS_COPYRIGHT_LENGTHS = (40, 60)
_DRS_VERSION = re.compile(rb'\d\.\d\d')
# A file's id, offset and size; a table's extension, offset and count.
_DRS_ENTRY, _DRS_TABLE = '<iii', '<4sii'


@dataclass
class DrsTable:
    extension: str              # "slp", "wav", "bina"
    offset: int
    entries: list               # [(id, offset, size)]


@dataclass
class DrsArchive:
    copyright: str
    version: str                # "1.00"
    type: str                   # "tribe", "swbg"
    header_size: int            # 64 or 84
    first_file_offset: int
    tables: list = field(default_factory=list)

    def files(self):
        return {fid: (ext.extension, off, size) for ext in self.tables for fid, off, size in ext.entries}


def _drs_layout(blob, copyright_length):
    """The header read with this copyright length, or None if it does not fit."""
    end = copyright_length + 24
    if len(blob) < end:
        return None
    version = blob[copyright_length:copyright_length + 4]
    if not _DRS_VERSION.fullmatch(version):
        return None
    count, first = struct.unpack_from('<ii', blob, copyright_length + 16)
    if count < 0 or end + count * 12 > len(blob) or not (end + count * 12 <= first <= len(blob)):
        return None
    return version, count, first, end


def read_drs(blob):
    layouts = [(n, _drs_layout(blob, n)) for n in DRS_COPYRIGHT_LENGTHS]
    layouts = [(n, found) for n, found in layouts if found]
    if not layouts:
        raise FormatError('DRS', 0, 'no known header layout fits: not a DRS archive, or truncated')
    if len(layouts) > 1:
        raise FormatError('DRS', 0, 'more than one header layout fits; the archive is ambiguous')
    length, (version, count, first, end) = layouts[0]
    archive = DrsArchive(
        copyright=blob[:length].split(b'\x1a')[0].rstrip(b'\0').decode('latin1'),
        version=version.decode('ascii'),
        type=blob[length + 4:length + 16].split(b'\0')[0].split(b'\x1a')[0].decode('latin1'),
        header_size=end, first_file_offset=first)
    seen = {}
    for t in range(count):
        raw_ext, offset, n = _unpack('DRS', _DRS_TABLE, blob, end + t * 12)
        if n < 0 or offset < end or offset + n * 12 > len(blob):
            raise FormatError('DRS', end + t * 12, f'table {t} lists {n} files at {offset}, outside the file')
        entries = []
        for i in range(n):
            fid, off, size = _unpack('DRS', _DRS_ENTRY, blob, offset + i * 12)
            if size < 0 or off < first or off + size > len(blob):
                raise FormatError('DRS', offset + i * 12, f'file {fid} at {off}, {size} bytes, lies outside the data')
            if fid in seen:
                raise FormatError('DRS', offset + i * 12, f'file id {fid} listed twice')
            seen[fid] = True
            entries.append((fid, off, size))
        archive.tables.append(DrsTable(raw_ext[::-1].decode('latin1').strip(), offset, entries))
    return archive


# --- SLP ----------------------------------------------------------------------

SLP_HEADER, SLP_FRAME = 32, 32
_SLP_TRANSPARENT_ROW = 0x8000


@dataclass
class SlpFrame:
    width: int
    height: int
    hotspot_x: int
    hotspot_y: int
    command_table: int
    outline_table: int


@dataclass
class SlpGraphic:
    version: str
    frames: list


def _slp_row(blob, kind, offset, width, row):
    """Walks one row's commands from `offset`; returns the pixels it covers."""
    p, pixels = offset, 0

    def byte():
        nonlocal p
        if p >= len(blob):
            raise FormatError(kind, p, f'row {row} runs past the end of the file')
        value = blob[p]
        p += 1
        return value

    while True:
        data = byte()
        if data == 0x0F:
            return pixels
        cmd = data & 0x0F
        if cmd in (0x0, 0x4, 0x8, 0xC):                    # copy, up to 63
            n = data >> 2
            p += n
        elif cmd in (0x1, 0x5, 0x9, 0xD):                  # skip, up to 63
            n = data >> 2
        elif cmd in (0x2, 0x3):                            # copy or skip, up to 4095
            n = ((data & 0xF0) << 4) | byte()
            if cmd == 0x2:
                p += n
        elif cmd in (0x6, 0x7, 0xA, 0xB):                  # player copy, fill, player fill, shadow
            n = data >> 4 or byte()
            p += n if cmd == 0x6 else (1 if cmd in (0x7, 0xA) else 0)
        elif cmd == 0xE:
            if data in (0x4E, 0x6E):                       # one outline pixel
                n = 1
            elif data in (0x5E, 0x7E):                     # a run of outline
                n = byte()
            elif data in (0x0E, 0x1E, 0x2E, 0x3E):         # mirror switches: no pixels
                n = 0
            else:
                raise FormatError(kind, p - 1, f'row {row}: unknown extended command 0x{data:02X}')
        else:
            raise FormatError(kind, p - 1, f'row {row}: unknown command 0x{data:02X}')
        pixels += n
        if pixels > width:
            raise FormatError(kind, p - 1, f'row {row} covers more than the frame\'s {width} pixels')
        if p > len(blob):
            raise FormatError(kind, len(blob), f'row {row} runs past the end of the file')


def read_slp(blob, walk_rows=True):
    kind = 'SLP'
    version_raw, count = _unpack(kind, '<4sH', blob, 0)
    version = version_raw.decode('latin1')
    if version != '2.0N':
        raise FormatError(kind, 0, f'version {version!r}: only 2.0N is read')
    if SLP_HEADER + count * SLP_FRAME > len(blob):
        raise FormatError(kind, 4, f'{count} frames do not fit the file\'s {len(blob)} bytes')
    frames = []
    for f in range(count):
        at = SLP_HEADER + f * SLP_FRAME
        commands, outline, _palette, _props, width, height, hx, hy = _unpack(kind, '<IIIIiiii', blob, at)
        if width < 0 or height < 0 or width > 4096 or height > 4096:
            raise FormatError(kind, at, f'frame {f} is {width}x{height}')
        for name, table, size in (('outline', outline, 4), ('command', commands, 4)):
            if table + height * size > len(blob):
                raise FormatError(kind, at, f'frame {f}\'s {name} table at {table} lies outside the file')
        frame = SlpFrame(width, height, hx, hy, commands, outline)
        if walk_rows:
            for row in range(height):
                left, right = struct.unpack_from('<HH', blob, outline + row * 4)
                if left == _SLP_TRANSPARENT_ROW or right == _SLP_TRANSPARENT_ROW:
                    continue
                if left + right > width:
                    raise FormatError(kind, outline + row * 4, f'frame {f} row {row}: edges {left}+{right} exceed {width}')
                start = struct.unpack_from('<I', blob, commands + row * 4)[0]
                if start >= len(blob):
                    raise FormatError(kind, commands + row * 4, f'frame {f} row {row} starts outside the file')
                covered = _slp_row(blob, kind, start, width, row)
                if left + covered + right != width:
                    raise FormatError(kind, start, f'frame {f} row {row} covers {left}+{covered}+{right}, not {width}')
        frames.append(frame)
    return SlpGraphic(version, frames)


# --- Palettes, sounds ---------------------------------------------------------

def read_jasc_palette(blob):
    """A JASC-PAL palette: a list of (r, g, b)."""
    kind = 'PAL'
    try:
        lines = blob.decode('ascii').split()
    except UnicodeDecodeError:
        raise FormatError(kind, 0, 'not text') from None
    if lines[:2] != ['JASC-PAL', '0100'] or len(lines) < 3 or not lines[2].isdigit():
        raise FormatError(kind, 0, 'no JASC-PAL 0100 header')
    count = int(lines[2])
    values = lines[3:]
    if len(values) != count * 3:
        raise FormatError(kind, 0, f'{count} colours announced, {len(values) / 3:g} given')
    try:
        colours = [tuple(int(v) for v in values[i:i + 3]) for i in range(0, len(values), 3)]
    except ValueError:
        raise FormatError(kind, 0, 'a colour that is not a number') from None
    if any(not 0 <= c <= 255 for colour in colours for c in colour):
        raise FormatError(kind, 0, 'a colour outside 0-255')
    return colours


@dataclass
class Wave:
    format: int                 # 1: PCM
    channels: int
    rate: int
    bits: int
    data_bytes: int


def read_wav(blob):
    kind = 'WAV'
    riff, size, wave = _unpack(kind, '<4sI4s', blob, 0)
    if riff != b'RIFF' or wave != b'WAVE':
        raise FormatError(kind, 0, 'not a RIFF WAVE file')
    if size + 8 > len(blob):
        raise FormatError(kind, 4, f'says {size + 8} bytes, the file has {len(blob)}')
    p, fmt, data = 12, None, None
    while p + 8 <= min(len(blob), size + 8):
        tag, length = struct.unpack_from('<4sI', blob, p)
        if p + 8 + length > len(blob):
            raise FormatError(kind, p, f'chunk {tag!r} runs past the end of the file')
        if tag == b'fmt ':
            fmt = _unpack(kind, '<HHIIHH', blob, p + 8)
        elif tag == b'data':
            data = length
        p += 8 + length + (length & 1)
    if fmt is None or data is None:
        raise FormatError(kind, 12, 'no fmt or no data chunk')
    return Wave(fmt[0], fmt[1], fmt[2], fmt[5], data)


# --- Rules, campaigns, scenarios ----------------------------------------------

def inflate(kind, blob, offset=0):
    try:
        return zlib.decompress(blob[offset:], -15)
    except zlib.error as error:
        raise FormatError(kind, offset, f'the deflated data is damaged ({error})') from None


def read_dat_version(blob):
    """A compressed dat's version string ("VER 5.7") and its inflated size."""
    body = inflate('DAT', blob)
    version = body[:8].split(b'\0')[0]
    if not re.fullmatch(rb'VER \d+\.\d+', version):
        raise FormatError('DAT', 0, f'version string {body[:8]!r} is not "VER N.N"')
    return version.decode('ascii'), len(body)


CAMPAIGN_NAME, CAMPAIGN_ENTRY = 256, 520


@dataclass
class CampaignScenario:
    name: str
    file: str
    offset: int
    size: int


def read_campaign(blob):
    kind = 'campaign'
    version = blob[:4]
    if not _DRS_VERSION.fullmatch(version):
        raise FormatError(kind, 0, f'version {version!r} is not "N.NN"')
    count = _unpack(kind, '<i', blob, 4 + CAMPAIGN_NAME)[0]
    table = 8 + CAMPAIGN_NAME
    if count < 0 or table + count * CAMPAIGN_ENTRY > len(blob):
        raise FormatError(kind, 4 + CAMPAIGN_NAME, f'{count} scenarios do not fit the file')
    scenarios = []
    for i in range(count):
        at = table + i * CAMPAIGN_ENTRY
        size, offset = _unpack(kind, '<ii', blob, at)
        name = blob[at + 8:at + 263].split(b'\0')[0].decode('latin1')
        file = blob[at + 263:at + 520].split(b'\0')[0].decode('latin1')
        if size <= 0 or offset < table + count * CAMPAIGN_ENTRY or offset + size > len(blob):
            raise FormatError(kind, at, f'scenario {i} at {offset}, {size} bytes, lies outside the file')
        scenarios.append(CampaignScenario(name, file, offset, size))
    return version.decode('ascii'), blob[4:4 + CAMPAIGN_NAME].split(b'\0')[0].decode('latin1'), scenarios


@dataclass
class ScenarioHeader:
    version: str                # the file's own, "1.21"
    header_version: int         # the uncompressed header's
    player_data_version: float  # at the start of the deflated body: 1.20, 1.22, 1.30
    next_unit_id: int
    body_bytes: int


def read_scenario_header(blob):
    kind = 'scenario'
    version = blob[:4]
    if not _DRS_VERSION.fullmatch(version):
        raise FormatError(kind, 0, f'version {version!r} is not "N.NN"')
    length = _unpack(kind, '<I', blob, 4)[0]
    if 8 + length > len(blob) or length < 4:
        raise FormatError(kind, 4, f'a header of {length} bytes does not fit')
    header_version = struct.unpack_from('<I', blob, 8)[0]
    body = inflate(kind, blob, 8 + length)
    next_id, player_data = _unpack(kind, '<If', body, 0)
    return ScenarioHeader(version.decode('ascii'), header_version, round(player_data, 4), next_id, len(body))


def read_language_strings(path):
    """{id: text} of a LANGUAGE.DLL's string resources."""
    import extract_language
    try:
        return {int(k): v for k, v in extract_language.extract(path).items()}
    except (struct.error, IndexError, ValueError) as error:
        raise FormatError('DLL', 0, f'its string resources cannot be read ({error})') from None
