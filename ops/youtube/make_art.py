# Departure YouTube channel art in the Glacier look: channel picture (800x800) and banner (2048x1152).
# Run: python3 make_art.py <path to qualia-fitness checkout>
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
app = sys.argv[1]
font = f"{app}/node_modules/@expo-google-fonts/saira-condensed/800ExtraBold/SairaCondensed_800ExtraBold.ttf"
semi = f"{app}/node_modules/@expo-google-fonts/saira-condensed/600SemiBold/SairaCondensed_600SemiBold.ttf"
TOP, BOTTOM, ICE, TEXT = (24, 44, 66), (10, 17, 28), (108, 203, 234), (237, 243, 249)

def gradient(w, h):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(TOP[i] * (1 - t) + BOTTOM[i] * t) for i in range(3)))
    return img

def glow(img, cx, cy, r):
    g = Image.new("L", img.size, 0)
    ImageDraw.Draw(g).ellipse([cx - r, cy - r, cx + r, cy + r], fill=90)
    g = g.filter(ImageFilter.GaussianBlur(r // 2))
    img.paste(Image.new("RGB", img.size, (40, 110, 150)), (0, 0), g)

def warrior(name, h):
    w = Image.open(f"{app}/assets/warrior/ranks/{name}.png").convert("RGBA")
    w = w.crop(w.getbbox())
    return w.resize((int(w.width * h / w.height), h), Image.LANCZOS)

# Channel picture: one warrior on the Glacier gradient, cropped to a circle by YouTube.
pic = gradient(800, 800); glow(pic, 400, 430, 300)
w = warrior("rank_legend", 560); pic.paste(w, (400 - w.width // 2, 400 - w.height // 2 + 10), w)
pic.save("channel-picture.png")

# Banner: everything inside the 1235x338 centre strip that phones show (x 406 to 1641, y 407 to 745).
ban = gradient(2048, 1152); glow(ban, 1024, 576, 480)
f, l = warrior("rank_legend_f", 320), warrior("rank_champion", 320)
ban.paste(f, (430, 576 - 160), f); ban.paste(l, (1618 - l.width, 576 - 160), l)
d = ImageDraw.Draw(ban)
def center(text, y, fnt, fill):
    tw = d.textlength(text, font=fnt); d.text(((2048 - tw) / 2, y), text, font=fnt, fill=fill)
center("FITNESS QUEST", 440, ImageFont.truetype(semi, 40), ICE)
center("DEPARTURE", 478, ImageFont.truetype(font, 118), TEXT)
center("Every workout you log", 628, ImageFont.truetype(semi, 38), TEXT)
center("makes your warrior stronger.", 672, ImageFont.truetype(semi, 38), TEXT)
ban.save("channel-banner.png")
print("ok")
