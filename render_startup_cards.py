"""
Startup & Innovation Visual Card Renderer (Pillow)
--------------------------------------------------
Generates crisp 1080x1080 blueprint cards for AkhandBharat2.0 Morning posts.
"""

import os
from PIL import Image, ImageDraw, ImageFont

DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(DIR, "images")
FONT_SEARCH_DIRS = [
    r"C:\Windows\Fonts",
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype",
]

os.makedirs(IMAGES_DIR, exist_ok=True)


def _load_font(names: list[str], size: int) -> ImageFont.FreeTypeFont:
    for folder in FONT_SEARCH_DIRS:
        if not os.path.isdir(folder):
            continue
        for n in names:
            p = os.path.join(folder, n)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int) -> list[str]:
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            test = f"{cur} {w}"
            b = draw.textbbox((0, 0), test, font=font)
            if (b[2] - b[0]) <= max_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def render_startup_card(post: dict, page_name: str = "AkhandBharat2.0", force: bool = False) -> str | None:
    rel = post.get("image_file")
    if not rel:
        return None
    out_path = os.path.join(DIR, rel)
    if not force and os.path.exists(out_path):
        return out_path

    w, h = 1080, 1080
    bg = (14, 19, 32)
    card = (24, 32, 52)
    saffron = (249, 115, 22)
    cyan = (56, 189, 248)
    white = (248, 250, 252)
    muted = (148, 163, 184)

    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)

    # Outer editorial border
    draw.rounded_rectangle([42, 42, w - 42, h - 42], radius=28, outline=(51, 65, 85), width=2)
    draw.rounded_rectangle([68, 68, w - 68, 210], radius=18, fill=card)

    f_tag = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 24)
    f_title = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 50)
    f_hook = _load_font(["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 34)
    f_foot = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 24)

    draw.text((96, 94), f"{page_name.upper()}  •  STARTUP & INNOVATION", font=f_tag, fill=saffron)
    draw.text((96, 138), f"PILLAR: {post['pillar'].upper()}  |  DAY {post['day_number']}", font=f_tag, fill=cyan)

    # Topic headline
    y = 265
    for line in _wrap(draw, post["topic"], f_title, w - 160):
        draw.text((80, y), line, font=f_title, fill=white)
        y += 66

    # Accent divider
    draw.line([80, y + 18, 240, y + 18], fill=saffron, width=6)

    # Hook box
    hook_top = y + 54
    draw.rounded_rectangle([80, hook_top, w - 80, 880], radius=22, fill=card, outline=cyan, width=2)
    hy = hook_top + 46
    for line in _wrap(draw, post["hook"], f_hook, w - 230):
        if hy > 820:
            break
        draw.text((115, hy), line, font=f_hook, fill=(226, 232, 240))
        hy += 48

    # Footer
    draw.line([80, 930, w - 80, 930], fill=(51, 65, 85), width=2)
    draw.text((80, 962), f"Follow {page_name} for daily Startup & Innovation insights", font=f_foot, fill=muted)
    draw.text((840, 962), f"Day {post['day_number']}/365", font=f_foot, fill=saffron)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, quality=95)
    return out_path


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=3)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    with open(os.path.join(DIR, "posts_database.json"), "r", encoding="utf-8") as f:
        posts = json.load(f)

    count = 0
    for p in posts:
        if p["day_number"] <= args.days and p.get("image_file"):
            render_startup_card(p, force=args.force)
            count += 1
    print(f"Rendered {count} Startup & Innovation card(s) for first {args.days} days.")
