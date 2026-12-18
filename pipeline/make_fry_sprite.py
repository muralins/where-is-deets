"""Render the Magic Fry as a crisp transparent PNG sprite (Pillow, supersampled).

This is the SAME character shown in the in-game "Find ×N" badge, composited into
each scene so every scene has EXACTLY the briefed number of findable fries.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "sprite"
S = 4  # supersample factor for anti-aliasing
W, H = 320, 540


def R(x):
    return int(x * S)


def build():
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # gloved hands (behind body)
    for hx, hy in [(88, 332), (232, 300)]:
        d.ellipse([R(hx - 24), R(hy - 24), R(hx + 24), R(hy + 24)], fill=(255, 255, 255, 255), outline=(183, 118, 10, 255), width=R(5))

    # fry body
    d.rounded_rectangle([R(95), R(40), R(225), R(500)], radius=R(58), fill=(247, 176, 28, 255), outline=(183, 118, 10, 255), width=R(9))
    # crinkle shading lines
    for cx in (128, 160, 192):
        d.line([R(cx), R(70), R(cx), R(488)], fill=(214, 142, 16, 200), width=R(6))

    # sunglasses
    d.rounded_rectangle([R(104), R(150), R(156), R(214)], radius=R(16), fill=(11, 108, 178, 255))
    d.rounded_rectangle([R(164), R(150), R(216), R(214)], radius=R(16), fill=(11, 108, 178, 255))
    d.rectangle([R(156), R(166), R(164), R(186)], fill=(11, 108, 178, 255))  # bridge
    d.rounded_rectangle([R(111), R(157), R(150), R(178)], radius=R(8), fill=(125, 205, 255, 235))  # highlights
    d.rounded_rectangle([R(170), R(157), R(209), R(178)], radius=R(8), fill=(125, 205, 255, 235))

    # smile
    d.arc([R(130), R(236), R(190), R(316)], start=18, end=162, fill=(122, 78, 0, 255), width=R(10))

    sprite = img.resize((W, H), Image.LANCZOS)
    bbox = sprite.getbbox()
    sprite = sprite.crop(bbox)
    OUT.mkdir(parents=True, exist_ok=True)
    sprite.save(OUT / "magic-fry.png")
    print(f"wrote {OUT / 'magic-fry.png'} size={sprite.size}")


if __name__ == "__main__":
    build()
