"""Projectiles. Built around the origin, travelling toward +X, viewed side-on."""

from math import cos, pi, sin

from .kit import *  # noqa: F401,F403
from .registry import model


@model("projectiles", "arrow")
def arrow():
    tube(WOOD, (-0.42, 0, 0), (0.3, 0, 0), 0.022)
    tube(metal((190, 192, 204)), (0.28, 0, 0), (0.5, 0, 0), 0.07, 0, seg=4)
    for z in (-1, 1):
        poly((235, 235, 225), [(-0.44, -0.01, 0), (-0.5, -0.01, z * 0.11), (-0.3, -0.01, z * 0.09), (-0.22, -0.01, 0)])
    poly((200, 50, 50), [(-0.44, -0.02, 0.02), (-0.48, -0.1, 0.02), (-0.3, -0.08, 0.02), (-0.22, -0.02, 0.02)])


@model("projectiles", "fireball")
def fireball():
    ball(glow(FIRE), (0.14, 0, 0), 0.3)
    ball(glow(FIRE2), (0.2, -0.2, 0), 0.19)
    ball(glow((255, 250, 220)), (0.24, -0.34, 0.02), 0.09)
    for z, L in ((0.14, 0.62), (-0.1, 0.56), (0.0, 0.7), (0.24, 0.4), (-0.22, 0.36)):
        tube(glow(FIRE), (0.05, 0, z), (0.05 - L, 0, z * 1.5), 0.16, 0)
    for p in ((-0.3, -0.1, 0.3), (-0.4, -0.1, -0.24), (-0.16, -0.1, -0.34)):
        ball(glow(FIRE2), p, 0.04)


@model("projectiles", "holy")
def holy():
    light, gold = glow((255, 255, 235)), glow((255, 220, 110))
    ball(light, (0, 0, 0), 0.2)
    ring(gold, (0, -0.05, 0), 0.3, 0.035, rot=(90, 0, 0))
    for i in range(8):
        a = i * pi / 4
        L = 0.5 if i % 2 == 0 else 0.4
        tube(gold, (cos(a) * 0.3, 0, sin(a) * 0.3), (cos(a) * L, 0, sin(a) * L), 0.05, 0)
    box(light, (0, -0.12, 0), (0.07, 0.04, 0.3))
    box(light, (0, -0.12, 0.04), (0.2, 0.04, 0.07))


@model("projectiles", "ice_shard")
def ice_shard():
    ice, pale = metal((150, 210, 255)), glow((225, 245, 255))
    tube(ice, (-0.1, 0, 0), (0.5, 0, 0), 0.15, 0, seg=6)
    tube(ice, (-0.1, 0, 0), (-0.45, 0, 0), 0.15, 0, seg=6)
    tube(pale, (0.0, -0.1, 0.02), (0.36, -0.1, 0.0), 0.05, 0, seg=4)
    for p, q in (((-0.2, 0, 0.1), (-0.42, 0, 0.3)), ((-0.2, 0, -0.1), (-0.44, 0, -0.26)), ((-0.36, 0, 0), (-0.5, 0, 0.1))):
        tube(ice, p, q, 0.06, 0, seg=5)
    for p in ((-0.3, -0.1, 0.36), (0.1, -0.1, 0.24), (-0.1, -0.1, -0.3)):
        ball(pale, p, 0.03)


@model("projectiles", "lightning")
def lightning():
    core, halo_c = glow((255, 255, 210)), glow((120, 190, 255))
    pts = [(-0.5, 0, 0.12), (-0.26, 0, -0.14), (-0.1, 0, 0.16), (0.12, 0, -0.1), (0.26, 0, 0.1), (0.5, 0, -0.04)]
    chain(halo_c, [add(p, (0, 0.05, 0)) for p in pts], 0.085, 0.05)
    chain(core, pts, 0.045, 0.02)
    chain(halo_c, [(-0.1, 0, 0.16), (0.02, 0, 0.34), (0.16, 0, 0.3)], 0.035, 0.008)
    chain(halo_c, [(0.12, 0, -0.1), (0.2, 0, -0.3), (0.36, 0, -0.32)], 0.035, 0.008)
    ball(core, (0.5, -0.02, -0.04), 0.08)


@model("projectiles", "magic")
def magic():
    core, aura = glow((230, 190, 255)), glow((160, 90, 255))
    ball(aura, (0.06, 0, 0), 0.27)
    ball(core, (0.1, -0.2, 0.03), 0.15)
    ring(glow((110, 220, 255)), (0.06, -0.05, 0), 0.36, 0.025, rot=(70, 25, 0))
    for z, L in ((0.1, 0.5), (-0.1, 0.44), (0.0, 0.58)):
        tube(aura, (0, 0, z), (-L, 0, z * 1.8), 0.12, 0)
    for p in ((-0.36, -0.1, 0.3), (-0.26, -0.1, -0.32), (0.4, -0.1, 0.32), (0.36, -0.1, -0.3)):
        tube(core, add(p, (0, 0, -0.06)), add(p, (0, 0, 0.06)), 0.03, 0, seg=4)
        tube(core, add(p, (0, 0, 0.06)), add(p, (0, 0, -0.06)), 0.03, 0, seg=4)
        tube(core, add(p, (-0.06, 0, 0)), add(p, (0.06, 0, 0)), 0.03, 0, seg=4)
        tube(core, add(p, (0.06, 0, 0)), add(p, (-0.06, 0, 0)), 0.03, 0, seg=4)


@model("projectiles", "melee")
def melee():
    edge, trail = glow((255, 255, 245)), M((200, 210, 225), "metal")
    R = 0.46
    arc = [(R * cos(a) - 0.1, 0, R * sin(a)) for a in [(-70 + i * 20) * pi / 180 for i in range(8)]]
    inner = [(R * 0.62 * cos(a) - 0.02, 0, R * 0.8 * sin(a)) for a in [(70 - i * 20) * pi / 180 for i in range(8)]]
    poly(trail, [(p[0], 0.02, p[2]) for p in arc] + [(p[0], 0.02, p[2]) for p in inner])
    chain(edge, arc, 0.04, 0.04)
    for a in (-40, 0, 40):  # speed lines
        r = a * pi / 180
        tube(edge, (R * 0.2 * cos(r) - 0.3, 0, R * 0.5 * sin(r)), (R * 0.2 * cos(r) - 0.5, 0, R * 0.5 * sin(r)), 0.022, 0)


@model("projectiles", "poison")
def poison():
    goo, bright, dark = glow((110, 220, 60)), glow((200, 255, 120)), (50, 120, 40)
    ball(goo, (0.14, 0, 0), (0.3, 0.26, 0.27))
    ball(bright, (0.24, -0.2, 0.08), 0.1)
    tube(goo, (0.05, 0, 0), (-0.42, 0, 0.05), 0.2, 0)
    for p, r in (((-0.3, 0, -0.22), 0.07), ((-0.46, 0, 0.2), 0.05), ((-0.14, 0, 0.32), 0.06), ((0.1, 0, -0.36), 0.05)):
        ball(goo, p, r)
    for p, r in (((0.0, -0.24, -0.08), 0.06), ((0.3, -0.2, -0.12), 0.045)):
        ring(dark, p, r, 0.012, rot=(90, 0, 0))  # bubbles


@model("projectiles", "rock")
def rock():
    stone, dark = M((138, 130, 120), "stone"), M((98, 92, 86), "stone")
    box(stone, (0, 0, 0), (0.5, 0.44, 0.44), rot=(20, 25, 15))
    box(dark, (0.14, 0.04, -0.12), (0.4, 0.4, 0.34), rot=(50, 10, 40))
    box(stone, (-0.14, -0.05, 0.12), (0.34, 0.34, 0.32), rot=(10, 50, 60))
    box(dark, (0.1, -0.1, 0.16), (0.26, 0.26, 0.24), rot=(35, 35, 5))
    for p, s in (((-0.42, 0, 0.2), 0.08), ((-0.48, 0, -0.14), 0.06), ((-0.36, 0, -0.3), 0.05)):
        box(dark, p, (s, s, s), rot=(30, 20, 40))  # chips trailing behind


@model("projectiles", "shadow")
def shadow():
    void, edge = (22, 14, 34), glow((170, 90, 230))
    ball(void, (0.1, 0, 0), 0.28)
    ring(edge, (0.1, -0.06, 0), 0.3, 0.03, rot=(90, 0, 0))
    for z, L in ((0.12, 0.56), (-0.12, 0.5), (0.0, 0.66), (0.24, 0.36), (-0.24, 0.32)):
        tube(void, (0.05, 0, z), (0.05 - L, 0, z * 1.6), 0.13, 0)
    for s in (-1, 1):
        ball(edge, (0.2, -0.26, s * 0.07), (0.05, 0.03, 0.035))  # it is looking back at you
    for p in ((-0.34, -0.1, 0.3), (-0.44, -0.1, -0.2)):
        ball(edge, p, 0.03)
