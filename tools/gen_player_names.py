"""Build the English player-name table compiled into src/pp95_names.c.

Usage: python tools/gen_player_names.py translations/pp95_players_en.toml OUT.inc [PREVIEW.png]

Each [[player]] entry gives the three glyph codes the game stores in the player
record and the English name. Every distinct name is pre-rendered here into the
game's name-box format: three 16x16 4bpp cells (48x16), index 1 for the face
and index 2 for the outline and its bottom-right shadow, centred. Letters are
bold (2-pixel vertical stems) as far as the name's width allows. The optional
PREVIEW.png shows every name as it will appear (authoring aid; needs Pillow).
"""
import sys
import tomllib
from pathlib import Path

BOX_W, BOX_H = 48, 16
TOP = 2              # first face row in the cell
FACE, OUTLINE = 1, 2

# Proportional font, 11 rows: rows 0-8 stand on the baseline, rows 9-10 are
# descenders. Capitals are 9 rows tall, lower case 6. '#' is a lit pixel.
_GLYPHS = """
A .##. #..# #..# #..# #### #..# #..# #..# #..# .... ....
B ###. #..# #..# #..# ###. #..# #..# #..# ###. .... ....
C .##. #..# #... #... #... #... #... #..# .##. .... ....
D ###. #..# #..# #..# #..# #..# #..# #..# ###. .... ....
E #### #... #... #... ###. #... #... #... #### .... ....
F #### #... #... #... ###. #... #... #... #... .... ....
G .##. #..# #... #... #.## #..# #..# #..# .### .... ....
H #..# #..# #..# #..# #### #..# #..# #..# #..# .... ....
I ### .#. .#. .#. .#. .#. .#. .#. ### ... ...
J ..## ...# ...# ...# ...# ...# #..# #..# .##. .... ....
K #..# #..# #.#. #.#. ##.. #.#. #.#. #..# #..# .... ....
L #... #... #... #... #... #... #... #... #### .... ....
M #...# ##.## #.#.# #.#.# #...# #...# #...# #...# #...# ..... .....
N #..# ##.# ##.# #.## #.## #..# #..# #..# #..# .... ....
O .##. #..# #..# #..# #..# #..# #..# #..# .##. .... ....
P ###. #..# #..# #..# ###. #... #... #... #... .... ....
Q .##. #..# #..# #..# #..# #..# #.## #..# .##. ...# ....
R ###. #..# #..# #..# ###. #.#. #..# #..# #..# .... ....
S .##. #..# #... #... .##. ...# ...# #..# .##. .... ....
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#.. ..#.. ..#.. ..... .....
U #..# #..# #..# #..# #..# #..# #..# #..# .##. .... ....
V #...# #...# #...# #...# #...# .#.#. .#.#. .#.#. ..#.. ..... .....
W #...# #...# #...# #...# #.#.# #.#.# #.#.# ##.## #...# ..... .....
X #..# #..# #..# .##. .##. .##. #..# #..# #..# .... ....
Y #...# #...# .#.#. .#.#. ..#.. ..#.. ..#.. ..#.. ..#.. ..... .....
Z #### ...# ...# ..#. .##. .#.. #... #... #### .... ....
a ... ... ... ##. ..# .## #.# #.# .## ... ...
b #.. #.. #.. ##. #.# #.# #.# #.# ##. ... ...
c ... ... ... .## #.. #.. #.. #.. .## ... ...
d ..# ..# ..# .## #.# #.# #.# #.# .## ... ...
e ... ... ... .#. #.# ### #.. #.. .## ... ...
f .## #.. #.. ##. #.. #.. #.. #.. #.. ... ...
g ... ... ... .## #.# #.# #.# #.# .## ..# ##.
h #.. #.. #.. ##. #.# #.# #.# #.# #.# ... ...
i . # . # # # # # # . .
j .. .# .. .# .# .# .# .# .# .# #.
k #.. #.. #.. #.# #.# ##. #.# #.# #.# ... ...
l # # # # # # # # # . .
m ..... ..... ..... ####. #.#.# #.#.# #.#.# #.#.# #.#.# ..... .....
n ... ... ... ##. #.# #.# #.# #.# #.# ... ...
o ... ... ... .#. #.# #.# #.# #.# .#. ... ...
p ... ... ... ##. #.# #.# #.# #.# ##. #.. #..
q ... ... ... .## #.# #.# #.# #.# .## ..# ..#
r ... ... ... #.# ##. #.. #.. #.. #.. ... ...
s ... ... ... .## #.. #.. .#. ..# ##. ... ...
t ... #.. #.. ### #.. #.. #.. #.. .## ... ...
u ... ... ... #.# #.# #.# #.# #.# .## ... ...
v ... ... ... #.# #.# #.# #.# .#. .#. ... ...
w ..... ..... ..... #...# #...# #.#.# #.#.# #.#.# .#.#. ..... .....
x ... ... ... #.# #.# .#. .#. #.# #.# ... ...
y ... ... ... #.# #.# #.# #.# #.# .## ..# ##.
z ... ... ... ### ..# .#. .#. #.. ### ... ...
. . . . . . . . . # . .
- .. .. .. .. .. ## .. .. .. .. ..
' # # . . . . . . . . .
"""
FONT = {}
for line in _GLYPHS.strip().splitlines():
    ch, *rows = line.split(" ")
    assert len(rows) == 11 and len({len(r) for r in rows}) == 1, ch
    FONT[ch] = rows
SPACE = 2

# Bold weights are made from the glyphs above by doubling stem columns. Columns
# listed here replace the default (first and last); '' keeps the glyph as it is.
_STEMS = {"I": "1", "T": "2", "Y": "2", "L": "0", "E": "0", "F": "0", "J": "3",
          "i": "0", "l": "0", "j": "1", "t": "0", "r": "0", "f": "0", "k": "0",
          ".": "0", "'": "0", "-": ""}


def embolden(ch: str, columns: list[int]) -> list[str]:
    """Double `columns`. A doubled blank beside a lit pixel is lit on the inner
    side, so rounded corners stay one pixel."""
    out = []
    for row in FONT[ch]:
        cells = ""
        for i, p in enumerate(row):
            if i not in columns:
                cells += p
            elif p == "#":
                cells += "##"
            elif i == 0 and row[1:2] == "#":
                cells += ".#"
            elif i == len(row) - 1 and i > 0 and row[i - 1] == "#":
                cells += "#."
            else:
                cells += ".."
        out.append(cells)
    return out


def weight(ch: str, level: int) -> list[str]:
    """level 2: every stem doubled; 1: the left stem only; 0: as drawn."""
    last = len(FONT[ch][0]) - 1
    columns = [int(c) for c in _STEMS[ch]] if ch in _STEMS else sorted({0, last})
    return embolden(ch, columns[:level])


# (capitals, lower case), boldest first: the first that fits the box is used.
WEIGHTS = [(2, 2), (2, 1), (1, 1), (2, 0), (1, 0), (0, 0)]


def render(text: str):
    """48x16 grid of palette indices, or None when the name is too wide."""
    for c in text:
        if c != " " and c not in FONT:
            raise SystemExit(f"character {c!r} in {text!r} has no glyph")
    for caps, lower in WEIGHTS:
        glyphs = [None if c == " " else weight(c, lower if c.islower() else caps) for c in text]
        width = sum(SPACE if g is None else len(g[0]) for g in glyphs) + len(text) - 1
        if width <= BOX_W - 2:       # keep a column for the outline on each side
            break
    else:
        return None, width
    grid = [[0] * BOX_W for _ in range(BOX_H)]
    x = (BOX_W - width) // 2
    for rows in glyphs:
        if rows is None:
            x += SPACE + 1
            continue
        for r, row in enumerate(rows):
            for i, p in enumerate(row):
                if p == "#":
                    grid[TOP + r][x + i] = FACE
        x += len(rows[0]) + 1
    # Outline on all eight sides, plus one pixel further down and right.
    around = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)] + [(2, 1), (1, 2), (2, 2)]
    for y in range(BOX_H):
        for x in range(BOX_W):
            if grid[y][x] != FACE:
                continue
            for dy, dx in around:
                yy, xx = y + dy, x + dx
                if 0 <= yy < BOX_H and 0 <= xx < BOX_W and grid[yy][xx] == 0:
                    grid[yy][xx] = OUTLINE
    return grid, width


def cells_bytes(grid) -> bytes:
    """Three 16x16 4bpp cells, rows of 8 bytes, low nibble = left pixel."""
    out = bytearray()
    for cell in range(3):
        for y in range(BOX_H):
            for x in range(0, 16, 2):
                a, b = grid[y][cell * 16 + x], grid[y][cell * 16 + x + 1]
                out.append(a | (b << 4))
    return bytes(out)


def main() -> int:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    preview = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    players = tomllib.loads(src.read_text(encoding="utf-8")).get("player", [])
    by_codes, names = {}, []
    for p in players:
        where = f"team {p.get('team')} slot {p.get('slot')}"
        codes, en = tuple(p.get("codes", ())), p.get("en", "")
        if len(codes) != 3 or not all(0 <= c <= 0xFFFF for c in codes) or not en:
            raise SystemExit(f"{src}: {where} needs three codes and en")
        if codes in by_codes:
            if by_codes[codes] != en:
                raise SystemExit(f"{src}: {where}: codes already named {by_codes[codes]!r}, not {en!r}")
            continue
        by_codes[codes] = en
        if en not in names:
            names.append(en)
    images = {}
    for en in names:
        grid, width = render(en)
        if grid is None:
            raise SystemExit(f"{src}: {en!r} is {width} pixels wide; the name box holds {BOX_W - 2}")
        images[en] = grid
    index = {en: i for i, en in enumerate(names)}
    lines = [f"/* Generated by tools/gen_player_names.py from {src.name}; do not edit. */",
             f"#define PP95_NAME_COUNT {len(names)}",
             f"#define PP95_KEY_COUNT {len(by_codes)}",
             "static const uint8_t k_name_cells[PP95_NAME_COUNT][384] = {"]
    for en in names:
        data = cells_bytes(images[en])
        lines.append(f"    {{ /* {en} */")
        for i in range(0, len(data), 24):
            lines.append("        " + ",".join("0x%02X" % b for b in data[i:i + 24]) + ",")
        lines.append("    },")
    lines.append("};")
    lines.append("static const PP95NameKey k_name_keys[PP95_KEY_COUNT] = {")
    for codes, en in sorted(by_codes.items()):
        lines.append("    { 0x%04X, 0x%04X, 0x%04X, %d }, /* %s */" % (*codes, index[en], en))
    lines.append("};")
    text = "\n".join(lines) + "\n"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or out.read_text(encoding="ascii") != text:
        out.write_text(text, encoding="ascii", newline="\n")
    if preview:
        from PIL import Image
        cols = 6
        img = Image.new("RGB", (cols * (BOX_W + 4), (len(names) + cols - 1) // cols * (BOX_H + 4)),
                        (90, 90, 90))
        pal = {0: (49, 140, 255), FACE: (255, 255, 255), OUTLINE: (16, 16, 16)}
        for n, en in enumerate(names):
            ox, oy = (n % cols) * (BOX_W + 4) + 2, (n // cols) * (BOX_H + 4) + 2
            for y, row in enumerate(images[en]):
                for x, v in enumerate(row):
                    img.putpixel((ox + x, oy + y), pal[v])
        img.resize((img.width * 3, img.height * 3), Image.NEAREST).save(preview)
    return 0


if __name__ == "__main__":
    sys.exit(main())
