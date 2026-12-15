# One First Floor sector, drawn as a plan. Not a built level.
# Wide halls form the sides of a square. Twisting passages split the
# inside into four neighborhoods. Bathrooms, the tutorial guild, and
# safe rooms are different rooms.

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "Docs" / "Floor1_sector.png"

# Cell is 8 metres. The square is smaller than the book on purpose,
# so one sector can be walked.
CELL = 22
PAD = 48


def main():
    cols, rows = 46, 42
    legend_w = 430
    w = PAD * 2 + cols * CELL + legend_w
    h = PAD * 2 + rows * CELL + 80
    img = Image.new("RGB", (w, h), "#120e0c")
    g = ImageDraw.Draw(img)
    font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 15)
    small = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 13)
    bold = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)

    def box(c0, r0, c1, r1, fill, label="", dark=False):
        x0 = PAD + c0 * CELL
        y0 = PAD + r0 * CELL
        x1 = PAD + c1 * CELL
        y1 = PAD + r1 * CELL
        g.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=fill, outline="#1a1210")
        if not label:
            return
        color = "#1a1210" if dark else "#f4efe6"
        tw = g.textlength(label, font=small)
        if tw < (x1 - x0 - 8):
            g.text(((x0 + x1 - tw) / 2, (y0 + y1) / 2 - 8), label, fill=color, font=small)

    # Wide border halls.
    box(2, 2, 44, 6, "#6d6458")
    box(2, 36, 44, 40, "#6d6458")
    box(2, 6, 6, 36, "#6d6458")
    box(40, 6, 44, 36, "#6d6458")

    # Four neighborhoods. Passages inside are the gaps between rooms.
    # North-west: goblins. North-east: unnamed. South-west: unnamed. South-east: hoarder.
    def neighborhood(c, r, name):
        g.text((PAD + c * CELL, PAD + r * CELL - 2), name, fill="#cbbba8", font=small)

    neighborhood(8, 8, "Goblins")
    neighborhood(24, 8, "North-east")
    neighborhood(8, 22, "South-west")
    neighborhood(24, 22, "Hoarder")

    # Goblin neighborhood.
    box(8, 9, 14, 13, "#8d3b32", "Fight")
    box(16, 10, 22, 14, "#8a7040", "Workshop", True)
    box(9, 15, 13, 19, "#3e8f62", "Safe", True)
    box(16, 16, 21, 20, "#e07a32", "Boss", True)
    box(8, 9, 9, 18, "#5c554c")
    box(13, 12, 17, 13, "#5c554c")

    # North-east neighborhood.
    box(26, 9, 32, 13, "#8d3b32", "Fight")
    box(34, 11, 38, 15, "#e07a32", "Boss", True)
    box(27, 15, 31, 19, "#6b4c86", "Tavern", True)
    box(26, 9, 27, 16, "#5c554c")

    # South-west neighborhood.
    box(8, 24, 14, 28, "#8d3b32", "Fight")
    box(16, 25, 21, 29, "#3c6d8a", "Puzzle", True)
    box(9, 30, 14, 34, "#e07a32", "Boss", True)
    box(8, 24, 9, 33, "#5c554c")

    # Hoarder, south-east.
    box(25, 24, 32, 29, "#8d3b32", "Rubbish")
    box(34, 26, 39, 31, "#e07a32", "Hoarder", True)
    box(26, 31, 31, 35, "#3e8f62", "Safe", True)
    box(25, 28, 35, 29, "#5c554c")

    # Rooms that interrupt the wide halls. These are not the same kind of door.
    box(8, 3, 13, 6, "#e0b85a", "Mordecai", True)
    box(18, 3, 22, 6, "#d7d2c8", "Bathroom", True)
    box(30, 3, 36, 6, "#d7d2c8", "Bathroom", True)
    box(16, 36, 21, 40, "#3aabb4", "Stair down", True)
    box(4, 18, 6, 23, "#f3efe4", "Stairs in", True)

    # Llamas sit across the south hall, in the next square. Shown as a cap.
    box(18, 40, 28, 42, "#7a4a32", "Llamas, next square", True)

    g.text((PAD, h - 68), "One sector of Floor 1", fill="#f4efe6", font=bold)
    g.text(
        (PAD, h - 38),
        "Grey borders are the wide halls. Dark grey twists inside each neighborhood. One cell is 8 metres.",
        fill="#cbbba8",
        font=small,
    )

    lx = PAD + cols * CELL + 28
    g.text((lx, 36), "How to read it", fill="#f4efe6", font=bold)
    rows_l = [
        ("#6d6458", "Wide hall", "Border of the square"),
        ("#5c554c", "Twist", "The maze inside a neighborhood"),
        ("#f3efe4", "Stairs in", "Where Carl arrives"),
        ("#e0b85a", "Mordecai", "Tutorial guild, a safe zone"),
        ("#d7d2c8", "Bathroom", "A toilet. Not a safe room"),
        ("#3e8f62", "Safe room", "Rest, heal, open a box"),
        ("#8a7040", "Workshop", "Goblin tools and machines"),
        ("#8d3b32", "Fight", "The neighborhood's mobs"),
        ("#e07a32", "Boss", "Locks when you walk in"),
        ("#6b4c86", "Tavern", "Shared room"),
        ("#3c6d8a", "Puzzle", "One per neighborhood"),
        ("#3aabb4", "Stair down", "Not on a boss"),
    ]
    y = 78
    for col, name, note in rows_l:
        g.rectangle([lx, y, lx + 22, y + 22], fill=col, outline="#1a1210")
        g.text((lx + 32, y - 1), name, fill="#f4efe6", font=font)
        g.text((lx + 32, y + 18), note, fill="#b7a898", font=small)
        y += 46

    notes = [
        "This square is about 350 m.",
        "The book sector is much larger.",
        "Four of these squares make a borough.",
        "The borough boss and its stair",
        "sit beyond this first square.",
        "Llamas are across the south hall.",
    ]
    y += 16
    for line in notes:
        g.text((lx, y), line, fill="#f4efe6", font=font)
        y += 24

    img.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
