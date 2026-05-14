#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Soft Geometry 카드뉴스 생성기 v2 (PIL 기반) - 1080×1350 4페이지"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

C = {
    "BG":          (253, 244, 247),
    "PINK_50":     (251, 234, 240),
    "PINK_100":    (244, 192, 209),
    "PINK_200":    (237, 147, 177),
    "PINK_ACCENT": (212,  83, 126),
    "PINK_800":    (153,  53,  86),
    "INK":         ( 75,  21,  40),
    "WHITE":       (255, 255, 255),
}
HEX = {"BG":"#FDF4F7","PINK_50":"#FBEAF0","PINK_100":"#F4C0D1","PINK_200":"#ED93B1",
       "PINK_ACCENT":"#D4537E","PINK_800":"#993556","INK":"#4B1528","WHITE":"#FFFFFF"}

W, H = 1080, 1350

def find_font(*candidates):
    here = os.path.dirname(os.path.abspath(__file__))
    paths = [
        os.path.join(here, ".fonts"),
        os.path.expanduser("~/.local/share/fonts/korean"),
        "/usr/share/fonts",
        "C:\\Windows\\Fonts",
    ]
    for cand in candidates:
        if os.path.isfile(cand): return cand
        for base in paths:
            if not os.path.isdir(base): continue
            for root, _, files in os.walk(base):
                for f in files:
                    if f.lower() == cand.lower() or cand.lower() in f.lower():
                        return os.path.join(root, f)
    return None

GAEGU_PATH = find_font("Gaegu-Bold.ttf", "Gaegu_700Bold.ttf")
GOWUN_PATH = find_font("GowunDodum-Regular.ttf", "GowunDodum_400Regular.ttf")

_font_cache = {}
def font(kind, size):
    key = (kind, size)
    if key in _font_cache: return _font_cache[key]
    path = GAEGU_PATH if kind == "gaegu" else GOWUN_PATH
    f = ImageFont.truetype(path, size) if path else ImageFont.load_default()
    _font_cache[key] = f
    return f

def svg_header():
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            '<defs><style>\n'
            '@import url("https://fonts.googleapis.com/css2?family=Gaegu:wght@700&amp;family=Gowun+Dodum&amp;display=swap");\n'
            '.gaegu { font-family: Gaegu, "Gowun Dodum", sans-serif; font-weight: 700; }\n'
            '.gowun { font-family: "Gowun Dodum", "Nanum Gothic", sans-serif; }\n'
            '</style></defs>\n')

def esc(t):
    return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

class Page:
    def __init__(self):
        self.svg_parts = [svg_header()]
        self.img = Image.new("RGB", (W, H), C["BG"])
        self.draw = ImageDraw.Draw(self.img)

    def rect(self, x, y, w, h, color_name, opacity=1.0, rx=0, stroke=None, stroke_w=0):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{HEX[color_name]}" opacity="{opacity}"'
        if rx > 0: s += f' rx="{rx}" ry="{rx}"'
        if stroke: s += f' stroke="{HEX[stroke]}" stroke-width="{stroke_w}"'
        s += '/>\n'
        self.svg_parts.append(s)
        rgb = C[color_name]; bg = C["BG"]
        blended = tuple(int(rgb[i]*opacity + bg[i]*(1-opacity)) for i in range(3))
        if rx > 0:
            self.draw.rounded_rectangle([x, y, x+w, y+h], radius=rx, fill=blended,
                outline=C[stroke] if stroke else None, width=stroke_w if stroke else 0)
        else:
            self.draw.rectangle([x, y, x+w, y+h], fill=blended,
                outline=C[stroke] if stroke else None, width=stroke_w if stroke else 0)

    def circle(self, cx, cy, r, color_name, opacity=1.0):
        self.svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{HEX[color_name]}" opacity="{opacity}"/>\n')
        rgb = C[color_name]; bg = C["BG"]
        blended = tuple(int(rgb[i]*opacity + bg[i]*(1-opacity)) for i in range(3))
        self.draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=blended)

    def text(self, x, y, content, size, kind, color_name, anchor="start", letter_spacing=0):
        f = font(kind, size)
        bbox = f.getbbox(content)
        text_w = bbox[2] - bbox[0]
        if anchor == "middle":
            pil_x = x - text_w / 2; svg_x = x
        elif anchor == "end":
            pil_x = x - text_w; svg_x = x
        else:
            pil_x = x; svg_x = x
        pil_y = y - bbox[1]
        cls = "gaegu" if kind == "gaegu" else "gowun"
        ls = f' letter-spacing="{letter_spacing}"' if letter_spacing else ''
        ascent, _ = f.getmetrics()
        y_baseline = y + ascent
        self.svg_parts.append(
            f'<text x="{svg_x}" y="{y_baseline}" font-size="{size}" fill="{HEX[color_name]}" '
            f'class="{cls}" text-anchor="{anchor}"{ls}>{esc(content)}</text>\n')
        if letter_spacing:
            cur_x = pil_x
            for ch in content:
                self.draw.text((cur_x, pil_y), ch, fill=C[color_name], font=f)
                cb = f.getbbox(ch)
                cur_x += (cb[2] - cb[0]) + letter_spacing
        else:
            self.draw.text((pil_x, pil_y), content, fill=C[color_name], font=f)
        return text_w

    def polyline(self, points, stroke_color, stroke_w):
        pts = " ".join(f"{px},{py}" for px, py in points)
        self.svg_parts.append(
            f'<polyline points="{pts}" fill="none" stroke="{HEX[stroke_color]}" '
            f'stroke-width="{stroke_w}" stroke-linecap="round" stroke-linejoin="round"/>\n')
        for i in range(len(points)-1):
            self.draw.line([points[i], points[i+1]], fill=C[stroke_color], width=stroke_w)

    def save_svg(self, path):
        self.svg_parts.append("</svg>")
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(self.svg_parts))

    def save_png(self, path):
        self.img.save(path, "PNG")

def draw_segments(page, x, y, segments, size, kind, default_color="INK", gap_px=0):
    cur_x = x
    last_idx = len(segments) - 1
    for i, seg in enumerate(segments):
        if seg.startswith("ACCENT "):
            text_str, col = seg[7:], "PINK_ACCENT"
        elif seg.startswith("MUTED "):
            text_str, col = seg[6:], "PINK_800"
        else:
            text_str, col = seg, default_color
        w = page.text(cur_x, y, text_str, size, kind, col)
        cur_x += w
        if gap_px and i < last_idx:
            cur_x += gap_px
    return cur_x - x

def index_pill(page, num, label):
    page.rect(90, 130, 76, 56, "PINK_200", rx=28)
    page.text(128, 142, num, 28, "gaegu", "WHITE", anchor="middle")
    page.text(184, 144, label, 26, "gowun", "PINK_800")

def page_number(page, n):
    page.text(990, 1325, f"{n:02d} / 04", 22, "gowun", "PINK_800", anchor="end")

def render_page1(content, meta):
    p = Page()
    p.circle(940, 180, 120, "PINK_100", 0.55)
    p.circle(130, 1180, 160, "PINK_100", 0.40)
    p.circle(900, 1240, 60,  "PINK_200", 0.50)
    p.rect(90, 140, 220, 56, "PINK_200", rx=28)
    p.text(200, 152, meta.get("tag", "2026 TREND"), 28, "gaegu", "WHITE", anchor="middle")
    p.text(90, 234, meta.get("category", ""), 32, "gowun", "PINK_800", letter_spacing=2)
    for i, line in enumerate(content["headline"]):
        ly = 388 + i * 150
        if isinstance(line, str):
            p.text(90, ly, line, 115, "gaegu", "INK")
        else:
            draw_segments(p, 90, ly, line, 115, "gaegu", gap_px=4)
    for i, line in enumerate(content.get("subcopy", [])):
        p.text(90, 884 + i * 66, line, 38, "gowun", "PINK_800")
    p.circle(104, 1212, 14, "PINK_ACCENT")
    p.text(134, 1195, content.get("keyword", ""), 34, "gaegu", "INK")
    p.text(90, 1267, meta.get("source", ""), 24, "gowun", "PINK_800")
    p.rect(840, 1200, 150, 56, "INK", rx=28)
    p.text(915, 1212, "SWIPE -->", 26, "gaegu", "PINK_50", anchor="middle")
    return p

def render_page2(content):
    p = Page()
    p.circle(980, 120, 80, "PINK_100", 0.45)
    p.circle(80, 1260, 100, "PINK_100", 0.35)
    index_pill(p, "01", content.get("index_label", ""))
    for i, line in enumerate(content["headline"]):
        ly = 270 + i * 140
        if isinstance(line, str):
            p.text(90, ly, line, 100, "gaegu", "INK")
        else:
            draw_segments(p, 90, ly, line, 100, "gaegu", gap_px=4)
    p.rect(90, 780, 900, 2, "PINK_200", opacity=0.5)
    bef = content["before"]
    p.text(90, 824, bef["lead"], 34, "gowun", "INK")
    draw_segments(p, 90, 884, bef["tail"], 34, "gowun")
    aft = content["after"]
    p.text(90, 984, aft["lead"], 34, "gowun", "INK")
    draw_segments(p, 90, 1044, aft["tail"], 34, "gowun")
    p.rect(90, 1180, 900, 120, "PINK_50", rx=28, stroke="PINK_200", stroke_w=2)
    draw_segments(p, 130, 1218, content["highlight"], 32, "gowun")
    page_number(p, 2)
    return p

def render_page3(content):
    p = Page()
    p.circle(980, 120, 80, "PINK_100", 0.45)
    index_pill(p, "02", content.get("index_label", ""))
    headline = content["headline"]
    for i, line in enumerate(headline):
        ly = 220 + i * 100
        color = "PINK_ACCENT" if i == len(headline) - 1 else "INK"
        p.text(90, ly, line, 78, "gaegu", color)
    base_y = 640
    items = content["items"]
    for i, item in enumerate(items):
        ty = base_y + i * 126
        is_last = (i == len(items) - 1)
        if is_last:
            p.rect(90, ty, 900, 110, "PINK_ACCENT", rx=24)
        else:
            p.rect(90, ty, 900, 110, "WHITE", rx=24, stroke="PINK_100", stroke_w=2)
        p.circle(150, ty + 55, 30, "PINK_50")
        p.text(150, ty + 36, f"{i+1:02d}", 30, "gaegu", "PINK_ACCENT", anchor="middle")
        title_color = "WHITE" if is_last else "INK"
        desc_color = "PINK_50" if is_last else "PINK_800"
        p.text(210, ty + 20, item["title"], 32, "gaegu", title_color)
        p.text(210, ty + 66, item["desc"], 21, "gowun", desc_color)
    page_number(p, 3)
    return p

def render_page4(content, meta):
    p = Page()
    p.circle(940, 180, 120, "PINK_100", 0.55)
    p.circle(130, 1180, 160, "PINK_100", 0.40)
    p.circle(900, 1100, 40, "PINK_200", 0.60)
    p.rect(90, 150, 76, 56, "PINK_200", rx=28)
    p.text(128, 162, "03", 28, "gaegu", "WHITE", anchor="middle")
    p.text(184, 164, content.get("index_label", ""), 26, "gowun", "PINK_800")
    for i, line in enumerate(content["headline"]):
        ly = 305 + i * 140
        if isinstance(line, str):
            p.text(90, ly, line, 105, "gaegu", "INK")
        else:
            draw_segments(p, 90, ly, line, 105, "gaegu", gap_px=4)
    for i, line in enumerate(content.get("invitation", [])):
        p.text(90, 790 + i * 55, line, 32, "gowun", "PINK_800")
    cta_top = 960
    p.rect(90, cta_top, 900, 260, "PINK_ACCENT", rx=32)
    first_y = cta_top + 45
    item_gap = 75
    for i, ct in enumerate(content["ctas"][:3]):
        iy = first_y + i * item_gap
        p.circle(150, iy + 22, 22, "PINK_50")
        p.polyline([(142, iy + 22), (148, iy + 28), (160, iy + 16)], "PINK_ACCENT", 3)
        p.text(214, iy + 12, ct, 30, "gaegu", "WHITE")
    p.rect(90, 1252, 900, 2, "PINK_200", opacity=0.5)
    p.circle(104, 1295, 14, "PINK_ACCENT")
    p.text(134, 1278, meta.get("brand", "@your_brand"), 30, "gaegu", "INK")
    page_number(p, 4)
    return p

def render_all(content, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    meta = content.get("meta", {})
    pages = [
        ("page1", render_page1(content["page1"], meta)),
        ("page2", render_page2(content["page2"])),
        ("page3", render_page3(content["page3"])),
        ("page4", render_page4(content["page4"], meta)),
    ]
    paths = []
    for name, page in pages:
        svg_path = os.path.join(output_dir, name + ".svg")
        png_path = os.path.join(output_dir, name + ".png")
        page.save_svg(svg_path)
        page.save_png(png_path)
        paths.append(svg_path); paths.append(png_path)
    return paths

if __name__ == "__main__":
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    content_path = sys.argv[2] if len(sys.argv) > 2 else "content.json"
    with open(content_path, "r", encoding="utf-8") as f:
        content = json.load(f)
    paths = render_all(content, output_dir)
    for p in paths:
        print(p)
