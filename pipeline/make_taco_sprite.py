"""Render Magic Taco sprites in 6 fiesta shell colors (Pillow, supersampled).

Generates assets/sprite/magic-taco-<color>.png (and magic-taco.png for gold)
so each level can feature a different colored Magic Taco.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "sprite"
S = 4  # supersample factor for anti-aliasing
W, H = 520, 420

TACO_PALETTES = {
    "gold": {
        "shell": (247, 185, 34, 255),
        "rim": (224, 152, 18, 255),
        "stroke": (183, 118, 10, 255),
        "rim_stroke": (168, 102, 8, 255),
        "speckle": (204, 134, 14, 185),
        "smile": (122, 78, 0, 255),
    },
    "blue": {
        "shell": (79, 156, 249, 255),
        "rim": (37, 99, 235, 255),
        "stroke": (30, 58, 138, 255),
        "rim_stroke": (23, 37, 84, 255),
        "speckle": (29, 78, 216, 185),
        "smile": (23, 37, 84, 255),
    },
    "red": {
        "shell": (244, 63, 94, 255),
        "rim": (225, 29, 72, 255),
        "stroke": (136, 19, 55, 255),
        "rim_stroke": (110, 14, 44, 255),
        "speckle": (190, 18, 60, 185),
        "smile": (110, 14, 44, 255),
    },
    "green": {
        "shell": (74, 222, 128, 255),
        "rim": (22, 163, 74, 255),
        "stroke": (20, 83, 45, 255),
        "rim_stroke": (16, 65, 35, 255),
        "speckle": (21, 128, 61, 185),
        "smile": (20, 83, 45, 255),
    },
    "purple": {
        "shell": (192, 132, 252, 255),
        "rim": (147, 51, 234, 255),
        "stroke": (88, 28, 135, 255),
        "rim_stroke": (69, 20, 107, 255),
        "speckle": (126, 34, 206, 185),
        "smile": (69, 20, 107, 255),
    },
    "pink": {
        "shell": (244, 114, 182, 255),
        "rim": (219, 39, 119, 255),
        "stroke": (131, 24, 67, 255),
        "rim_stroke": (105, 18, 53, 255),
        "speckle": (190, 24, 93, 185),
        "smile": (105, 18, 53, 255),
    },
}


def R(x):
    return int(round(x * S))


def render_taco(color_name: str) -> Image.Image:
    pal = TACO_PALETTES[color_name]
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # gloved hands
    for hx, hy in [(72, 265), (448, 240)]:
        d.ellipse(
            [R(hx - 24), R(hy - 24), R(hx + 24), R(hy + 24)],
            fill=(255, 255, 255, 255),
            outline=pal["stroke"],
            width=R(5),
        )

    # back shell rim
    d.chord(
        [R(95), R(78), R(425), R(390)],
        start=180,
        end=360,
        fill=pal["rim"],
        outline=pal["rim_stroke"],
        width=R(8),
    )

    # lettuce
    lettuce_blobs = [
        (145, 165, 36),
        (195, 138, 40),
        (255, 126, 42),
        (315, 136, 40),
        (372, 162, 36),
    ]
    for lx, ly, lr in lettuce_blobs:
        d.ellipse(
            [R(lx - lr), R(ly - lr), R(lx + lr), R(ly + lr)],
            fill=(76, 187, 68, 255),
            outline=(45, 130, 40, 255),
            width=R(6),
        )

    # tomato / salsa chunks
    for tx, ty, tr in [(175, 154, 18), (275, 136, 20), (345, 156, 17)]:
        d.ellipse(
            [R(tx - tr), R(ty - tr), R(tx + tr), R(ty + tr)],
            fill=(232, 54, 42, 255),
            outline=(168, 28, 20, 255),
            width=R(4),
        )

    # shredded cheese highlights
    cheese_pts = [
        [(205, 156), (235, 136), (242, 148), (212, 168)],
        [(295, 146), (328, 132), (334, 144), (301, 158)],
        [(246, 162), (282, 154), (285, 166), (249, 174)],
    ]
    for poly in cheese_pts:
        d.polygon([(R(x), R(y)) for x, y in poly], fill=(255, 224, 72, 255))

    # front crunchy taco shell
    d.chord(
        [R(85), R(130), R(435), R(450)],
        start=180,
        end=360,
        fill=pal["shell"],
        outline=pal["stroke"],
        width=R(9),
    )
    d.rounded_rectangle(
        [R(85), R(282), R(435), R(302)],
        radius=R(10),
        fill=pal["shell"],
        outline=pal["stroke"],
        width=R(7),
    )
    d.rectangle([R(93), R(275), R(427), R(295)], fill=pal["shell"])

    # toasted shell speckles
    for sx, sy, sr in [
        (135, 252, 5), (168, 212, 4), (205, 268, 5),
        (312, 266, 5), (355, 218, 4), (382, 254, 5),
        (260, 275, 4),
    ]:
        d.ellipse([R(sx - sr), R(sy - sr), R(sx + sr), R(sy + sr)], fill=pal["speckle"])

    # signature blue sunglasses with crisp white outline so they pop on every shell color
    d.rounded_rectangle([R(184), R(178), R(252), R(236)], radius=R(17), fill=(255, 255, 255, 255))
    d.rounded_rectangle([R(268), R(178), R(336), R(236)], radius=R(17), fill=(255, 255, 255, 255))
    d.rounded_rectangle([R(188), R(182), R(248), R(232)], radius=R(15), fill=(11, 108, 178, 255))
    d.rounded_rectangle([R(272), R(182), R(332), R(232)], radius=R(15), fill=(11, 108, 178, 255))
    d.rectangle([R(246), R(196), R(274), R(214)], fill=(11, 108, 178, 255))
    d.rounded_rectangle([R(196), R(189), R(240), R(206)], radius=R(7), fill=(125, 205, 255, 235))
    d.rounded_rectangle([R(280), R(189), R(324), R(206)], radius=R(7), fill=(125, 205, 255, 235))

    # happy smile
    d.arc([R(226), R(226), R(294), R(274)], start=15, end=165, fill=pal["smile"], width=R(9))

    sprite = img.resize((W, H), Image.LANCZOS)
    bbox = sprite.getbbox()
    return sprite.crop(bbox)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for color_name in TACO_PALETTES:
        sprite = render_taco(color_name)
        out_path = OUT / f"magic-taco-{color_name}.png"
        sprite.save(out_path)
        if color_name == "gold":
            sprite.save(OUT / "magic-taco.png")
        print(f"wrote {out_path} size={sprite.size}")


if __name__ == "__main__":
    build()
