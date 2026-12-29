#!/usr/bin/env python3
"""Draws the save icons and the sqdecoder picture into public/img. Run it after changing a drawing.

An icon is three frames of 16x16, side by side."""
import math, struct, zlib
from pathlib import Path

OUT = Path(__file__).parent.parent / 'public/img'

def save(name, w, h, dots):
    rows = b''.join(b'\0' + b''.join(bytes.fromhex(c + 'ff') if (c := dots.get((x, y))) else b'\0' * 4 for x in range(w)) for y in range(h))
    chunk = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    (OUT / f'{name}.png').write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 6, 0, 0, 0))
                                      + chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b''))

def strip(name, frames):
    save(name, 48, 16, {(x + 16 * i, y): c for i, f in enumerate(frames) for (x, y), c in f.items()})

def round_icon(colour):
    """colour(distance from the middle, angle in degrees) for each dot of a circle."""
    dots = {}
    for y in range(16):
        for x in range(16):
            a, b = x - 7.5, y - 7.5
            if (r := math.hypot(a, b)) < 7.9 and (c := colour(r, math.degrees(math.atan2(b, a)) % 360)):
                dots[x, y] = c
    return dots

def disc(turn):
    def colour(r, t):
        t = (t - turn) % 180
        if r < 1.3: return None
        if r < 2.6 or r > 7.2: return '8c94ac'
        return 'ff9ad5' if t < 28 else '8df0ff' if t < 52 else 'dfe3f0'
    return round_icon(colour)

def dvd(turn):
    """A recordable DVD: violet, with a gold and pink shine going round."""
    def colour(r, t):
        t = (t - turn) % 180
        if r < 1.3: return None
        if r < 2.6 or r > 7.2: return '8c94ac'
        return 'fff0a0' if t < 28 else 'ff9ad5' if t < 52 else 'a98ee8'
    return round_icon(colour)

def record(turn):
    def colour(r, t):
        if r < .9: return 'ffffff'
        if r < 3.4: return 'fff0c8' if (t - turn) % 360 < 90 and r > 1.5 else 'ffb848'
        if 285 < t < 320 or 105 < t < 140: return '6a6a78'
        return '2a2a36' if int(r) % 2 else '0c0c12'
    return round_icon(colour)

def gauge(needle):
    """The dial starts at the lower left (140 degrees) and ends at the lower right (400)."""
    def colour(r, t):
        t = t if t > 90 else t + 360
        if r > 7: return '5b6478'
        if r > 4.6 and 140 <= t <= 400: return 'ff4a6a' if t > 345 else '2fe3ea' if t <= needle else '1d4a5c'
        return '0b0d16'
    dots = round_icon(colour)
    for i in range(10):
        a = math.radians(needle)
        dots[int(8 + math.cos(a) * i / 2), int(8 + math.sin(a) * i / 2)] = 'ffffff'
    return dots

COLOURS = {'w': 'ffffff', 'b': '2a78c8', 'k': '17121f', 'g': 'c8ccd8', 'd': '6b7084', 'p': 'ff6bb0', 'n': '8a4a20', 'c': '8df0ff', 's': '7ab8f0', 'y': 'fff0a0'}

def art(rows):
    return {(x, y): COLOURS[c] for y, row in enumerate(rows.split()) for x, c in enumerate(row) if c != '.'}

def linkedin(shine):
    dots = art('''................ .bbbbbbbbbbbbbb. .bbbbbbbbbbbbbb. .bbwwbbbbbbbbbb. .bbwwbbbbbbbbbb. .bbbbbbbbbbbbbb.
        .bbwwbwwbwwwbbb. .bbwwbwwwwwwwbb. .bbwwbwwwbbwwbb. .bbwwbwwbbbwwbb. .bbwwbwwbbbwwbb. .bbwwbwwbbbwwbb.
        .bbwwbwwbbbwwbb. .bbbbbbbbbbbbbb. .bbbbbbbbbbbbbb. ................''')
    return {(x, y): COLOURS['s'] if c == COLOURS['b'] and shine <= x + y < shine + 3 else c for (x, y), c in dots.items()}

def github(gap):
    dots = {(x, y): '6b7084' if x in (1, 14) or y in (1, 14) else '17121f' for y in range(1, 15) for x in range(1, 15)}
    for y in range(-2, 3):
        for w in (0, 1):
            dots[4 - gap + abs(y) + w - 1, 7 + y] = dots[12 + gap - abs(y) - w, 7 + y] = 'ffffff'
    return dots

def instagram(flash):
    dots = art('''................ ................ .....gggggg..... ....gggggggg.... .gggggggggggggg. .gppggkkkkggggg. .gppgkkcckkgggg.
        .ggggkccbbkgggg. .kkkkkcbbbkkkkk. .kkkkkbbbbkkkkk. .kkkkkkbbkkkkkk. .kkkkkkkkkkkkkk. .gggggggggggggg. ................ ................ ................''')
    if flash:
        dots |= art('''................ ..y......y...... ...y....y....... ................ ................ .gyygg.......... .gyygg..........''')
        dots |= {(x, y): 'ffffff' for x in (7, 8) for y in (7, 8)}
    return dots

def tip(sway):
    cup = '................ ................ ................ ................ ..wwwwwwwwwww... ..wnnnnnnnnnwww. ..wwwwwwwwwwwgw. ..wwwwppwppwwgw. ..wwwwpppppwwgw. ..wwwwwpppwwww.. ..wwwwwwpwwwww.. ...wwwwwwwww.... ....wwwwwww..... ..ggggggggggg... ................ ................'
    dots = art(cup)
    for y in range(3):
        for x in (5, 9):
            dots[x + (y + sway) % 2, y] = 'c8ccd8'
    return dots

def quad():
    """A record with a speaker in each corner of the room, seen from above."""
    speakers = [(24, 22), (136, 22), (24, 98), (136, 98)]
    dots = {(x, y): '24103a' if x % 8 == 0 or y % 8 == 0 else '1a0a28' for x in range(160) for y in range(120)}
    for (x, y) in dots:
        r = math.hypot(x - 79.5, y - 59.5)
        if r < 30:
            dots[x, y] = 'ffffff' if r < 1.5 else 'ffb848' if r < 10 else '33333f' if int(r) % 4 == 0 else '0c0c12'
        elif r > 31:
            for a, b in speakers:
                q = math.hypot(x - a, y - b)
                if 20 < q < 58 and int(q) % 9 == 0 and (x - a) * (80 - a) > 0 and (y - b) * (60 - b) > 0:
                    dots[x, y] = 'a63bea'
    for a, b in speakers:
        for x in range(-12, 12):
            for y in range(-16, 16):
                r = math.hypot(x + .5, y - 3.5)
                dots[a + x, b + y] = ('8c94ac' if x in (-12, 11) or y in (-16, 15) else 'c8ccd8' if r < 3 or (-3 <= x < 3 and -13 <= y < -8)
                                      else '111111' if r < 7.4 else '555555' if r < 8.6 else '3a2a20')
    return dots

save('icon', 32, 32, {(x, y): c for (a, b), c in disc(100).items() for x in (2 * a, 2 * a + 1) for y in (2 * b, 2 * b + 1)})
strip('disctwo', [disc(t) for t in (100, 160, 220)])
strip('dvdtwo', [dvd(t) for t in (100, 160, 220)])
strip('pspdash', [gauge(t) for t in (200, 280, 350)])
strip('sqdecoder', [record(t) for t in (0, 120, 240)])
strip('linkedin', [linkedin(s) for s in (-9, 8, 18)])
strip('github', [github(g) for g in (0, 1, 0)])
strip('instagram', [instagram(f) for f in (0, 0, 1)])
strip('tip', [tip(s) for s in (0, 1, 0)])
save('quad', 160, 120, quad())
