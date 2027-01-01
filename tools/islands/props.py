"""props.py -- plants, creatures and themed buildings for the island scenes."""
import math
import random

from kit import *

GLOW = "#ffe08a"


# ------------------------------------------------------------------ nature
def tree(p, s=1, leaf="#4fae3c", trunk="#6d4528", seed=0, petals=False):
    with at(*p, rot=seed * 1.9, s=s):
        t = mat(trunk, .9, bump=.6)
        tube([(0, 0, -.15), (.04, 0, .4), (-.03, .03, .8), (.02, 0, 1.15)], .1, t, [1.5, 1, .8, .6])
        tube([(0, 0, .6), (.2, .06, .85), (.38, .1, 1.05)], .05, t, [1, .8, .5])
        lm = mat(leaf, .75, var=.35, sss=.1)
        for i, (x, y, z, r) in enumerate([(0, 0, 1.45, .56), (.42, .1, 1.2, .38), (-.4, -.05, 1.22, .4), (.05, -.34, 1.18, .36), (.02, .34, 1.25, .38)]):
            leafball((x, y, z), r, lm, seed + i, petals=petals, leaf=.16 if petals else .2)


def pine(p, s=1, leaf="#2f7d4a", snow=None, seed=0):
    with at(*p, rot=seed, s=s):
        cyl((0, 0, -.1), .09, .5, mat("#5b3a24", .9))
        for i, (z, r) in enumerate([(.25, .56), (.58, .45), (.9, .34), (1.2, .22)]):
            prof = ((r, 0), (r * .93, .03), (r * .5, .25), (.02, .55))
            lathe(prof, mat(leaf, .85, var=.25, bump=.5), (0, 0, z), 18, (0, 0, i), ribs=9, rib=.16)
            if snow: lathe(((r * .82, .07), (r * .5, .275), (.02, .58)), mat(snow, .5, sss=.2), (0, 0, z + .01), 18, (0, 0, i + .3), ribs=7, rib=.3)


def palm(p, s=1, leaf="#3fae4a", lean=.35, seed=0, nuts=True, trunk="#9a6f45"):
    with at(*p, rot=seed * 2.1, s=s):
        t = mat(trunk, .9, bump=.8); top = (lean * 1.3, 0, 1.75)
        tube([(0, 0, -.1), (lean * .25, 0, .6), (lean * .75, 0, 1.2), top], .085, t, [1.5, 1.05, .9, .8])
        for i in range(9):
            k = i / 9; torus((lean * 1.3 * k ** 1.5, 0, 1.75 * k), .088 * (1.35 - .5 * k), .013, mat("#6f4c2c", .9), seg=12)
        for i in range(9): frond(top, TAU * i / 9 + .2, .95 + .12 * (i % 3), .15, mat(leaf, .5, var=.25), .55 + .15 * (i % 2))
        if nuts:
            for a in (0, 2, 4): ball((top[0] + .09 * math.cos(a), .09 * math.sin(a), 1.68), .07, mat("#5a3a20", .7), sub=2)


def bigleaf(p, s=1, leaf="#2f9e4d", n=7, seed=0, W=.17):
    with at(*p, rot=seed, s=s):
        for i in range(n): frond((0, 0, 0), TAU * i / n, .6 + .15 * (i % 2), W, mat(leaf, .45, var=.3), .3 + .2 * (i % 2), notch=False)


def fern(p, s=1, leaf="#58b84a", seed=0):
    with at(*p, rot=seed, s=s):
        for i in range(9): frond((0, 0, 0), TAU * i / 9, .42, .07, mat(leaf, .6, var=.3), .45, n=10)


def flower(p, c, s=1, center="#ffd94a", seed=0, emit=0, h=.24):
    with at(*p, rot=seed, s=s, tilt=(.25, 0)):
        cyl((0, 0, -.03), .012, h, mat("#3f8a35", .8), seg=6)
        pm = mat(c, .5, emit=emit, sss=.15, var=.12)
        for i in range(6):
            a = TAU * i / 6; ball((.055 * math.cos(a), .055 * math.sin(a), h), .045, pm, (1, .62, .3), 1, (0, -.35, a))
        ball((0, 0, h + .01), .032, mat(center, .5), sub=1)


def tulip(p, c, s=1, seed=0):
    with at(*p, rot=seed, s=s):
        cyl((0, 0, -.03), .012, .25, mat("#3f8a35", .8), seg=6)
        lathe(((.01, 0), (.05, .03), (.058, .08), (.045, .14)), mat(c, .5, var=.1), (0, 0, .2), 12, ribs=3, rib=.25)


def mushroom(p, s=1, cap="#e2352f", seed=0, spots="#fff6e6", stem="#f4e6cf", emit=0, lean=.12):
    with at(*p, rot=seed * 1.7, s=s, tilt=(lean, 0)):
        lathe(((.15, -.15), (.13, .12), (.09, .4), (.1, .66), (.02, .7)), mat(stem, .7, sss=.2, bump=.3), seg=20)
        lathe(((.08, .5), (.13, .5), (.18, .44)), mat(stem, .7), seg=20)
        prof = ((.02, .66), (.3, .62), (.5, .58), (.56, .6), (.55, .68), (.46, .86), (.3, .99), (.12, 1.05), (0, 1.06))
        lathe(prof, mat(cap, .32, coat=.4, emit=emit, grain=.15), seg=36)
        rnd = random.Random(seed)
        for i in range(11):
            a = i * 2.4; t = .1 + .8 * (i / 11); r = .5 * math.sin(t * 1.45); z = .62 + .44 * math.cos(t * 1.45)
            ball((r * math.cos(a), r * math.sin(a), z), .035 + .03 * rnd.random(), mat(spots, .5), (1, 1, .55), 2, (0, t * 1.2, a))


def crystal(p, s=1, c="#8fe9ff", n=6, seed=0, emit=.9, tall=1.5):
    rnd = random.Random(seed)
    m = mat(c, .08, emit=emit, coat=1, grain=.35)
    with at(*p, rot=seed, s=s):
        for i in range(n):
            a = TAU * i / n; d = 0 if i == 0 else rnd.uniform(.16, .3); k = 1 if i == 0 else rnd.uniform(.35, .7); r = .17 * (.6 + .5 * k); H = tall * k
            with at(d * math.cos(a), d * math.sin(a), -.1, a, tilt=(0, 0 if i == 0 else rnd.uniform(.2, .5))):
                lathe(((r * .75, 0), (r, H * .68), (.001, H)), m, seg=6, shade=0)


def lollipop(p, s=1, c=("#ff4f8b", "#ffffff"), seed=0):
    with at(*p, rot=.25 * ((seed % 3) - 1), s=s):
        cyl((0, 0, -.1), .035, 1.1, mat("#fff8f0", .4, coat=.5))
        with at(0, 0, 1.3):
            lathe(((0, -.085), (.3, -.085), (.37, -.04), (.37, .04), (.3, .085), (0, .085)), mat(c[0], .15, coat=1), rot=(math.pi / 2, 0, 0), seg=40)
            for side in (-1, 1):
                pts = [(.033 * t * math.cos(t * 1.25), side * .09, .033 * t * math.sin(t * 1.25)) for t in [i * .45 for i in range(3, 22)]]
                tube(pts, .025, mat(c[1], .2, coat=1))


def candycane(p, s=1, c="#f0344f", rot=0):
    with at(*p, rot=rot, s=s):
        pts = [(0, 0, z * .2 - .1) for z in range(6)] + [(.25 - .25 * math.cos(a), 0, .95 + .25 * math.sin(a)) for a in (.4, .9, 1.57, 2.2, 2.8, 3.3)]
        tube(pts, .075, mat("#fffaf4", .2, coat=1))
        for i in range(5): torus((0, 0, .06 + i * .19), .066, .022, mat(c, .2, coat=1), (.45, .3, 0), seg=16)
        for a in (.5, 1.25, 2.0, 2.75): torus((.25 - .25 * math.cos(a), 0, .95 + .25 * math.sin(a)), .066, .022, mat(c, .2, coat=1), (.3, a + .3, 0), seg=16)


def gumdrop(p, s=1, c="#8be04e"):
    lathe(((.2, -.05), (.21, .05), (.16, .22), (.07, .3), (0, .31)), mat(c, .35, sss=.4, bump=.25, coat=.3), p, 20, s=s)


def cactus(p, s=1, seed=0, c="#4f9e57"):
    with at(*p, rot=seed, s=s):
        m = mat(c, .7, var=.15); col = ((.13, -.1), (.15, .3), (.15, .8), (.1, .95), (0, 1))
        lathe(col, m, seg=36, ribs=9, rib=.16)
        for d, z, k in ((1, .4, .5), (-1, .55, .38)):
            tube([(0, 0, z), (d * .22, 0, z), (d * .3, 0, z + .08), (d * .3, 0, z + k)], .075, m)
        flower((0, 0, .95), "#ff5f9e", 1.1, h=.05)


def coral(p, s=1, c="#ff6f7d", seed=0, kind=0):
    rnd = random.Random(seed); m = mat(c, .6, var=.15, sss=.15, bump=.4)
    with at(*p, rot=seed, s=s):
        if kind == 0:                                        # branching
            def grow(q, d, L, r, k):
                e = (q[0] + d[0] * L, q[1] + d[1] * L, q[2] + d[2] * L); tube([q, tuple((a + b) / 2 for a, b in zip(q, e)), e], r, m, [1, .9, .8])
                ball(e, r * .95, m, sub=2)
                if k:
                    for _ in range(3):
                        v = Vector((d[0] + rnd.uniform(-.8, .8), d[1] + rnd.uniform(-.8, .8), d[2] + .35)).normalized(); grow(e, v, L * .74, r * .76, k - 1)
            grow((0, 0, -.1), (0, 0, 1), .38, .075, 2)
        elif kind == 1:                                      # sea fan
            for i in range(9):
                a = -.95 + i * .2375; L = .95 - .25 * abs(a)
                tube([(0, 0, 0), (.35 * math.sin(a) * L, .03 * (i % 2), .5 * L), (math.sin(a) * L, 0, math.cos(a) * L)], .024, m, [1.4, 1, .6])
            for r in (.35, .55, .74): tube([(r * math.sin(a / 5), 0, r * math.cos(a / 5)) for a in range(-4, 5)], .017, m)
        else:                                                # tubes
            for i in range(7):
                a = i * 2.4; d = .05 * i ** .8; H = rnd.uniform(.3, .75)
                lathe(((.06, 0), (.07, H * .8), (.1, H), (.065, H), (.05, H * .7)), m, (d * math.cos(a), d * math.sin(a), -.05), 14)


def lantern(p, s=1, c=GLOW, post="#5a4636"):
    with at(*p, s=s):
        cyl((0, 0, -.1), .03, .62, mat(post, .8)); box((0, 0, .5), (.17, .17, .04), mat(post, .8)); box((0, 0, .54), (.12, .12, .15), mat(c, .5, emit=6))
        lathe(((.15, 0), (.02, .11)), mat(post, .8), (0, 0, .69), 4, (0, 0, math.pi / 4), shade=0)


def stones(pts, h, c="#d8cdb8", s=.16, step=.3):
    """Stepping-stone path along pts."""
    k = 0
    for A, B in zip(pts, pts[1:]):
        L = math.dist(A, B); n = max(1, int(L / step))
        for i in range(n):
            t = i / n; x = A[0] + (B[0] - A[0]) * t; y = A[1] + (B[1] - A[1]) * t; k += 1
            cyl((x + .05 * math.sin(k * 7), y, h(x, y) - .03), s * (.85 + .25 * abs(math.sin(k * 3))), .07, mat(c, .85, var=.12, bump=.4), seg=9, rot=(0, 0, k))


def boat(p, s=1, c="#b5382f", rot=0, sail="#fff4df"):
    with at(*p, rot=rot, s=s):
        lathe(((0, -.16), (.14, -.13), (.24, -.02), (.27, .08), (.24, .08), (.2, 0), (0, -.06)), mat(c, .6), seg=24, s=(1.9, .8, 1))
        cyl((0, 0, -.05), .02, .95, mat("#7a5230", .8)); prism([(.04, .15), (.5, .2), (.04, .88)], .015, mat(sail, .8)); prism([(-.04, .2), (-.32, .22), (-.04, .7)], .015, mat(sail, .8))


def cloudpuff(p, s=1, seed=0, c="#ffffff", n=9, flat=.6, emit=.12):
    rnd = random.Random(seed); m = mat(c, 1, sss=.3, emit=emit)
    with at(*p, s=s):
        for i in range(n):
            t = (i / (n - 1)) * 2 - 1; r = .42 * (1 - .55 * t * t) * rnd.uniform(.8, 1.2)
            ball((t * .95, rnd.uniform(-.22, .22), rnd.uniform(-.04, .14)), r, m, (1.1, 1, flat + .2), 3)


def dragon(p, s=1, rot=0, c="#3fb98a", belly="#ffe2a0", wing="#ff8a4f"):
    """A baby dragon, curled up asleep."""
    with at(*p, rot=rot, s=s):
        m = mat(c, .5, coat=.3, grain=.18); b = mat(belly, .6); hm = mat("#fff3d6", .4)
        ball((0, 0, .34), .44, m, (1.15, .92, .82)); ball((.1, -.14, .28), .36, b, (1, .9, .75))
        tail = [(-.35, .1, .25), (-.68, -.1, .14), (-.62, -.52, .1), (-.15, -.72, .09), (.35, -.68, .09), (.6, -.5, .1)]
        tube(tail, .16, m, [1.3, 1, .75, .55, .38, .2]); prism([(0, .16), (.14, 0), (0, -.1), (-.14, 0)], .05, mat(wing, .6), (.66, -.44, .12), (0, 1.3, .6))
        with at(.48, -.28, .3, rot=-.35):                    # head resting on paws
            ball((0, 0, .06), .27, m, (1, .95, .88)); ball((.03, -.22, -.02), .17, m, (1.05, 1, .7)); ball((.03, -.25, -.06), .15, b, (1, 1, .6))
            for x in (-.07, .1): ball((x, -.375, .02), .02, mat("#1f4a3a"), sub=1)
            for x in (-.14, .17):
                tube([(x - .05, -.21, .1), (x, -.235, .075), (x + .05, -.21, .1)], .014, mat("#12352a"))
                tube([(x, .08, .24), (x * 1.3, .17, .38), (x * 1.5, .3, .44)], .045, hm, [1, .7, .25])
                ball((x * 1.1, -.2, -.02), .035, mat("#ff9a8a"), (1, .4, .7), 2)
            for i in range(3): prism([(0, .1), (.06, 0), (-.06, 0)], .04, mat(wing, .6), (.01, .02 + i * .11, .27 - i * .05), (0, 0, math.pi / 2))
        for i in range(5): prism([(0, .15), (.08, 0), (-.08, 0)], .05, mat(wing, .6), (.3 - i * .16, .03, .69 - .035 * (i - 1.5) ** 2), (0, 0, 0))
        for sx, sy in ((1, 1), (-1, 1)):
            prism([(0, 0), (.16, .5), (.34, .34), (.5, .42), (.62, .14), (.44, .04), (.2, -.04)], .035, mat(wing, .6, sss=.2), (-.05 * sx, .2 * sy, .46), (.45, 0, .5 if sx > 0 else 2.6), .95)
        for x, y in ((.3, -.42), (.62, -.45)): ball((x, y, .07), .1, m, (1, 1.3, .6), 2)


def dino(p, s=1, rot=0, c="#6cbf5a", spot="#3f8f6a"):
    """Friendly long-neck."""
    with at(*p, rot=rot, s=s):
        m = mat(c, .6, grain=.2); sp = mat(spot, .6)
        ball((0, 0, .95), .58, m, (1.35, .85, .85))
        for x in (-.42, .42):
            for y in (-.28, .28): cyl((x, y, -.05), .16, .8, m, .17); ball((x, y, 0), .18, m, (1, 1.1, .45), 2)
        tube([(.5, 0, 1.05), (.98, 0, 1.45), (1.12, 0, 2.1), (1.2, 0, 2.6)], .27, m, [1.3, .85, .6, .5])
        tube([(-.6, 0, .95), (-1.15, 0, .7), (-1.6, .15, .45), (-2, .35, .5)], .3, m, [1, .6, .3, .1])
        with at(1.3, 0, 2.7):
            ball((0, 0, 0), .22, m, (1.1, .9, .85)); ball((.2, 0, -.05), .15, m, (1.15, 1, .75))
            for y in (-.17, .17): ball((.08, y, .07), .055, mat("#ffffff", .2)); ball((.1, y * 1.22, .075), .034, mat("#1b1b22", .1, coat=1)); ball((.17, y * .95, -.07), .03, mat("#ff9aa2"), sub=1)
            tube([(.33, -.09, -.07), (.37, 0, -.1), (.33, .09, -.07)], .012, mat("#2c5a30"))
        for i, (x, y, z) in enumerate([(-.3, -.4, 1.2), (.05, -.44, 1.13), (.35, -.4, 1.15), (-.1, -.3, 1.38), (.2, -.28, 1.38), (-.55, -.32, 1.03)]): ball((x, y, z), .1 - .01 * (i % 3), sp, (1, .5, .8), 2)


def animal(p, s=1, rot=0, kind="penguin"):
    with at(*p, rot=rot, s=s):
        eye = mat("#15151c", .1, coat=1)
        if kind == "penguin":
            k = mat("#27324a", .5); w = mat("#ffffff", .6); o = mat("#ffa52e", .5)
            ball((0, 0, .2), .17, k, (1, .9, 1.25)); ball((0, -.06, .18), .14, w, (.9, .8, 1.15)); ball((0, -.01, .44), .125, k); ball((0, -.05, .43), .1, w, (.95, .8, .8))
            for x in (-.045, .045): ball((x, -.135, .46), .018, eye, sub=1); ball((x * 1.7, -.06, .01), .05, o, (1, 1.4, .4), 2)
            cyl((0, -.13, .42), .025, .07, o, .002, 8, (math.pi / 2, 0, 0))
            for x in (-1, 1): ball((x * .17, 0, .22), .1, k, (.3, .6, 1.2), 2, (0, x * -.35, 0))
        elif kind == "parrot":
            r = mat("#f0392f", .6); ball((0, 0, .2), .11, r, (.9, 1, 1.35)); ball((0, -.02, .39), .09, r); ball((0, -.1, .38), .04, mat("#ffcf3a"), (.8, 1.1, 1), 2)
            for x in (-1, 1): ball((x * .09, .03, .19), .09, mat("#2b7fe0", .6), (.35, .8, 1.5), 2); ball((x * .05, -.065, .42), .018, eye, sub=1)
            for x, c in ((-.03, "#ffcf3a"), (.03, "#2b7fe0")): ball((x, .09, -.04), .05, mat(c), (.6, .5, 3), 2, (.4, 0, 0))
        elif kind == "bunny":
            w = mat("#fff6f0", .8); ball((0, .04, .13), .14, w, (1, 1.15, 1)); ball((0, -.1, .27), .105, w); ball((0, .2, .14), .05, w, sub=2)
            for x in (-.045, .045): ball((x, -.07, .42), .05, w, (.55, .45, 1.9), 2, (0, x * 3, 0)); ball((x, -.195, .29), .017, eye, sub=1)
            ball((0, -.2, .255), .014, mat("#ff8fa3"), sub=1)
        elif kind == "fish":
            o = mat("#ff8a2b", .4, coat=.6); ball((0, 0, 0), .13, o, (1.5, .55, .9)); torus((.03, 0, 0), .1, .014, mat("#ffffff"), (0, math.pi / 2, 0), (1, .62, 1)); prism([(0, 0), (-.16, .12), (-.16, -.12)], .03, o, (-.15, 0, 0))
            ball((.12, -.06, .03), .02, eye, sub=1); prism([(-.07, 0), (.06, 0), (-.04, .1)], .02, o, (0, 0, .1))
        elif kind == "bee":
            y = mat("#ffc928", .6); ball((0, 0, 0), .12, y, (1.35, 1, 1))
            for x in (-.05, .05): torus((x, 0, 0), .105, .022, mat("#3a2a1a"), (0, math.pi / 2, 0))
            for q in (-1, 1): ball((0, q * .07, .13), .1, mat("#eaf6ff", .1, alpha=.6), (.6, .9, .2), 2, (q * .5, 0, 0)); ball((.14, q * .05, .03), .018, eye, sub=1)


def chest(p, s=1, rot=0):
    with at(*p, rot=rot, s=s):
        w = mat("#8a5228", .7, bump=.5); g = mat("#ffc83d", .25, metal=1)
        box((0, 0, 0), (.6, .4, .28), w); cyl((-.3, .2, .42), .2, .6, w, seg=20, rot=(0, math.pi / 2, 0))
        for x in (-.24, .24): box((x, 0, 0), (.06, .42, .29), g)
        rnd = random.Random(4)
        for _ in range(46): cyl((rnd.uniform(-.25, .25), rnd.uniform(-.17, .12), .26 + rnd.uniform(0, .09)), .05, .012, g, seg=14, rot=(rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), 0))
        for i, c in enumerate(("#ff3d5e", "#35d07f", "#47a8ff")): ball((-.13 + i * .13, -.06, .37), .05, mat(c, .05, emit=.6, coat=1), sub=1)


def gear(p, r, m, rot=(0, 0, 0), teeth=12, depth=.12, hub=None):
    poly = []
    for i in range(teeth):
        for d, k in ((-.3, .82), (-.2, 1), (.2, 1), (.3, .82)):
            a = TAU * (i + d) / teeth; poly.append((k * math.cos(a), k * math.sin(a)))
    with at(*p, rot=rot[2], tilt=rot[:2], s=(r, 1, r)):
        prism(poly, depth, m, bevel=.02); torus((0, 0, 0), .6, .06, hub or m, (math.pi / 2, 0, 0), (1, 1, depth * 9)); ball((0, 0, 0), .2, hub or m, (1, depth * 5, 1))


def balloon(p, s=1, c=("#ff5a6e", "#ffd35a")):
    with at(*p, s=s):
        prof = [(.1, 0), (.2, .14), (.44, .46), (.56, .85), (.5, 1.2), (.3, 1.43), (0, 1.52)]
        lathe(prof, mat(c[0], .5, emit=.12), seg=48, ribs=12, rib=.05)
        for i in range(6):
            a = TAU * i / 6; pts = [(r * .985 * math.cos(a), r * .985 * math.sin(a), z) for r, z in prof]; tube(pts, .05, mat(c[1], .5, emit=.12), [.4, .8, 1.5, 1.8, 1.6, 1, .2])
        box((0, 0, -.5), (.26, .26, .2), mat("#9a6434", .9, bump=.8), bevel=.05); torus((0, 0, -.29), .15, .025, mat("#6b4020"))
        for x in (-.11, .11):
            for y in (-.11, .11): cyl((x, y, -.32), .008, .35, mat("#4a3020"), seg=5)


# ------------------------------------------------------------------ building kit
def window(p, r=.08, rot=0, c=GLOW, frame="#5a3a24", arch=True):
    with at(*p, rot=rot):
        box((0, 0, -r), (r * 1.5, .05, r * 1.7), mat(frame, .7), bevel=.01); box((0, -.014, -r * .8), (r * 1.1, .05, r * 1.35), mat(c, .5, emit=4), bevel=0)
        if arch: cyl((0, .025, r * .6), r * .75, .05, mat(frame, .7), seg=18, rot=(math.pi / 2, 0, 0)); cyl((0, .012, r * .55), r * .55, .05, mat(c, .5, emit=4), seg=18, rot=(math.pi / 2, 0, 0))
        box((0, -.045, -r * .8), (r * .16, .01, r * 1.9), mat(frame, .7), bevel=0)


def door(p, w=.24, h=.4, rot=0, c="#7a4526", frame="#e8d9be"):
    with at(*p, rot=rot):
        for k, m, y in ((1.3, mat(frame, .8), 0), (1, mat(c, .7, bump=.4), -.02)):
            box((0, y, 0), (w * k, .07, h * .75), m, bevel=.01); cyl((0, y + .035, h * .75), w * k / 2, .07, m, seg=24, rot=(math.pi / 2, 0, 0))
        ball((w * .28, -.06, h * .45), .022, mat("#ffcf4a", .2, metal=1), sub=2)


def flag(p, c="#ff4d6d", s=1):
    with at(*p, s=s):
        cyl((0, 0, 0), .014, .42, mat("#6a5540", .5), seg=8); ball((0, 0, .43), .03, mat("#ffcf4a", .2, metal=1), sub=2)
        prism([(.01, .4), (.16, .385), (.3, .33), (.2, .27), (.3, .2), (.14, .23), (.01, .22)], .018, mat(c, .7), bevel=0)


def coneroof(p, r, h, c, kind="cone", trim=None):
    m = mat(c, .55, grain=.14, coat=.15)
    if kind == "onion": lathe(((r * .8, -.02), (r * 1.02, h * .14), (r * 1.06, h * .28), (r * .85, h * .5), (r * .36, h * .74), (r * .09, h * .92), (0, h * 1.05)), m, p, 36, ribs=10, rib=.07); ball((p[0], p[1], p[2] + h * 1.06), r * .13, mat("#ffcf4a", .2, metal=1), sub=2)
    elif kind == "pagoda": lathe(((r * 1.45, h * .12), (r * 1.15, .0), (r * .7, h * .2), (r * .3, h * .55), (0, h)), m, p, 4, (0, 0, math.pi / 4), shade=20)
    elif kind == "spire": lathe(((r * 1.1, 0), (r * .62, h * .5), (0, h * 1.5)), mat(c, .1, emit=.35, coat=1, grain=.2), p, 6, shade=0)
    elif kind == "frost": lathe(((r * 1.2, 0), (r * 1.18, h * .1), (r * .8, h * .36), (r * .66, h * .4), (r * .5, h * .66), (r * .36, h * .7), (r * .1, h), (0, h * 1.06)), mat(c, .25, coat=1), p); ball((p[0], p[1], p[2] + h * 1.1), r * .22, mat("#ff3658", .1, coat=1), sub=3)
    elif kind == "cap":
        lathe(((r * .6, -.03), (r * 1.55, -.06), (r * 1.62, h * .05), (r * 1.35, h * .4), (r * .75, h * .68), (0, h * .78)), mat(c, .3, coat=.5), p, 36)
        for i in range(8): a = i * 2.4; t = .25 + i * .09; ball((p[0] + r * 1.5 * math.sin(t * 1.5) * math.cos(a), p[1] + r * 1.5 * math.sin(t * 1.5) * math.sin(a), p[2] + h * .76 * math.cos(t * 1.4)), r * .16, mat("#fff6e6", .5), (1, 1, .6), 2)
    elif kind == "dome": lathe(((r * 1.04, 0), (r * 1.0, r * .35), (r * .75, r * .75), (r * .4, r * .95), (0, r * 1.02)), m, p, 32)
    else:
        lathe(((r * 1.28, -.03), (r * 1.22, .02), (r * .8, h * .36), (r * .4, h * .7), (0, h)), m, p, 28)
        for k in (.18, .4, .62): torus((p[0], p[1], p[2] + h * k), r * (1.1 - 1.04 * k), .012, mat(c, .8), seg=28)
    if trim and kind in ("cone", "dome"): torus((p[0], p[1], p[2]), r * 1.18, .03, mat(trim, .5))


def turret(p, r, h, wall, roof, rh, kind="cone", trim="#ffffff", glow=GLOW, fl=None, win=True, seg=28):
    x, y, z = p; seg = 6 if kind == "spire" else seg
    wm = mat(wall, .12 if kind == "spire" else .8, emit=.12 if kind == "spire" else 0, grain=.1, bump=0 if kind in ("spire", "frost") else .5, coat=.8 if kind == "spire" else 0)
    cyl((x, y, z - .3), r * 1.06, h + .3, wm, r * .96, seg=seg); cyl((x, y, z - .3), r * 1.18, .42, mat(wall, .9, bump=.5, grain=.15), seg=seg)
    cyl((x, y, z + h - .09), r * 1.14, .13, mat(trim, .6), seg=seg); coneroof((x, y, z + h + .04), r, rh, roof, kind, trim)
    if win:
        for a in (-.45, .45): window((x + r * 1.0 * math.sin(a), y - r * 1.0 * math.cos(a), z + h * .68), min(.08, r * .28), a, glow)
    if fl: flag((x, y, z + h + rh * (.78 if kind == "cap" else 1.05)), fl, .8)


def crenel(x0, x1, y, z, m, n):
    for i in range(n): box((x0 + (x1 - x0) * i / (n - 1), y, z), (.12, .14, .13), m, bevel=.012)


# ------------------------------------------------------------------ builds
def hut(p, t):
    """Build 1. Kinds: cottage, round, igloo, tent, mushroom, pod, shell, pumpkin."""
    k = t.get("hut", "cottage"); wall, roof, trim, glow = t["wall"], t["roof"], t["trim"], t.get("glow", GLOW)
    with at(*p, rot=t.get("hutrot", .35), s=1.12):
        if k == "cottage":
            box((0, 0, -.25), (1.06, .86, .35), mat("#9a9088", .9, bump=.6, grain=.15)); box((0, 0, .05), (.96, .76, .62), mat(wall, .85, grain=.06, bump=.25), bevel=.02)
            prism([(-.48, 0), (.48, 0), (0, .5)], .74, mat(wall, .85), (0, 0, .66))
            tm = mat(trim, .8, bump=.4)
            for x in (-.47, .47): box((x, -.375, .05), (.07, .06, .62), tm, bevel=.01)
            box((0, -.38, .63), (.98, .06, .06), tm, bevel=.01)
            for sx in (-1, 1):                               # shingled roof, row by row
                for i in range(6):
                    u = i / 6; box((sx * (.62 - .6 * u), 0, .55 + .56 * u), (.17, 1.04 - .01 * (i % 2), .05), mat(roof, .7, var=.1, grain=.15), (0, sx * .76, 0), .015)
            box((0, 0, 1.14), (.1, 1.08, .06), mat(roof, .7)); box((.28, .18, .85), (.15, .15, .5), mat("#8d7468", .9, bump=.6)); box((.28, .18, 1.33), (.19, .19, .05), mat(trim))
            door((0, -.39, .03), .24, .42, c=t.get("door", "#7a4526"), frame=trim); window((-.31, -.39, .38), .075, c=glow, frame=trim); window((.31, -.39, .38), .075, c=glow, frame=trim); window((0, -.39, .86), .06, c=glow, frame=trim); window((.49, 0, .38), .08, math.pi / 2, glow, trim)
            for i, (x, z) in enumerate([(.36, 1.52), (.42, 1.7), (.52, 1.92)]): ball((x, .18, z), .07 + .035 * i, mat("#ffffff", 1, alpha=.55, emit=.15), sub=2)
            if t.get("icing"):
                for sx in (-1, 1):
                    for i in range(7): u = i / 6; ball((sx * (.66 - .64 * u), -.53, .52 + .6 * u), .062, mat(t["icing"], .3, coat=.5), sub=2); gumdrop((sx * (.55 - .48 * u), .1, .66 + .56 * u), .2, ("#ff5c8a", "#ffd23f", "#7be04e", "#5cc9ff")[i % 4])
        elif k == "round":
            cyl((0, 0, -.25), .5, .85, mat(wall, .9, bump=.5, grain=.12), .47); lathe(((.72, .48), (.7, .55), (.5, .8), (.22, 1.15), (.05, 1.38), (0, 1.38)), mat(roof, 1, bump=1, grain=.22), seg=40, ribs=20, rib=.05)
            torus((0, 0, 1.14), .2, .035, mat(trim)); door((0, -.47, 0), .26, .44, frame=trim); window((-.33, -.345, .34), .07, -.75, glow, trim); window((.33, -.345, .34), .07, .75, glow, trim)
            for i in range(10): a = TAU * i / 10; cyl((.56 * math.cos(a), .56 * math.sin(a), -.2), .028, .72, mat(trim, .9), seg=8)
        elif k == "igloo":
            m = mat(wall, .5, sss=.3, var=.06, grain=.08)
            for r in range(5):
                n = max(5, 15 - r * 3); z = .62 * math.sin(r * .31); q = .62 * math.cos(r * .31)
                for i in range(n):
                    a = TAU * (i + .5 * (r % 2)) / n
                    box((q * .97 * math.cos(a), q * .97 * math.sin(a), z - .04), (.14, TAU * q / n * .94, .2), m, (0, -r * .31, a), .035)
            ball((0, 0, .05), .58, m); cyl((0, -.5, -.05), .27, .36, m, rot=(math.pi / 2, 0, 0)); cyl((0, -.56, -.04), .19, .32, mat("#ffcf7a", .5, emit=2.2), rot=(math.pi / 2, 0, 0)); flag((0, .1, .62), t["roof"], .9)
        elif k == "tent":
            for i in range(10):                              # striped bell tent
                a = TAU * i / 10; m = mat(roof if i % 2 else wall, .8)
                def wedge(bm, i=i):
                    for z0, r0, z1, r1 in ((0, .56, .5, .6), (.47, .72, 1.3, .03)):
                        q = [bm.verts.new((r * math.cos(b), r * math.sin(b), z)) for r, z, b in ((r0, z0, a), (r0, z0, a + TAU / 10), (r1, z1, a + TAU / 10), (r1, z1, a))]; bm.faces.new(q)
                put(mesh(None, wedge, 0), m)
                ball((.7 * math.cos(a + .31), .7 * math.sin(a + .31), .46), .1, m, (1, 1, .8), 2)
            with at(0, -.6, 0): prism([(-.16, 0), (.16, 0), (0, .46)], .04, mat("#3a2a3a", .9)); ball((0, -.01, .12), .06, mat(glow, emit=6), sub=2)
            ball((0, 0, 1.33), .06, mat("#ffcf4a", .2, metal=1)); flag((0, 0, 1.3), trim, .9)
        elif k == "mushroom":
            lathe(((.42, -.2), (.46, .15), (.36, .6), (.32, .78)), mat(wall, .7, bump=.3, grain=.08)); coneroof((0, 0, .72), .52, .86, roof, "cap"); door((0, -.43, 0), .26, .44, frame=trim); window((-.3, -.3, .42), .07, -.78, glow, trim); window((.3, -.3, .42), .07, .78, glow, trim)
            cyl((.3, .1, 1.0), .05, .45, mat("#8d7468"), seg=10)
        elif k == "pod":
            cyl((0, 0, -.2), .56, .32, mat(trim, .4, metal=.7)); lathe(((.52, .1), (.54, .3), (.42, .62), (.2, .77), (0, .8)), mat(wall, .25, coat=.8)); torus((0, 0, .3), .53, .035, mat(roof, .3, emit=.3))
            for a in (-.75, 0, .75): cyl((.47 * math.sin(a), -.47 * math.cos(a), .42), .12, .08, mat(trim, .3, metal=.8), rot=(math.pi / 2 - .35, 0, a)); cyl((.5 * math.sin(a), -.5 * math.cos(a), .43), .09, .08, mat(glow, .1, emit=3), rot=(math.pi / 2 - .35, 0, a))
            tube([(0, .1, .75), (.02, .1, 1.2)], .02, mat(trim, .3, metal=.8)); ball((.02, .1, 1.24), .055, mat(roof, emit=4), sub=2); lathe(((0, 0), (.16, .04), (.24, .13), (.22, .13), (.14, .06), (0, .03)), mat(wall, .3), (.36, .2, .72), 20, (.5, .7, 0))
        elif k == "shell":
            lathe([(.03 + .6 * (1 - u / 40) ** .8 * (1 + .09 * math.sin(u * TAU / 7)), -.1 + 1.75 * (u / 40) ** .9) for u in range(40)] + [(0, 1.66)], mat(wall, .3, coat=.7, grain=.12))
            for i in range(5): u = i * 7 + 5; torus((0, 0, -.1 + 1.75 * (u / 40) ** .9), .6 * (1 - u / 40) ** .8, .022, mat(roof, .4, coat=.5)); door((0, -.5, -.02), .26, .42, c=roof, frame=trim)
            for a in (-.9, .9): window((.45 * math.sin(a), -.45 * math.cos(a), .5), .07, a, glow, trim)
        elif k == "pumpkin":
            lathe(((.1, -.1), (.5, -.06), (.68, .2), (.7, .45), (.55, .78), (.25, .92), (.06, .86), (0, .86)), mat(wall, .45, coat=.3, grain=.12), seg=72, ribs=12, rib=.11); tube([(0, 0, .82), (.03, 0, 1.05), (.17, 0, 1.2)], .08, mat("#5f7a35", .8), [1.4, 1, .8]); door((0, -.64, -.02), .26, .42, frame=trim)
            for a in (-.75, .75): window((.62 * math.sin(a), -.62 * math.cos(a), .48), .09, a, glow, trim)
            for i in range(3): frond((.05, 0, .88), i * 2.1, .45, .12, mat("#5f9a3a", .6), .5, notch=False)


def garden(p, t, h):
    """Build 2: fenced beds, themed flowers and a centrepiece."""
    f = t["flowers"]; gx, gy, gz = p; rail = mat(t["trim"], .8, bump=.3)
    for i in range(20):                                     # ring fence with a front gate
        a = TAU * i / 20 - math.pi / 2
        if i in (0,): continue
        x, y = gx + 1.06 * math.cos(a), gy + .78 * math.sin(a); z = h(x, y)
        cyl((x, y, z - .1), .032, .4, rail, seg=8); ball((x, y, z + .31), .042, rail, sub=1)
        if i != 19:
            b = a + TAU / 20; x2, y2 = gx + 1.06 * math.cos(b), gy + .78 * math.sin(b)
            for q in (.13, .24): tube([(x, y, z + q), ((x + x2) / 2, (y + y2) / 2, (z + h(x2, y2)) / 2 + q), (x2, y2, h(x2, y2) + q)], .016, rail, res=1)
    with at(gx, gy, gz):
        rnd = random.Random(5); c = t.get("center", "fountain"); stone = mat(t.get("stone", "#e6dcc8"), .7, bump=.4, grain=.08)
        if c == "fountain":
            lathe(((.36, -.1), (.38, .14), (.32, .15), (.3, .07), (0, .07)), stone); cyl((0, 0, 0), .05, .42, stone); lathe(((.04, .36), (.2, .44), (.18, .46), (0, .42)), stone)
            cyl((0, 0, .1), .3, .01, mat("#5fdcff", .05, emit=.3, coat=1))
            for i in range(8): a = TAU * i / 8; tube([(0, 0, .46), (.1 * math.cos(a), .1 * math.sin(a), .66), (.24 * math.cos(a), .24 * math.sin(a), .5), (.28 * math.cos(a), .28 * math.sin(a), .1)], .014, mat("#c9f6ff", .1, emit=.8), res=1)
        elif callable(c): c()
        for ring, n in ((.5, 9), (.66, 12), (.82, 15)):
            for i in range(n):
                a = TAU * i / n + ring * 3
                if abs((a + math.pi / 2 + math.pi) % TAU - math.pi) < .3: continue
                x, y = ring * 1.08 * math.cos(a), ring * .8 * math.sin(a); f[(i + int(ring * 10)) % len(f)]((x, y, h(gx + x, gy + y) - gz), rnd)
        for i in range(3): cyl((0, -.42 - i * .17, h(gx, gy - .42 - i * .17) - gz - .02), .1, .04, stone, seg=10)


def tower(p, t):
    """Build 3. Kinds: wizard, lighthouse, pagoda, spire, rocket, clock, tree, mill."""
    k = t.get("tower", "wizard"); wall, roof, trim, glow = t["wall"], t["roof"], t["trim"], t.get("glow", GLOW)
    with at(*p, s=1.05):
        if k == "wizard":
            lathe(((.5, -.3), (.46, .15), (.36, .9), (.34, 1.5), (.5, 1.72), (.52, 2.05), (.4, 2.06)), mat(wall, .85, bump=.6, grain=.14))
            tube([(0, 0, 2.0), (0, 0, 2.5), (.06, 0, 2.95), (.3, 0, 3.25)], .5, mat(roof, .6, grain=.15), [1.25, .72, .34, .04], 8); torus((0, 0, 2.05), .58, .05, mat(trim))
            for a in (-.5, .5): window((.5 * math.sin(a), -.5 * math.cos(a), 1.9), .09, a, glow, trim)
            window((-.1, -.37, 1.1), .08, -.25, glow, trim); door((0, -.46, -.02), .28, .48, frame=trim); ball((.32, 0, 3.28), .09, mat(t["accent"], emit=5), sub=2)
            for i in range(9): a = -1.9 + i * .42; box((.47 * math.sin(a), -.47 * math.cos(a), .12 + i * .1), (.3, .2, .05), mat(trim, .8), (0, 0, a))
        elif k == "lighthouse":
            for i in range(5): r0 = .47 - .045 * i; cyl((0, 0, -.2 + i * .46), r0, .47, mat((wall, roof)[i % 2], .55, coat=.2), r0 - .045)
            cyl((0, 0, 2.08), .38, .07, mat(trim)); torus((0, 0, 2.3), .36, .016, mat(trim))
            for i in range(12): a = TAU * i / 12; cyl((.36 * math.cos(a), .36 * math.sin(a), 2.12), .012, .18, mat(trim), seg=6)
            cyl((0, 0, 2.15), .2, .34, mat(glow, .2, emit=8)); coneroof((0, 0, 2.49), .24, .36, roof, "dome"); ball((0, 0, 2.76), .05, mat(trim)); door((0, -.46, -.02), .26, .46, frame=trim); window((0, -.385, 1.0), .08, 0, glow, trim); window((0, -.34, 1.6), .07, 0, glow, trim)
        elif k == "pagoda":
            for i in range(4):
                w = .78 - .14 * i; z = i * .62 - .05; box((0, 0, z - (.2 if i == 0 else 0)), (w, w, .5 + (.2 if i == 0 else 0)), mat(wall, .8)); 
                for x in (-1, 1): box((x * w * .48, -w * .5, z), (.05, .05, .46), mat(trim)); window((x * w * .22, -w * .5, z + .28), .06, 0, glow, trim, False)
                coneroof((0, 0, z + .46), w * .72, .34, roof, "pagoda")
                for x in (-1, 1): ball((x * w * .72, -w * .72, z + .44), .045, mat(glow, emit=5), sub=2)
            cyl((0, 0, 2.5), .03, .5, mat("#ffcf4a", .2, metal=1)); [torus((0, 0, 2.72 + .1 * i), .08 - .02 * i, .016, mat("#ffcf4a", .2, metal=1), seg=14) for i in range(3)]; door((0, -.4, -.02), .24, .4, c=roof, frame=trim)
        elif k == "spire":
            m = mat(wall, .08, emit=.35, coat=1, grain=.3); lathe(((.52, -.3), (.44, 1.0), (.5, 1.1), (.34, 2.1), (.4, 2.2), (.001, 3.5)), m, seg=6, shade=0)
            for i in range(5): a = i * 1.26; lathe(((.13, -.2), (.16, .7 + .25 * (i % 3)), (.001, 1.2 + .3 * (i % 3))), mat(roof, .08, emit=.6, coat=1), (.5 * math.cos(a), .5 * math.sin(a), 0), 6, (.2 * math.sin(-a), .2 * math.cos(a), 0), shade=0)
            torus((0, 0, 2.55), .6, .035, mat(t["accent"], emit=3), (.3, .2, 0)); door((0, -.43, -.02), .26, .46, frame=trim); window((0, -.44, 1.35), .09, 0, glow, trim); window((0, -.36, 1.85), .07, 0, glow, trim)
        elif k == "rocket":
            lathe(((.22, .25), (.4, .5), (.47, 1.1), (.42, 1.75), (.28, 2.25), (.1, 2.6), (0, 2.68)), mat(wall, .3, coat=.8)); lathe(((.335, 2.1), (.29, 2.27), (.11, 2.62), (0, 2.71)), mat(roof, .3, coat=.8), s=(1.01, 1.01, 1))
            torus((0, 0, .62), .43, .04, mat(roof, .3)); cyl((0, 0, .05), .28, .24, mat("#5a6070", .3, metal=.8), .2)
            for i in range(4): prism([(.3, .9), (.78, .3), (.78, -.15), (.6, .1), (.3, .3)], .07, mat(roof, .3, coat=.6), rot=(0, 0, TAU * i / 4 + .5))
            for z, r in ((1.55, .15), (1.08, .12)): cyl((0, -.38, z), r * 1.3, .1, mat(trim, .3, metal=.8), rot=(math.pi / 2, 0, 0)); cyl((0, -.41, z), r, .1, mat(glow, .05, emit=2.5), rot=(math.pi / 2, 0, 0))
            cyl((0, 0, -.2), .85, .28, mat("#8d93a5", .5, metal=.5)); [ball((.75 * math.cos(a), .75 * math.sin(a), .1), .045, mat(t["accent"], emit=6), sub=2) for a in [i * .785 for i in range(8)]]
        elif k == "clock":
            box((0, 0, -.3), (.84, .84, .55), mat("#8a7460", .8, bump=.5)); box((0, 0, .2), (.7, .7, 1.75), mat(wall, .7, grain=.1, bump=.3)); box((0, 0, 1.9), (.86, .86, .1), mat(trim, .3, metal=.9)); coneroof((0, 0, 2.0), .46, .95, roof, "pagoda"); ball((0, 0, 2.98), .07, mat(trim, .2, metal=1))
            cyl((0, -.33, 1.5), .29, .06, mat(trim, .25, metal=1), seg=36, rot=(math.pi / 2, 0, 0)); cyl((0, -.35, 1.5), .24, .06, mat("#fff4d8", .5, emit=1.3), seg=36, rot=(math.pi / 2, 0, 0))
            for a, L in ((.6, .17), (-1.2, .12)): box((0, -.425, 1.5), (.028, .015, L), mat("#3a2a20"), (0, a, 0), 0)
            gear((.42, -.15, .75), .3, mat("#d98b3a", .3, metal=1), (0, 0, math.pi / 2)); gear((.05, -.39, .82), .25, mat("#e8b04a", .25, metal=1)); gear((-.22, -.39, .5), .17, mat("#b8643a", .3, metal=1), (0, .2, 0), 9); door((.16, -.36, -.02), .22, .4, frame=trim)
            tube([(-.38, .1, .3), (-.55, .1, .5), (-.5, .1, 1.3), (-.5, .1, 2.3)], .06, mat("#c9783f", .25, metal=1))
        elif k == "tree":
            b = mat("#7a5233", .95, bump=1, grain=.2); tube([(0, 0, -.3), (.05, 0, .6), (-.05, .05, 1.3), (0, 0, 2.2)], .3, b, [1.7, 1.05, .95, .7])
            for a in (0, 1.3, 2.5, 3.9, 5.1): tube([(0, 0, .35), (.4 * math.cos(a), .4 * math.sin(a), .1), (.75 * math.cos(a), .75 * math.sin(a), -.15)], .11, b, [1.2, .8, .3])
            cyl((0, 0, 1.25), .78, .07, mat(trim, .9, bump=.5), seg=10); torus((0, 0, 1.5), .74, .018, mat(trim))
            for i in range(10): a = TAU * i / 10; cyl((.74 * math.cos(a), .74 * math.sin(a), 1.3), .02, .22, mat(trim), seg=6)
            with at(0, -.1, 1.32, .15, .74): cyl((0, 0, 0), .5, .62, mat(wall, .9, bump=.5)); coneroof((0, 0, .6), .52, .7, roof); door((0, -.48, 0), .24, .42, frame=trim); window((.34, -.35, .34), .08, .78, glow, trim)
            lm = mat(t.get("leaf", "#3fa043"), .75, var=.3)
            for i, (x, y, z, r) in enumerate([(-.6, .35, 2.2, .5), (.6, .35, 2.3, .52), (0, .45, 2.65, .6), (-.35, .6, 1.8, .4), (.1, .1, 2.95, .42)]): leafball((x, y, z), r, lm, i)
            for i in range(7): box((-.55, -.5, -.1 + i * .2), (.22, .03, .03), mat(trim)); 
            for x in (-.65, -.45): cyl((x, -.5, -.2), .015, 1.5, mat(trim), seg=6)
        elif k == "mill":
            lathe(((.56, -.3), (.5, .2), (.36, 1.6), (.38, 1.65)), mat(wall, .85, bump=.4, grain=.08)); coneroof((0, 0, 1.65), .38, .62, roof, "dome"); coneroof((0, 0, 1.62), .36, .7, roof); door((0, -.5, -.02), .28, .46, frame=trim); window((0, -.44, .95), .08, 0, glow, trim)
            with at(0, -.47, 1.72):
                ball((0, 0, 0), .08, mat(trim))
                for i in range(4):
                    a = TAU * i / 4 + .4; box((0, 0, 0), (.045, .03, 1.25), mat(trim), (0, a, 0), .005)
                    with at(0, 0, 0):
                        q = [(.03, .25), (.3, .25), (.3, 1.2), (.03, 1.2)]; prism([(x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)) for x, z in q], .015, mat(t["accent"], .8), bevel=0)


def bridge(a, b, t, h1, h2):
    """Build 4: an arched plank bridge with lanterns, from a to b (x, y)."""
    n = 17; k = t.get("bridge", "wood"); dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); ang = math.atan2(dy, dx); nx, ny = -dy / L, dx / L
    P = [(a[0] + dx * i / (n - 1), a[1] + dy * i / (n - 1), h1 + (h2 - h1) * i / (n - 1) + .05 + .5 * math.sin(math.pi * i / (n - 1))) for i in range(n)]
    rb = ("#ff5a6e", "#ff9f43", "#ffd93d", "#5fd068", "#4db8ff", "#7a78ff", "#c86bff")
    for i, (x, y, z) in enumerate(P):
        sl = math.atan2(P[min(i + 1, n - 1)][2] - P[max(i - 1, 0)][2], L * 2 / (n - 1)) if 0 < i < n - 1 else math.atan2(P[1][2] - P[0][2], L / (n - 1)) * (1 if i == 0 else -1)
        c = rb[i % 7] if k == "rainbow" else t.get("plank", "#b07a48"); m = mat(c, .12 if k == "ice" else .75, emit=.25 if k in ("ice",) else 0, var=.1, bump=.0 if k == "ice" else .5, coat=.8 if k in ("ice", "rainbow") else 0)
        box((x, y, z), (L / n * .88, .62, .07), m, (0, -sl, ang), .015)
    for s in (-1, 1):
        q = [(x + nx * s * .32, y + ny * s * .32, z + .36) for x, y, z in P]; tube(q, .026, mat(t["trim"], .6), res=2); tube([(x, y, z - .32) for x, y, z in q], .045, mat(t["trim"], .7), res=2)
        for i in range(0, n, 4):
            x, y, z = q[i]; cyl((x, y, z - .4), .035, .45, mat(t["trim"], .7), seg=8); ball((x, y, z + .11), .07, mat(t.get("lamp", t["accent"]), .4, emit=5), sub=2)


def castle(p, t):
    """Build 5. Roof kinds: cone, onion, spire, pagoda, frost, cap, dome; or temple / moonbase."""
    k = t.get("castle", "cone"); wall, roof, trim, glow = t["wall2"] if "wall2" in t else t["wall"], t["roof2"] if "roof2" in t else t["roof"], t["trim"], t.get("glow", GLOW); ac = t["accent"]
    with at(*p):
        st = mat(wall, .85, bump=.5, grain=.12)
        if k == "pagoda":
            box((0, 0, -.3), (3.0, 2.1, .55), mat("#a9a49c", .9, bump=.6, grain=.15))
            for i in range(4):
                w = 2.3 - .52 * i; d = 1.5 - .3 * i; z = .25 + .78 * i; box((0, 0, z), (w, d, .66), mat(wall, .8))
                for j in range(5): box((-w / 2 + w * j / 4, -d / 2, z), (.07, .07, .62), mat(trim))
                for j in range(4): window((-w / 2 + w * (j + .5) / 4, -d / 2, z + .36), .085, 0, glow, trim, False) if not (i == 0 and j in (1, 2)) else None
                with at(0, 0, z + .6, s=(w / 1.5, d / 1.5, 1)): coneroof((0, 0, 0), .92, .55 if i < 3 else .85, roof, "pagoda")
                for x in (-1, 1): ball((x * w * .64, -d * .64, z + .6), .075, mat(glow, emit=5), sub=2)
            door((0, -.78, .25), .36, .52, c=roof, frame=trim); cyl((0, 0, 3.5), .035, .6, mat("#ffcf4a", .2, metal=1)); ball((0, 0, 4.05), .09, mat(ac, emit=4), sub=2)
            for i in range(3): box((0, -1.2 - i * .13, -.3), (.8, .2, .5 - .14 * i), mat("#c9c3b8", .9))
        elif k == "temple":
            for i in range(5): w = 3.0 - .5 * i; box((0, 0, -.35 + i * .46), (w, w * .76, .5), mat(wall, .9, bump=.9, grain=.2)); box((0, 0, .11 + i * .46 - .05), (w + .08, w * .76 + .08, .07), mat(trim, .8, bump=.5))
            for i in range(14): box((0, -1.24 + i * .068, -.2 + i * .155), (.62, .12, .3), mat(t.get("stone", "#d9c9a0"), .9, bump=.4), bevel=.01)
            for x in (-.28, .28):
                for y in (-.22, .22): cyl((x, y, 1.95), .07, .6, mat(trim, .8))
            coneroof((0, 0, 2.55), .5, .5, roof, "pagoda"); ball((0, 0, 2.28), .17, mat(ac, .1, emit=5)); ball((0, 0, 3.12), .1, mat("#ffcf4a", .2, metal=1))
            for x in (-1, 1): cyl((x * .95, -1.18, -.3), .1, .95, mat(wall, .9, bump=.6)); lathe(((.1, 0), (.18, .1), (.15, .1)), mat(trim), (x * .95, -1.18, .62)); ball((x * .95, -1.18, .78), .12, mat("#ff9a2e", emit=7), (1, 1, 1.5), 2)
        elif k == "moonbase":
            m = mat(wall, .3, coat=.6); met = mat(trim, .3, metal=.8)
            cyl((0, 0, -.3), 1.35, .5, mat("#8d93a5", .5, metal=.3)); lathe(((1.15, .15), (1.15, .5), (.98, 1.0), (.6, 1.4), (0, 1.55)), m); torus((0, 0, .5), 1.16, .05, mat(ac, emit=2))
            for a in (-.9, -.45, 0, .45, .9): window((1.14 * math.sin(a), -1.14 * math.cos(a), .75), .15, a, glow, trim) if a else door((0, -1.17, .15), .4, .62, c=roof, frame=trim)
            for x, r, H in ((-1.45, .5, .9), (1.45, .5, 1.3)):
                cyl((x, .1, -.3), r, H + .3, m); coneroof((x, .1, H), r, 1, roof, "dome"); torus((x, .1, H), r, .04, mat(ac, emit=2)); window((x, -.4, H * .6), .11, 0, glow, trim); cyl((x, .1, .3), .2, abs(x), m, rot=(0, -math.copysign(math.pi / 2, x), 0))
            cyl((0, .1, 1.5), .22, 1.0, m, .18); lathe(((.18, 0), (.5, .1), (.5, .2), (.3, .42), (0, .5)), mat(glow, .1, emit=.8, coat=1), (0, .1, 2.45)); torus((0, .1, 2.57), .52, .05, met); tube([(0, .1, 2.9), (0, .1, 3.5)], .025, met); ball((0, .1, 3.53), .07, mat(ac, emit=6), sub=2)
        else:
            tm = mat(trim, .6, bump=.2)
            box((0, -.55, -.3), (2.2, .3, 1.25), st); box((0, .3, -.3), (1.7, 1.3, 1.75), st, bevel=.04); crenel(-.95, .95, -.66, .95, st, 8); crenel(-.78, .78, -.32, 1.45, st, 7)
            box((0, -.55, .88), (2.24, .36, .07), tm); box((0, .3, 1.38), (1.76, 1.36, .08), tm)
            box((0, -.72, -.3), (.74, .3, 1.45), st); crenel(-.3, .3, -.8, 1.15, st, 4); door((0, -.89, -.05), .4, .72, c=t.get("door", "#7a4526"), frame=trim); window((0, -.89, .95), .09, 0, ac, trim)
            for x in (-.62, .62): window((x, -.72, .5), .09, 0, glow, trim)
            for x in (-.5, 0, .5): window((x, -.37, 1.2), .08, 0, glow, trim)
            turret((-1.15, -.55, 0), .32, 1.35, wall, roof, .95, k, trim, glow, ac); turret((1.15, -.55, 0), .32, 1.35, wall, roof, .95, k, trim, glow, ac)
            turret((-.8, .75, 0), .34, 2.05, wall, roof, 1.05, k, trim, glow); turret((.85, .8, 0), .3, 2.35, wall, roof, 1.0, k, trim, glow)
            turret((0, .35, 1.2), .46, 1.35, wall, roof, 1.35, k, trim, glow, ac)
            prism(star_poly(), .05, mat("#ffcf4a", .25, metal=1, emit=.3), (0, -.14, 2.05), s=.14)
            for x in (-.62, .62): prism([(-.1, 0), (.1, 0), (.1, -.42), (0, -.54), (-.1, -.42)], .02, mat(ac, .8), (x, -.9 if abs(x) < .4 else -.73, .36), bevel=0) if False else None


def finale(t, h):
    """Build 6: rainbow, fireworks, hot-air balloon and bunting lights."""
    rb = ("#ff4d5e", "#ff9838", "#ffe03d", "#4fd866", "#3db2ff", "#6a6cff", "#c564ff")
    for i, c in enumerate(rb):
        r = 5.55 - i * .17
        def arc(bm, r=r):
            prev = None
            for j in range(65):
                a = math.pi * j / 64; row = [bm.verts.new((q * math.cos(a), 0, q * math.sin(a))) for q in (r - .176, r)]
                if prev: bm.faces.new([prev[0], prev[1], row[1], row[0]])
                prev = row
        put(mesh(None, arc, 0), mat(c, 1, emit=.85, alpha=.62), (.4, 3.3, -.9))
    for fx, fy, fz, c, r in ((-4.1, 1.5, 5.0, "#ff5f8f", .85), (4.9, 1.2, 4.9, "#5fe0ff", .9), (-1.9, 2.2, 5.6, "#ffe14a", .65), (2.6, 2, 5.5, t["accent"], .6)):
        for i in range(46):
            z = 1 - 2 * (i + .5) / 46; a = i * 2.39996; q = math.sqrt(1 - z * z); d = Vector((q * math.cos(a), q * math.sin(a), z)); m = mat(c if i % 3 else "#ffffff", emit=5)
            o = Vector((fx, fy, fz)); tube([tuple(o + d * r * .45), tuple(o + d * r * .75), tuple(o + d * r - Vector((0, 0, .06)))], .022, m, [.3, .8, 1.2], 1); ball(tuple(o + d * r - Vector((0, 0, .06))), .036, m, sub=1)
    balloon((5.9, -.6, 3.1), .95, (t["roof"], t["accent"])); balloon((-5.0, -1.2, 2.6), .7, (t["accent"], t["trim"]))
