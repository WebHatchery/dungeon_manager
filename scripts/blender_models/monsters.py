"""Dungeon creatures. Palettes follow the original procedural sprites."""

from math import cos, pi, sin

from .kit import *  # noqa: F401,F403
from .registry import model


# ------------------------------------------------------------ basic folk

@model("monsters", "imp", scale=0.86)
def imp():
    red = (200, 50, 50)
    A = humanoid(red, red, b=0.9, hr=0.33, eye=(255, 255, 0), eye_glow=True)
    horns(A, (100, 20, 20), L=0.28)
    ears(A, red, 0.2)
    wings((120, 25, 25), z=1.0, span=0.6, h=0.42)
    tail(red, [(0, 0.2, 0.6), (-0.3, 0.4, 0.4), (-0.52, 0.42, 0.62)], 0.05, tip=(100, 20, 20))
    pick(A["hr"])


@model("monsters", "goblin", scale=0.9)
def goblin():
    skin = (50, 150, 50)
    A = humanoid(skin, M((110, 80, 45), "leather"), arms=skin, legs=(70, 60, 40), hr=0.33,
                 eye=(255, 50, 0), eye_glow=True)
    ears(A, (70, 170, 70), 0.42)
    snout(A, skin, 0.05, 0.3, nose=None)
    club(A["hr"], WOOD, L=0.6, r=0.1)


@model("monsters", "hobgoblin")
def hobgoblin():
    skin, plate = (96, 138, 74), metal((112, 96, 72))
    A = humanoid(skin, plate, arms=skin, legs=(70, 104, 56), feet=plate, b=1.1, la="hold",
                 eye=(255, 190, 70), eye_glow=True)
    helm(A, plate, plume=(168, 52, 44), style="cap")
    ears(A, skin, 0.22)
    pads(A, plate)
    belt(A, (168, 52, 44))
    spear(A["hr"], metal((158, 160, 168)), (102, 72, 42))
    shield(A["hl"], (168, 52, 44), plate, emblem=metal((158, 160, 168)))


@model("monsters", "beastling", scale=1.15, yaw=30, forward=90)
def beastling():
    hide, dark = M((146, 122, 130), "flesh"), M((112, 92, 100), "flesh")
    A = quadruped(hide, L=0.8, H=0.5, r=0.24, hr=0.24, leg=dark, snout=0.14, ear=0.2,
                  eye=(190, 255, 170), tail=dark)
    for i in range(4):
        x = -0.25 + i * 0.17
        tube(dark, (x, 0, A["back"] - 0.04), (x + 0.05, 0, A["back"] + 0.14), 0.05, 0)


@model("monsters", "orc", scale=1.05)
def orc():
    skin = (100, 180, 80)
    A = humanoid(skin, M((90, 70, 50), "leather"), arms=skin, legs=(70, 55, 40), b=1.28,
                 eye=(255, 50, 0), eye_glow=True)
    tusks(A, M(BONE, "bone"))
    pads(A, metal((120, 120, 130)))
    belt(A, (50, 40, 30), buckle=metal())
    ears(A, skin, 0.14)
    axe(A["hr"], metal((169, 169, 175)), WOOD, L=1.0, size=0.24)


@model("monsters", "gnoll")
def gnoll():
    fur, dark = (150, 126, 88), (104, 84, 58)
    A = humanoid(fur, M((96, 70, 46), "leather"), arms=fur, legs=dark, b=1.1,
                 eye=(255, 190, 70), eye_glow=True)
    snout(A, fur, 0.2, 0.48)
    hc, r = A["head"], A["r"]
    for s in (-1, 1):
        tube(dark, add(hc, (s * 0.5 * r, 0, 0.7 * r)), add(hc, (s * 0.75 * r, 0, 1.55 * r)), 0.3 * r, 0)
    ball(dark, add(hc, (0, 0.2, 0.1)), (0.16, 0.2, 0.3))  # mane
    for i in range(5):  # hide spots
        ball(dark, (0.2 * cos(i * 2.2), -0.2, 0.75 + 0.07 * i), 0.045)
    axe(A["hr"], metal((150, 152, 160)), (100, 70, 42), L=1.45, size=0.17)


@model("monsters", "kobold", scale=0.86)
def kobold():
    skin, pale = (112, 122, 78), (146, 150, 108)
    A = humanoid(skin, M((96, 70, 46), "leather"), arms=skin, legs=skin, hr=0.31,
                 eye=(255, 120, 60), eye_glow=True)
    snout(A, pale, 0.22, 0.42)
    ears(A, skin, 0.16, up=1.0)
    hc, r = A["head"], A["r"]
    tube((196, 128, 44), add(hc, (0, 0, r * 0.9)), add(hc, (0, 0, r * 1.35)), 0.06)  # candle
    flame(add(hc, (0, 0, r * 1.5)), 0.09)
    tail(skin, [(0, 0.2, 0.55), (0.25, 0.4, 0.35), (0.5, 0.45, 0.3)], 0.07)
    pick(A["hr"], metal((140, 142, 150)))


# --------------------------------------------------------------- casters

@model("monsters", "warlock")
def warlock():
    A = humanoid((38, 28, 52), (80, 40, 120), robe=True, hands=(150, 130, 150),
                 eye=(150, 255, 150), eye_glow=True)
    hood(A, (60, 30, 90))
    belt(A, (60, 30, 90), buckle=glow((200, 100, 255)))
    staff(A["hr"], (101, 67, 33), glow((200, 100, 255)), prongs=(101, 67, 33))


@model("monsters", "cultist")
def cultist():
    A = humanoid((26, 13, 13), (126, 48, 42), robe=True, hands=(170, 130, 110), la="up",
                 eye=(255, 95, 60), eye_glow=True)
    hood(A, (92, 34, 30))
    belt(A, (96, 64, 36))
    dagger(A["hr"], metal((150, 150, 160)), (96, 64, 36), L=0.38)
    tube((225, 215, 190), add(A["hl"], (0, 0, 0.02)), add(A["hl"], (0, 0, 0.24)), 0.045)
    flame(add(A["hl"], (0, 0, 0.34)), 0.1, (255, 175, 60))


@model("monsters", "hexbinder")
def hexbinder():
    green = (90, 255, 180)
    A = humanoid((206, 210, 194), (42, 78, 70), robe=True, hands=(206, 210, 194), ra="up", la="up",
                 eye=(120, 255, 160), eye_glow=True)
    hood(A, (26, 50, 46))
    hc, r = A["head"], A["r"]
    box((26, 50, 46), add(hc, (0, -r, -0.35 * r)), (r * 0.5, 0.04, 0.03))  # mask mouth slit
    for h in (A["hr"], A["hl"]):
        ball(glow(green), add(h, (0, -0.02, 0.16)), 0.09)
        ring(glow((120, 255, 160)), add(h, (0, -0.02, 0.16)), 0.15, 0.015, rot=(60, 20, 0))
    for i in range(3):  # binding sigils on the robe
        ring(glow(green), (0, -0.29 + i * 0.01, 0.2 + i * 0.16), 0.07 - i * 0.012, 0.012, rot=(90, 0, 0))


@model("monsters", "overseer", scale=1.05)
def overseer():
    gold = (184, 152, 60)
    A = humanoid(M((148, 128, 108), "flesh"), (92, 54, 96), robe=True, b=1.15,
                 eye=(255, 210, 120), eye_glow=True)
    belt(A, gold, buckle=metal((178, 150, 66)))
    tube(gold, (0, 0, 0.02), (0, 0, 0.09), 0.44, 0.43)  # hem
    pads(A, metal((178, 150, 66)), 1.1)
    ring(metal((178, 150, 66)), (0, 0, 1.17), 0.2, 0.045)  # collar
    hc, r = A["head"], A["r"]
    ring(metal((178, 150, 66)), add(hc, (0, 0, r * 0.55)), r * 0.82, 0.03)  # circlet
    whip(A["hr"], (60, 36, 30))


@model("monsters", "archivist")
def archivist():
    A = humanoid(M((150, 132, 112), "flesh"), (58, 72, 104), robe=True, la="hold",
                 eye=(150, 220, 255), eye_glow=True)
    hood(A, (42, 54, 80), point=False)
    hc, r = A["head"], A["r"]
    for s in (-1, 1):  # spectacles
        ring(metal(GOLD), add(hc, (s * 0.4 * r, -0.93 * r, 0.1 * r)), 0.22 * r, 0.015, rot=(90, 0, 0))
    h = A["hl"]
    for i, c in enumerate(((122, 62, 44), (74, 96, 58), (96, 78, 120))):
        box(M(c, "leather"), add(h, (0, -0.1, 0.07 + i * 0.1)), (0.32 - i * 0.03, 0.26, 0.09), rot=(0, 0, i * 14 - 10))
        box((224, 216, 190), add(h, (0, -0.115, 0.07 + i * 0.1)), (0.28 - i * 0.03, 0.26, 0.055), rot=(0, 0, i * 14 - 10))
    tube((224, 216, 190), add(A["hr"], (0, -0.02, -0.16)), add(A["hr"], (0.05, -0.02, 0.26)), 0.05)  # scroll
    belt(A, (42, 54, 80))


# -------------------------------------------------------- aberrations

@model("monsters", "flesh_amalgam", scale=1.1, yaw=-10)
def flesh_amalgam():
    a, b, c = M((186, 158, 148), "flesh"), M((132, 132, 124), "flesh"), M((158, 106, 96), "flesh")
    stitch = (70, 54, 50)
    ball(a, (0, 0, 0.62), (0.56, 0.44, 0.6))
    ball(b, (0.34, -0.05, 1.0), (0.36, 0.32, 0.36))
    ball(c, (-0.36, 0.0, 0.9), (0.34, 0.3, 0.4))
    ball(a, (-0.05, -0.05, 1.36), (0.28, 0.26, 0.27))
    ball(c, (0.3, -0.25, 0.4), (0.26, 0.22, 0.26))
    for p, r, g in (((-0.1, -0.3, 1.4), 0.08, (255, 236, 180)), ((0.38, -0.33, 1.08), 0.07, (180, 255, 200)),
                    ((-0.42, -0.27, 1.0), 0.06, (255, 236, 180)), ((0.1, -0.44, 0.75), 0.05, (180, 255, 200))):
        ball(glow(g), p, r)
    limb(b, (0.5, 0, 1.0), (0.82, -0.1, 0.55), 0.13, 0.11)
    ball(b, (0.84, -0.12, 0.45), 0.14)
    limb(c, (-0.5, 0, 0.9), (-0.8, -0.15, 0.4), 0.12, 0.1)
    ball(c, (-0.82, -0.17, 0.3), 0.13)
    limb(a, (0.1, 0.1, 1.4), (0.42, 0.1, 1.72), 0.08, 0.06)  # the arm that should not be there
    ball(a, (0.45, 0.1, 1.77), 0.08)
    for i in range(6):  # stitches across the seams
        box(stitch, (-0.2 + i * 0.07, -0.42 + abs(i - 2.5) * 0.02, 0.98 + i * 0.03), (0.02, 0.03, 0.1), rot=(0, 30, 0))
    for s in (-1, 1):
        ball(b, (s * 0.3, -0.1, 0.1), (0.2, 0.26, 0.12))


@model("monsters", "void_touched")
def void_touched():
    violet = (180, 110, 255)
    A = humanoid((46, 38, 62), (32, 26, 46), arms=(46, 38, 62), legs=(32, 26, 46), la="up",
                 eye=(228, 190, 255), eye_glow=True)
    ball(glow(violet), (0, -0.19, 0.9), 0.11)  # the hole where something came through
    ring((62, 44, 78), (0, -0.2, 0.9), 0.13, 0.03, rot=(90, 0, 0))
    for p in ((0.12, -0.2, 0.7), (-0.14, -0.19, 1.05), (0.18, -0.15, 1.08), (-0.08, -0.2, 0.6)):
        ball(glow(violet), p, 0.03)
    hc, r = A["head"], A["r"]
    tube(glow(violet), add(hc, (0.1, -0.2, r * 0.75)), add(hc, (-0.05, -0.1, r * 1.0)), 0.03)
    for i in range(6):  # shards pulled out of place
        a = i * pi / 3
        p = (cos(a) * 0.72, sin(a) * 0.3 - 0.05, 0.75 + 0.5 * sin(a * 2.3))
        tube((62, 44, 78) if i % 2 else glow(violet), p, add(p, (0.03, 0, 0.2)), 0.05, 0, seg=4)
    ball(glow((228, 190, 255)), add(A["hl"], (0, 0, 0.14)), 0.07)


@model("monsters", "shadow_stalker", alpha=0.93)
def shadow_stalker():
    A = humanoid((12, 12, 20), (24, 22, 36), b=0.82, hr=0.27, la="hold",
                 eye=(150, 245, 255), eye_glow=True)
    hood(A, (18, 16, 28))
    cape(A, (16, 14, 26))
    steel = metal((140, 160, 180))
    dagger(A["hr"], steel, tilt=28, L=0.5)
    dagger(A["hl"], steel, tilt=-28, L=0.5)
    for i in range(4):  # trailing wisps
        tube((16, 14, 26), (-0.3 + i * 0.2, 0.3, 0.3), (-0.4 + i * 0.25, 0.42, 0.02), 0.09, 0)


# ----------------------------------------------------------------- tanks

@model("monsters", "troll", scale=1.2)
def troll():
    skin = (120, 140, 100)
    A = humanoid(skin, skin, legs=(101, 67, 33), feet=skin, b=1.38, hr=0.26,
                 eye=(255, 255, 0), eye_glow=True)
    ball((140, 158, 118), (0, -0.14, 0.78), (0.3, 0.2, 0.26))  # paunch
    snout(A, (104, 124, 88), 0.1, 0.36, nose=None)  # heavy nose
    ears(A, skin, 0.24, up=0.1)
    tusks(A, M(BONE, "bone"), 0.3)
    for i in range(3):  # warts along the back
        ball((96, 116, 82), (-0.2 + i * 0.2, 0.2, 1.12), 0.07)
    club(A["hr"], (101, 67, 33), L=1.0, r=0.16)


@model("monsters", "ogre", scale=1.25)
def ogre():
    skin, dark = (124, 108, 90), (90, 78, 64)
    A = humanoid(skin, skin, legs=dark, feet=skin, b=1.55, hr=0.25, eye=(220, 190, 90), eye_glow=True)
    ball((140, 122, 102), (0, -0.16, 0.74), (0.4, 0.28, 0.32))  # belly
    belt(A, dark, z=0.56, buckle=metal((88, 90, 96)))
    tusks(A, M(BONE, "bone"), 0.5)
    ears(A, skin, 0.12)
    hc, r = A["head"], A["r"]
    tube(M(BONE, "bone"), add(hc, (0, 0, r * 0.8)), add(hc, (0, 0.05, r * 1.4)), 0.07, 0)  # stub horn
    club(A["hr"], (104, 72, 40), L=1.05, r=0.17, band=metal((88, 90, 96)), spikes=metal((88, 90, 96)))


@model("monsters", "ironbound", scale=1.1)
def ironbound():
    iron, dark, blue = metal((98, 102, 110)), metal((62, 66, 74)), glow((120, 200, 255))
    A = humanoid(iron, iron, arms=dark, legs=dark, hands=iron, feet=iron, b=1.3, la="hold", eye=None)
    helm(A, iron, visor=blue)
    pads(A, iron, 1.25)
    box(dark, (0, -0.24, 0.9), (0.36, 0.1, 0.34))
    ball(blue, (0, -0.3, 0.92), 0.08)  # the binding core
    for s in (-1, 1):
        ball(iron, add(A["hr" if s > 0 else "hl"], (0, -0.02, -0.02)), 0.17)  # gauntlet fists
        for z in (0.72, 1.06):
            ball(dark, (s * 0.2, -0.27, z), 0.035)  # rivets
    belt(A, dark)


@model("monsters", "stone_warden", scale=1.15)
def stone_warden():
    rock, dark, moss = M((126, 122, 112), "stone"), M((92, 88, 82), "stone"), (74, 104, 56)
    amber = glow((255, 176, 72))
    for s in (-1, 1):
        box(dark, (s * 0.22, 0, 0.26), (0.3, 0.34, 0.52))
        box(rock, (s * 0.22, -0.04, 0.08), (0.36, 0.44, 0.16))
        box(rock, (s * 0.62, 0, 1.2), (0.36, 0.4, 0.34), rot=(0, s * 12, 0))  # shoulder boulder
        box(dark, (s * 0.68, -0.04, 0.82), (0.24, 0.26, 0.5))
        box(rock, (s * 0.7, -0.1, 0.46), (0.32, 0.34, 0.32))  # fist
        ball(moss, (s * 0.6, 0.02, 1.4), (0.2, 0.2, 0.08))
        ball(amber, (s * 0.1, -0.2, 1.62), 0.045)
    box(rock, (0, 0, 0.9), (0.8, 0.5, 0.78))
    box(dark, (0, -0.02, 1.34), (0.5, 0.42, 0.14))
    box(rock, (0, -0.02, 1.6), (0.44, 0.38, 0.4))
    box(dark, (0, -0.2, 1.47), (0.3, 0.06, 0.06))  # jaw line
    ball(moss, (-0.1, 0, 1.82), (0.2, 0.18, 0.07))
    ring(amber, (0, -0.26, 0.95), 0.13, 0.025, rot=(90, 0, 0))  # ward rune
    box(amber, (0, -0.26, 0.95), (0.03, 0.03, 0.2))
    for p in ((0.25, -0.26, 0.7), (-0.3, -0.26, 1.15)):  # cracks
        box(dark, p, (0.03, 0.02, 0.2), rot=(0, 25, 0))


# ---------------------------------------------------------------- undead

def _skeleton(bone, eye, b=1.0):
    """Bare-boned biped; returns hand anchors."""
    for s in (-1, 1):
        limb(bone, (s * 0.12, 0, 0.6), (s * 0.14, -0.02, 0.32), 0.045, 0.04)
        limb(bone, (s * 0.14, -0.02, 0.32), (s * 0.15, 0, 0.06), 0.04, 0.035)
        ball(bone, (s * 0.15, -0.07, 0.04), (0.07, 0.13, 0.045))
    ball(bone, (0, 0, 0.62), (0.2, 0.11, 0.09))  # pelvis
    tube(bone, (0, 0.02, 0.62), (0, 0.02, 1.16), 0.04)  # spine
    for i in range(4):
        ring(bone, (0, 0, 0.8 + i * 0.09), 0.17 + i * 0.012, 0.028)
    hands = {}
    for s, key in ((1, "hr"), (-1, "hl")):
        sh, el, h = (s * 0.26, 0, 1.1), (s * 0.4, 0, 0.86), (s * 0.44, -0.2, 0.8)
        limb(bone, sh, el, 0.045, 0.04)
        limb(bone, el, h, 0.04, 0.035)
        ball(bone, h, 0.06)
        hands[key] = h
    hc = (0, -0.02, 1.4)
    ball(bone, hc, (0.25, 0.26, 0.25))
    box(bone, add(hc, (0, -0.08, -0.24)), (0.24, 0.24, 0.12))  # jaw
    for s in (-1, 1):
        ball(DARK, add(hc, (s * 0.1, -0.22, 0.03)), 0.07)
        if eye:
            ball(glow(eye), add(hc, (s * 0.1, -0.26, 0.03)), 0.032)
    for i in range(4):
        box(DARK, add(hc, (-0.075 + i * 0.05, -0.2, -0.22)), (0.015, 0.02, 0.08))  # teeth gaps
    hands.update(head=hc, r=0.26, top=1.66, b=b)
    return hands


@model("monsters", "skeleton")
def skeleton():
    A = _skeleton(M(BONE, "bone"), (255, 60, 40))
    sword(A["hr"], metal((192, 192, 200)), (70, 60, 50), L=0.7)
    shield(A["hl"], (90, 70, 50), metal((120, 120, 128)), r=0.2, emblem=M(BONE, "bone"))


@model("monsters", "vampire")
def vampire():
    A = humanoid((220, 220, 230), (30, 30, 40), legs=(24, 24, 32), hands=(220, 220, 230), la="up",
                 eye=(255, 0, 0), eye_glow=True)
    cape(A, (40, 10, 10), collar=True)
    hair(A, (14, 12, 18))
    hc, r = A["head"], A["r"]
    tube((14, 12, 18), add(hc, (0, -0.7 * r, 0.75 * r)), add(hc, (0, -0.95 * r, 0.3 * r)), 0.1, 0)  # widow's peak
    for s in (-1, 1):
        tube((250, 250, 250), add(hc, (s * 0.12 * r, -0.92 * r, -0.4 * r)), add(hc, (s * 0.12 * r, -0.94 * r, -0.62 * r)), 0.02, 0)
    box((150, 20, 20), (0, -0.21, 0.92), (0.14, 0.03, 0.3))  # waistcoat
    ball(metal(GOLD), (0, -0.2, 1.1), 0.045)
    ears(A, (220, 220, 230), 0.12)


@model("monsters", "zombie")
def zombie():
    skin, rags = M((100, 140, 80), "flesh"), (80, 70, 60)
    A = humanoid(skin, rags, arms=skin, legs=(64, 58, 52), feet=skin, ra="fwd", la="fwd",
                 eye=(200, 200, 100), eye_glow=True)
    hc, r = A["head"], A["r"]
    ball((70, 96, 58), add(hc, (0.14, -0.1, 0.2)), 0.1)  # exposed scalp wound
    box(DARK, add(hc, (0, -r, -0.45 * r)), (r * 0.6, 0.04, 0.05))  # slack mouth
    for i in range(5):  # torn hem
        a = i * 2 * pi / 5
        tube(rags, (cos(a) * 0.22, sin(a) * 0.16, 0.58), (cos(a) * 0.26, sin(a) * 0.2, 0.42), 0.08, 0, seg=4)
    box((120, 40, 40), (0.1, -0.21, 0.9), (0.12, 0.03, 0.16))  # old wound


@model("monsters", "ghost", alpha=0.82)
def ghost():
    body = M((180, 200, 255), "flesh")
    blue = glow((100, 150, 255))
    ball(body, (0, 0, 1.3), 0.36)
    tube(body, (0, 0, 1.25), (0, 0, 0.55), 0.36, 0.3)
    for i in range(6):  # ragged hem
        a = i * 2 * pi / 6
        tube(body, (cos(a) * 0.2, sin(a) * 0.2, 0.6), (cos(a) * 0.3, sin(a) * 0.3, 0.2), 0.14, 0)
    for s in (-1, 1):
        chain(body, [(s * 0.3, 0, 1.05), (s * 0.55, -0.12, 1.0), (s * 0.66, -0.25, 1.15)], 0.09, 0.05)
        ball(blue, (s * 0.14, -0.32, 1.36), (0.06, 0.04, 0.09))
    ball(DARK, (0, -0.33, 1.15), (0.07, 0.04, 0.1))  # the wail
    chain(metal((120, 130, 150)), [(-0.3, -0.1, 0.9), (-0.2, -0.3, 0.75), (0.05, -0.34, 0.7), (0.25, -0.25, 0.8)], 0.03, 0.03)


@model("monsters", "lich", scale=1.05)
def lich():
    teal, trim = (120, 245, 210), (120, 104, 168)
    A = humanoid(M((232, 228, 208), "bone"), (74, 66, 112), robe=True, la="up",
                 eye=teal, eye_glow=True)
    hc, r = A["head"], A["r"]
    box(DARK, add(hc, (0, -r, -0.42 * r)), (r * 0.55, 0.04, 0.04))
    for s in (-1, 1):
        ball(DARK, add(hc, (s * 0.4 * r, -0.86 * r, 0.1 * r)), 0.26 * r)  # sockets behind the glow
        ball(glow(teal), add(hc, (s * 0.4 * r, -0.98 * r, 0.1 * r)), 0.12 * r)
    crown(A, metal(trim), gem=glow(teal))
    cape(A, trim, collar=True)
    belt(A, trim, buckle=glow(teal))
    tube(trim, (0, 0, 0.02), (0, 0, 0.09), 0.4, 0.39)
    staff(A["hr"], (60, 54, 80), glow(teal), prongs=M(BONE, "bone"), orb_r=0.11)
    ball(glow(teal), add(A["hl"], (0, 0, 0.16)), 0.09)  # phylactery spark


@model("monsters", "grave_hulk", scale=1.25)
def grave_hulk():
    hide, rot, plate = (186, 172, 138), (146, 158, 116), M((228, 222, 200), "bone")
    A = humanoid(hide, hide, legs=rot, arms=rot, hands=hide, b=1.6, hr=0.24,
                 eye=(255, 200, 70), eye_glow=True)
    ball(rot, (0, -0.1, 0.76), (0.4, 0.3, 0.3))
    for i in range(3):  # ribs breaking the skin
        ring(plate, (0, -0.06, 0.84 + i * 0.1), 0.4 + i * 0.03, 0.03)
    pads(A, plate, 1.3)
    hc, r = A["head"], A["r"]
    ball(plate, add(hc, (0, 0, r * 0.4)), (r * 1.1, r * 1.1, r * 0.7))  # skull cap
    box(plate, add(hc, (0, -r * 0.8, -r * 0.6)), (r * 1.1, 0.12, 0.1))  # jaw plate
    for s in (-1, 1):
        tube(plate, (s * 0.5, 0.05, 1.15), (s * 0.7, 0.1, 1.5), 0.07, 0)  # grave spurs
        ball(hide, add(A["hr" if s > 0 else "hl"], (0, 0, -0.03)), 0.17)
    for p in ((0.3, -0.3, 0.62), (-0.28, -0.32, 0.9)):
        ball((110, 70, 60), p, 0.06)


# ---------------------------------------------------------------- demons

@model("monsters", "demon_spawn", scale=0.95)
def demon_spawn():
    red, dark = (180, 20, 20), (80, 0, 0)
    A = humanoid(red, red, legs=(140, 14, 14), la="up", eye=(255, 100, 0), eye_glow=True)
    horns(A, dark, L=0.34, out=0.35)
    ears(A, red, 0.18)
    wings((100, 10, 10), z=1.0, span=0.7, h=0.5, bone=dark)
    tail(red, [(0, 0.2, 0.6), (0.3, 0.42, 0.42), (0.55, 0.45, 0.66)], 0.05, tip=dark)
    flame(add(A["hl"], (0, 0, 0.16)), 0.11, (255, 140, 0))
    for s in (-1, 1):
        tube(dark, add(A["hr"], (s * 0.04, -0.06, 0)), add(A["hr"], (s * 0.07, -0.2, -0.04)), 0.03, 0)


@model("monsters", "bile_demon", scale=1.1, yaw=-12)
def bile_demon():
    hide, belly, bone = (180, 200, 50), (206, 220, 110), M(BONE, "bone")
    ball(hide, (0, 0, 0.62), (0.72, 0.6, 0.6))
    ball(belly, (0, -0.2, 0.52), (0.56, 0.46, 0.44))
    ball(hide, (0, -0.1, 1.2), (0.42, 0.38, 0.32))
    for s in (-1, 1):
        chain(bone, [(s * 0.3, -0.05, 1.36), (s * 0.62, -0.05, 1.5), (s * 0.78, -0.1, 1.82)], 0.1, 0.01)
        ball(glow((255, 100, 0)), (s * 0.16, -0.43, 1.3), 0.06)
        ball(hide, (s * 0.5, -0.2, 0.12), (0.24, 0.3, 0.13))
        limb(hide, (s * 0.62, -0.1, 0.8), (s * 0.82, -0.3, 0.5), 0.13, 0.11)
        for i in range(2):
            tube(bone, (s * (0.1 + i * 0.14), -0.44, 1.08), (s * (0.1 + i * 0.14), -0.46, 0.96), 0.035, 0)  # fangs
    box((70, 40, 20), (0, -0.42, 1.09), (0.44, 0.08, 0.07))  # maw
    for p in ((0.45, -0.42, 0.75), (-0.3, -0.52, 0.5), (0.1, -0.6, 0.35), (-0.55, -0.25, 0.9)):
        ball((150, 170, 40), p, 0.07)  # boils


@model("monsters", "succubus")
def succubus():
    skin, dress, dark = M((220, 160, 180), "flesh"), (80, 40, 60), (60, 20, 40)
    A = humanoid(skin, dress, arms=skin, legs=skin, feet=(40, 20, 30), b=0.88, la="up",
                 eye=(255, 100, 200), eye_glow=True)
    hair(A, dark, long=True)
    horns(A, (40, 20, 30), L=0.22, out=0.3, thick=0.2)
    wings(dark, z=1.05, span=0.78, h=0.55, bone=(40, 20, 30))
    tail(skin, [(0, 0.2, 0.6), (-0.3, 0.4, 0.3), (-0.55, 0.42, 0.5)], 0.035, tip=(40, 20, 30))
    tube(dress, (0, 0, 0.5), (0, 0, 0.66), 0.3, 0.24)  # skirt
    ball(glow((255, 100, 200)), add(A["hl"], (0, 0, 0.15)), 0.07)  # charm
    whip(A["hr"], (40, 20, 30))


def _fire_ridge(A, n=5, size=0.12):
    for i in range(n):
        x = -A["L"] * 0.35 + i * A["L"] * 0.7 / (n - 1)
        flame((x, 0, A["back"] + 0.02), size * (1.0 - 0.1 * abs(i - 1)))


@model("monsters", "hellhound", scale=1.15, yaw=30, forward=90)
def hellhound():
    red = (180, 50, 40)
    A = quadruped(red, L=1.0, H=0.56, r=0.22, hr=0.2, leg=(140, 36, 30), eye=(255, 200, 50), snout=0.22)
    _fire_ridge(A)
    flame((0.68, 0, 0.82), 0.13)
    chain(red, [(0.45, 0, 0.6), (0.6, 0, 0.7), (0.68, 0, 0.8)], 0.06)
    hc = A["head"]
    for sy in (-1, 1):
        tube(M(BONE, "bone"), add(hc, (-0.36, sy * 0.05, -0.1)), add(hc, (-0.36, sy * 0.05, -0.2)), 0.025, 0)


@model("monsters", "infernal_hound", scale=1.3, yaw=30, forward=90)
def infernal_hound():
    hide, dark = (96, 42, 44), (58, 24, 28)
    A = quadruped(hide, L=1.05, H=0.6, r=0.26, hr=0.21, leg=dark, eye=(255, 230, 90), snout=0.24, belly=dark)
    # second head, snarling low beside the first
    hc2 = add(A["head"], (0.06, -0.3, -0.12))
    limb(hide, (-0.4, -0.1, 0.68), hc2, 0.16, 0.16)
    ball(hide, hc2, 0.19)
    limb(hide, add(hc2, (-0.1, 0, -0.05)), add(hc2, (-0.34, 0, -0.08)), 0.12, 0.08)
    for sy in (-1, 1):
        ball(glow((255, 230, 90)), add(hc2, (-0.14, sy * 0.1, 0.06)), 0.04)
    _fire_ridge(A, 6, 0.13)
    flame((0.74, 0, 0.9), 0.15)
    chain(dark, [(0.48, 0, 0.66), (0.64, 0, 0.76), (0.74, 0, 0.88)], 0.07)
    for i in range(3):  # ember cracks along the flank
        ball(glow((255, 150, 40)), (-0.2 + i * 0.22, -0.25, 0.6 + 0.04 * (i % 2)), 0.04)


@model("monsters", "balor", scale=1.3)
def balor():
    skin, dark = (112, 30, 26), (78, 20, 18)
    A = humanoid(skin, skin, legs=dark, feet=dark, b=1.4, hr=0.26, la="hold",
                 eye=(255, 235, 120), eye_glow=True)
    horns(A, (76, 60, 50), L=0.5, out=0.75, thick=0.36)
    wings((56, 18, 18), z=1.05, span=1.15, h=0.8, bone=dark)
    pads(A, metal((70, 60, 62)), 1.25)
    belt(A, metal((70, 60, 62)), buckle=glow((255, 130, 30)))
    for i in range(3):  # furnace cracks in the chest
        box(glow((255, 130, 30)), (-0.12 + i * 0.12, -0.3, 0.95 - 0.06 * (i % 2)), (0.03, 0.03, 0.2), rot=(0, 20 - i * 20, 0))
    tusks(A, M(BONE, "bone"), 0.3)
    # flaming sword
    with at(A["hr"], (-8, 14, 0)):
        tube(metal((70, 60, 62)), (0, 0, -0.12), (0, 0, 0.08), 0.035)
        box(metal((70, 60, 62)), (0, 0, 0.1), (0.3, 0.07, 0.06))
        box(glow(FIRE), (0, 0, 0.55), (0.14, 0.05, 0.86))
        box(glow(FIRE2), (0, -0.01, 0.5), (0.06, 0.06, 0.7))
        flame((0, 0, 1.0), 0.14)
    chain(glow((255, 140, 50)), [A["hl"], add(A["hl"], (-0.25, -0.1, 0.3)), add(A["hl"], (-0.5, -0.1, 0.2)),
                                  add(A["hl"], (-0.6, -0.12, -0.15)), add(A["hl"], (-0.45, -0.15, -0.45))], 0.035, 0.012)
    tail(dark, [(0, 0.25, 0.6), (0.4, 0.5, 0.3), (0.75, 0.5, 0.45)], 0.07, tip=(76, 60, 50))


# ---------------------------------------------------------------- beasts

@model("monsters", "spider", scale=1.45, yaw=20, forward=90)
def spider():
    body, dark, leg = (40, 40, 45), (30, 30, 35), (35, 35, 40)
    ball(body, (0.32, 0, 0.5), (0.5, 0.42, 0.38))  # abdomen
    ball(dark, (-0.24, 0, 0.42), (0.3, 0.28, 0.24))  # head
    ball((150, 20, 20), (0.38, 0, 0.86), (0.16, 0.14, 0.04))  # hourglass
    for sy in (-1, 1):
        for i in range(4):
            x = -0.32 + i * 0.16
            knee = (x - 0.1 + i * 0.1, sy * 0.52, 0.8 - i * 0.04)
            foot = (x - 0.22 + i * 0.2, sy * 0.74, 0.02)
            limb(leg, (x, sy * 0.2, 0.42), knee, 0.065, 0.055)
            limb(leg, knee, foot, 0.055, 0.03)
        tube(M(BONE, "bone"), (-0.42, sy * 0.08, 0.36), (-0.5, sy * 0.05, 0.2), 0.04, 0)  # fangs
        for j in range(3):
            ball(glow((200, 20, 20)), (-0.44 + j * 0.04, sy * (0.06 + j * 0.05), 0.5 + j * 0.04), 0.04 - j * 0.006)


@model("monsters", "lizard", scale=1.3, yaw=30, forward=90)
def lizard():
    scale, belly = metal((60, 140, 60)), (40, 100, 40)
    A = quadruped(scale, L=1.0, H=0.34, r=0.2, hr=0.17, leg=belly, leg_r=0.06, snout=0.26, ear=0,
                  eye=(255, 255, 0), belly=(150, 170, 90))
    chain(scale, [(0.45, 0, 0.34), (0.75, 0.08, 0.26), (1.0, 0.2, 0.16), (1.2, 0.36, 0.08)], 0.13, 0.02)
    for i in range(7):  # dorsal crest
        x = -0.5 + i * 0.16
        tube(belly, (x, 0, A["back"] - 0.03 + (0.1 if i == 0 else 0)), (x + 0.04, 0, A["back"] + 0.12 + (0.1 if i == 0 else 0)), 0.05, 0, seg=4)
    hc = A["head"]
    tube((200, 60, 80), add(hc, (-0.42, 0, -0.08)), add(hc, (-0.58, 0, -0.12)), 0.015)  # tongue


@model("monsters", "bat_swarm", yaw=0)
def bat_swarm():
    fur, wing = (40, 30, 50), (58, 44, 70)
    spots = (((0, -0.1, 1.2), 1.15), ((-0.55, 0, 1.55), 0.8), ((0.55, 0.05, 1.6), 0.85),
             ((-0.5, 0.1, 0.8), 0.75), ((0.5, 0, 0.75), 0.9), ((0.05, 0.15, 1.9), 0.65))
    for i, (p, s) in enumerate(spots):
        with at(p, (0, 0, (i * 37) % 50 - 25), (s, s, s)):
            ball(fur, (0, 0, 0), (0.11, 0.1, 0.13))
            ball(fur, (0, -0.02, 0.15), 0.09)
            flap = 0.16 if i % 2 else -0.04
            for sx in (-1, 1):
                tube(fur, (sx * 0.05, 0, 0.21), (sx * 0.09, 0, 0.32), 0.035, 0)
                poly(wing, [(sx * 0.08, 0, 0.06), (sx * 0.3, 0, 0.2 + flap), (sx * 0.52, 0, 0.1 + flap),
                            (sx * 0.4, 0, -0.04 + flap * 0.5), (sx * 0.24, 0, -0.1)])
                ball(glow((255, 50, 50)), (sx * 0.04, -0.09, 0.17), 0.025)


@model("monsters", "dark_elf")
def dark_elf():
    skin, plate = (80, 70, 90), metal((40, 40, 50))
    A = humanoid(skin, plate, arms=(52, 46, 62), legs=(36, 34, 46), hands=skin, b=0.92, la="hold",
                 eye=(200, 50, 200), eye_glow=True)
    hair(A, (240, 240, 255), long=True)
    ears(A, skin, 0.3, up=0.5)
    pads(A, plate, 0.9)
    belt(A, (60, 40, 80), buckle=metal((150, 100, 200)))
    cape(A, (44, 30, 60))
    blade = metal((150, 100, 200))
    sword(A["hr"], blade, DARK, L=0.62, w=0.08, tilt=24)
    sword(A["hl"], blade, DARK, L=0.62, w=0.08, tilt=-24)
