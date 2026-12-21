"""Make English replacements for the game's text textures.

Usage:
  python tools/make_panel_art.py DUMP.png OUT.png FONT.ttf SPEC [SPEC ...]
  python tools/make_panel_art.py --sheets LAYOUT.toml OUTDIR FONT.ttf

The first form edits a dumped team or stadium panel. The second draws the
banners, buttons, badges and match labels listed in LAYOUT.toml
(translations/pp95_graphics_en.toml) from scratch: no dump is needed, and
everything is drawn in palette indices, so one layout gives every colour
variant the game uses.

Panels:

DUMP.png is an original texture from the HD texture dumper (native size).
Each SPEC clears a band to the panel colour and draws text in the game's panel
style (outline and drop shadow). A SPEC is either

  "Y:TEXT"            the 16 native rows from row Y, full width except the
                      last column, yellow gradient text, left-aligned;
  "k=v,k=v,...:TEXT"  with keys y, h (rows, default 16), x0, x1 (columns,
                      x1 exclusive; default 0 and width-1), align (l, c or r)
                      style (yellow or white) and line (1 repaints the
                      band's first row as the cyan divider line and draws
                      the text in the rows below it).

The result is written at 4x the native size, so the OpenGL renderer shows it
sharp at 4x resolution. OUT.png must keep the dump's filename for the texture
to match.
"""
import sys
import tomllib
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

SCALE = 4
PANEL = (49, 140, 255, 255)          # panel blue (PSX 0x7E26)
OUTLINE = (0, 0, 90, 255)            # 0x2C00
SHADOW = (25, 58, 173, 255)          # 0x54E3
DIVIDER = (115, 239, 206, 255)       # cyan line above stadium titles
GRADIENT = [(255, 255, 0), (255, 222, 0), (255, 181, 0), (255, 140, 0), (255, 99, 0)]


def gradient_colour(t: float):
    t = min(max(t, 0.0), 1.0) * (len(GRADIENT) - 1)
    i = min(int(t), len(GRADIENT) - 2)
    f = t - i
    a, b = GRADIENT[i], GRADIENT[i + 1]
    return tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3)) + (255,)


def parse_spec(spec: str, width: int) -> dict:
    head, text = spec.split(":", 1)
    opts = {"y": 0, "h": 16, "x0": 0, "x1": width - 1, "align": "l", "style": "yellow",
            "line": 0}
    if "=" in head:
        for item in head.split(","):
            k, v = item.split("=", 1)
            opts[k] = v if k in ("align", "style") else int(v)
    else:
        opts["y"] = int(head)
    opts["text"] = text
    return opts


def draw_band(img: Image.Image, spec: dict, font_path: str) -> None:
    text = spec["text"]
    if spec["line"]:
        ImageDraw.Draw(img).rectangle([spec["x0"] * SCALE, spec["y"] * SCALE,
                                       spec["x1"] * SCALE - 1, (spec["y"] + 1) * SCALE - 1],
                                      fill=DIVIDER)
        spec = dict(spec, y=spec["y"] + 1, h=spec["h"] - 1, line=0)
    left, right = spec["x0"] * SCALE, spec["x1"] * SCALE
    top, height = spec["y"] * SCALE, spec["h"] * SCALE
    w = right - left
    ImageDraw.Draw(img).rectangle([left, top, right - 1, top + height - 1], fill=PANEL)
    if not text:
        return
    size = height - 14
    stroke = SCALE
    while True:
        font = ImageFont.truetype(font_path, size)
        box = font.getbbox(text, stroke_width=stroke)
        if box[2] - box[0] + SCALE * 4 <= w or size <= 12:
            break
        size -= 1
    text_w, text_h = box[2] - box[0], box[3] - box[1]
    if spec["align"] == "c":
        x = left + (w - text_w - SCALE) // 2 - box[0]
    elif spec["align"] == "r":
        x = right - 2 * SCALE - text_w - box[0]
    else:
        x = left + 2 * SCALE - box[0]
    y = top + (height - text_h) // 2 - box[1] - SCALE // 2
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Drop shadow, then outline, then the face.
    d.text((x + SCALE, y + SCALE), text, font=font, fill=SHADOW, stroke_width=stroke,
           stroke_fill=SHADOW)
    d.text((x, y), text, font=font, fill=OUTLINE, stroke_width=stroke, stroke_fill=OUTLINE)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
    if spec["style"] == "white":
        face = Image.new("RGBA", img.size, (255, 255, 255, 255))
    else:
        face = Image.new("RGBA", img.size, (0, 0, 0, 0))
        fp = face.load()
        for yy in range(top, top + height):
            c = gradient_colour((yy - top - 6) / (height - 16))
            for xx in range(left, right):
                fp[xx, yy] = c
    layer.paste(face, (0, 0), mask)
    band = layer.crop((left, top, right, top + height))
    img.alpha_composite(band, (left, top))


# ---- sheets: banners, buttons, badges and match labels ---------------------
#
# A sheet is drawn as an "L" image of palette indices at SCALE times the native
# size. Shapes (bevel, pill, badge, ring, fill) come first, then labels.

def shifted(mask: Image.Image, dx: int, dy: int) -> Image.Image:
    out = Image.new("L", mask.size, 0)
    out.paste(mask, (dx, dy))
    return out


def grown(mask: Image.Image, radius: int) -> Image.Image:
    """`mask` widened by a round brush: the arcade outline."""
    out = mask.copy()
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if (dx or dy) and dx * dx + dy * dy <= radius * radius + 1:
                out = ImageChops.lighter(out, shifted(mask, dx, dy))
    return out


def draw_shape(img: Image.Image, origin: tuple, shape: dict) -> None:
    """Background of a label. `tones` are [highlight, fill, shade, edge]."""
    x, y, w, h = shape["box"]
    x0, y0 = (x - origin[0]) * SCALE, (y - origin[1]) * SCALE
    x1, y1 = x0 + w * SCALE, y0 + h * SCALE
    d = ImageDraw.Draw(img)
    kind = shape["kind"]
    if kind == "fill":
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=shape["tone"])
        return
    if kind == "ring":
        # `tones` are [edge, line]: a one-pixel line between two edge lines.
        edge, line = shape["tones"]
        for inset, tone in ((0, edge), (1, line), (2, edge)):
            k = inset * SCALE
            d.ellipse([x0 + k, y0 + k, x1 - 1 - k, y1 - 1 - k], outline=tone, width=SCALE)
        return
    hi, fill, shade, edge = shape["tones"]
    if kind == "bevel":
        # Light top row; shaded left and right columns; `base` closes the
        # bottom with a shade row and an edge row, `right` adds an edge column.
        s = SCALE
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=fill)
        if shape.get("sides", True):
            d.rectangle([x0, y0, x0 + s - 1, y1 - 1], fill=shade)
            d.rectangle([x1 - s, y0, x1 - 1, y1 - 1], fill=shade)
        if shape.get("right"):
            d.rectangle([x1 - 2 * s, y0, x1 - s - 1, y1 - 1], fill=shade)
            d.rectangle([x1 - s, y0, x1 - 1, y1 - 1], fill=edge)
        d.rectangle([x0, y0, x1 - 2 * s - 1, y0 + s - 1], fill=hi)
        if shape.get("base"):
            d.rectangle([x0, y1 - 2 * s, x1 - 1, y1 - s - 1], fill=shade)
            d.rectangle([x0, y1 - s, x1 - 1, y1 - 1], fill=edge)
        return
    # pill: round ends; badge: small corners. Lit from the top left.
    mask = Image.new("L", img.size, 0)
    radius = h * SCALE // 2 if kind == "pill" else 5 * SCALE
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius, fill=255)
    below = ImageChops.subtract(mask, shifted(mask, 0, -2 * SCALE))
    last = ImageChops.subtract(mask, shifted(mask, 0, -SCALE))
    lit = ImageChops.subtract(mask, shifted(mask, SCALE // 2, SCALE))
    for tone, part in ((fill, mask), (hi, lit), (shade, below), (edge, last)):
        img.paste(tone, (0, 0), part)


def text_mask(text: str, width: int, height: int, font_path: str, tracking: float) -> Image.Image:
    """`text` as a hard-edged mask `height` tall, narrowed to fit `width`."""
    font = ImageFont.truetype(font_path, 200)
    probe = font.getbbox("H")
    advance, pens = 0, []
    for c in text:
        pens.append(advance)
        advance += font.getlength(c) * (0.55 if c == " " else 1) + 200 * tracking
    big = Image.new("L", (int(advance) + 200, 400), 0)
    d = ImageDraw.Draw(big)
    for c, pen in zip(text, pens):
        d.text((100 + pen, 50), c, font=font, fill=255)
    box = big.getbbox()
    # Same cap height for every label, whatever its letters.
    big = big.crop((box[0], 50 + probe[1], box[2], 50 + probe[3]))
    w = min(width, round(big.width * height / big.height))
    return big.resize((max(w, 1), height), Image.LANCZOS).point(lambda v: 255 if v >= 128 else 0)


def draw_label(img: Image.Image, origin: tuple, label: dict, style: dict, inks: dict,
               font_path: str) -> None:
    """Text centred in `box` (native pixels, the area of the letters' faces)."""
    x, y, w, h = label["box"]
    lines = label["text"].split("\n")
    gap = style.get("line_gap", 3)
    line_h = (h - gap * (len(lines) - 1)) / len(lines)
    face = Image.new("L", img.size, 0)
    bands = []
    for n, line in enumerate(lines):
        mask = text_mask(line, round(w * SCALE), round(line_h * SCALE), font_path,
                         style.get("tracking", 0.04))
        left = {"l": 0, "c": (w * SCALE - mask.width) // 2, "r": w * SCALE - mask.width}
        px = round((x - origin[0]) * SCALE + left[label.get("align", "c")])
        py = round((y - origin[1] + n * (line_h + gap)) * SCALE)
        face.paste(255, (px, py), mask)
        bands.append((py, mask.height))
    body = grown(face, style["outline"])
    # Hard drop shadow, furthest tone first.
    for depth, tone in reversed(list(enumerate(inks.get("shadow", []) if style.get("shadow") else [], 1))):
        trail = body
        for k in range(1, depth * SCALE + 1):
            trail = ImageChops.lighter(trail, shifted(body, k, k))
        img.paste(tone, (0, 0), trail)
    img.paste(inks["outline"], (0, 0), body)
    ramp = label.get("ramp", inks["face"])
    paint = Image.new("L", img.size, ramp[0])
    d = ImageDraw.Draw(paint)
    for py, height in bands:
        for row in range(height):
            tone = ramp[min(row * len(ramp) // height, len(ramp) - 1)]
            d.rectangle([0, py + row, img.width - 1, py + row], fill=tone)
    img.paste(paint, (0, 0), face)
    if style.get("bevel"):
        bottom = ImageChops.subtract(face, shifted(face, -2, -3))
        top = ImageChops.subtract(face, shifted(face, 2, 3))
        if "low" in inks:
            img.paste(inks["low"], (0, 0), bottom)
        if "high" in inks:
            img.paste(inks["high"], (0, 0), top)


def load_layout(layout_path: str) -> dict:
    """Read a layout. `base` names another layout whose styles, inks and palettes
    it extends, and whose sheets it can redraw for another game's textures:

      [[reuse]]
      from = "<texture hash in the base layout>"
      hash = "<texture hash in this game>"
      skip = ["sheet id", ...]             # optional
      only = ["sheet id", ...]             # optional
      swap = { orange = "menu_orange" }    # optional: draw just these palettes
    """
    layout = tomllib.loads(Path(layout_path).read_text(encoding="utf-8"))
    if "base" not in layout:
        return layout
    base = load_layout(str(Path(layout_path).parent / layout["base"]))
    for table in ("style", "ink", "palette"):
        layout[table] = dict(base[table], **layout.get(table, {}))
    sheets = []
    for reuse in layout.get("reuse", []):
        swap, count = reuse.get("swap"), len(sheets)
        for sheet in base["sheet"]:
            if sheet["hash"] != reuse["from"] or sheet["id"] in reuse.get("skip", []):
                continue
            if "only" in reuse and sheet["id"] not in reuse["only"]:
                continue
            names = sheet["palettes"] if swap is None else [swap[n] for n in sheet["palettes"] if n in swap]
            sheets.append(dict(sheet, hash=reuse["hash"], palettes=names))
        if len(sheets) == count:
            raise SystemExit(f"nothing to reuse from {reuse['from']}")
    layout["sheet"] = sheets + layout.get("sheet", [])
    if "folder" in layout:
        layout["sheet"] = [dict(s, folder=layout["folder"]) for s in layout["sheet"]]
    return layout


def colour(text: str) -> tuple:
    """RRGGBB, or RRGGBBAA for a colour the game draws half transparent."""
    value = tuple(bytes.fromhex(text))
    return value if len(value) == 4 else value + (255,)


def make_sheets(layout_path: str, outdir: str, font_path: str) -> int:
    layout = load_layout(layout_path)
    palettes, styles, count = layout["palette"], layout["style"], 0
    for sheet in layout["sheet"]:
        x, y, w, h = sheet["rect"]
        for name in sheet["palettes"]:
            pal = palettes[name]
            img = Image.new("L", (w * SCALE, h * SCALE), 0)
            for shape in sheet.get("shape", []):
                draw_shape(img, (x, y), shape)
            for label in sheet.get("label", []):
                inks = dict(pal.get("ink", {}), **layout["ink"].get(label.get("ink", ""), {}))
                draw_label(img, (x, y), label, styles[label["style"]], inks, font_path)
            colours = {int(k): colour(v) for k, v in pal["colours"].items()}
            colours.setdefault(0, (0, 0, 0, 0))
            used = {v for _, v in img.getcolors(256)}
            if used - colours.keys():
                raise SystemExit(f"{sheet['id']}: palette {name} has no colour {sorted(used - colours.keys())}")
            out = Image.new("RGBA", img.size)
            for index in used:
                out.paste(colours[index], (0, 0), img.point(lambda v, i=index: 255 if v == i else 0))
            kind = sheet.get("kind", "STP4")
            lo, hi = pal["range"]
            path = Path(outdir) / sheet["folder"] / (
                f"texupload-{kind}-{sheet['hash']}-{pal['hash']}-{sheet.get('size', '32x128')}"
                f"-{x}-{y}-{w}x{h}-P{lo}-{hi}.png")
            path.parent.mkdir(parents=True, exist_ok=True)
            out.save(path, optimize=True)
            count += 1
    print(f"{count} textures written to {outdir}")
    return 0


def main() -> int:
    if len(sys.argv) == 5 and sys.argv[1] == "--sheets":
        return make_sheets(*sys.argv[2:])
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    dump, out, font_path = sys.argv[1:4]
    src = Image.open(dump).convert("RGBA")
    img = src.resize((src.width * SCALE, src.height * SCALE), Image.NEAREST)
    for spec in sys.argv[4:]:
        draw_band(img, parse_spec(spec, src.width), font_path)
    img.save(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
