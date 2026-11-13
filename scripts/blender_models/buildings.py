"""Hero-faction buildings. Built on a ~1.6 unit footprint, scaled to fill the frame."""

from math import cos, pi, sin

from .kit import *  # noqa: F401,F403
from .registry import model

PLASTER = (214, 196, 160)
TIMBER = (96, 66, 40)
SLATE = (84, 92, 120)
TILE_RED = (158, 62, 48)
THATCH = (196, 166, 86)
WARM = (255, 214, 120)


def _door(x, y, w=0.3, h=0.5, m=TIMBER, arch=True):
    box(m, (x, y, h / 2), (w, 0.06, h))
    if arch:
        tube(m, (x, y - 0.03, h), (x, y + 0.03, h), w / 2)
    ball(metal(GOLD), (x + w * 0.28, y - 0.04, h * 0.5), 0.03)


def _window(x, y, z, w=0.18, h=0.22, lit=WARM, frame=TIMBER):
    box(frame, (x, y, z), (w + 0.06, 0.05, h + 0.06))
    box(glow(lit), (x, y - 0.02, z), (w, 0.05, h))


def _flag(x, y, z, colour, h=0.5, s=1):
    tube(TIMBER, (x, y, z), (x, y, z + h), 0.02)
    poly(colour, [(x, y, z + h), (x + s * 0.34, y, z + h - 0.1), (x, y, z + h - 0.22)])


def _stone_courses(m, w, d, h, y_front, rows=3):
    """A few offset blocks so flat stone walls read as masonry."""
    for r in range(rows):
        for c in range(3):
            x = (-0.33 + c * 0.33 + (0.12 if r % 2 else 0)) * w
            box(m, (x, y_front - 0.012, (r + 0.5) * h / (rows + 0.5)), (w * 0.2, 0.03, h * 0.12))


@model("buildings", "town_hall")
def town_hall():
    stone, dark = M((176, 168, 150), "stone"), M((132, 126, 114), "stone")
    box(stone, (0, 0, 0.45), (1.6, 1.1, 0.9))
    gable(SLATE, (0, 0, 0.9), (1.75, 1.25, 0.5))
    box(stone, (0, -0.1, 1.0), (0.5, 0.5, 2.0))  # clock tower
    pyramid(SLATE, (0, -0.1, 2.0), 0.62, 0.5)
    ball((240, 236, 220), (0, -0.37, 1.65), (0.15, 0.03, 0.15))
    box(DARK, (0, -0.4, 1.69), (0.02, 0.02, 0.1))
    box(DARK, (0.04, -0.4, 1.65), (0.08, 0.02, 0.02))
    for s in (-1, 1):
        tube(dark, (s * 0.2, -0.62, 0), (s * 0.2, -0.62, 0.7), 0.05)  # portico columns
        _window(s * 0.56, -0.56, 0.5)
    box(dark, (0, -0.62, 0.74), (0.6, 0.16, 0.08))
    _door(0, -0.57, 0.26, 0.48)
    box(dark, (0, -0.7, 0.03), (0.7, 0.3, 0.06))  # steps
    _flag(0, -0.1, 2.48, (60, 90, 190))
    _stone_courses(dark, 1.6, 1.1, 0.9, -0.55)


@model("buildings", "barracks")
def barracks():
    stone, dark = M(STONE, "stone"), M((112, 108, 100), "stone")
    box(stone, (0, 0, 0.4), (1.7, 1.0, 0.8))
    gable(TILE_RED, (0, 0, 0.8), (1.85, 1.15, 0.55))
    _door(0, -0.52, 0.3, 0.5)
    for s in (-1, 1):
        _window(s * 0.55, -0.51, 0.5, 0.16, 0.16)
        ball(metal(), (s * 0.3, -0.53, 0.56), (0.1, 0.03, 0.12))  # hung shields
        ball((180, 30, 30), (s * 0.3, -0.55, 0.56), (0.07, 0.03, 0.09))
        _flag(s * 0.8, -0.45, 0.8, (180, 30, 30), 0.6, s)
    with at((0.62, -0.75, 0)):  # weapon rack
        box(TIMBER, (0, 0, 0.2), (0.4, 0.04, 0.04))
        for i in range(3):
            tube(TIMBER, (-0.14 + i * 0.14, 0, 0.0), (-0.14 + i * 0.14, -0.04, 0.5), 0.015)
            tube(metal(), (-0.14 + i * 0.14, -0.04, 0.5), (-0.14 + i * 0.14, -0.05, 0.62), 0.03, 0, seg=4)
    _stone_courses(dark, 1.7, 1.0, 0.8, -0.5)


@model("buildings", "archery_range")
def archery_range():
    grass = (96, 132, 70)
    box(grass, (0, 0, 0.02), (1.7, 1.3, 0.04))
    box(TIMBER, (-0.5, 0.35, 0.3), (0.7, 0.5, 0.6))  # equipment hut
    gable(THATCH, (-0.5, 0.35, 0.6), (0.82, 0.62, 0.3))
    for i, x in enumerate((0.15, 0.6)):  # straw butts
        z = 0.42 + i * 0.06
        tube(THATCH, (x, 0.32, z), (x, 0.44, z), 0.3)
        for j, (rr, c) in enumerate(((0.26, (245, 245, 245)), (0.18, (200, 40, 40)), (0.1, (245, 245, 245)), (0.045, (220, 180, 40)))):
            tube(c, (x, 0.32 - 0.012 * (j + 1), z), (x, 0.33, z), rr)
        for s in (-1, 1):
            tube(TIMBER, (x + s * 0.18, 0.46, z), (x + s * 0.26, 0.6, 0), 0.025)
        tube(TIMBER, (x + 0.06, -0.05, z + 0.05), (x + 0.04, 0.3, z + 0.03), 0.012)  # a stuck arrow
        poly((220, 60, 50), [(x + 0.06, -0.05, z + 0.05), (x + 0.06, -0.12, z + 0.1), (x + 0.06, -0.14, z + 0.04)])
    for i in range(5):  # shooting line fence
        x = -0.75 + i * 0.37
        tube(TIMBER, (x, -0.55, 0), (x, -0.55, 0.26), 0.03)
    box(TIMBER, (0, -0.55, 0.2), (1.56, 0.03, 0.04))
    box(TIMBER, (0, -0.55, 0.1), (1.56, 0.03, 0.04))
    _flag(-0.82, 0.58, 0.6, (70, 130, 70), 0.55)


@model("buildings", "church")
def church():
    white, grey = (232, 228, 216), M((150, 150, 158), "stone")
    box(white, (0.15, 0, 0.45), (1.3, 0.9, 0.9))
    gable(SLATE, (0.15, 0, 0.9), (1.42, 1.02, 0.6))
    box(white, (-0.6, 0, 0.85), (0.5, 0.56, 1.7))  # bell tower
    pyramid(SLATE, (-0.6, 0, 1.7), 0.62, 0.7)
    box(metal(GOLD), (-0.6, 0, 2.55), (0.04, 0.04, 0.34))
    box(metal(GOLD), (-0.6, 0, 2.6), (0.18, 0.04, 0.04))
    box(DARK, (-0.6, -0.29, 1.4), (0.2, 0.04, 0.26))  # belfry
    ball(metal(GOLD), (-0.6, -0.27, 1.38), 0.07)
    _door(-0.6, -0.29, 0.26, 0.5)
    for i in range(3):  # stained glass
        x = -0.15 + i * 0.36
        c = ((120, 180, 255), (255, 200, 110), (230, 120, 160))[i]
        box(grey, (x, -0.46, 0.5), (0.2, 0.04, 0.44))
        box(glow(c), (x, -0.48, 0.48), (0.13, 0.04, 0.32))
        tube(glow(c), (x, -0.5, 0.64), (x, -0.46, 0.64), 0.065)
    box(grey, (0.15, -0.47, 0.06), (1.3, 0.06, 0.12))


@model("buildings", "mage_tower")
def mage_tower():
    stone, dark, arc = M((126, 116, 150), "stone"), M((92, 84, 116), "stone"), glow((120, 220, 255))
    tube(dark, (0, 0, 0), (0, 0, 0.2), 0.62, 0.56, seg=20)
    tube(stone, (0, 0, 0.2), (0, 0, 1.7), 0.44, 0.36, seg=20)
    tube(dark, (0, 0, 1.7), (0, 0, 1.85), 0.36, 0.52, seg=20)  # flared gallery
    tube(stone, (0, 0, 1.85), (0, 0, 2.15), 0.46, 0.46, seg=20)
    tube((70, 60, 150), (0, 0, 2.15), (0, 0, 3.0), 0.58, 0, seg=20)
    ball(arc, (0, 0, 3.08), 0.12)
    ring(metal(GOLD), (0, 0, 3.08), 0.19, 0.02, rot=(70, 0, 30))
    _door(0, -0.46, 0.24, 0.46, m=(60, 44, 80))
    for i in range(4):  # spiral of lit windows
        a = -pi / 2 + (i - 1.5) * 0.5
        z = 0.75 + i * 0.26
        rr = 0.42 - i * 0.02
        ball(arc, (cos(a) * rr, sin(a) * rr, z), (0.06, 0.06, 0.1))
    for i in range(6):
        a = i * pi / 3
        ball(arc, (cos(a) * 0.47, sin(a) * 0.47, 2.0), 0.05)
    for i in range(3):  # drifting runes
        a = i * 2.1 + 0.6
        ring(arc, (cos(a) * 0.8, sin(a) * 0.5 - 0.2, 1.3 + i * 0.4), 0.07, 0.015, rot=(90, 0, i * 40))


@model("buildings", "stable")
def stable():
    box(TIMBER, (0, 0.1, 0.4), (1.6, 0.9, 0.8))
    gable(THATCH, (0, 0.1, 0.8), (1.78, 1.1, 0.55))
    for i in range(2):  # stalls
        x = -0.4 + i * 0.8
        box(DARK, (x, -0.36, 0.36), (0.5, 0.04, 0.6))
        box((130, 92, 56), (x, -0.39, 0.2), (0.5, 0.04, 0.3))
    # a horse looking out
    limb((150, 100, 60), (-0.4, -0.38, 0.4), (-0.42, -0.6, 0.62), 0.09, 0.08)
    limb((150, 100, 60), (-0.42, -0.6, 0.62), (-0.42, -0.76, 0.52), 0.08, 0.06)
    for s in (-1, 1):
        tube((150, 100, 60), (-0.42 + s * 0.05, -0.58, 0.68), (-0.42 + s * 0.07, -0.56, 0.8), 0.03, 0)
        ball(DARK, (-0.42 + s * 0.06, -0.68, 0.62), 0.02)
    tube((60, 40, 24), (-0.42, -0.5, 0.7), (-0.42, -0.4, 0.5), 0.04, 0.03)  # mane
    for i in range(3):  # hay bales
        box(THATCH, (0.55 - (i % 2) * 0.12, -0.72, 0.1 + (i // 2) * 0.2), (0.3, 0.22, 0.2), rot=(0, 0, i * 12))
    box(TIMBER, (0.15, -0.8, 0.12), (0.34, 0.16, 0.1))  # water trough
    box((90, 150, 210), (0.15, -0.8, 0.17), (0.3, 0.12, 0.02))
    for i in range(4):
        tube(TIMBER, (-0.85, -0.3 - i * 0.2, 0), (-0.85, -0.3 - i * 0.2, 0.3), 0.025)
    box(TIMBER, (-0.85, -0.6, 0.22), (0.03, 0.66, 0.04))


@model("buildings", "armory")
def armory():
    stone, dark, iron = M((120, 118, 122), "stone"), M((86, 84, 90), "stone"), metal((110, 112, 122))
    box(stone, (0, 0, 0.5), (1.5, 1.2, 1.0))
    box(dark, (0, 0, 1.03), (1.6, 1.3, 0.08))
    crenels(stone, (0, 0, 1.07), 1.6, 1.3, n=5, s=0.14, h=0.16)
    box(iron, (0, -0.61, 0.32), (0.44, 0.06, 0.64))  # iron-bound door
    for z in (0.14, 0.34, 0.54):
        box(dark, (0, -0.65, z), (0.46, 0.02, 0.04))
    with at((0, -0.63, 0.82)):  # crossed swords over a shield
        ball(iron, (0, 0, 0), (0.15, 0.03, 0.17))
        ball((170, 40, 40), (0, -0.02, 0), (0.11, 0.03, 0.13))
        for s in (-1, 1):
            box(metal((220, 220, 228)), (0, -0.04, 0), (0.035, 0.02, 0.5), rot=(0, s * 45, 0))
    for s in (-1, 1):
        box(DARK, (s * 0.52, -0.61, 0.6), (0.06, 0.03, 0.26))  # arrow slits
        with at((s * 0.6, -0.78, 0)):  # stacked arms
            box(TIMBER, (0, 0, 0.1), (0.26, 0.2, 0.2))
            tube(iron, (0, 0, 0.2), (0.03 * s, 0, 0.56), 0.02)
            ball(iron, (0, 0, 0.24), 0.08)
    _stone_courses(dark, 1.5, 1.2, 1.0, -0.6)


@model("buildings", "hero_wall", yaw=20)
def hero_wall():
    stone, dark = M((158, 152, 140), "stone"), M((116, 112, 104), "stone")
    # Square, and identical on all four sides: wall tiles butt against each
    # other in any direction and are seen from wherever the camera orbits.
    box(stone, (0, 0, 0.6), (1.8, 1.8, 1.2))
    box(dark, (0, 0, 1.23), (1.9, 1.9, 0.08))
    crenels(stone, (0, 0, 1.27), 1.9, 1.9, n=4, s=0.2, h=0.22)
    for side in range(4):
        with at((0, 0, 0), (0, 0, side * 90)):
            for r in range(4):  # masonry
                for c in range(4):
                    x = -0.68 + c * 0.45 + (0.22 if r % 2 else 0)
                    if abs(x) < 0.85:
                        box(dark, (x, -0.902, 0.3 + r * 0.24), (0.02, 0.02, 0.2))
                box(dark, (0, -0.902, 0.2 + r * 0.24), (1.8, 0.02, 0.02))
            box(DARK, (0, -0.91, 0.75), (0.06, 0.03, 0.3))  # arrow slit


@model("buildings", "hero_gate", yaw=20)
def hero_gate():
    stone, dark, iron = M((158, 152, 140), "stone"), M((116, 112, 104), "stone"), metal((90, 92, 100))
    for s in (-1, 1):
        box(stone, (s * 0.68, 0, 0.8), (0.5, 0.74, 1.6))
        box(dark, (s * 0.68, 0, 1.63), (0.58, 0.82, 0.08))
        crenels(stone, (s * 0.68, 0, 1.67), 0.58, 0.82, n=2, s=0.16, h=0.18)
        box(DARK, (s * 0.68, -0.38, 1.1), (0.06, 0.03, 0.26))
        tube(TIMBER, (s * 0.44, -0.4, 0.75), (s * 0.44, -0.48, 0.85), 0.02)  # torch brackets
        flame((s * 0.44, -0.5, 0.92), 0.07)
    box(stone, (0, 0, 1.25), (0.9, 0.6, 0.5))  # lintel
    crenels(stone, (0, 0, 1.5), 0.9, 0.6, n=3, s=0.14, h=0.16)
    box(DARK, (0, 0.05, 0.5), (0.86, 0.4, 1.0))  # passage
    for i in range(5):  # portcullis, half raised
        x = -0.34 + i * 0.17
        tube(iron, (x, -0.26, 0.42), (x, -0.26, 1.0), 0.022)
        tube(iron, (x, -0.26, 0.42), (x, -0.26, 0.34), 0.022, 0, seg=4)
    for z in (0.55, 0.75, 0.95):
        box(iron, (0, -0.26, z), (0.84, 0.03, 0.03))
    box((180, 30, 30), (0, -0.31, 1.25), (0.3, 0.02, 0.36))  # banner
    ball(metal(GOLD), (0, -0.33, 1.27), (0.08, 0.02, 0.08))


@model("buildings", "guard_tower")
def guard_tower():
    stone, dark = M((156, 150, 138), "stone"), M((112, 108, 100), "stone")
    box(dark, (0, 0, 0.12), (1.0, 1.0, 0.24))
    box(stone, (0, 0, 0.95), (0.8, 0.8, 1.5))
    box(dark, (0, 0, 1.75), (1.02, 1.02, 0.12))
    crenels(stone, (0, 0, 1.81), 1.02, 1.02, n=3, s=0.14, h=0.18)
    for s in (-1, 1):
        for t in (-1, 1):
            tube(TIMBER, (s * 0.4, t * 0.4, 1.81), (s * 0.4, t * 0.4, 2.2), 0.03)
    pyramid(TILE_RED, (0, 0, 2.2), 1.15, 0.5)
    _door(0, -0.41, 0.24, 0.42)
    for z in (0.95, 1.4):
        box(DARK, (0, -0.41, z), (0.06, 0.03, 0.24))
    _flag(0, 0, 2.7, (180, 30, 30), 0.45)
    ball(glow(FIRE2), (0, -0.3, 2.0), 0.07)  # watch lantern
    _stone_courses(dark, 0.8, 0.8, 1.6, -0.4, rows=5)


@model("buildings", "blacksmith")
def blacksmith():
    stone, dark = M((132, 124, 116), "stone"), M((84, 80, 78), "stone")
    box(stone, (-0.2, 0.1, 0.4), (1.2, 0.9, 0.8))
    gable((92, 70, 56), (-0.2, 0.1, 0.8), (1.34, 1.04, 0.42))
    box(dark, (0.3, 0.3, 0.9), (0.3, 0.3, 1.8))  # chimney
    box(stone, (0.3, 0.3, 1.82), (0.38, 0.38, 0.08))
    for i in range(3):  # smoke
        ball((120, 116, 118), (0.34 + i * 0.1, 0.3, 2.0 + i * 0.2), 0.1 + i * 0.045)
    box(DARK, (-0.2, -0.36, 0.34), (0.5, 0.04, 0.5))  # forge mouth
    ball(glow(FIRE), (-0.2, -0.36, 0.22), (0.2, 0.05, 0.14))
    ball(glow(FIRE2), (-0.2, -0.39, 0.18), (0.11, 0.04, 0.07))
    box(TIMBER, (0.65, -0.3, 0.75), (0.7, 0.9, 0.06), rot=(0, 10, 0))  # lean-to
    for y in (-0.7, 0.1):
        tube(TIMBER, (0.95, y, 0), (0.95, y, 0.68), 0.03)
    with at((0.6, -0.55, 0)):  # anvil on a stump
        tube(TIMBER, (0, 0, 0), (0, 0, 0.2), 0.13)
        box(metal((70, 72, 80)), (0, 0, 0.26), (0.16, 0.12, 0.12))
        box(metal((70, 72, 80)), (0, 0, 0.34), (0.34, 0.14, 0.06))
        tube(metal((70, 72, 80)), (-0.17, 0, 0.34), (-0.3, 0, 0.34), 0.035, 0)
        tube(TIMBER, (0.05, -0.02, 0.4), (0.2, -0.05, 0.58), 0.018)  # hammer
        box(metal(), (0.05, -0.02, 0.4), (0.12, 0.06, 0.06), rot=(0, 40, 0))
    tube(TIMBER, (-0.7, -0.55, 0), (-0.7, -0.55, 0.26), 0.14)  # quench barrel
    tube((90, 150, 210), (-0.7, -0.55, 0.26), (-0.7, -0.55, 0.27), 0.12)


@model("buildings", "tavern")
def tavern():
    box(M((126, 118, 108), "stone"), (0, 0, 0.2), (1.5, 1.05, 0.4))
    box(PLASTER, (0, 0, 0.72), (1.56, 1.1, 0.66))  # jettied upper floor
    gable((112, 72, 46), (0, 0, 1.05), (1.72, 1.26, 0.62))
    for x in (-0.78, -0.26, 0.26, 0.78):  # half-timbering
        box(TIMBER, (x, -0.555, 0.72), (0.05, 0.03, 0.66))
    box(TIMBER, (0, -0.555, 0.41), (1.58, 0.03, 0.06))
    box(TIMBER, (0, -0.555, 1.04), (1.58, 0.03, 0.05))
    for s in (-1, 1):
        box(TIMBER, (s * 0.52, -0.556, 0.72), (0.04, 0.02, 0.76), rot=(0, s * 38, 0))
        _window(s * 0.52, -0.56, 0.75, 0.16, 0.2)
        _window(s * 0.5, -0.53, 0.22, 0.14, 0.14)
    _window(0, -0.56, 0.76, 0.16, 0.2)
    _door(0, -0.53, 0.26, 0.36, arch=False)
    box(M((126, 118, 108), "stone"), (0.5, 0.25, 1.2), (0.24, 0.24, 1.3))  # chimney
    for i in range(2):
        ball((150, 146, 142), (0.54 + i * 0.1, 0.25, 1.98 + i * 0.2), 0.09 + i * 0.04)
    tube(TIMBER, (-0.6, -0.56, 0.95), (-0.6, -0.9, 0.95), 0.02)  # hanging sign
    box(TIMBER, (-0.6, -0.84, 0.8), (0.04, 0.22, 0.2))
    ball(glow(WARM), (-0.62, -0.84, 0.8), (0.03, 0.07, 0.07))
    for i in range(2):  # barrels by the door
        tube((120, 84, 50), (0.4 + i * 0.22, -0.7, 0), (0.4 + i * 0.22, -0.7, 0.24), 0.1)
        ring(metal((80, 80, 88)), (0.4 + i * 0.22, -0.7, 0.12), 0.1, 0.012)
