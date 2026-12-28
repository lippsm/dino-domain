"""Draws the home screen icon (Tango the triceratops) without needing any extra software."""
import pathlib, struct, zlib

SIZE, S = 512, 3                                   # final size, smoothing
def oval(cx, cy, rx, ry): return lambda x, y: ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1
def box(x0, y0, w, h): return lambda x, y: x0 <= x <= x0+w and y0 <= y <= y0+h
def tri(a, b, c):
    side = lambda p, q, x, y: (q[0]-p[0])*(y-p[1]) - (q[1]-p[1])*(x-p[0])
    return lambda x, y: len({side(p, q, x, y) > 0 for p, q in ((a, b), (b, c), (c, a))}) == 1

DINO, CREAM = "ff7a59", "fff8e6"                    # same shapes as the game's 100 x 80 drawing
SHAPES = [(tri((32,44), (2,62), (36,62)), DINO), (box(34,56,10,20), DINO), (box(56,56,10,20), DINO),
          (oval(46,52,24,17), DINO), (oval(64,34,11,20), "ffd9a0"),
          (tri((72,24), (94,10), (81,26)), CREAM), (tri((82,36), (99,28), (89,39)), CREAM),
          (oval(72,34,15,13), DINO), (oval(74,30,4.5,4.5), "ffffff"), (oval(75,30,2.4,2.4), "222222")]

def color(px, py):
    x, y = px/SIZE*106 - 2.5, py/SIZE*106 - 9       # centre the dino in the square
    for inside, c in reversed(SHAPES):
        if inside(x, y): return bytes.fromhex(c)
    return bytes.fromhex("12406b" if y < 75 else "35b35a")

rows = bytearray()
for j in range(SIZE):
    rows.append(0)
    for i in range(SIZE):
        px = [color(i + (a+.5)/S, j + (b+.5)/S) for a in range(S) for b in range(S)]
        rows += bytes(sum(p[k] for p in px)//len(px) for k in range(3))
chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t+d))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b"")
out = pathlib.Path(__file__).resolve().parent.parent / "docs"
out.mkdir(exist_ok=True)
(out / "icon.png").write_bytes(png)
