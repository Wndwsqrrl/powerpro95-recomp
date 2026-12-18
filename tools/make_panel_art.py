"""Make an English replacement for a dumped text panel texture.

Usage:
  python tools/make_panel_art.py DUMP.png OUT.png FONT.ttf SPEC [SPEC ...]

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
from PIL import Image, ImageDraw, ImageFont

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


def main() -> int:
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
