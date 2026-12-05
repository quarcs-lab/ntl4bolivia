"""The link-preview card (Open Graph / X): 1200 x 630, one per language.

Output: site/public/og/ntl4bolivia-{en,es}.png, named in every page's head by src/layouts/Base.astro
(og:image, twitter:card summary_large_image). The picture is the site's own VIIRS-like 2024 frame
(public/imagery/viirslike/2024.webp, made by imagery.py, with its colours and stretch) over the
department and municipality lines, beside the title, in the site's palette and Inter (DESIGN.md).

The frame is shrunk by keeping the BRIGHTEST pixel of each block, as imagery.py does for its
timelapse frames, so a lone lit village is not averaged away with its dark neighbours.

Run:  cd site && uv run --project scripts scripts/og_image.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SITE = Path(__file__).resolve().parents[1]
REPO = SITE.parent
FRAME = SITE / "public/imagery/viirslike/2024.webp"
MANIFEST = SITE / "public/imagery/viirslike/manifest.json"
BOUNDARIES = REPO / "datasets/_shared/boundaries/bolivia343.geojson"
FONT = SITE / "node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2"
OUT = SITE / "public/og"

W, H = 1200, 630
PAGE, SURFACE_2, LINE = "#071417", "#122b30", "#1b3c42"
INK, INK_2, INK_3, ACCENT = "#f2f7f6", "#a9bebb", "#87a09d", "#dc4a63"
MAP_H, MAP_TOP, MAP_RIGHT = 570, 30, 1170   # the map's box
SS = 3                                      # supersampling of the boundary lines

TEXT = {
    "en": {"eyebrow": "OPEN DATA · CC BY 4.0",
           "sub": "Night lights for Bolivia’s 343 municipalities, every year from 1992 to 2024",
           "facts": "Four datasets, many zonal statistics, one common evaluation",
           "caption": "VIIRS-like light, 2024"},
    "es": {"eyebrow": "DATOS ABIERTOS · CC BY 4.0",
           "sub": "Luces nocturnas de los 343 municipios de Bolivia, cada año de 1992 a 2024",
           "facts": "Cuatro conjuntos de datos, muchos estadísticos zonales, una evaluación común",
           "caption": "Luz VIIRS-like, 2024"},
}
URL = "quarcs-lab.github.io/ntl4bolivia"


def font(size: int, weight: str) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_name(weight)
    return f


def brightest_blocks(rgba: np.ndarray, k: int) -> np.ndarray:
    """Shrink by k, keeping in each k x k block the pixel with the highest luminance x alpha."""
    h, w = (rgba.shape[0] // k) * k, (rgba.shape[1] // k) * k
    a = rgba[:h, :w].reshape(h // k, k, w // k, k, 4).transpose(0, 2, 1, 3, 4).reshape(h // k, w // k, k * k, 4)
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) * a[..., 3]
    idx = lum.argmax(axis=2)
    return np.take_along_axis(a, idx[..., None, None], axis=2)[:, :, 0, :]


def lights(target_h: int) -> Image.Image:
    rgba = np.asarray(Image.open(FRAME).convert("RGBA"))
    k = math.ceil(rgba.shape[0] / target_h)
    small = Image.fromarray(brightest_blocks(rgba, k), "RGBA")
    w = round(small.width * target_h / small.height)
    return small.resize((w, target_h), Image.Resampling.NEAREST)


def lines(w: int, h: int) -> Image.Image:
    """Municipality, department and country lines on the frame's Web Mercator box."""
    (x0, y_top), (x1, _), _, (_, y_bot) = json.loads(MANIFEST.read_text())["coordinates"]
    merc = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    m_top, m_bot = merc(y_top), merc(y_bot)

    def px(coords):
        return [((lon - x0) / (x1 - x0) * w * SS, (m_top - merc(lat)) / (m_top - m_bot) * h * SS) for lon, lat in coords]

    def rings(geom):
        for poly in getattr(geom, "geoms", [geom]):
            yield poly.exterior.coords
            yield from (r.coords for r in poly.interiors)

    g = gpd.read_file(BOUNDARIES)
    g["dept"] = g["geo_id"].str[3:5]
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for geom, colour, width in ((g.geometry, SURFACE_2, 1), (g.dissolve(by="dept").geometry, LINE, 2),
                                ([g.union_all()], LINE, 3)):
        for one in geom:
            for ring in rings(one):
                d.line(px(ring), fill=colour, width=width * SS, joint="curve")
    return img.resize((w, h), Image.Resampling.LANCZOS)


def wrap(text: str, f: ImageFont.FreeTypeFont, width: int) -> list[str]:
    out, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if f.getlength(trial) <= width or not line:
            line = trial
        else:
            out.append(line)
            line = word
    return out + [line]


def card(lang: str, light: Image.Image, edges: Image.Image) -> Image.Image:
    t = TEXT[lang]
    img = Image.new("RGB", (W, H), PAGE)
    x_map = MAP_RIGHT - light.width
    img.paste(edges, (x_map, MAP_TOP), edges)
    img.paste(light, (x_map, MAP_TOP), light)
    d = ImageDraw.Draw(img)
    left, width = 64, x_map - 64 - 40
    d.text((left, 92), t["eyebrow"], font=font(22, "SemiBold"), fill=ACCENT)
    d.text((left, 126), "NTL4Bolivia", font=font(84, "Bold"), fill=INK)
    y = 248
    f_sub = font(34, "Regular")
    for row in wrap(t["sub"], f_sub, width):
        d.text((left, y), row, font=f_sub, fill=INK_2)
        y += 46
    y += 22
    f_facts = font(24, "Regular")
    for row in wrap(t["facts"], f_facts, width):
        d.text((left, y), row, font=f_facts, fill=INK_3)
        y += 34
    d.line([(left, 528), (left + 56, 528)], fill=ACCENT, width=3)
    d.text((left, 546), URL, font=font(24, "Medium"), fill=INK_2)
    f_cap = font(18, "Regular")
    d.text((MAP_RIGHT - f_cap.getlength(t["caption"]), H - 30), t["caption"], font=f_cap, fill=INK_3)
    return img


def main() -> None:
    light = lights(MAP_H)
    edges = lines(light.width, light.height)
    OUT.mkdir(exist_ok=True)
    for lang in TEXT:
        p = OUT / f"ntl4bolivia-{lang}.png"
        card(lang, light, edges).save(p, optimize=True)
        print(f"og_image: {p.relative_to(SITE)} {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
