"""Put the textures drawn by make_panel_art.py --sheets on one review picture.

Usage:
  python tools/make_contact_sheet.py LAYOUT.toml ARTDIR OUT.png [FOLDER_OR_ID ...]

ARTDIR is the OUTDIR make_panel_art.py wrote. With no FOLDER_OR_ID every sheet
of LAYOUT.toml is shown; otherwise only the sheets in those folders or with
those ids. Each texture is shown at its full 4x size above its id and palette.
"""
import sys
import tomllib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH, MARGIN, GAP, CAPTION = 2000, 28, 20, 24
BACKGROUND, CELL, EDGE = (30, 31, 34), (44, 46, 50), (66, 69, 75)
TEXT, TITLE = (205, 208, 214), (255, 206, 84)


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    layout = tomllib.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    art, out, wanted = Path(sys.argv[2]), sys.argv[3], set(sys.argv[4:])
    small, large = ImageFont.load_default(15), ImageFont.load_default(26)
    groups = {}
    for sheet in layout["sheet"]:
        if wanted and not wanted & {sheet["folder"], sheet["id"]}:
            continue
        x, y, w, h = sheet["rect"]
        for name in sheet["palettes"]:
            key = f"-{sheet['hash']}-{layout['palette'][name]['hash']}-"
            found = [p for p in (art / sheet["folder"]).glob("*.png")
                     if key in p.name and f"-{x}-{y}-{w}x{h}-" in p.name]
            if len(found) != 1:
                raise SystemExit(f"{sheet['id']} ({name}): {len(found)} files")
            groups.setdefault((sheet["folder"], sheet["hash"]), []).append(
                (Image.open(found[0]).convert("RGBA"), f"{sheet['id']} ({name})"))
    # First pass places everything, second pass draws.
    ops, y = [], MARGIN
    for (folder, digest), items in groups.items():
        ops.append(("title", MARGIN, y, f"{folder} / {digest}"))
        x, y, row = MARGIN, y + 40, 0
        for img, caption in items:
            w = max(img.width, round(small.getlength(caption))) + 16
            if x + w > WIDTH - MARGIN and row:
                x, y, row = MARGIN, y + row + GAP, 0
            ops.append(("cell", x, y, (img, caption, w)))
            x, row = x + w + GAP, max(row, img.height + 16 + CAPTION)
        y += row + GAP + 12
    page = Image.new("RGBA", (WIDTH, y + MARGIN), BACKGROUND + (255,))
    d = ImageDraw.Draw(page)
    for kind, x, y, data in ops:
        if kind == "title":
            d.text((x, y), data, font=large, fill=TITLE)
            continue
        img, caption, w = data
        d.rectangle([x, y, x + w - 1, y + img.height + 15 + CAPTION], fill=CELL, outline=EDGE)
        page.alpha_composite(img, (x + (w - img.width) // 2, y + 8))
        d.text((x + 8, y + img.height + 14), caption, font=small, fill=TEXT)
    page.convert("RGB").save(out, optimize=True)
    print(f"{sum(map(len, groups.values()))} textures on {out} {page.size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
