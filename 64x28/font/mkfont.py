"""Build the 5x8 monospaced 64-column font for the C64 KERNAL patch.
Letters, digits and punctuation come from the public-domain X11 'misc-fixed 5x8'
font; PETSCII graphics are drawn here. Output: font.bin (128 glyphs, screen codes
0-127 of the upper-case/graphics set), lfont.bin (26 lower-case letters),
preview.png. Each glyph = 8 bytes, pixels in bits 7..3 (bit 7 = left)."""
import gzip, io, os
from PIL import PcfFontFile, Image
pcf = PcfFontFile.PcfFontFile(io.BytesIO(gzip.open(
    '/usr/share/fonts/X11/misc/5x7-ISO8859-1.pcf.gz').read()), "iso8859-1")

def x11(ch):                  # 5x7 glyph, padded with an empty 8th row
    im = pcf.glyph[ord(ch)][3]
    return [[1 if im.getpixel((x, y)) else 0 for x in range(5)] for y in range(7)] + [[0]*5]

def blank(): return [[0]*5 for _ in range(8)]
def art(*rows):              # 8 strings of 5 chars, '#' = pixel
    assert len(rows) == 8 and all(len(r) == 5 for r in rows), rows
    return [[1 if c == '#' else 0 for c in r] for r in rows]
def rect(x0, y0, x1, y1, g=None):
    g = g or blank()
    for y in range(y0, y1+1):
        for x in range(x0, x1+1): g[y][x] = 1
    return g
def hl(r0, r1, x0=0, x1=4, g=None): return rect(x0, r0, x1, r1, g)
def vl(c, y0=0, y1=7, g=None):      return rect(c, y0, c, y1, g)
def merge(*gs):
    g = blank()
    for h in gs:
        for y in range(8):
            for x in range(5): g[y][x] |= h[y][x]
    return g

G = {}
# --- 0..63: text characters
G[0] = x11('@')
for i in range(26): G[1+i] = x11(chr(65+i))
G[27] = x11('['); G[28] = x11('£'); G[29] = x11(']')
G[30] = art("..#..", ".###.", "#.#.#", "..#..", "..#..", "..#..", "..#..", ".....")  # up arrow
G[31] = art(".....", "..#..", ".#...", "#####", ".#...", "..#..", ".....", ".....")  # left arrow
for c in range(32, 64): G[c] = x11(chr(c))
G[ord('.')] = art(".....", ".....", ".....", ".....", ".##..", ".##..", ".....", ".....")
G[ord('Y') - 64] = art("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", ".....", ".....")  # wide Y, as in 5x8
G[ord('0')] = art(".##..", "#..#.", "#.##.", "##.#.", "#..#.", ".##..", ".....", ".....")  # O with a slash
G[ord(',')] = art(".....", ".....", ".....", ".....", ".##..", ".##..", ".#...", ".....")

# --- 64..127: PETSCII graphics (own drawings for a 5-pixel cell)
H = {0x40: (3, 4), 0x43: (3, 4), 0x44: (2, 3), 0x45: (1, 2), 0x46: (4, 5), 0x52: (5, 6),
     0x63: (0, 0), 0x64: (7, 7)}
for k, (a, b) in H.items(): G[k] = hl(a, b)
V = {0x42: 2, 0x5D: 2, 0x47: 1, 0x48: 3, 0x54: 1, 0x59: 3, 0x65: 0, 0x74: 0, 0x67: 4, 0x6A: 4}
for k, c in V.items(): G[k] = vl(c)
G[0x41] = art("..#..", ".###.", "#####", "#####", ".###.", "..#..", ".###.", ".....")  # spade
G[0x53] = art(".#.#.", "#####", "#####", "#####", ".###.", "..#..", ".....", ".....")  # heart
G[0x58] = art("..#..", ".###.", "..#..", "##.##", "##.##", "..#..", ".###.", ".....")  # club
G[0x5A] = art("..#..", ".###.", "#####", "#####", ".###.", "..#..", ".....", ".....")  # diamond
G[0x51] = art(".....", ".###.", "#####", "#####", "#####", ".###.", ".....", ".....")  # ball
G[0x57] = art(".....", ".###.", "#...#", "#...#", "#...#", ".###.", ".....", ".....")  # circle
G[0x5E] = art(".....", ".....", "....#", "#####", ".#.#.", ".#.#.", ".#.#.", ".....")  # pi
G[0x49] = art(".....", ".....", ".....", "##...", "###..", "..#..", "..#..", "..#..")  # arc down-left
G[0x4A] = art("..#..", "..#..", "..#..", "..###", "...##", ".....", ".....", ".....")  # arc up-right
G[0x4B] = art("..#..", "..#..", "..#..", "###..", "##...", ".....", ".....", ".....")  # arc up-left
G[0x55] = art(".....", ".....", ".....", "...##", "..###", "..#..", "..#..", "..#..")  # arc down-right
G[0x4D] = art("#....", "##...", ".#...", ".##..", "..##.", "...#.", "...##", "....#")  # \
G[0x4E] = art("....#", "...##", "...#.", "..##.", ".##..", ".#...", "##...", "#....")  # /
G[0x56] = merge(G[0x4D], G[0x4E])                                                       # X
G[0x4C] = merge(vl(0), hl(6, 7))
G[0x4F] = merge(vl(0), hl(0, 1))
G[0x50] = merge(vl(4), hl(0, 1))
G[0x7A] = merge(vl(4), hl(6, 7))
G[0x5B] = merge(vl(2), hl(3, 4))                       # +
G[0x6B] = merge(vl(2), hl(3, 4, 2, 4))                 # |-
G[0x73] = merge(vl(2), hl(3, 4, 0, 2))                 # -|
G[0x71] = merge(vl(2, 0, 4), hl(3, 4))                 # _|_
G[0x72] = merge(vl(2, 3, 7), hl(3, 4))                 # T
G[0x6D] = merge(vl(2, 0, 4), hl(3, 4, 2, 4))           # L
G[0x7D] = merge(vl(2, 0, 4), hl(3, 4, 0, 2))           # _|
G[0x70] = merge(vl(2, 3, 7), hl(3, 4, 2, 4))           # r
G[0x6E] = merge(vl(2, 3, 7), hl(3, 4, 0, 2))           # 7
G[0x60] = blank()
G[0x61] = rect(0, 0, 2, 7)                             # left half
G[0x62] = rect(0, 4, 4, 7)                             # lower half
G[0x75] = rect(0, 0, 1, 7)                             # left 3/8
G[0x76] = rect(3, 0, 4, 7)                             # right 3/8
G[0x77] = rect(0, 0, 4, 1); G[0x78] = rect(0, 0, 4, 2)
G[0x79] = rect(0, 5, 4, 7); G[0x6F] = rect(0, 6, 4, 7)
G[0x6C] = rect(3, 4, 4, 7); G[0x7B] = rect(0, 4, 2, 7)
G[0x7C] = rect(3, 0, 4, 3); G[0x7E] = rect(0, 0, 2, 3)
G[0x7F] = merge(G[0x7E], G[0x6C])
chk = [[(x + y) & 1 for x in range(5)] for y in range(8)]
G[0x66] = chk
G[0x68] = [r if y >= 4 else [0]*5 for y, r in enumerate(chk)]
G[0x5C] = [[v if x <= 2 else 0 for x, v in enumerate(r)] for r in chk]
G[0x69] = [[1 if x + (y*5)//8 <= 4 else 0 for x in range(5)] for y in range(8)]   # upper-left triangle
G[0x5F] = [[1 if x >= (y*5)//8 else 0 for x in range(5)] for y in range(8)]       # upper-right triangle
assert sorted(G) == list(range(128)), set(range(128)) - set(G)

# ---- squeeze the graphics (drawn for 8 lines) into 7 lines
def to7(g):
    if not any(g[7]): return g[:7] + [[0]*5]          # bottom line empty: drop it
    return g[:4] + g[5:] + [[0]*5]                   # else drop line 4
G[30] = to7(G[30]); G[31] = to7(G[31])
for c in range(64, 128): G[c] = to7(G[c])
chk = [[(x + y) & 1 for x in range(5)] for y in range(7)] + [[0]*5]
G[0x66] = chk
G[0x68] = [r if 4 <= y < 7 else [0]*5 for y, r in enumerate(chk)]
G[0x5C] = [[v if x <= 2 else 0 for x, v in enumerate(r)] for r in chk]
G[0x69] = [[1 if x + (y*5)//7 <= 4 else 0 for x in range(5)] for y in range(7)] + [[0]*5]
G[0x5F] = [[1 if x >= (y*5)//7 else 0 for x in range(5)] for y in range(7)] + [[0]*5]

# ROM format: one bitstream, 7 rows x 5 bits per character, left pixel
# first; upper-case/graphics set (128) followed by the 26 lower-case letters
L = [x11(chr(97+i)) for i in range(26)]
L[ord('m')-97] = art(".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", ".....", ".....")
L[ord('w')-97] = art(".....", ".....", "#...#", "#.#.#", "#.#.#", ".#.#.", ".....", ".....")
bits = []
for g in [G[i] for i in range(128)] + L:
    assert not any(g[7]), "row 8 must be empty"
    for y in range(7):
        bits += g[y]
bits += [0] * (-len(bits) % 8)
data = bytes(int(''.join(map(str, bits[i:i+8])), 2) for i in range(0, len(bits), 8))
open('font.bin', 'wb').write(data)
if os.path.exists('lfont.bin'): os.remove('lfont.bin')

# preview: upper set, lower letters below, scaled x4
im = Image.new('L', (32*6, 5*9), 40)
for i in range(128):
    for y in range(8):
        for x in range(5):
            if G[i][y][x]: im.putpixel(((i % 32)*6+x, (i//32)*9+y), 255)
for i in range(26):
    for y in range(8):
        for x in range(5):
            if L[i][y][x]: im.putpixel((i*6+x, 4*9+y), 255)
im.resize((im.width*4, im.height*4), Image.NEAREST).save('preview.png')
print('ok', len(G))
