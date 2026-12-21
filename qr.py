#!/usr/bin/env python3
# QR code encoder - byte mode, version 3, ECC level L - pure Python, self-verified
# Usage: python3 qr.py "https://..." > output.svg   (encre: bleu charte #074D75)
import sys

URL = sys.argv[1] if len(sys.argv) > 1 else "https://leitremaconseil-debug.github.io/kim-j/"
INK = sys.argv[2] if len(sys.argv) > 2 else "#074D75"
assert len(URL) <= 55, "URL trop longue pour la version 3 ECC L"
VERSION = 3
SIZE = 17 + 4 * VERSION
DATA_CW = 55
ECC_CW = 15

EXP = [0] * 512
LOG = [0] * 256
x = 1
for i in range(255):
    EXP[i] = x
    LOG[x] = i
    x <<= 1
    if x & 0x100:
        x ^= 0x11D
for i in range(255, 512):
    EXP[i] = EXP[i - 255]

def gmul(a, b):
    if a == 0 or b == 0:
        return 0
    return EXP[LOG[a] + LOG[b]]

gen_hi = [1]
root = 1
for i in range(ECC_CW):
    new = [0] * (len(gen_hi) + 1)
    for j, c in enumerate(gen_hi):
        new[j] ^= c
        new[j + 1] ^= gmul(c, root)
    gen_hi = new
    root = gmul(root, 2)
assert len(gen_hi) == ECC_CW + 1 and gen_hi[0] == 1

def rs_remainder(data):
    rem = list(data) + [0] * ECC_CW
    for i in range(len(data)):
        coef = rem[i]
        if coef:
            for j in range(ECC_CW + 1):
                rem[i + j] ^= gmul(gen_hi[j], coef)
    return rem[len(data):]

def syndromes_ok(full):
    for j in range(ECC_CW):
        r = 0
        for c in full:
            r = gmul(r, EXP[j]) ^ c
        if r != 0:
            return False
    return True

bits = []
def append_bits(val, n):
    for i in range(n - 1, -1, -1):
        bits.append((val >> i) & 1)

data = URL.encode("latin-1")
append_bits(0b0100, 4)
append_bits(len(data), 8)
for b in data:
    append_bits(b, 8)
append_bits(0, min(4, DATA_CW * 8 - len(bits)))
while len(bits) % 8:
    bits.append(0)
codewords = []
for i in range(0, len(bits), 8):
    v = 0
    for b in bits[i:i + 8]:
        v = v * 2 + b
    codewords.append(v)
pad = [0xEC, 0x11]
k = 0
while len(codewords) < DATA_CW:
    codewords.append(pad[k % 2]); k += 1
ecc = rs_remainder(codewords)
full = codewords + ecc
assert syndromes_ok(full), "RS FAILED"
bits = []
for cw in full:
    append_bits(cw, 8)
all_bits = bits
assert len(all_bits) == 560

M = [[None] * SIZE for _ in range(SIZE)]

def place_finder(r0, c0):
    for dr in range(-1, 8):
        for dc in range(-1, 8):
            rr, cc = r0 + dr, c0 + dc
            if 0 <= rr < SIZE and 0 <= cc < SIZE:
                if dr in (-1, 7) or dc in (-1, 7):
                    M[rr][cc] = False
                else:
                    ring = dr in (0, 6) or dc in (0, 6)
                    core = 2 <= dr <= 4 and 2 <= dc <= 4
                    M[rr][cc] = ring or core

place_finder(0, 0)
place_finder(0, SIZE - 7)
place_finder(SIZE - 7, 0)
for i in range(8, SIZE - 8):
    M[6][i] = (i % 2 == 0)
    M[i][6] = (i % 2 == 0)
for dr in range(-2, 3):
    for dc in range(-2, 3):
        M[22 + dr][22 + dc] = (max(abs(dr), abs(dc)) != 1)
M[4 * VERSION + 9][8] = True

def is_function(r, c):
    if (r <= 8 and c <= 8) or (r <= 8 and c >= SIZE - 8) or (r >= SIZE - 8 and c <= 8):
        return True
    if r == 6 or c == 6:
        return True
    if 20 <= r <= 24 and 20 <= c <= 24:
        return True
    return False

FORMAT = set()
for c in range(9):
    if c != 6: FORMAT.add((8, c))
for r in range(9):
    if r != 6: FORMAT.add((r, 8))
for c in range(SIZE - 8, SIZE):
    FORMAT.add((8, c))
for r in range(SIZE - 7, SIZE):
    FORMAT.add((r, 8))
for (r, c) in FORMAT:
    M[r][c] = False

bit_iter = iter(all_bits)
upward = True
col = SIZE - 1
while col > 0:
    if col == 6:
        col -= 1
        continue
    rows = range(SIZE - 1, -1, -1) if upward else range(SIZE)
    for r in rows:
        for c in (col, col - 1):
            if not is_function(r, c) and (r, c) not in FORMAT:
                try:
                    M[r][c] = bool(next(bit_iter))
                except StopIteration:
                    M[r][c] = False
    col -= 2
    upward = not upward

try:
    next(bit_iter)
    sys.exit("ERROR: bits left over")
except StopIteration:
    pass

def mask_func(mid):
    return [
        lambda i, j: (i + j) % 2 == 0,
        lambda i, j: i % 2 == 0,
        lambda i, j: j % 3 == 0,
        lambda i, j: (i + j) % 3 == 0,
        lambda i, j: (i // 2 + j // 3) % 2 == 0,
        lambda i, j: (i * j) % 2 + (i * j) % 3 == 0,
        lambda i, j: ((i * j) % 2 + (i * j) % 3) % 2 == 0,
        lambda i, j: ((i + j) % 2 + (i * j) % 3) % 2 == 0,
    ][mid]

def format_bits(ecc_bits, mask):
    data = (ecc_bits << 3) | mask
    v = data << 10
    for i in range(14, 9, -1):
        if (v >> i) & 1:
            v ^= 0x537 << (i - 10)
    return ((data << 10) | v) ^ 0x5412

def build(mask):
    f = mask_func(mask)
    g = [row[:] for row in M]
    for r in range(SIZE):
        for c in range(SIZE):
            if not is_function(r, c) and f(r, c):
                g[r][c] = not g[r][c]
    fb = format_bits(0b01, mask)
    pos1 = [(8,0),(8,1),(8,2),(8,3),(8,4),(8,5),(8,7),(8,8),(7,8),(5,8),(4,8),(3,8),(2,8),(1,8),(0,8)]
    for idx, (r, c) in enumerate(pos1):
        g[r][c] = bool((fb >> (14 - idx)) & 1)
    for i in range(8):
        g[8][SIZE - 1 - i] = bool((fb >> (14 - i)) & 1)
    for i in range(8, 15):
        g[SIZE - 15 + i][8] = bool((fb >> (14 - i)) & 1)
    return g

def penalty(g):
    p = 0
    cols = [[g[r][c] for r in range(SIZE)] for c in range(SIZE)]
    for line in list(g) + cols:
        run = 1
        for i in range(1, SIZE):
            if line[i] == line[i-1]:
                run += 1
            else:
                if run >= 5: p += 3 + run - 5
                run = 1
        if run >= 5: p += 3 + run - 5
    for r in range(SIZE - 1):
        for c in range(SIZE - 1):
            if g[r][c] == g[r][c+1] == g[r+1][c] == g[r+1][c+1]:
                p += 3
    pat1 = [1,0,1,1,1,0,1,0,0,0]
    pat2 = pat1[::-1]
    def line_score(line):
        s = 0
        for i in range(len(line) - 9):
            seg = line[i:i+10]
            if seg == pat1 or seg == pat2:
                s += 40
        return s
    for i in range(SIZE):
        row = [1 if g[i][c] else 0 for c in range(SIZE)]
        colv = [1 if g[r][i] else 0 for r in range(SIZE)]
        p += line_score(row) + line_score(colv)
    dark = sum(1 for r in range(SIZE) for c in range(SIZE) if g[r][c])
    pct = dark * 100 // (SIZE * SIZE)
    p += 10 * (abs(pct - 50) // 5)
    return p

best = None
for m in range(8):
    g = build(m)
    s = penalty(g)
    if best is None or s < best[1]:
        best = (g, s, m)
grid, score, mask_used = best

def selftest(grid, mask):
    f = mask_func(mask)
    read = [[grid[r][c] for c in range(SIZE)] for r in range(SIZE)]
    for r in range(SIZE):
        for c in range(SIZE):
            if not is_function(r, c) and f(r, c):
                read[r][c] = not read[r][c]
    got = []
    upward = True
    col = SIZE - 1
    while col > 0:
        if col == 6:
            col -= 1
            continue
        rows = range(SIZE - 1, -1, -1) if upward else range(SIZE)
        for r in rows:
            for c in (col, col - 1):
                if not is_function(r, c) and (r, c) not in FORMAT:
                    got.append(1 if read[r][c] else 0)
        col -= 2
        upward = not upward
    cws = []
    for i in range(0, 560, 8):
        v = 0
        for b in got[i:i+8]:
            v = v * 2 + b
        cws.append(v)
    assert syndromes_ok(cws)
    assert cws[:DATA_CW] == codewords and cws[DATA_CW:] == ecc
    mode = int("".join(map(str, got[0:4])), 2)
    count = int("".join(map(str, got[4:12])), 2)
    text = b""
    for i in range(count):
        chunk = got[12+i*8:20+i*8]
        assert len(chunk) == 8
        text += bytes([int("".join(map(str, chunk)), 2)])
    assert mode == 4 and count == len(data) and text == data
    return True

selftest(grid, mask_used)

quiet = 4
dim = SIZE + 2 * quiet
d = []
for r in range(SIZE):
    for c in range(SIZE):
        if grid[r][c]:
            d.append("M%d %dh1v1h-1z" % (c + quiet, r + quiet))
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" shape-rendering="crispEdges">'
       '<rect width="%d" height="%d" fill="#ffffff"/><path fill="%s" d="%s"/></svg>'
       % (dim, dim, dim, dim, INK, "".join(d)))
sys.stderr.write("SELF-TEST OK mask=%d penalty=%d\n" % (mask_used, score))
print(svg)
