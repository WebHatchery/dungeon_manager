"""Invading heroes. Palettes follow the original procedural sprites."""

from math import cos, pi, sin

from .kit import *  # noqa: F401,F403
from .registry import model

BROWN_HAIR = (96, 64, 36)
WHITE_HAIR = (236, 236, 240)


# ----------------------------------------------------------------- tier 1

@model("heroes", "peasant", scale=0.95)
def peasant():
    A = humanoid(SKIN, (160, 140, 100), legs=(110, 90, 60), arms=(160, 140, 100), feet=(80, 60, 40))
    hat_wide(A, (215, 185, 95), band=(150, 110, 60))
    belt(A, (100, 70, 40))
    pitchfork(A["hr"], metal((169, 169, 175)))


@model("heroes", "peasant_militia", scale=0.97)
def peasant_militia():
    A = humanoid(SKIN, (150, 130, 95), legs=(100, 84, 60), feet=(80, 60, 40), la="hold")
    helm(A, metal((150, 150, 156)), style="cap")
    box((176, 60, 50), (0, -0.2, 0.86), (0.3, 0.06, 0.5))  # levy tabard
    belt(A, (100, 70, 40))
    spear(A["hr"], metal((169, 169, 175)), L=1.5)
    shield(A["hl"], WOOD, (100, 70, 40), r=0.23, emblem=metal((150, 150, 156)))


@model("heroes", "scout", scale=0.95)
def scout():
    green = M((100, 120, 80), "leather")
    A = humanoid(SKIN, green, legs=(84, 74, 56), feet=(70, 50, 34), b=0.92, la="up")
    hood(A, (78, 98, 62))
    cape(A, (78, 98, 62))
    belt(A, WOOD, buckle=metal())
    dagger(A["hr"], hilt=WOOD, L=0.4)
    tube(WOOD, add(A["hl"], (0, -0.04, -0.06)), add(A["hl"], (0, -0.04, 0.2)), 0.045)  # spyglass
    ring(metal(GOLD), add(A["hl"], (0, -0.04, 0.2)), 0.05, 0.015)


@model("heroes", "acolyte", scale=0.95)
def acolyte():
    A = humanoid(SKIN, (240, 240, 250), robe=True, la="hold")
    hair(A, BROWN_HAIR)
    belt(A, metal(GOLD))
    box(metal(GOLD), (0, -0.215, 0.95), (0.05, 0.03, 0.26))  # sun-cross on the chest
    box(metal(GOLD), (0, -0.215, 1.0), (0.18, 0.03, 0.05))
    top = staff(A["hr"], WOOD, None, L=1.35)
    with at(top):
        box(metal(GOLD), (0, 0, 0.1), (0.05, 0.04, 0.3))
        box(metal(GOLD), (0, 0, 0.14), (0.2, 0.04, 0.05))
    book(A["hl"], M((120, 40, 40), "leather"))


# ----------------------------------------------------------------- tier 2

@model("heroes", "knight")
def knight():
    plate, dark = metal((180, 180, 200)), metal((100, 100, 120))
    A = humanoid(plate, plate, legs=dark, arms=dark, hands=plate, feet=plate, b=1.1, la="hold", eye=None)
    helm(A, plate, plume=(200, 0, 0))
    pads(A, plate, 1.1)
    belt(A, (120, 30, 30), buckle=metal(GOLD))
    sword(A["hr"], metal((220, 220, 228)), GOLD, L=0.8)
    shield(A["hl"], (200, 0, 0), plate, r=0.26, kite=True, cross=metal((220, 220, 228)))


@model("heroes", "archer", scale=0.97)
def archer():
    A = humanoid(SKIN, M((120, 100, 70), "leather"), legs=(80, 95, 60), feet=(80, 60, 40),
                 arms=(70, 110, 60), b=0.95)
    hc, r = A["head"], A["r"]
    ball((70, 110, 60), add(hc, (0, 0.03, r * 0.5)), (r * 1.1, r * 1.15, r * 0.6))  # cap
    tube((70, 110, 60), add(hc, (0, -r * 0.6, r * 0.6)), add(hc, (0, -r * 1.5, r * 0.5)), r * 0.5, 0)
    tube((220, 60, 50), add(hc, (r * 0.7, 0, r * 0.8)), add(hc, (r * 1.2, 0.1, r * 1.7)), 0.035, 0)  # feather
    belt(A, WOOD)
    bow(A["hr"])
    with at((-0.16, 0.26, 0.9), (0, -22, 0)):  # quiver
        tube(M((96, 64, 40), "leather"), (0, 0, -0.25), (0, 0, 0.3), 0.09, 0.1)
        for i in range(3):
            tube(WOOD, (-0.04 + i * 0.04, 0, 0.3), (-0.05 + i * 0.05, 0, 0.5), 0.012)
            tube((235, 235, 225), (-0.05 + i * 0.05, 0, 0.44), (-0.05 + i * 0.05, 0, 0.56), 0.03, 0)


@model("heroes", "battle_cleric")
def battle_cleric():
    plate = metal((200, 200, 220))
    A = humanoid(SKIN, plate, legs=metal((150, 150, 170)), feet=plate, b=1.08, la="hold")
    helm(A, plate, style="cap")
    pads(A, plate)
    box(metal(GOLD), (0, -0.22, 0.8), (0.26, 0.05, 0.62))  # tabard
    box((250, 250, 250), (0, -0.25, 0.9), (0.05, 0.03, 0.26))
    box((250, 250, 250), (0, -0.25, 0.95), (0.16, 0.03, 0.05))
    mace(A["hr"], metal((150, 150, 158)), WOOD)
    shield(A["hl"], (236, 236, 240), plate, r=0.25, cross=metal(GOLD))


@model("heroes", "rogue", scale=0.95)
def rogue():
    A = humanoid((35, 30, 42), (60, 60, 80), legs=(44, 44, 60), hands=(50, 50, 70), b=0.9, la="hold",
                 eye=(255, 255, 0), eye_glow=True)
    hood(A, (50, 50, 70))
    cape(A, (44, 44, 62))
    belt(A, (30, 28, 40), buckle=metal((192, 192, 200)))
    for i in range(3):  # bandolier of throwing knives
        box(metal((192, 192, 200)), (-0.12 + i * 0.12, -0.215, 1.0 - i * 0.08), (0.03, 0.03, 0.1), rot=(0, 30, 0))
    dagger(A["hr"], tilt=26, L=0.42)
    dagger(A["hl"], tilt=-26, L=0.42)


# ----------------------------------------------------------------- tier 3

@model("heroes", "barbarian", scale=1.08)
def barbarian():
    skin, fur, hairc = (200, 140, 100), M((120, 80, 40), "leather"), (60, 40, 20)
    A = humanoid(skin, skin, legs=fur, feet=fur, b=1.3, la="down")
    tube(fur, (0, 0, 0.5), (0, 0, 0.68), 0.4, 0.36)  # kilt
    belt(A, hairc, z=0.68, buckle=metal(GOLD))
    poly(fur, [(-0.4, -0.2, 1.12), (-0.1, -0.3, 1.1), (0.36, -0.26, 0.7), (0.2, -0.28, 0.62)])  # strap
    hair(A, hairc, long=True)
    beard(A, hairc, 0.2)
    helm(A, metal((150, 150, 156)), style="cap")
    horns(A, M(BONE, "bone"), L=0.26, out=0.9, thick=0.26)
    for s in (-1, 1):
        ring(M(WOOD, "leather"), (s * 0.56, -0.02, 0.76), 0.1, 0.03, rot=(0, 90, 0))  # bracers
    axe(A["hr"], metal((180, 180, 188)), hairc, L=1.15, double=True, size=0.22)


@model("heroes", "alchemist", scale=0.97)
def alchemist():
    green = (100, 255, 100)
    A = humanoid(SKIN, (40, 140, 80), robe=True, la="up", eye=green, eye_glow=True)
    hair(A, (200, 200, 205))
    hc, r = A["head"], A["r"]
    for s in (-1, 1):  # goggles
        ring(metal((100, 80, 60)), add(hc, (s * 0.4 * r, -0.92 * r, 0.1 * r)), 0.22 * r, 0.025, rot=(90, 0, 0))
    ring(M((80, 60, 40), "leather"), add(hc, (0, 0, 0.1 * r)), r * 1.03, 0.02)
    belt(A, M((80, 60, 40), "leather"), buckle=metal((100, 80, 60)))
    for i, c in enumerate(((255, 90, 90), (90, 160, 255), (255, 210, 80))):  # belt vials
        tube(glow(c), (-0.16 + i * 0.16, -0.27, 0.5), (-0.16 + i * 0.16, -0.27, 0.62), 0.035)
    box(M((80, 60, 40), "leather"), (0, 0.27, 0.9), (0.4, 0.2, 0.46))  # pack
    flask(A["hl"], green)
    flask(add(A["hr"], (0, 0, -0.12)), (190, 110, 255))


@model("heroes", "paladin", scale=1.05)
def paladin():
    gold, steel = metal((220, 200, 100)), metal((200, 200, 220))
    A = humanoid(gold, gold, legs=steel, arms=steel, hands=gold, feet=gold, b=1.15, la="hold", eye=None)
    helm(A, gold, visor=glow((255, 255, 200)), plume=(245, 245, 250))
    pads(A, gold, 1.15)
    cape(A, (240, 240, 246))
    belt(A, (240, 240, 246), buckle=metal(GOLD))
    sword(A["hr"], glow((255, 255, 200)), GOLD, L=0.85, w=0.11)
    shield(A["hl"], steel, metal(GOLD), r=0.27, kite=True, cross=metal(GOLD))


@model("heroes", "wizard")
def wizard():
    A = humanoid(SKIN, (50, 80, 200), robe=True)
    beard(A, WHITE_HAIR, 0.36)
    hair(A, WHITE_HAIR)
    tip = hat_point(A, (40, 70, 180), H=0.62, band=metal(GOLD))
    ball(glow((255, 255, 0)), add(tip, (0, 0, 0.03)), 0.05)
    for p in ((0.1, -0.17, 0.25), (-0.18, -0.12, 0.42), (0.2, -0.05, 0.5)):  # hat stars
        ball(glow((255, 255, 0)), (A["head"][0] + p[0], A["head"][1] + p[1], A["head"][2] + A["r"] * 0.5 + p[2] * 0.6), 0.03)
    belt(A, metal(GOLD))
    tube((40, 70, 180), (0, 0, 0.02), (0, 0, 0.09), 0.4, 0.39)
    staff(A["hr"], WOOD, glow((100, 200, 255)), prongs=WOOD, orb_r=0.11)


# ----------------------------------------------------------------- tier 4

@model("heroes", "inquisitor", scale=1.03)
def inquisitor():
    A = humanoid(SKIN, (140, 30, 30), robe=True, la="up", eye=(255, 0, 0), eye_glow=True)
    hat_wide(A, (60, 10, 10), band=metal((220, 220, 228)))
    cape(A, (60, 10, 10), collar=True)
    belt(A, (60, 10, 10), buckle=metal((220, 220, 228)))
    box(metal((220, 220, 228)), (0, -0.22, 0.95), (0.05, 0.03, 0.3))  # the Order's mark
    box(metal((220, 220, 228)), (0, -0.22, 1.02), (0.2, 0.03, 0.05))
    sword(A["hr"], metal((220, 220, 228)), (60, 10, 10), L=0.8, w=0.08)
    torch(A["hl"], (255, 100, 0), size=0.14)


@model("heroes", "geomancer", scale=1.03)
def geomancer():
    rock, crystal = M((100, 90, 80), "stone"), glow((200, 100, 200))
    A = humanoid(SKIN, rock, robe=True, la="up")
    hood(A, (78, 70, 62))
    belt(A, (60, 54, 48), buckle=crystal)
    beard(A, (120, 110, 100), 0.2)
    top = staff(A["hr"], (70, 60, 52), None, L=1.5)
    with at(top):
        tube(crystal, (0, 0, -0.02), (0, 0, 0.16), 0.02, 0.09, seg=6)
        tube(crystal, (0, 0, 0.16), (0, 0, 0.36), 0.09, 0, seg=6)
    for i in range(5):  # orbiting stones
        a = i * 2 * pi / 5 + 0.4
        p = (cos(a) * 0.72, sin(a) * 0.36 - 0.05, 0.5 + 0.22 * i)
        box(rock, p, (0.16, 0.14, 0.13), rot=(i * 30, i * 50, i * 20))
    ball(crystal, add(A["hl"], (0, 0, 0.16)), 0.07)


@model("heroes", "knight_commander", scale=1.1)
def knight_commander():
    plate, gold = metal((200, 200, 220)), metal(GOLD)
    A = humanoid(plate, plate, legs=metal((150, 150, 170)), hands=plate, feet=plate, b=1.2, la="hold", eye=None)
    helm(A, plate, plume=(150, 0, 0))
    crown(A, gold)
    pads(A, gold, 1.2)
    cape(A, (180, 0, 0))
    belt(A, (150, 0, 0), buckle=gold)
    box(gold, (0, -0.25, 0.95), (0.2, 0.04, 0.2), rot=(0, 45, 0))  # chest sigil
    sword(A["hr"], metal((225, 225, 235)), GOLD, L=1.0, w=0.12)
    shield(A["hl"], (180, 0, 0), gold, r=0.28, kite=True, emblem=gold)
    tube(WOOD, (-0.2, 0.3, 0.5), (-0.2, 0.3, 2.0), 0.025)  # war banner
    poly((180, 0, 0), [(-0.2, 0.3, 1.98), (-0.72, 0.3, 1.9), (-0.6, 0.3, 1.66), (-0.72, 0.3, 1.42), (-0.2, 0.3, 1.5)])
    ball(gold, (-0.2, 0.3, 2.02), 0.05)


@model("heroes", "high_priest", scale=1.05)
def high_priest():
    cream, gold, light = (240, 230, 200), metal(GOLD), glow((255, 255, 255))
    A = humanoid(SKIN, cream, robe=True, la="up")
    beard(A, WHITE_HAIR, 0.3)
    hc, r = A["head"], A["r"]
    ball(cream, add(hc, (0, 0, r * 0.95)), (r * 0.8, r * 0.55, r * 0.95))  # mitre
    box(gold, add(hc, (0, -r * 0.45, r * 0.95)), (0.06, 0.1, r * 1.5))
    ring(gold, add(hc, (0, 0, r * 0.5)), r * 0.85, 0.035)
    for s in (-1, 1):
        box(gold, (s * 0.12, -0.26, 0.5), (0.09, 0.05, 1.0))  # stole
    tube(gold, (0, 0, 0.02), (0, 0, 0.09), 0.4, 0.39)
    top = staff(A["hr"], metal(GOLD), None, L=1.5)
    with at(top):
        ball(light, (0, 0, 0.14), 0.1)
        ring(gold, (0, 0, 0.14), 0.17, 0.025, rot=(90, 0, 0))
        for i in range(8):
            a = i * pi / 4
            tube(gold, (cos(a) * 0.18, 0, 0.14 + sin(a) * 0.18), (cos(a) * 0.28, 0, 0.14 + sin(a) * 0.28), 0.025, 0)
    ball(light, add(A["hl"], (0, 0, 0.17)), 0.09)  # blessing
    halo(A, glow((255, 240, 170)), up=2.2)


@model("heroes", "archmage", scale=1.05)
def archmage():
    violet = glow((150, 100, 255))
    A = humanoid(SKIN, (100, 50, 200), robe=True, la="up", eye=(200, 150, 255), eye_glow=True)
    beard(A, WHITE_HAIR, 0.42)
    hair(A, WHITE_HAIR)
    tip = hat_point(A, (80, 40, 180), H=0.75, brim=1.7, band=violet)
    ball(violet, add(tip, (0, 0, 0.04)), 0.06)
    pads(A, (80, 40, 180), 1.1)
    cape(A, (80, 40, 180), collar=True)
    belt(A, metal(GOLD), buckle=violet)
    tube(metal(GOLD), (0, 0, 0.02), (0, 0, 0.09), 0.4, 0.39)
    top = staff(A["hr"], WOOD, None, L=1.6, prongs=metal(GOLD))
    with at(top):
        tube(glow((200, 150, 255)), (0, 0, 0.0), (0, 0, 0.14), 0.02, 0.08, seg=6)
        tube(glow((200, 150, 255)), (0, 0, 0.14), (0, 0, 0.32), 0.08, 0, seg=6)
    for i in range(3):  # orbiting motes
        a = i * 2 * pi / 3 + 0.5
        ball(violet, (cos(a) * 0.75, sin(a) * 0.3 - 0.1, 1.0 + 0.35 * i), 0.07)
    ball(violet, add(A["hl"], (0, 0, 0.18)), 0.1)
    ring(glow((200, 150, 255)), add(A["hl"], (0, 0, 0.18)), 0.16, 0.015, rot=(70, 20, 0))


def _champion(wings_of_light):
    gold, pale, light = metal((255, 215, 100)), metal((255, 240, 180)), glow((255, 255, 200))
    A = humanoid(gold, gold, legs=pale, arms=pale, hands=gold, feet=gold, b=1.22, la="hold", eye=None)
    helm(A, gold, visor=light)
    hc, r = A["head"], A["r"]
    for s in (-1, 1):  # winged helm
        poly((250, 250, 255), [add(hc, (s * r, 0.02, 0)), add(hc, (s * r * 1.9, 0.1, r * 1.1)),
                               add(hc, (s * r * 1.5, 0.1, r * 0.2)), add(hc, (s * r * 1.7, 0.1, r * 0.5))])
    pads(A, gold, 1.25)
    cape(A, (245, 245, 250))
    belt(A, (245, 245, 250), buckle=light)
    ball(light, (0, -0.27, 0.98), 0.07)  # sun gem
    ring(metal(GOLD), (0, -0.27, 0.98), 0.1, 0.02, rot=(90, 0, 0))
    if wings_of_light:
        wings(light, z=1.05, span=1.0, h=0.75, bone=glow((255, 240, 170)))
        halo(A, glow((255, 240, 170)), up=1.6)
        sword(A["hr"], light, GOLD, L=1.05, w=0.13)
    else:
        sword(A["hr"], pale, GOLD, L=1.0, w=0.13)
    shield(A["hl"], (245, 245, 250), metal(GOLD), r=0.27, kite=True, cross=metal(GOLD))


@model("heroes", "champion", scale=1.1)
def champion():
    _champion(False)


@model("heroes", "champion_of_light", scale=1.15)
def champion_of_light():
    _champion(True)


# ----------------------------------------------------------------- tier 5

@model("heroes", "dragon_knight", scale=1.15)
def dragon_knight():
    scale, brass, ember = metal((100, 150, 100)), metal((200, 180, 100)), glow((255, 150, 0))
    A = humanoid(scale, scale, legs=metal((70, 110, 70)), hands=brass, feet=brass, b=1.22, la="hold", eye=None)
    helm(A, scale, visor=ember)
    horns(A, brass, L=0.4, out=0.6, thick=0.3)
    hc, r = A["head"], A["r"]
    for i in range(3):  # crest of spines
        tube(brass, add(hc, (0, 0.1 * i, r * (1.0 - 0.1 * i))), add(hc, (0, 0.1 * i + 0.06, r * (1.5 - 0.15 * i))), 0.05, 0, seg=4)
    pads(A, brass, 1.2)
    wings((60, 100, 62), z=1.05, span=0.95, h=0.7, bone=brass)
    belt(A, brass, buckle=ember)
    tail(scale, [(0, 0.25, 0.6), (0.35, 0.45, 0.3), (0.7, 0.45, 0.4)], 0.07, tip=brass)
    with at(A["hr"], (-4, 8, 0)):  # dragonfire lance
        tube(brass, (0, 0, -0.7), (0, 0, 0.9), 0.035)
        tube(scale, (0, 0, -0.1), (0, 0, 0.1), 0.1, 0.05)
        tube(brass, (0, 0, 0.9), (0, 0, 1.25), 0.08, 0, seg=4)
        flame((0, 0, 1.12), 0.13)
    shield(A["hl"], brass, scale, r=0.27, kite=True, emblem=ember)
