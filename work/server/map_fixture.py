"""Synthetic layouts consumed by the unmodified Heart renderer."""
import json
import struct
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[1] / 'data' / 'fixtures'


def fixture(name):
    return json.loads((FIXTURES / (name + '.json')).read_text(encoding='utf-8'))


MAPS = fixture('maps')
QUEST = fixture('quest')


def lines(*items):
    return ''.join(item + '\n' for item in items).encode()


def record(kind, body):
    return struct.pack('>HB', len(body) + 1, kind) + body


def number(value):
    if -128 <= value < 127:
        return struct.pack('b', value)
    return b'\x7f' + struct.pack('<H', value)


def field(value):
    data = value.encode()
    if len(data) > 126:
        raise ValueError('label too long')
    return bytes((129 + len(data),)) + data + b'\0'


def marker(stage):
    return ('!', '?', '·')[stage] + QUEST['npc']


def actor(name, sprite, identity, x, y):
    return record(4, field(name) + b''.join(map(number, (sprite * 10, 0, identity, x, y))))


def map_events(role):
    scene = role['scene']
    spec = MAPS[scene]
    width, height = spec['size']
    header = bytearray(20)
    header[2], header[14] = 1, 1
    header[18:20] = bytes((width, height))
    cells = bytearray((0, 0, 255, 15)) * (width * height)
    for x, y in spec['blocks']:
        cells[(y * width + x) * 4 + 3] = 0
    decorations = bytearray()
    building = spec['building']
    left, top = building['origin']
    tiles = list(spec['decor'])
    for row in range(building['rows']):
        for column in range(building['columns']):
            tiles.append((left + column, top + row, building['atlas'] * 64 + row * 8 + column))
    for index, (x, y, tile) in enumerate(tiles):
        decorations.extend(struct.pack('<BH', 0, tile))
        offset = (y * width + x) * 4
        cells[offset + 2] = index
        cells[offset + 3] |= 128
    header[6] = len(tiles)
    offset = len(header) + len(cells)
    for pos, address in ((4, offset), (8, offset + 4), (16, offset + 4 + len(decorations))):
        struct.pack_into('<H', header, pos, address)
    layout = header + cells + struct.pack('<HH', 0, spec['tileset']) + decorations
    layout += struct.pack('<BBH', *spec['portal'])
    key = scene + '.sj'
    packet = lines('<r>cdc ' + ','.join(map(str, spec['palette'])))
    packet += record(127, key.encode() + b'\0' + struct.pack('<H', len(layout)) + layout)
    packet += record(1, field(key))
    packet += actor(role['name'] + '【占位】', role['sprite'], 1, role['x'], role['y'])
    if scene == 'field':
        packet += actor(marker(role['quest']), QUEST['sprite'], QUEST['id'], *QUEST['position'])
        packet += lines(f"<r>npc {QUEST['id']}:!")
    return packet + lines('<title>' + spec['name'], '<r>walk 1', '<r>noenter', f"<r>exp {role['xp']},{QUEST['maximum']}")
