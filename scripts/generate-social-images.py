#!/usr/bin/env python3
"""
Generate Instagram-ready images (1080x1350, 4:5) for all social media posts.
Creates monster stat cards, feature screenshots, and engagement posts.
"""

import os
import json
from PIL import Image, ImageDraw, ImageFont

# Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)
PUBLIC = os.path.join(ROOT, "public")
SOCIAL_DIR = os.environ.get("SOCIAL_OUT") or os.path.join(PUBLIC, "social")  # SOCIAL_OUT: write somewhere else for a trial run
MONSTERS_DIR = os.path.join(PUBLIC, "monsters")
SCREENSHOTS_DIR = os.path.join(PUBLIC, "screenshots")

# Instagram dimensions (4:5 portrait)
W, H = 1080, 1350

# Brand colors
BG_COLOR = (11, 22, 34)        # #0B1622
SURFACE = (16, 30, 46)         # #101E2E
PRIMARY = (108, 203, 234)      # #6CCBEA
PRIMARY_LIGHT = (169, 226, 245) # #A9E2F5
ACCENT = (234, 248, 255)       # #EAF8FF
TEXT = (237, 243, 249)         # #EDF3F9
TEXT_MUTED = (159, 179, 200)   # #9FB3C8
GOLD = (245, 158, 11)          # #F59E0B
RED = (239, 68, 68)            # #EF4444
SURFACE_LINE = (43, 95, 120)    # #2B5F78, the outline around cards and photos

# Group colors
GROUP_COLORS = {
    "goblin": (34, 197, 94),    # green
    "swamp": (34, 197, 94),
    "forest": (34, 197, 94),
    "skeleton": (148, 163, 184), # slate
    "dark_sorcerer": (148, 163, 184),
    "lich": (148, 163, 184),
    "bone": (148, 163, 184),
    "orc": (59, 130, 246),      # blue
    "stone": (59, 130, 246),
    "minotaur": (59, 130, 246),
    "dire": (245, 158, 11),     # amber
    "frost": (245, 158, 11),
    "kraken": (245, 158, 11),
    "swarm": (245, 158, 11),
    "shadow": (108, 203, 234),  # ice blue
    "ancient": (108, 203, 234),
    "dragon": (108, 203, 234),
    "world": (108, 203, 234),
    "titan": (239, 68, 68),     # red
    "allfather": (239, 68, 68),
    "ragnarok": (239, 68, 68),
    "celestial": (239, 68, 68),
}

# Monster data
MONSTERS = {
    "goblin_scout": {"name": "Goblin Scout", "group": "Goblin Horde", "str": 10, "def": 6, "res": 8, "desc": "A sneaky scout lurking in the shadows"},
    "swamp_rat": {"name": "Swamp Rat", "group": "Goblin Horde", "str": 14, "def": 8, "res": 10, "desc": "Vicious rodent from the marshlands"},
    "goblin_shaman": {"name": "Goblin Shaman", "group": "Goblin Horde", "str": 18, "def": 10, "res": 16, "desc": "Twisted magic from the swamps"},
    "forest_spider": {"name": "Forest Spider", "group": "Goblin Horde", "str": 22, "def": 12, "res": 16, "desc": "Eight-legged terror of the woods"},
    "skeleton_warrior": {"name": "Skeleton Warrior", "group": "Undead Legion", "str": 30, "def": 20, "res": 24, "desc": "Risen bones wielding rusted blades"},
    "dark_sorcerer": {"name": "Dark Sorcerer", "group": "Undead Legion", "str": 50, "def": 24, "res": 44, "desc": "Channels forbidden necromantic arts"},
    "lich_king": {"name": "Lich King", "group": "Undead Legion", "str": 70, "def": 50, "res": 60, "desc": "Undead sovereign of dark dominion"},
    "bone_colossus": {"name": "Bone Colossus", "group": "Undead Legion", "str": 90, "def": 80, "res": 70, "desc": "Towering construct of fused skeletons"},
    "orc_berserker": {"name": "Orc Berserker", "group": "Orc Warband", "str": 100, "def": 70, "res": 80, "desc": "Rage-fueled warrior charging blind"},
    "stone_golem": {"name": "Stone Golem", "group": "Orc Warband", "str": 110, "def": 100, "res": 90, "desc": "Living rock guardian of orc strongholds"},
    "orc_warchief": {"name": "Orc Warchief", "group": "Orc Warband", "str": 120, "def": 90, "res": 110, "desc": "Commands the horde with iron fists"},
    "minotaur_champion": {"name": "Minotaur Champion", "group": "Orc Warband", "str": 140, "def": 110, "res": 120, "desc": "Bull-headed arena champion"},
    "dire_wolf_pack": {"name": "Dire Wolf Pack", "group": "Ancient Beasts", "str": 160, "def": 120, "res": 140, "desc": "Coordinated predators of the frozen wastes"},
    "frost_giant": {"name": "Frost Giant", "group": "Ancient Beasts", "str": 180, "def": 150, "res": 160, "desc": "Mountain-sized titan of ice and stone"},
    "kraken": {"name": "Kraken", "group": "Ancient Beasts", "str": 200, "def": 180, "res": 160, "desc": "Terror of the deep, devourer of ships"},
}

def get_font(size):
    """Try to load a system font, fall back to default."""
    font_paths = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for fp in font_paths:
        try:
            return ImageFont.truetype(fp, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()

def get_group_color(slug):
    """Get the group color for a monster based on its slug."""
    for key, color in GROUP_COLORS.items():
        if key in slug:
            return color
    return PRIMARY

def draw_stat_bar(draw, x, y, w, h, value, max_value, color, label, font_small):
    """Draw a stat bar with label and value."""
    # Background bar
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=(40, 40, 60))
    # Filled portion
    fill_w = int(w * min(value / max_value, 1.0))
    if fill_w > 0:
        draw.rounded_rectangle([x, y, x + fill_w, y + h], radius=4, fill=color)
    # Label
    draw.text((x, y - 22), label, fill=TEXT_MUTED, font=font_small)
    # Value
    val_text = str(value)
    bbox = draw.textbbox((0, 0), val_text, font=font_small)
    draw.text((x + w - (bbox[2] - bbox[0]), y - 22), val_text, fill=TEXT, font=font_small)

def create_monster_card(slug, data, output_path):
    """Create a monster stat card image."""
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    group_color = get_group_color(slug)

    # Fonts
    font_title = get_font(52)
    font_group = get_font(24)
    font_desc = get_font(22)
    font_stat_label = get_font(20)
    font_stat_value = get_font(36)
    font_small = get_font(18)
    font_brand = get_font(28)

    # Top: "DEPARTURE" branding
    brand = "DEPARTURE"
    bbox = draw.textbbox((0, 0), brand, font=font_brand)
    bw = bbox[2] - bbox[0]
    draw.text(((W - bw) // 2, 40), brand, fill=PRIMARY, font=font_brand)

    # Group label
    group_text = data["group"].upper()
    bbox = draw.textbbox((0, 0), group_text, font=font_group)
    gw = bbox[2] - bbox[0]
    draw.text(((W - gw) // 2, 85), group_text, fill=group_color, font=font_group)

    # Decorative line
    draw.line([(W // 2 - 100, 120), (W // 2 + 100, 120)], fill=group_color, width=2)

    # Monster art
    monster_path = os.path.join(MONSTERS_DIR, f"{slug}.png")
    if os.path.exists(monster_path):
        monster = Image.open(monster_path).convert("RGBA")
        # Scale to ~500px
        mw, mh = monster.size
        scale = 500 / max(mw, mh)
        new_w, new_h = int(mw * scale), int(mh * scale)
        monster = monster.resize((new_w, new_h), Image.LANCZOS)

        # Create a dark circular backdrop
        backdrop_size = 520
        backdrop = Image.new("RGBA", (backdrop_size, backdrop_size), (0, 0, 0, 0))
        bd = ImageDraw.Draw(backdrop)
        bd.ellipse([0, 0, backdrop_size, backdrop_size], fill=(20, 20, 35, 200))

        bx = (W - backdrop_size) // 2
        by = 140
        img.paste(Image.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, 0)),
                  Image.new("RGBA", img.size, (0, 0, 0, 0))).convert("RGB"), (0, 0))
        img = Image.new("RGB", (W, H), BG_COLOR)
        draw = ImageDraw.Draw(img)

        # Redraw top elements
        draw.text(((W - bw) // 2, 40), brand, fill=PRIMARY, font=font_brand)
        draw.text(((W - gw) // 2, 85), group_text, fill=group_color, font=font_group)
        draw.line([(W // 2 - 100, 120), (W // 2 + 100, 120)], fill=group_color, width=2)

        # Draw circular backdrop
        for i in range(backdrop_size):
            for j in range(backdrop_size):
                cx, cy = backdrop_size // 2, backdrop_size // 2
                dist = ((i - cx) ** 2 + (j - cy) ** 2) ** 0.5
                if dist < backdrop_size // 2:
                    alpha = max(0, 1 - dist / (backdrop_size // 2))
                    r, g, b = img.getpixel((bx + i, by + j))
                    nr = int(r * (1 - alpha * 0.5) + 25 * alpha * 0.5)
                    ng = int(g * (1 - alpha * 0.5) + 25 * alpha * 0.5)
                    nb = int(b * (1 - alpha * 0.5) + 40 * alpha * 0.5)
                    img.putpixel((bx + i, by + j), (nr, ng, nb))

        # Paste monster
        mx = (W - new_w) // 2
        my = 140 + (backdrop_size - new_h) // 2
        img.paste(monster, (mx, my), monster)
        draw = ImageDraw.Draw(img)

    # Monster name
    name = data["name"].upper()
    bbox = draw.textbbox((0, 0), name, font=font_title)
    nw = bbox[2] - bbox[0]
    draw.text(((W - nw) // 2, 690), name, fill=TEXT, font=font_title)

    # Description
    desc = f'"{data["desc"]}"'
    bbox = draw.textbbox((0, 0), desc, font=font_desc)
    dw = bbox[2] - bbox[0]
    draw.text(((W - dw) // 2, 755), desc, fill=TEXT_MUTED, font=font_desc)

    # Stat bars
    bar_y_start = 820
    bar_w = 700
    bar_h = 28
    bar_x = (W - bar_w) // 2
    bar_gap = 75

    max_stat = max(data["str"], data["def"], data["res"]) * 1.3

    # STR
    draw_stat_bar(draw, bar_x, bar_y_start, bar_w, bar_h, data["str"], max_stat, RED, "STR", font_stat_label)
    # DEF
    draw_stat_bar(draw, bar_x, bar_y_start + bar_gap, bar_w, bar_h, data["def"], max_stat, ACCENT, "DEF", font_stat_label)
    # RES
    draw_stat_bar(draw, bar_x, bar_y_start + bar_gap * 2, bar_w, bar_h, data["res"], max_stat, (34, 197, 94), "RES", font_stat_label)

    # Big stat numbers
    stats_y = 1060
    stat_w = W // 3
    for i, (label, val, color) in enumerate([("STR", data["str"], RED), ("DEF", data["def"], ACCENT), ("RES", data["res"], (34, 197, 94))]):
        cx = stat_w * i + stat_w // 2
        val_str = str(val)
        bbox = draw.textbbox((0, 0), val_str, font=font_stat_value)
        vw = bbox[2] - bbox[0]
        draw.text((cx - vw // 2, stats_y), val_str, fill=color, font=font_stat_value)
        bbox = draw.textbbox((0, 0), label, font=font_stat_label)
        lw = bbox[2] - bbox[0]
        draw.text((cx - lw // 2, stats_y + 44), label, fill=TEXT_MUTED, font=font_stat_label)

    # Bottom branding
    tagline = "departure.engagequalia.com"
    bbox = draw.textbbox((0, 0), tagline, font=font_small)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, H - 45), tagline, fill=TEXT_MUTED, font=font_small)

    # Decorative corners
    corner_len = 40
    draw.line([(30, 30), (30 + corner_len, 30)], fill=group_color, width=3)
    draw.line([(30, 30), (30, 30 + corner_len)], fill=group_color, width=3)
    draw.line([(W - 30, 30), (W - 30 - corner_len, 30)], fill=group_color, width=3)
    draw.line([(W - 30, 30), (W - 30, 30 + corner_len)], fill=group_color, width=3)
    draw.line([(30, H - 30), (30 + corner_len, H - 30)], fill=group_color, width=3)
    draw.line([(30, H - 30), (30, H - 30 - corner_len)], fill=group_color, width=3)
    draw.line([(W - 30, H - 30), (W - 30 - corner_len, H - 30)], fill=group_color, width=3)
    draw.line([(W - 30, H - 30), (W - 30, H - 30 - corner_len)], fill=group_color, width=3)

    img.save(output_path, "JPEG", quality=92)
    print(f"  Created: {os.path.basename(output_path)}")

def create_screenshot_post(screenshot_name, output_name, title=None, subtitle=None):
    """Create a branded screenshot post — crop and fill the frame, minimal blank space."""
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    font_brand = get_font(32)
    font_url = get_font(14)

    top_margin = 55
    bottom_margin = 35

    ss_path = os.path.join(SCREENSHOTS_DIR, screenshot_name)
    if os.path.exists(ss_path):
        ss = Image.open(ss_path).convert("RGBA")
        sw, sh = ss.size

        # The Glacier screens have no status bar, so only the bottom tab bar is trimmed
        crop_top = 0
        crop_bottom = int(sh * 0.07) # Skip bottom nav
        ss = ss.crop((0, crop_top, sw, sh - crop_bottom))
        sw, sh = ss.size

        # Scale to FILL the width, then crop height to fit
        available_h = H - top_margin - bottom_margin
        scale = W / sw  # Fill width completely
        new_w = W
        new_h = int(sh * scale)

        ss = ss.resize((new_w, new_h), Image.LANCZOS)

        # If taller than available space, crop from center
        if new_h > available_h:
            crop_y = 0  # Keep the top of the screen, so its own header shows under the title
            ss = ss.crop((0, crop_y, new_w, crop_y + available_h))

        # Flatten alpha onto dark background
        bg_layer = Image.new("RGB", ss.size, BG_COLOR)
        if ss.mode == "RGBA":
            bg_layer.paste(ss, (0, 0), ss)
        else:
            bg_layer.paste(ss, (0, 0))

        img.paste(bg_layer, (0, top_margin))
        draw = ImageDraw.Draw(img)

    # Title overlay at top with dark gradient background
    if title:
        # Dark gradient at top for text readability
        for y in range(top_margin + 40):
            alpha = max(0, 1.0 - y / (top_margin + 40))
            for x in range(W):
                r, g, b = img.getpixel((x, y))
                r = int(r * (1 - alpha * 0.8) + BG_COLOR[0] * alpha * 0.8)
                g = int(g * (1 - alpha * 0.8) + BG_COLOR[1] * alpha * 0.8)
                b = int(b * (1 - alpha * 0.8) + BG_COLOR[2] * alpha * 0.8)
                img.putpixel((x, y), (r, g, b))
        draw = ImageDraw.Draw(img)

        title_text = title
        if subtitle:
            title_text = f"{title}. {subtitle}"
        bbox = draw.textbbox((0, 0), title_text, font=font_brand)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, 12), title_text, fill=PRIMARY, font=font_brand)

    # Bottom dark gradient + URL
    for y in range(H - bottom_margin - 20, H):
        alpha = min(1.0, (y - (H - bottom_margin - 20)) / (bottom_margin + 20))
        for x in range(W):
            r, g, b = img.getpixel((x, y))
            r = int(r * (1 - alpha * 0.8) + BG_COLOR[0] * alpha * 0.8)
            g = int(g * (1 - alpha * 0.8) + BG_COLOR[1] * alpha * 0.8)
            b = int(b * (1 - alpha * 0.8) + BG_COLOR[2] * alpha * 0.8)
            img.putpixel((x, y), (r, g, b))
    draw = ImageDraw.Draw(img)

    url = "departure.engagequalia.com"
    bbox = draw.textbbox((0, 0), url, font=font_url)
    uw = bbox[2] - bbox[0]
    draw.text(((W - uw) // 2, H - 22), url, fill=TEXT_MUTED, font=font_url)

    output_path = os.path.join(SOCIAL_DIR, output_name)
    img.save(output_path, "JPEG", quality=92)
    print(f"  Created: {output_name}")

def create_future_self_post(output_name):
    """Future Self post: the photo from today beside the AI picture of the goal, both shown whole.

    The two photos are cut out of public/screenshots/future-self.png, where they sit one above
    the other. The usual screenshot post fills the width and would cut the second photo off.
    """
    src_path = os.path.join(SCREENSHOTS_DIR, "future-self.png")
    if not os.path.exists(src_path):
        print("  SKIP (not found): future-self.png")
        return
    src = Image.open(src_path).convert("RGB")
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    title = "DEPARTURE. AI Future Self"
    font_brand = get_font(32)
    bbox = draw.textbbox((0, 0), title, font=font_brand)
    draw.text(((W - (bbox[2] - bbox[0])) // 2, 12), title, fill=PRIMARY, font=font_brand)

    # Headline, wrapped to the width of the picture
    font_head = get_font(64)
    lines, cur = [], ""
    for word in "Turn a selfie into the body you are training for.".split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font_head) <= W - 120:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    y = 230
    for line in lines:
        draw.text(((W - draw.textlength(line, font=font_head)) // 2, y), line, fill=TEXT, font=font_head)
        y += 80

    # The two photos side by side, each with its label above it
    size, gap = 500, 24
    left = (W - 2 * size - gap) // 2
    top = y + 110
    font_label = get_font(30)
    photos = [
        ("TODAY", (82, 162, 678, 758), TEXT_MUTED, SURFACE_LINE),
        ("YOUR FUTURE SELF", (82, 845, 678, 1441), PRIMARY, PRIMARY),
    ]
    for i, (label, box, label_color, outline) in enumerate(photos):
        x = left + i * (size + gap)
        draw.text((x + 4, top - 48), label, fill=label_color, font=font_label)
        photo = src.crop(box).resize((size, size), Image.LANCZOS)
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=28, fill=255)
        img.paste(photo, (x, top), mask)
        draw.rounded_rectangle([x, top, x + size - 1, top + size - 1], radius=28, outline=outline, width=4)

    # What the feature does, in two centered lines
    font_body = get_font(34)
    y = top + size + 70
    for line in ("Take a selfie and set a goal for fat loss or muscle gain.",
                 "The app uses AI to picture how you could look when you reach it."):
        draw.text(((W - draw.textlength(line, font=font_body)) // 2, y), line, fill=TEXT_MUTED, font=font_body)
        y += 50

    font_url = get_font(14)
    url = "departure.engagequalia.com"
    draw.text(((W - draw.textlength(url, font=font_url)) // 2, H - 22), url, fill=TEXT_MUTED, font=font_url)

    img.save(os.path.join(SOCIAL_DIR, output_name), "JPEG", quality=92)
    print(f"  Created: {output_name}")

def main():
    os.makedirs(SOCIAL_DIR, exist_ok=True)

    print("Generating monster stat cards...")
    for slug, data in MONSTERS.items():
        output_path = os.path.join(SOCIAL_DIR, f"monster-{slug.replace('_', '-')}.jpg")
        create_monster_card(slug, data, output_path)

    print("\nGenerating screenshot posts...")
    # Screens in the Glacier look, from public/screenshots. The output names start with
    # "post-" so they never replace the 1200x630 share image at social/home-screen.jpg.
    screenshots = [
        ("home-screen.png", "post-home.jpg", "DEPARTURE", "Fitness Quest"),
        ("battles.png", "post-battles.jpg", "DEPARTURE", "Monster Battles"),
        ("log-workout.png", "post-log-workout.jpg", "DEPARTURE", "Workout Tracker"),
        ("train.png", "post-train.jpg", "DEPARTURE", "Training Log"),
        ("arena.png", "post-arena.jpg", "DEPARTURE", "The Arena"),
        ("team-warpath.png", "post-team-warpath.jpg", "DEPARTURE", "Team Warpath"),
        ("equip.png", "post-equip.jpg", "DEPARTURE", "Equipment & Loot"),
        ("shop.png", "post-shop.jpg", "DEPARTURE", "The Armory"),
        ("ranks.png", "post-ranks.jpg", "DEPARTURE", "24 Ranks: Recruit to Legend"),
    ]

    for ss_name, out_name, title, subtitle in screenshots:
        if os.path.exists(os.path.join(SCREENSHOTS_DIR, ss_name)):
            create_screenshot_post(ss_name, out_name, title, subtitle)
        else:
            print(f"  SKIP (not found): {ss_name}")

    # Future Self has its own layout, so both photos show whole
    create_future_self_post("post-future-self.jpg")

    print(f"\nDone! All images saved to {SOCIAL_DIR}")

if __name__ == "__main__":
    main()
