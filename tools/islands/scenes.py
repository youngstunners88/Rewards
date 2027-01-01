"""scenes.py -- the 20 islands. Each entry: land shape, theme for the six
builds, a deco() that adds what makes the island special, sky and light."""
import math
import random

from kit import *
from props import *

PLOTS = dict(hut=(-2.75, -1.55, 1.0), garden=(.55, -2.2, 1.2), tower=(3.15, -.75, .85), castle=(.75, 1.35, 1.8), hero=(-2.75, 1.35, 1.6))
ISLET = (7.15, .55)


class Scene:
    def __init__(self, seed, land, plots=None, islet=None):
        self.p = {**PLOTS, **(plots or {})}; self.seed = seed
        flat = [v for k, v in self.p.items() if k != "hero"]
        self.L = Land(seed=seed, plots=flat, **land); self.h = self.L.h; self.keep = []
        il = {k: v for k, v in land.items() if k in ("top", "cliff", "rocks", "beach", "under", "paint", "lip")}; il.update(islet or {})
        self.I = Land(seed=seed + 50, rx=1.25, ry=1.05, cx=ISLET[0], cy=ISLET[1], cz=.35, depth=1.5, bumpy=.08, res=(18, 72), **il)

    def at(self, k, dz=0): x, y, _ = self.p[k]; return (x, y, self.h(x, y) + dz)

    def free(self, x, y, pad=.1, edge=.9, plots=True):
        if self.L.rho(x, y) > edge or self.L.wet(x, y, pad): return False
        if plots and any(math.hypot(x - a, y - b) < r + pad for a, b, r in self.p.values()): return False
        return all(math.hypot(x - a, y - b) > r + pad for a, b, r in self.keep)

    def scatter(self, n, fn, pad=.1, seed=0, edge=.9, gap=0, plots=True, slope=.9, where=None):
        rnd = random.Random(self.seed * 100 + seed); done = 0
        for _ in range(n * 40):
            if done >= n: break
            a = rnd.uniform(0, TAU); t = math.sqrt(rnd.random()); r = self.L.R(a) * t; x, y = r * math.cos(a), r * math.sin(a)
            if not self.free(x, y, pad, edge, plots) or self.L.slope(x, y) > slope or (where and not where(x, y)) or (gap >= .35 and y < -1.45): continue
            p = (x, y, self.h(x, y)); k = .62 if gap >= .35 and y < -1.2 else 1     # keep the front low so builds stay visible
            with at(*[v * (1 - k) for v in p], s=k): fn(p, rnd)
            done += 1
            if gap: self.keep.append((x, y, gap))

    def rim(self, fn, angles, t=.84, gap=.3):
        for i, a in enumerate(angles):
            r = self.L.R(a) * t; x, y = r * math.cos(a), r * math.sin(a); p = (x, y, self.h(x, y))
            if self.L.spout and y < -2 and abs(x - self.L.spout) < .6: continue      # nothing stands in the waterfall
            k = .42 if y < -1.2 else .8 if y < 0 else 1
            with at(*[v * (1 - k) for v in p], s=k): fn(p, i)
            if gap: self.keep.append((x, y, gap))

    def grass(self, cols, n=900, s=1):
        ms = [mat(c, .8, var=.3) for c in cols]
        self.scatter(n, lambda p, r: blade_tuft(p, r.choice(ms), s * r.uniform(.6, 1.1), r.randrange(6)), .02, 91, .97, slope=.7, plots=False, where=lambda x, y: not any(math.hypot(x - a, y - b) < r * .86 for a, b, r in self.p.values()))
        for k in ("hut", "garden", "tower", "castle"):           # empty plots are meadow until built on
            x, y, r = self.p[k]; rnd = random.Random(len(k))
            with layer("empty_" + k):
                for _ in range(int(26 * r * r)):
                    a = rnd.uniform(0, TAU); d = r * math.sqrt(rnd.random()); q = (x + d * math.cos(a), y + d * math.sin(a)); blade_tuft((*q, self.h(*q)), rnd.choice(ms), s * rnd.uniform(.5, .9), rnd.randrange(6))

    def flowers(self, cols, n=60, s=1, emit=0):
        self.scatter(n, lambda p, r: flower(p, r.choice(cols), s * r.uniform(.8, 1.3), seed=r.random() * 6, emit=emit), .03, 17)

    def rocks(self, c, n=16, lo=.07, hi=.22, **k):
        m = mat(c, .9, bump=.6, var=.1, grain=.12); self.scatter(n, lambda p, r: rock(p, r.uniform(lo, hi), m, r.randrange(7), rot=r.random() * 6), .05, 23, **k)

    def hang(self, fn, n=14, arc=(math.pi * 1.05, math.pi * 1.95)):
        for i in range(n):
            a = arc[0] + (arc[1] - arc[0]) * (i + .5) / n; r = self.L.R(a); fn((r * math.cos(a), r * math.sin(a), self.h(r * .99 * math.cos(a), r * .99 * math.sin(a))), a, i)


def fl(*cols): return [lambda p, r, c=c: flower(p, c, 1.35, seed=r.random() * 6) for c in cols]
def tu(*cols): return [lambda p, r, c=c: tulip(p, c, 1.35, seed=r.random() * 6) for c in cols]
def vines(c):
    def f(p, a, i):
        m = mat(c, .7, var=.2); L = .5 + .6 * abs(math.sin(i * 2.3)); d = (math.cos(a), math.sin(a)); tube([(p[0], p[1], p[2]), (p[0] + d[0] * .1, p[1] + d[1] * .1, p[2] - .15), (p[0] + d[0] * .05, p[1] + d[1] * .05, p[2] - L)], .018, m, res=1)
        for k in range(7): z = p[2] - .1 - L * k / 7; ball((p[0] + d[0] * .09 + .04 * math.sin(k * 3), p[1] + d[1] * .09, z), .055, m, (1, .6, .8), 1)
    return f


# ------------------------------------------------------------------ decorations
def d_crystal(S):
    S.L.water("#7af5ff", "#3a49d8", .25); S.L.fall([(-.9, -1.2), (-1.0, -2.2), (-1.05, -3.35)], .4, 3.1, "#8cf0ff", .35)
    S.keep.append((-1, -2.4, .4)); x, y, z = S.at("hero")
    crystal((x, y, z), 2.3, "#8f7bff", 9, 2, .8, 1.35); crystal((x - 1.1, y - .3, S.h(x - 1.1, y - .3)), 1.3, "#5ff0e6", 7, 3); crystal((x + 1.05, y + .35, S.h(x + 1.05, y + .35)), 1.4, "#ff7fe0", 7, 4)
    S.rim(lambda p, i: crystal(p, .8 + .35 * (i % 3), ("#5ff0e6", "#ff7fe0", "#8f7bff", "#7fd0ff")[i % 4], 6, i), [.35, 1.0, 1.7, 2.5, 3.1, 3.55, 4.25, 5.1, 5.75])
    S.scatter(16, lambda p, r: crystal(p, r.uniform(.25, .5), r.choice(("#5ff0e6", "#ff7fe0", "#8f7bff")), 5, r.randrange(20)), .1, 5)
    S.scatter(7, lambda p, r: tree(p, r.uniform(.65, .9), r.choice(("#4f7be8", "#9a5ae0", "#35b8b0")), "#4b3a6a", r.randrange(9)), .25, 6, gap=.5)
    S.hang(lambda p, a, i: crystal((p[0] * .8, p[1] * .8, p[2] - 1.5 - .3 * (i % 3)), .9, ("#5ff0e6", "#8f7bff", "#ff7fe0")[i % 3], 5, i) if i % 2 else None, 12)
    S.grass(("#3fc9ae", "#2d9fa8", "#6fe0c0"), 800); S.flowers(("#c99bff", "#8ffff0"), 50, emit=.5); S.rocks("#6a63a8", 16)


def d_candy(S):
    S.L.water("#8a4b2a", "#4a2110"); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .45, 2.6, "#7a3f20", .05); S.keep.append((-1, -2.4, .45))
    x, y, z = S.at("hero")                                       # giant sundae-cake
    for i, (r, c) in enumerate(((1.25, "#ffc2dc"), (.95, "#fff0d6"), (.65, "#a6ecd6"))):
        zz = z - .15 + i * .62; cyl((x, y, zz), r, .6, mat(c, .6, sss=.2, bump=.15), seg=48); lathe(((r * 1.03, -.12), (r * 1.06, 0), (r * .98, .08), (0, .1)), mat("#ffffff" if i % 2 else "#ff6fae", .3, coat=.6), (x, y, zz + .58), 60, ribs=14, rib=.06)
        for j in range(12 - 3 * i): a = TAU * j / (12 - 3 * i); ball((x + r * 1.0 * math.cos(a), y + r * 1.0 * math.sin(a), zz + .68), .1, mat(("#ff3d6e", "#ffd23f", "#62d6ff", "#8be04e")[j % 4], .15, coat=1), sub=2)
    lathe(((.5, 0), (.56, .12), (.4, .34), (.3, .36), (.34, .46), (.14, .66), (.02, .82), (0, .82)), mat("#fffdf8", .4, sss=.3), (x, y, z + 1.72)); ball((x, y, z + 2.62), .17, mat("#e8163c", .08, coat=1)); tube([(x, y, z + 2.75), (x + .05, y, z + 2.95), (x + .18, y, z + 3.08)], .016, mat("#4f8a2a"))
    S.rim(lambda p, i: (lollipop(p, 1.05 + .25 * (i % 2), (("#ff4f8b", "#fff"), ("#45c4ff", "#fff"), ("#9a62ff", "#ffe14a"), ("#ff8a2b", "#fff3c0"), ("#4fce6a", "#fff"))[i % 5] if True else 0, i) if i % 3 else candycane(p, 1.25, ("#f0344f", "#2fb56a")[i % 2], i)), [.15, .75, 1.3, 1.9, 2.5, 3.05, 3.6, 4.4, 5.05, 5.6])
    S.scatter(46, lambda p, r: gumdrop(p, r.uniform(.45, 1), r.choice(("#ff5c8a", "#ffd23f", "#7be04e", "#5cc9ff", "#b57bff", "#ff9b3d"))), .05, 5)
    S.scatter(8, lambda p, r: tree(p, r.uniform(.6, .85), r.choice(("#ff9ccb", "#a9e8ff", "#fff0a8")), "#8a4b2a", r.randrange(9)), .2, 6, gap=.45)
    rnd = random.Random(2); S.scatter(260, lambda p, r: cyl((p[0], p[1], p[2] + .01), .018, .09, mat(r.choice(("#ff3d6e", "#ffd23f", "#45c4ff", "#7be04e", "#ffffff")), .3), seg=6, rot=(math.pi / 2, 0, r.random() * 6)), .02, 7)
    S.hang(lambda p, a, i: lathe(((0, -.35 - .25 * (i % 3)), (.1, -.3 - .25 * (i % 3)), (.13, 0), (.1, .1), (0, .12)), mat("#fff", .25, coat=.8, sss=.2), (p[0] * 1.0, p[1] * 1.0, p[2]), 14), 26, (math.pi * .98, TAU * 1.01))


def d_dragon(S):
    x, y, z = S.at("hero"); lava = mat("#ff5a14", .5, emit=4); S.L.water("#ffa01f", "#ff5a08", .8)
    for pts, w in (([(x + .25, y - .3), (x + .5, y - 1.1), (x + .9, y - 1.7), (-1.2, -1.3), (-1.0, -2.4), (-1.1, -3.4)], .3),): S.L.fall(pts, w, 2.6, "#ff6a10", .9, .55)
    S.keep += [(-1.1, -2.4, .4), (-1.3, -.9, .5), (x + .7, y - 1.3, .4)]
    for i, c in enumerate(("#7a6a66", "#8d7d78", "#a8958c", "#c9b2a4")): cloudpuff((x + .1 + .3 * i, y, S.h(x + .9, y) + 1.35 + .62 * i), .55 + .16 * i, i, c, 8, .7, .25)
    for i in range(22): a = i * 2.4; ball((x + .3 * math.cos(a) * (1 + i * .05), y + .3 * math.sin(a), S.h(x + .9, y) + .7 + .1 * i), .035, lava, sub=1)
    dragon((-.35, -.55, S.h(-.35, -.55)), 1.0, .2); S.keep.append((-.35, -.6, .95))
    m = mat("#3a2b2b", .4, bump=.7, coat=.3, grain=.2)
    S.rim(lambda p, i: lathe(((.3, -.3), (.22, .5), (.08, 1.05), (.001, 1.3)), m, p, 6, (.2 * math.sin(i), .2 * math.cos(i), i), 1 + .35 * (i % 3), shade=0), [.35, .8, 1.35, 1.9, 2.45, 2.9, 3.35, 3.95, 4.95, 5.5])
    S.scatter(9, lambda p, r: pine(p, r.uniform(.7, 1.05), r.choice(("#a83a22", "#c8562a", "#7a2c24")), seed=r.randrange(9)), .2, 5, gap=.4)
    S.scatter(8, lambda p, r: crystal(p, r.uniform(.35, .6), "#ff8a1b", 5, r.randrange(9), .8), .1, 8); S.rocks("#4a3634", 40, .07, .3)
    S.grass(("#c2602c", "#8f3f26", "#dd8a3a"), 420); S.flowers(("#ffb02e", "#ff5a3d"), 40)


def d_cloud(S):
    for i in range(26): a = TAU * i / 26; r = S.L.R(a); cloudpuff((r * .97 * math.cos(a), r * .97 * math.sin(a), -.62 - .2 * (i % 3)), 1.05 + .3 * (i % 2), i, "#ffffff", 9, .8)
    for i in range(20): a = TAU * i / 20 + .2; cloudpuff((3.5 * math.cos(a), 2.7 * math.sin(a), -1.45 - .25 * (i % 3)), 1.3, i + 9, ("#eaf3ff", "#ffeaf6")[i % 2], 9, .9)
    for i in range(9): a = TAU * i / 9; cloudpuff((1.6 * math.cos(a), 1.2 * math.sin(a), -2.3 - .2 * (i % 2)), 1.3, i + 30, "#dfeaff", 9, .9)
    S.L.water("#8fe6ff", "#4aa8ea", .05); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .42, 2.9); S.keep.append((-1, -2.4, .45))
    x, y, z = S.at("hero")                                       # a grand blossom tree + swing
    with at(x, y, z, s=1.9): tree((0, 0, 0), 1, "#ffb3dc", "#8a6248", 2, True)
    for i in range(12): a = i * .52; flower((x + 1.15 * math.cos(a), y + 1.0 * math.sin(a), S.h(x + 1.15 * math.cos(a), y + math.sin(a))), ("#ffffff", "#ffd94a", "#ff8ac2")[i % 3], 1.5, seed=i)
    S.scatter(9, lambda p, r: tree(p, r.uniform(.7, 1), r.choice(("#8fdc6a", "#ffc1e3", "#fff3b0", "#b9ecff")), "#8a6248", r.randrange(9), True), .22, 5, gap=.5, edge=.82)
    S.scatter(5, lambda p, r: animal(p, r.uniform(.8, 1.1), r.uniform(-.8, .8), "bunny"), .2, 9, gap=.3, where=lambda x, y: y < .2)
    S.grass(("#8fdc5a", "#6cc64a", "#b6ec7a"), 1100); S.flowers(("#ffffff", "#ff9ccf", "#ffd94a", "#b79bff"), 120)


def d_atoll(S):
    S.L.water("#74f7ec", "#1f6fd8", .28); x, y, z = S.at("hero"); S.keep.append((-.3, -.9, .2))
    prism(star_poly(5, 1, .5), .42, mat("#ffe056", .3, emit=1.1, coat=.5), (x, y, z + 1.0), (-.25, .2, .2), 1.05, .1)   # fallen star
    for i in range(12): a = i * 2.4; ball((x + 1.2 * math.cos(a) * (.6 + .05 * i), y + .8 * math.sin(a), z + .12 * i), .045, mat("#fff3a0", emit=6), sub=1)
    S.rim(lambda p, i: palm(p, 1.0 + .2 * (i % 3), ("#2fa07a", "#3fb56a")[i % 2], .35, i), [.25, .95, 1.5, 2.15, 2.75, 3.3, 3.85, 4.5, 5.3, 5.85], .8)
    S.scatter(14, lambda p, r: prism(star_poly(5, .2, .5), .06, mat(r.choice(("#ffe56b", "#ff8fb0", "#8fe3ff")), .5, emit=.8), (p[0], p[1], p[2] + .03), (math.pi / 2, 0, r.random() * 6), bevel=.02), .08, 5, gap=.15)
    S.scatter(9, lambda p, r: lantern(p, .9, "#ffe38a"), .1, 8, gap=.3); boat((-.45, -.85, S.L.pools[0][4] + .1), .95, "#3d5bd0", .4)
    for i, (a, b) in enumerate(((.7, -.35), (-1.3, -.35), (.9, -1.1), (-.9, -1.35))): ball((a, b, S.L.pools[0][4] + .04), .1, mat("#fff2a0", emit=4), (1, 1, .6), 2)
    S.grass(("#5fb87a", "#8fcf7a"), 240, .9); S.rocks("#9a8fb0", 16); S.scatter(14, lambda p, r: lathe(((.01, 0), (.07, .02), (.09, .06), (.02, .1)), mat(r.choice(("#ffd9c9", "#fff3e0", "#e6c9ff")), .3, coat=.6), p, 14, ribs=7, rib=.2), .05, 12)


def d_jungle(S):
    S.L.water("#57e6c8", "#0f7a86"); x, y, z = S.at("hero"); S.keep += [(-1.1, -2.4, .45), (-1.3, .3, .35)]
    S.L.fall([(-1.75, 1.15), (-1.42, .55), (-1.3, .1), (-1.1, -.3)], .55, .01, "#c9fff2", .2, .01); S.L.fall([(-1.0, -1.2), (-1.05, -2.2), (-1.15, -3.4)], .5, 3.2, "#bdf7ee")
    for i, (a, b) in enumerate(((x - .5, y + .3), (x + .25, y + .5), (x - .9, y - .4))): palm((a, b, S.h(a, b)), 1.15, "#2fa84c", .3, i + 3)
    S.rim(lambda p, i: (palm if i % 2 else lambda q, s, c, *_: tree(q, s * 1.05, "#2c9440", seed=i))(p, 1.05 + .2 * (i % 3), "#35b04c", .35, i), [.25, .7, 1.2, 1.6, 2.0, 2.8, 3.3, 3.7, 4.3, 5.1, 5.7], .83)
    S.scatter(34, lambda p, r: bigleaf(p, r.uniform(.5, 1), r.choice(("#2f9e4d", "#54bb45", "#1f8552")), 7, r.random() * 6), .1, 5); S.scatter(34, lambda p, r: fern(p, r.uniform(.7, 1.2), r.choice(("#58b84a", "#86cc4a")), r.random() * 6), .05, 6)
    for i, (a, b, zz) in enumerate(((-1.95, -.2, .9), (1.9, -1.1, .55), (-3.9, .2, .5))): q = S.h(a, b); tube([(a, b, q - .1), (a + .1, b, q + zz)], .06, mat("#6d4528", .9, bump=.6)); animal((a + .1, b, q + zz), 1.25, .3, "parrot")
    S.scatter(18, lambda p, r: flower(p, r.choice(("#ff3d7a", "#ff8a1f", "#ffd21f")), 2.1, seed=r.random() * 6), .05, 9)
    S.hang(vines("#3fa04a"), 20); S.grass(("#3fae3f", "#2c8f3c", "#7acb45"), 1000, 1.15); S.rocks("#6f7a5e", 20, .1, .3)


def d_frost(S):
    S.L.water("#c4f3ff", "#58b4e6", .08); x, y, z = S.at("hero")
    for i, (a, b, s) in enumerate(((0, 0, 2.1), (-.85, -.2, 1.45), (.85, .15, 1.5), (-.4, .75, 1.6), (.35, -.65, .95))): crystal((x + a, y + b, S.h(x + a, y + b)), s, ("#b6ecff", "#8fd4ff", "#d2f6ff")[i % 3], 5, i, .3, 1.5)
    S.rim(lambda p, i: pine(p, 1.05 + .25 * (i % 3), ("#3d8a78", "#2f7468")[i % 2], "#ffffff", i), [.3, .75, 1.25, 1.75, 2.25, 2.8, 3.3, 3.8, 4.35, 5.1, 5.7]); S.scatter(7, lambda p, r: pine(p, r.uniform(.6, .9), "#3d8a78", "#ffffff", r.randrange(9)), .2, 5, gap=.4)
    for i, (a, b) in enumerate(((-1.6, -.75), (-1.15, -1.15), (-.1, -.95), (1.8, -1.0))): animal((a, b, max(S.h(a, b), -.05)), 1.15 - .2 * (i % 2), .3 - .2 * i, "penguin"); S.keep.append((a, b, .25))
    with at(-1.0, -2.75, S.h(-1.0, -2.75), s=.95):                # snowman
        w = mat("#ffffff", .7, sss=.3)
        for q, r in ((.2, .27), (.55, .2), (.83, .15)): ball((0, 0, q), r, w)
        cyl((0, -.13, .84), .035, .2, mat("#ff8a2b"), .004, 8, (math.pi / 2, 0, 0)); torus((0, 0, .7), .15, .045, mat("#e8344f", .8)); cyl((0, 0, .94), .17, .02, mat("#2a3550")); cyl((0, 0, .95), .11, .17, mat("#2a3550"))
        for q in (-.05, .05): ball((q, -.135, .88), .02, mat("#16161e"), sub=1)
    S.keep.append((-1, -2.75, .4)); ic = mat("#c9f0ff", .08, coat=1, emit=.2)
    S.hang(lambda p, a, i: cyl((p[0] * .99, p[1] * .99, p[2] - .05), .08, .55 + .6 * abs(math.sin(i * 1.7)), ic, .004, 8, (math.pi, 0, 0)), 44, (math.pi * .97, TAU * 1.02))
    sn = mat("#ffffff", .8, sss=.3); S.scatter(34, lambda p, r: ball(p, r.uniform(.12, .32), sn, (1.3, 1, .4)), .05, 7); S.rocks("#8fa9c4", 12)


def d_sands(S):
    S.L.water("#5ff0e0", "#0f8fb0"); x, y, z = S.at("hero"); rk = mat("#d9814a", .9, bump=.8, grain=.25)
    for k, r in ((0, .55), (1, .5)):                              # stone arch
        for i in range(6): rock((x + (-1.05 if k == 0 else 1.0), y, z + i * .36), r * (1 - .03 * i), rk, i + k, (1, .9, .62), i, rough=.25)
    for i in range(9): a = math.pi * i / 8; rock((x + 1.05 * math.cos(a), y, z + 1.95 + .55 * math.sin(a)), .5, rk, i, (1, .85, .7), i, rough=.25)
    S.scatter(13, lambda p, r: cactus(p, r.uniform(.6, 1.15), r.randrange(9)), .15, 5, gap=.4)
    for i, a in enumerate((2.5, 3.2, 3.9, 5.2, .4)): q = (S.L.pools[0][0] + 1.35 * math.cos(a), S.L.pools[0][1] + 1.0 * math.sin(a)); palm((*q, S.h(*q)), .95, "#4fae4a", .35, i); S.keep.append((*q, .3))
    S.rim(lambda p, i: rock(p, .32 + .14 * (i % 3), rk, i, (1, .9, 1.1), i), [.3, .9, 1.5, 2.1, 2.8, 3.4, 4.3, 5.2, 5.8]); S.rim(lambda p, i: palm(p, 1.1, "#5fae3f", .4, i), [1.15, 1.85, 5.5], .8)
    S.scatter(26, lambda p, r: blade_tuft(p, mat("#b9a648", .8, var=.2), 1.3, r.randrange(6)), .05, 8); S.rocks("#c98a56", 26); cyl((1.95, -3.0, S.h(1.95, -3.0)), .1, .22, mat("#c8643a", .7), .14) if S.L.rho(1.95, -3.0) < .9 else None
    S.grass(("#a8b04a", "#c9b65a"), 90, .8)


def d_mushroom(S):
    S.L.water("#9a7bff", "#3a1f9a", .5); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .4, 2.9, "#b79bff", .5); S.keep.append((-1, -2.4, .45)); x, y, z = S.at("hero")
    mushroom((x, y, z), 2.9, "#e8354a", 1, lean=.05); mushroom((x - 1.15, y - .35, S.h(x - 1.15, y - .35)), 1.5, "#ff7a3d", 2); mushroom((x + 1.05, y - .55, S.h(x + 1.05, y - .55)), 1.25, "#b04fe8", 3)
    S.rim(lambda p, i: mushroom(p, 1.1 + .55 * (i % 3), ("#3fc4e8", "#e8354a", "#b04fe8", "#ff9f3d", "#ff6fb5")[i % 5], i, emit=.12), [.3, .85, 1.4, 1.95, 2.6, 3.2, 3.75, 4.4, 5.1, 5.7])
    S.scatter(38, lambda p, r: mushroom(p, r.uniform(.22, .55), r.choice(("#45e0e8", "#ff6fb5", "#ffb03d", "#9a7bff")), r.randrange(30), emit=.7), .06, 5)
    S.scatter(26, lambda p, r: fern(p, r.uniform(.8, 1.3), r.choice(("#5f8fe0", "#4fc0a0")), r.random() * 6), .05, 6); ff = mat("#eaff7a", emit=9)
    rnd = random.Random(8); [ball((rnd.uniform(-4.5, 4.5), rnd.uniform(-3, 2.5), rnd.uniform(.6, 2.8)), .038, ff, sub=1) for _ in range(46)]
    S.grass(("#5a4fc0", "#7a5fe0", "#4f8fc8"), 1000); S.hang(vines("#7a5fe0"), 14); S.rocks("#6a5a9a", 14)


def d_coral(S):
    S.L.water("#6ff3ea", "#1a86cf", .08); x, y, z = S.at("hero"); sh = mat("#ffb9cf", .25, coat=.9, grain=.12)   # giant clam + pearl
    for k, tl in ((1, -.95), (-1, .12)):
        with at(x, y + .35, z + .35, tilt=(tl, 0)):
            def half(bm, k=k):
                rows = []
                for i in range(13):
                    t = i / 12; row = []
                    for j in range(41):
                        a = math.pi * (1 + j / 40); rr = 1.35 * t * (1 + .07 * abs(math.cos(j * math.pi / 5)) * t); bulge = .42 * math.sin(t * math.pi * .55) * (1 if k > 0 else -1) * (1 + .14 * math.cos(j * math.pi / 2.5)) * (1.3 - t); row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), bulge)))
                    rows.append(row)
                for A, B in zip(rows[1:], rows[2:]):
                    for j in range(40): bm.faces.new([A[j], A[j + 1], B[j + 1], B[j]])
            put(mesh(None, half, 60), sh)
    ball((x, y - .25, z + .55), .36, mat("#fff8f2", .08, coat=1, emit=.45, sss=.3))
    S.rim(lambda p, i: coral(p, 1.35 + .3 * (i % 3), ("#ff5f7a", "#ff9a3d", "#c05ff0", "#ffcf3d", "#ff7fc0")[i % 5], i, i % 3), [.3, .7, 1.1, 1.5, 1.95, 2.45, 2.9, 3.35, 3.85, 4.35, 5.05, 5.6])
    S.scatter(34, lambda p, r: coral(p, r.uniform(.45, .95), r.choice(("#ff5f7a", "#ff9a3d", "#c05ff0", "#ffcf3d", "#40d0c0")), r.randrange(50), r.randrange(3)), .1, 5, gap=.2)
    S.scatter(70, lambda p, r: blade_tuft(p, mat(r.choice(("#2fb58a", "#4fd09a")), .6, var=.2), 1.8, r.randrange(6), 7, .32, .035, .1), .05, 6)
    S.scatter(16, lambda p, r: prism(star_poly(5, .17, .5), .06, mat(r.choice(("#ff7a4d", "#ff4f7f", "#ffd24a")), .7), (p[0], p[1], p[2] + .03), (math.pi / 2, 0, r.random() * 6), bevel=.02), .05, 8)
    for i, (a, b, zz) in enumerate(((-1.5, -1.9, 1.35), (-.9, -2.3, 1.75), (-4.3, -.4, 1.9), (1.9, .0, 2.9), (4.2, 1.3, 2.3))): animal((a, b, zz), 1.3, .3 * i, "fish")
    bb = mat("#dff9ff", .03, alpha=.4, coat=1); rnd = random.Random(8); [ball((rnd.uniform(-4.8, 4.8), rnd.uniform(-3, 2), rnd.uniform(.5, 3.6)), rnd.uniform(.03, .1), bb, sub=2) for _ in range(40)]
    S.hang(lambda p, a, i: coral((p[0] * .97, p[1] * .97, p[2] - .55), .7, ("#ff5f7a", "#c05ff0", "#ffcf3d")[i % 3], i, 2), 16); S.rocks("#b58f9a", 14)


def d_thunder(S):
    x, y, z = S.at("hero"); m = mat("#5b6584", .8, bump=.6, grain=.2, var=.05); m2 = mat("#8b96b8", .8, bump=.5)
    def col(a, b, H, r=.27): q = S.h(a, b); cyl((a, b, q - .5), r, H + .5, m, seg=6, shade=20, rot=(0, 0, .3)); cyl((a, b, q + H), r * .95, .04, m2, seg=6, rot=(0, 0, .3), shade=20)
    for i in range(-4, 5):                                       # basalt columns
        for j in range(-3, 4):
            a = x + i * .47 + (.235 if j % 2 else 0); b = y + j * .41; d = math.hypot(a - x, (b - y) * 1.1)
            if d < 1.75 and S.L.rho(a, b) < .96: col(a, b, max(.15, 2.5 - 1.35 * d + .35 * math.sin(i * 3 + j * 5)))
    for i, (a, b, s, c) in enumerate(((x, y, 1.25, "#6a7398"), (x - .8, y + .2, 1.0, "#545d80"), (x + .9, y + .1, 1.05, "#7f89b0"), (x + .1, y + .5, 1.3, "#4b5374"))): cloudpuff((a, b, z + 4.05 + .2 * (i % 2)), s, i, c, 10, .75, .05)
    bolt = [(.1, 1.3), (.42, 1.3), (.2, .78), (.44, .78), (-.12, 0), (.05, .58), (-.18, .58)]; bm_ = mat("#ffe94a", .4, emit=6)
    for a, b, zz, s, r in ((x + .55, y - .5, z + 2.35, 1.0, .1), (x - .75, y - .4, z + 2.3, 1.05, -.15), (x + 1.3, y - .2, z + 2.5, .8, .2)): prism(bolt, .07, bm_, (a, b, zz), (0, r, 0), s)
    S.L.water("#6fb4ff", "#2b3f9a", .2); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .42, 3.0, "#a9ccff", .25); S.keep.append((-1, -2.4, .45))
    S.rim(lambda p, i: [col(p[0] + dx, p[1] + dy, H * (1 + .5 * (i % 3)), .22) for dx, dy, H in ((0, 0, .8), (.38, .06, .45), (-.2, .32, .55))], [.35, 1.1, 1.75, 3.3, 4.0, 5.2, 5.75], .82, .45)
    S.scatter(12, lambda p, r: crystal(p, r.uniform(.4, .8), r.choice(("#ffe94a", "#8fc4ff")), 5, r.randrange(20), 1.8), .1, 5, gap=.2); S.scatter(9, lambda p, r: pine(p, r.uniform(.8, 1.15), r.choice(("#3d6a78", "#4a5f8f")), seed=r.randrange(9)), .2, 6, gap=.4)
    S.grass(("#5f8f8a", "#7aa39a", "#4a7088"), 850); S.flowers(("#ffe94a", "#b9a4ff"), 60); S.rocks("#6a7492", 26, .08, .28)


RB = ("#ff5364", "#ff9a3c", "#ffdf3f", "#55d468", "#3fb6ff", "#6d72ff", "#c76bff")


def d_rainbow(S):
    S.L.water("#7af0ff", "#3a8cf0", .1); S.keep.append((-1, -2.4, .7)); x, y, z = S.at("hero")
    for i, c in enumerate(RB): o = (i - 3) * .135; S.L.fall([(-.95 + o, -1.1), (-1.0 + o, -2.2), (-1.08 + o, -3.45)], .145, 2.9, c, .45)
    for i, c in enumerate(RB):                                   # rainbow arch growing out of the hill
        r = 1.65 - i * .145; tube([(x + r * math.cos(a), y, z - .2 + r * 1.15 * math.sin(a)) for a in [math.pi * k / 14 for k in range(15)]], .078, mat(c, .25, coat=.8, emit=.18), res=4)
    for s in (-1, 1): cloudpuff((x + s * 1.2, y - .15, z + .1), .7, 3 + s)
    S.rim(lambda p, i: tree(p, 1.0 + .2 * (i % 3), RB[i % 7], "#8a5a3c", i, True), [.2, .6, 1.0, 1.4, 1.85, 2.3, 2.75, 3.15, 3.55, 3.95, 4.4, 5.1, 5.55, 5.95], .83)
    S.scatter(12, lambda p, r: tree(p, r.uniform(.55, .8), r.choice(RB), "#8a5a3c", r.randrange(9), True), .2, 5, gap=.4); S.scatter(3, lambda p, r: animal(p, 1, r.uniform(-.5, .5), "bunny"), .2, 9, gap=.3)
    S.grass(("#63d66a", "#8fe86a", "#3fc27a"), 1000); S.flowers(RB, 190, 1.1)


def d_blossom(S):
    S.L.water("#7fe0d0", "#2a7f8f"); x, y, z = S.at("hero"); red = mat("#d8392b", .5, coat=.3)
    with at(x, y + .45, z, s=2.1): tree((0, 0, 0), 1, "#ff9fca", "#5b3a30", 1, True)
    with at(x + .45, y - 1.05, S.h(x + .45, y - 1.05), rot=.15, s=1.15):                # torii gate
        for q in (-.55, .55): cyl((q, 0, -.1), .075, 1.25, red, .065); cyl((q, 0, -.1), .1, .2, mat("#2c2530"))
        box((0, 0, .88), (1.35, .09, .1), red); tube([(-.9, 0, 1.25), (-.4, 0, 1.15), (.4, 0, 1.15), (.9, 0, 1.25)], .075, red); tube([(-.95, 0, 1.36), (-.4, 0, 1.25), (.4, 0, 1.25), (.95, 0, 1.36)], .06, mat("#2c2530")); box((0, 0, .95), (.14, .07, .2), mat("#ffcf4a", .3, metal=.8))
    pet = [mat(c, .7, sss=.1) for c in ("#ffb7d8", "#ff94c2", "#ffd9ea")]
    S.rim(lambda p, i: tree(p, 1.1 + .25 * (i % 3), ("#ffa6cf", "#ff8abf", "#ffc9e2")[i % 3], "#5b3a30", i, True), [.25, .75, 1.25, 1.75, 2.3, 2.85, 3.35, 3.85, 4.4, 5.15, 5.7], .82)
    S.scatter(420, lambda p, r: ball((p[0], p[1], p[2] + .015), .035, r.choice(pet), (1, .7, .2), 1, (0, 0, r.random() * 6)), .0, 5, plots=False)
    rnd = random.Random(3); [ball((rnd.uniform(-5, 5), rnd.uniform(-3.4, 2), rnd.uniform(-1, 3)), .035, rnd.choice(pet), (1, .7, .2), 1, (rnd.random() * 3, rnd.random() * 3, 0)) for _ in range(70)]
    P = S.L.pools[0]
    for i in range(7): a = i * 2.4; q = (P[0] + .8 * math.cos(a) * (.4 + .07 * i), P[1] + .5 * math.sin(a), P[4] + .015); cyl(q, .13, .015, mat("#4fa85a", .5)); flower((q[0], q[1], q[2]), "#ff9fd0", 1.1, h=.04) if i % 2 else None
    for i in range(3): ball((P[0] - .3 + .35 * i, P[1] - .1 + .15 * (i % 2), P[4] + .01), .075, mat(("#ff6a2b", "#ffffff", "#ff3d3d")[i], .2, coat=1), (1.9, .7, .4), 2, (0, 0, i))
    S.scatter(5, lambda p, r: lantern(p, 1.05, "#ffd88a", "#9a958c"), .12, 8, gap=.3)
    bam = mat("#7fb84a", .5, var=.15); [cyl((-4.05 + .17 * (i % 4), .15 + .2 * (i // 4), S.h(-4.0, .3) - .1), .035, 1.5 + .25 * (i % 3), bam, seg=8) for i in range(10)]
    S.grass(("#86c85a", "#6ab356", "#a9d877"), 850); S.rocks("#9b9a94", 22, .1, .28); S.flowers(("#ffffff", "#c79bff"), 50)


def d_dino(S):
    S.L.water("#63d8c8", "#1b7f92"); x, y, z = S.at("hero"); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .45, 3.0); S.keep.append((-1, -2.4, .45))
    dino((x - .25, y + .1, z), 1.15, -.35); dino((-1.75, -.25, S.h(-1.75, -.25)), .36, -.7, "#8fd06a"); S.keep.append((-1.75, -.25, .5))
    with at(1.95, -.35, S.h(1.95, -.35), s=.95):                 # nest of eggs
        torus((0, 0, .05), .36, .1, mat("#a67c48", 1, bump=1)); [ball((.15 * math.cos(a), .15 * math.sin(a), .2), .14, mat(c, .4, grain=.15), (1, 1, 1.35)) for a, c in ((0, "#fff0d0"), (2.1, "#bfe8ff"), (4.2, "#ffd0e0"))]
    S.keep.append((1.95, -.35, .5))
    S.rim(lambda p, i: palm(p, 1.15 + .25 * (i % 3), ("#4fae3c", "#2f9a50")[i % 2], .25, i, False, "#7a5a3a"), [.2, .65, 1.15, 1.6, 2.0, 2.9, 3.4, 3.85, 4.4, 5.2, 5.75], .84)
    S.scatter(46, lambda p, r: fern(p, r.uniform(.9, 1.7), r.choice(("#58b84a", "#3f9a45", "#93cc4a")), r.random() * 6), .05, 5); S.scatter(10, lambda p, r: bigleaf(p, r.uniform(.7, 1.1), "#3f9f46", 7, r.random() * 6), .1, 6)
    bone = mat("#f6ecd6", .7)
    with at(-3.75, -.55, S.h(-3.75, -.55), .5, .9): [tube([(i * .2, -.25, 0), (i * .2, -.3, .35), (i * .2, 0, .5), (i * .2, .3, .35), (i * .2, .25, 0)], .028, bone) for i in range(5)]; tube([(-.2, 0, .5), (1.05, 0, .46)], .04, bone)
    S.rocks("#a8875e", 34, .1, .32); S.grass(("#7fb53f", "#5d9c3a", "#a8c84a"), 950, 1.15); S.flowers(("#ff7a3d", "#ffd23f"), 45, 1.4); S.hang(vines("#5d9c3a"), 16)


def d_pirate(S):
    S.L.water("#62efe6", "#1487c4"); x, y, z = S.at("hero"); w = mat("#8a5a34", .85, bump=.8, grain=.25); dk = mat("#5d3a22", .85, bump=.8)
    with at(x - .05, y - .1, z + .35, .25, 1.35, (.1, -.14)):      # shipwreck
        def hull(bm):
            rows = []
            for i in range(17):
                t = i / 16; u = t * 2 - 1; W = .55 * (1 - abs(u) ** 2.6 * (1 if u > 0 else .35)); H = .62 + .42 * u * u; rows.append([bm.verts.new((u * 1.35, W * math.sin(a) * (1 if abs(a) < 1.5 else 1), H - (H + .28) * math.cos(a) ** .6 if abs(a) < 1.57 else H)) for a in [(-1 + 2 * j / 12) * 1.57 for j in range(13)]])
            for A, B in zip(rows, rows[1:]):
                for j in range(12): bm.faces.new([A[j], A[j + 1], B[j + 1], B[j]])
        put(mesh(None, hull, 60), w); box((0, 0, .5), (2.2, .86, .05), dk); box((-1.05, 0, .55), (.55, .82, .4), w); [window((-1.15 + .2 * i, -.41, .78), .06) for i in range(2)]
        for zz in (.25, .45): tube([(u * 1.37, -.56 * (1 - abs(u) ** 2.6 * (1 if u > 0 else .35)) , zz + .3 * u * u) for u in [-.95 + .19 * i for i in range(11)]], .025, mat("#d9a441", .4, metal=.6))
        for q, H in ((-.35, 2.0), (.5, 1.75)): cyl((q, 0, .4), .05, H, dk, .035); tube([(q, -.6, H * .95), (q, .6, H * .95)], .03, dk)
        for q, a, H in ((-.35, 0, 1.85), (.5, 0, 1.6)):
            with at(q, 0, 0, .12): prism([(-.55, H), (.55, H), (.5, H - .5), (.28, H - .78), (.1, H - .62), (-.15, H - .85), (-.5, H - .7)], .02, mat("#f2e6cc", .9), bevel=0)
        with at(-.35, 0, 2.35): prism([(0, .32), (.55, .3), (.48, .17), (.55, .02), (0, .0)], .02, mat("#222028", .8), bevel=0); ball((.25, -.02, .17), .075, mat("#ffffff"), (1, .3, 1), 2)
        tube([(1.25, 0, .95), (1.95, 0, 1.3)], .04, dk)
    chest((-1.1, -2.75, S.h(-1.1, -2.75)), 1.1, .25); S.keep.append((-1.1, -2.75, .5))
    S.rim(lambda p, i: palm(p, 1.15 + .25 * (i % 3), ("#3fae4a", "#58b845")[i % 2], .4, i), [.25, .8, 1.3, 1.9, 2.8, 3.3, 3.8, 5.15, 5.7], .82); S.scatter(5, lambda p, r: palm(p, r.uniform(.8, 1.1), "#3fae4a", .35, r.randrange(9)), .2, 5, gap=.4)
    for i, (a, b) in enumerate(((1.95, -.3), (2.1, .0), (-4.1, -.5))): cyl((a, b, S.h(a, b) - .03), .15, .4, w, .15); [torus((a, b, S.h(a, b) + q), .155, .016, mat("#4a4a52", .4, metal=.8), seg=20) for q in (.08, .28)]; S.keep.append((a, b, .2))
    S.scatter(12, lambda p, r: prism(star_poly(5, .15, .5), .05, mat(r.choice(("#ff7a4d", "#ffb04a")), .7), (p[0], p[1], p[2] + .03), (math.pi / 2, 0, r.random() * 6), bevel=.02), .05, 8); S.scatter(22, lambda p, r: cyl((p[0], p[1], p[2]), .05, .014, mat("#ffc83d", .25, metal=1), seg=14, rot=(.2, .2, 0)), .03, 11)
    boat((.05, -.45, S.L.pools[0][4] + .1), .8, "#d83b3b", .6); S.grass(("#7cc24f", "#a5cf5a"), 380); S.rocks("#a89478", 24, .1, .32)


def d_clock(S):
    S.L.water("#7fe8d8", "#2a7f8a"); x, y, z = S.at("hero"); br = mat("#d99a3c", .28, metal=1); cu = mat("#c4693a", .3, metal=1); st = mat("#9aa0a8", .3, metal=1)
    gear((x, y, z + 1.35), 1.35, br, (0, 0, .15), 16, .26, cu); gear((x + 1.45, y - .25, z + .62), .68, cu, (0, 0, .15), 11, .22, br); gear((x - 1.2, y - .3, z + .5), .6, st, (0, 0, .1), 10, .2, br); gear((x + .95, y + .2, z + 2.25), .5, st, (0, 0, .15), 9, .2, br)
    S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .4, 2.9, "#b6f2ea"); S.keep.append((-1, -2.4, .45))
    S.rim(lambda p, i: (tree(p, 1.1, ("#c98a3a", "#8fa84a", "#b8643a")[i % 3], "#6a4a34", i) if i % 2 else gear((p[0], p[1], p[2] + .3), .4 + .12 * (i % 3), (br, cu, st)[i % 3], (0, 0, i * .7), 10, .14)), [.25, .7, 1.2, 1.7, 2.2, 2.8, 3.3, 3.8, 4.35, 5.15, 5.7])
    for i, (a, b, H) in enumerate(((-1.75, -.3, 1.0), (1.95, -.4, .75), (-4.0, .1, .9))):
        q = S.h(a, b); tube([(a, b, q - .1), (a, b, q + H * .6), (a + .05, b, q + H), (a + .35, b, q + H), (a + .4, b, q + H * .7)], .075, cu); torus((a, b, q + .1), .1, .03, br); [ball((a + .42 + .06 * k, b, q + H * .7 + .25 * k + .2), .08 + .035 * k, mat("#ffffff", 1, alpha=.5, emit=.1), sub=2) for k in range(3)]; S.keep.append((a, b, .3))
    S.hang(lambda p, a, i: gear((p[0] * .93, p[1] * .93, p[2] - 1.0 - .25 * (i % 3)), .38 + .1 * (i % 3), (br, cu, st)[i % 3], (0, 0, a + math.pi / 2), 10, .2), 11)
    S.scatter(8, lambda p, r: tree(p, r.uniform(.65, .9), r.choice(("#c98a3a", "#8fa84a", "#a8b85a")), "#6a4a34", r.randrange(9)), .2, 5, gap=.45); S.scatter(9, lambda p, r: lantern(p, 1, "#ffcf6a", "#8a5a34"), .1, 8, gap=.3)
    S.scatter(30, lambda p, r: gear((p[0], p[1], p[2] + .03), r.uniform(.08, .16), r.choice((br, cu, st)), (math.pi / 2, 0, 0), 9, .1), .05, 9); S.grass(("#a8a84a", "#7f9a45", "#c4a850"), 800); S.rocks("#8f7a64", 20); S.flowers(("#ff9a3d", "#ffe08a"), 50)


def d_autumn(S):
    S.L.water("#6fc8d8", "#25607a"); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .45, 3.0); S.keep.append((-1, -2.4, .45)); x, y, z = S.at("hero"); cols = ("#e8622a", "#f29a2e", "#d63a2a", "#f7c43a")
    with at(x, y + .2, z, s=2.2): tree((0, 0, 0), 1, "#f0782a", "#5b3a28", 3)
    def pumpkin(p, s, c="#f58220", face=False):
        with at(*p, s=s):
            lathe(((.05, -.05), (.28, -.02), (.38, .16), (.3, .36), (.1, .4), (.03, .36), (0, .36)), mat(c, .45, coat=.3, grain=.1), seg=60, ribs=10, rib=.13); tube([(0, 0, .34), (.02, 0, .46), (.1, 0, .52)], .035, mat("#5f7a35"))
            if face: [prism([(-.06, 0), (.06, 0), (0, .09)], .05, mat("#ffe27a", emit=6), (q, -.34, .2), bevel=0) for q in (-.11, .11)]; prism([(-.16, .03), (-.05, .0), (.05, .0), (.16, .03), (.08, -.06), (-.08, -.06)], .05, mat("#ffe27a", emit=6), (0, -.35, .11), bevel=0)
    for i, (a, b, s) in enumerate(((x - .9, y - 1.0, 1.3), (x + .15, y - 1.15, 1.0), (x + .8, y - .95, .8))): pumpkin((a, b, S.h(a, b)), s, face=i < 2)
    S.rim(lambda p, i: tree(p, 1.1 + .25 * (i % 3), cols[i % 4], "#5b3a28", i), [.2, .65, 1.1, 1.55, 2.0, 2.5, 2.95, 3.4, 3.85, 4.4, 5.15, 5.7], .83); S.scatter(6, lambda p, r: tree(p, r.uniform(.65, .95), r.choice(cols), "#5b3a28", r.randrange(9)), .2, 5, gap=.45)
    S.scatter(20, lambda p, r: pumpkin(p, r.uniform(.35, .75), r.choice(("#f58220", "#ffb03a", "#f2e2c0"))), .12, 6, gap=.2); lf = [mat(c, .7, var=.1) for c in cols]
    S.scatter(520, lambda p, r: ball((p[0], p[1], p[2] + .02), .05, r.choice(lf), (1, .7, .15), 1, (r.random(), r.random(), r.random() * 6)), 0, 7, plots=False); S.scatter(14, lambda p, r: mushroom(p, r.uniform(.25, .42), "#c8402a", r.randrange(20)), .06, 9)
    rnd = random.Random(3); [ball((rnd.uniform(-5, 5), rnd.uniform(-3.4, 2), rnd.uniform(-1, 3)), .045, rnd.choice(lf), (1, .7, .15), 1, (rnd.random() * 3, rnd.random() * 3, 0)) for _ in range(50)]
    S.grass(("#b8a53a", "#94953a", "#d0a040"), 850); S.rocks("#8f8272", 22, .1, .26)


def d_moon(S):
    x, y, z = S.at("hero"); g = mat("#dfe3f2", .9, bump=.5)
    lathe(((.95, 0), (.95, 0), (.9, .45), (.67, .67), (.45, .9), (0, .95), ), mat("#e8894a", .6, grain=.3), (x, y, z + 1.35), 48); lathe(((0, -.95), (.45, -.9), (.67, -.67), (.9, -.45), (.95, 0)), mat("#e8894a", .6, grain=.3), (x, y, z + 1.35), 48)
    for zz, c in ((.3, "#ffd9a0"), (-.05, "#c8603a"), (-.4, "#ffc07a"), (.6, "#d9713f")): q = math.sqrt(.95 ** 2 - zz * zz); torus((x, y, z + 1.35 + zz), q - .03, .06, mat(c, .6), seg=48)
    for R, c in ((1.35, "#ffe2b0"), (1.52, "#b88fff"), (1.68, "#8fd8ff")): torus((x, y, z + 1.35), R, .06, mat(c, .3, emit=.5), (.38, .28, 0), (1, 1, .3), 72)     # ringed mini planet
    cyl((x, y, z - .1), .3, .5, mat("#8d93a5", .4, metal=.7), .12)
    gl = ("#5ff0ff", "#c77bff", "#ff7fd0"); S.rim(lambda p, i: rock(p, .35 + .16 * (i % 3), g, i, (1, 1, .9), i), [.4, 1.1, 1.8, 2.6, 3.3, 3.9, 5.1, 5.8])
    S.scatter(15, lambda p, r: crystal(p, r.uniform(.45, .9), r.choice(gl), 5, r.randrange(20), 1.5), .12, 5, gap=.25)
    def plant(p, r):
        c = r.choice(gl); H = r.uniform(.45, .9); tube([p, (p[0] + .05, p[1], p[2] + H * .5), (p[0] + .16, p[1], p[2] + H)], .025, mat("#5a6ac0")); ball((p[0] + .17, p[1], p[2] + H + .06), .1, mat(c, .2, emit=2.2), sub=3); torus((p[0] + .17, p[1], p[2] + H + .06), .15, .012, mat(c, emit=1.5), (.4, .3, 0), seg=20)
    S.scatter(26, plant, .1, 6, gap=.15)
    with at(-1.0, -1.35, S.h(-1.0, -1.35), .5, .95):               # rover
        w = mat("#f4f6ff", .3, coat=.6); box((0, 0, .18), (.75, .42, .2), w, bevel=.05); box((.1, 0, .38), (.3, .3, .16), mat("#5ff0ff", .1, emit=.8)); [torus((a, b, .13), .1, .05, mat("#3a4056", .8), (math.pi / 2, 0, 0), seg=18) for a in (-.28, 0, .28) for b in (-.26, .26)]; tube([(-.3, 0, .36), (-.3, 0, .75)], .018, w); ball((-.3, 0, .8), .06, mat("#ff5f7a", emit=4), sub=2)
    S.keep.append((-1.0, -1.35, .5)); flag((1.95, -.35, S.h(1.95, -.35)), "#ff5f8f", 1.9); S.keep.append((1.95, -.35, .2)); S.rocks("#b9bfd8", 50, .05, .2)
    S.scatter(24, lambda p, r: ball((p[0], p[1], p[2] + .01), .05, mat("#8ff4ff", emit=3), (1, 1, .5), 1), .05, 12)


def d_lavender(S):
    S.L.water("#8fe0f0", "#3d7fc0"); S.L.fall([(-.95, -1.1), (-1.0, -2.2), (-1.1, -3.4)], .42, 2.9); S.keep.append((-1, -2.4, .45)); x, y, z = S.at("hero")
    with at(x, y + .15, z, .15, 1.25):                            # giant beehive + honey
        cyl((0, 0, -.1), .95, .3, mat("#8a5f3a", .9, bump=.7), .9)
        for i in range(8): r = (.78, .88, .92, .88, .78, .62, .42, .2)[i]; torus((0, 0, .3 + i * .235), r * .78, .17, mat(("#f7b52e", "#ffc94a")[i % 2], .55, grain=.12, sss=.15), seg=40)
        cyl((0, 0, .15), .7, 1.5, mat("#f0a820", .6), .45); cyl((0, -.6, .6), .2, .28, mat("#4a2c12", .9), rot=(math.pi / 2, 0, 0))
        for a, L in ((-.5, .5), (.25, .75), (.7, .4)): tube([(.84 * math.sin(a), -.84 * math.cos(a), .95), (.95 * math.sin(a), -.95 * math.cos(a), .95 - L * .5), (.93 * math.sin(a), -.93 * math.cos(a), .95 - L)], .07, mat("#ffab14", .05, coat=1, emit=.25), [.6, .9, 1.3])
    def lav(p, r):
        m = mat(r.choice(("#8f62e0", "#a77bf0", "#7450cc")), .7, var=.15); s = r.uniform(.8, 1.2)
        for i in range(6): a = i * 2.4; q = (p[0] + .07 * math.cos(a), p[1] + .07 * math.sin(a), p[2]); H = .3 * s; tube([q, (q[0] + .03 * math.cos(a), q[1] + .03 * math.sin(a), q[2] + H)], .009, mat("#6f9a4f"), res=1); ball((q[0] + .035 * math.cos(a), q[1] + .035 * math.sin(a), q[2] + H + .04), .035, m, (1, 1, 2.8), 1)
    for row in range(-9, 10):                                     # lavender rows
        for k in range(-26, 27):
            a, b = k * .2, row * .42 + .16 * math.sin(k * .25)
            if S.free(a, b, .08, .86) and S.L.slope(a, b) < .6: lav((a, b, S.h(a, b)), random.Random(row * 99 + k))
    for i in range(13): a = i * 2.4; animal((x + (.9 + .09 * i) * math.cos(a), y - .3 + .9 * math.sin(a), z + .7 + .14 * i), 1.05, a + 1.6, "bee")
    S.rim(lambda p, i: (tree(p, 1.1 + .2 * (i % 3), ("#7fb84a", "#b79bf0", "#5fa04a")[i % 3], seed=i, petals=i % 3 == 1)), [.25, .8, 1.35, 1.9, 2.5, 3.05, 3.55, 4.35, 5.2, 5.75], .87, .4)
    S.grass(("#8fc455", "#74b04c", "#b4d870"), 800); S.flowers(("#ffd94a", "#ffffff"), 40, 1.2); S.rocks("#b0a48c", 12)


def d_toy(S):
    x, y, z = S.at("hero"); S.L.water("#7fd8ff", "#2f7fe8"); S.keep.append((-1, -2.4, .3))
    with at(x, y, z, .18, 1.55):                                  # giant teddy bear
        f = mat("#c98a4b", 1, grain=.15, bump=1); l = mat("#f2d3a4", 1, bump=.8); k = mat("#1c1a22", .1, coat=1)
        ball((0, 0, .5), .5, f, (1, .85, 1.05)); ball((0, -.2, .47), .36, l, (1, .75, 1)); ball((0, -.03, 1.18), .38, f); ball((0, -.33, 1.09), .17, l, (1.1, .8, .85)); ball((0, -.46, 1.15), .055, k, (1.3, .8, .9), 2)
        for s in (-1, 1): ball((s * .28, .02, 1.48), .14, f, (1, .6, 1)); ball((s * .28, -.05, 1.48), .09, l, (1, .5, 1)); ball((s * .14, -.35, 1.27), .042, k, sub=2); ball((s * .5, -.18, .62), .16, f, (.9, 1, 1.7), 3, (.5, s * -.5, 0)); ball((s * .36, -.5, .12), .19, f, (1, 1.2, 1)); ball((s * .36, -.7, .13), .12, l, (1, .4, 1))
        for s in (-1, 1): ball((s * .14, -.36, .86), .11, mat("#ff4d6d", .5), (1.4, .5, .9), 2, (0, s * .3, 0))
        ball((0, -.4, .86), .055, mat("#ff4d6d", .5), sub=2)
    def block(p, s, c, r):                                        # stud-topped toy brick
        with at(*p, rot=r, s=s):
            m = mat(c, .25, coat=.8); box((0, 0, -.05), (.62, .42, .34), m, bevel=.025)
            for a in (-.15, .15):
                for b in (-.1, .1): cyl((a, b, .28), .07, .06, m, seg=18)
    def blocks(p, i):
        for j in range(1 + i % 3): block((p[0], p[1], p[2] + j * .34 * 1.25), 1.25, RB[(i * 3 + j * 2) % 7], i * .7 + j * .5)
    S.rim(blocks, [.3, .75, 1.2, 1.65, 2.1, 2.9, 3.35, 3.8, 4.35, 5.1, 5.65], .83, .45); S.scatter(22, lambda p, r: block(p, r.uniform(.4, .75), r.choice(RB), r.random() * 6), .1, 5, gap=.2)
    S.scatter(8, lambda p, r: tree(p, r.uniform(.75, 1), r.choice(("#4fc85a", "#ff9ccf", "#5fc8ff")), "#d98a4a", r.randrange(9)), .2, 6, gap=.45); S.scatter(16, lambda p, r: [ball((p[0], p[1], p[2] + .1), .12, mat(r.choice(RB), .15, coat=1), sub=3)], .1, 7)
    C = S.L.pools[0]                                              # toy train circling the pond
    for i in range(44): a = TAU * i / 44; q = (C[0] + 1.42 * math.cos(a), C[1] + 1.05 * math.sin(a)); box((*q, S.h(*q)), (.06, .3, .04), mat("#a8703f", .8), (0, 0, a + math.pi / 2), .01)
    for o in (-.08, .08): tube([(C[0] + (1.42 + o) * math.cos(TAU * i / 30), C[1] + (1.05 + o) * math.sin(TAU * i / 30), S.h(C[0] + 1.42 * math.cos(TAU * i / 30), C[1] + 1.05 * math.sin(TAU * i / 30)) + .06) for i in range(31)], .018, mat("#b9c0cc", .3, metal=.9))
    for i, c in enumerate(("#e8344f", "#3f8ff0", "#ffc928", "#4fc85a")):
        a = -1.25 - i * .36; q = (C[0] + 1.42 * math.cos(a), C[1] + 1.05 * math.sin(a))
        with at(*q, S.h(*q) + .06, a + math.pi / 2, 1.15):
            m = mat(c, .25, coat=.8); box((0, 0, .07), (.36, .22, .2), m); [cyl((u, v, .07), .06, .03, mat("#2a2a38"), seg=16, rot=(math.pi / 2, 0, 0)) for u in (-.1, .1) for v in (-.1, .13)]
            if i == 0: box((-.1, 0, .25), (.16, .22, .16), m); box((-.1, 0, .4), (.2, .26, .03), mat("#ffc928")); cyl((.1, 0, .25), .035, .14, mat("#2a2a38"), .05)
            else: [ball((u, 0, .3), .07, mat(RB[(i * 2 + int(u * 20)) % 7], .2, coat=1), sub=2) for u in (-.09, .09)]
    S.grass(("#6fd45a", "#55bf58", "#9be56a"), 750); S.flowers(RB, 70, 1.2)


# ------------------------------------------------------------------ the list
def volcano(x, y):
    d = math.hypot(x + 2.75, y - 1.35) * (1 + .1 * noise.noise((x * 1.5, y * 1.5, 3))); return 2.9 * (1 - smooth(.1, 1.95, d)) ** 1.15 - 1.25 * (1 - smooth(.1, .5, d))
def craters(x, y):
    h = 0
    for a, b, r in ((-1.1, .35, .55), (1.9, -1.6, .35), (-1.2, -2.9, .4), (-4.1, -.2, .42), (2.5, 2.6, .4), (3.9, .9, .4), (-.95, 2.6, .5)): d = math.hypot(x - a, y - b) / r; h += -.32 * (1 - smooth(.45, 1, d)) + .15 * math.exp(-((d - 1.1) / .2) ** 2)
    return h
def mesa(x, y): d = math.hypot((x + 2.75) * .95, y - 1.5) + .25 * noise.noise((x * 1.7, y * 1.7, 2)); return 1.75 * (1 - smooth(1.35, 1.75, d))
def dunes(x, y): return .2 * abs(math.sin(x * .9 + y * 1.6 + .8 * noise.noise((x * .4, y * .4, 1)))) ** .7
def volc_paint(x, y, z, t, c, sl):
    d = math.hypot(x + 2.75, y - 1.35)
    if d < .5: return (1, .12, .01)
    return mixc(c, (.045, .025, .025), (1 - smooth(1.0, 2.3, d)) * .92)
def rbw_paint(x, y, z, t, c, sl): return c


POOL = [(-.95, -.55, .85, .62, -.05)]
S_ = lambda *a: a
ISLANDS = {
    "crystal-cove": dict(seed=3, deco=d_crystal, sky=("#1a1250", "#5b3fc4", "#e08cff"), bg="stars", sun=("#e6d9ff", 2.6), fill=("#8f8cff", .9), rim=("#5ff0ff", 260),
        land=dict(top=("#46cdb0", "#2a8fa0"), cliff="#6a5fa8", rocks=("#5b4a9a", "#3c3274", "#8a74d0"), pools=[(-.95, -.35, 1.0, .75, -.05)]),
        theme=dict(wall="#d9d0ff", roof="#6a4fe0", trim="#43307f", accent="#6ff5ff", glow="#aef8ff", hut="round", tower="spire", castle="spire", wall2="#b9a4ff", roof2="#62e6f0", bridge="ice", plank="#9fe8ff", stone="#8f84cc",
                   flowers=[lambda p, r, c=c: crystal(p, .3, c, 4, r.randrange(20), 1.4) for c in ("#5ff0e6", "#ff7fe0", "#8f7bff")] + fl("#c99bff"))),
    "candy-cliffs": dict(seed=7, deco=d_candy, sky=("#ff8fc8", "#ffc4e0", "#fff0d8"), bg="clouds", sun=("#fff1e0", 3.4), fill=("#ffd6ec", 1.0), rim=("#ffffff", 120), mirror=True,
        land=dict(top=("#ffb8d9", "#ff9ac8"), cliff="#fff3e0", rocks=("#f7d9a8", "#ff8fb8", "#8a4b2a", "#fff3e0"), steps=.0, pools=POOL, spikes=.4, hills=[(.75, 1.35, 2.5, .45, .7)], lip=.5),
        theme=dict(wall="#d98f4e", roof="#ff6fae", trim="#ffffff", accent="#ffe14a", hut="cottage", icing="#ffffff", door="#fff0d6", tower="lighthouse", castle="frost", wall2="#ffd9ea", roof2="#7fdcf0", bridge="rainbow", stone="#fff0f6",
                   flowers=[lambda p, r, c=c: lollipop(p, .36, (c, "#ffffff"), r.randrange(9)) for c in ("#ff4f8b", "#45c4ff", "#9a62ff", "#ff9b3d")] + [lambda p, r: gumdrop(p, .7, "#7be04e")])),
    "dragon-peak": dict(seed=5, deco=d_dragon, sky=("#2b0a1e", "#a8322a", "#ffa04a"), bg="embers", sun=("#ffd0a0", 3.0), fill=("#c05a5a", .75), rim=("#ff7a2e", 320),
        land=dict(top=("#8a5a3a", "#6a3f2e"), cliff="#4a3030", rocks=("#4a3030", "#2c1c20", "#6e4238"), pools=[(-1.45, -1.05, .6, .42, -.05)], height=volcano, paint=volc_paint, spikes=1.35, bumpy=.24),
        theme=dict(wall="#b59a86", roof="#c23a24", trim="#3a2624", accent="#ffb02e", hut="cottage", tower="wizard", castle="cone", wall2="#8d7f80", roof2="#b02a20", plank="#7a4a34", stone="#8a7570", flowers=fl("#ffb02e", "#ff5a3d", "#ffe27a") + [lambda p, r: crystal(p, .28, "#ff8a1b", 4, 2, .8)], center=lambda: crystal((0, 0, 0), .75, "#ffa01b", 7, 3, .9))),
    "cloud-garden": dict(seed=9, deco=d_cloud, sky=("#4fb2ff", "#a5dcff", "#fff4f8"), bg="clouds", sun=("#fff6e0", 3.6), fill=("#cfe8ff", 1.0), rim=("#ffe2f2", 100),
        land=dict(top=("#9be05f", "#6cc24a"), cliff="#e9dfcf", rocks=("#f4f8ff", "#dfeaff", "#ffffff"), pools=POOL, under="cloud", depth=2.6, lip=.15),
        theme=dict(wall="#fffaf0", roof="#ffa4cf", trim="#e8b04a", accent="#ffd94a", hut="cottage", tower="mill", castle="dome", roof2="#7fc4ff", wall2="#ffffff", plank="#fff3e0", door="#7fb8e8", flowers=tu("#ff6fa8", "#ffd94a", "#b79bff", "#ffffff"))),
    "starlight-atoll": dict(seed=11, deco=d_atoll, sky=("#050a30", "#1f2f8a", "#6a5fd0"), bg="galaxy", sun=("#cfdcff", 2.5), fill=("#6f86e8", .85), rim=("#ffe08a", 220), mirror=True,
        land=dict(top=("#f4dfa6", "#e0bf7c"), cliff="#c9a061", rocks=("#b08a5c", "#8a6848", "#d9b980"), pools=[(-.5, -.75, 1.75, .9, -.02, .7)], bumpy=.12, spikes=.7, depth=3.0),
        plots=dict(hut=(-3.35, -1.1, .9), garden=(.9, -2.55, 1.05)),
        theme=dict(wall="#f7ecd2", roof="#2f4fb8", trim="#8a6a45", accent="#ffe56b", hut="tent", tower="lighthouse", castle="onion", wall2="#e6e0ff", roof2="#3a56c8", plank="#c99a62", flowers=fl("#ffe56b", "#8fe3ff", "#ffffff"))),
    "jungle-jewel": dict(seed=13, deco=d_jungle, sky=("#0f6a5a", "#5fd0a0", "#fff2b0"), bg="clouds", sun=("#fff0c0", 3.5), fill=("#a5e8c8", .8), rim=("#d8ff9a", 140),
        land=dict(top=("#5cb83c", "#338a36"), cliff="#7a6a4c", rocks=("#77644a", "#54452f", "#94805a"), pools=[(-.95, -.65, .9, .62, -.05)], height=mesa, bumpy=.26),
        theme=dict(wall="#c9a06a", roof="#a8823f", trim="#6a4526", accent="#ffb52e", hut="round", tower="tree", castle="temple", wall2="#a5a184", roof2="#3f9a6a", plank="#a8743f", flowers=fl("#ff3d7a", "#ff8a1f", "#ffd21f") + [lambda p, r: bigleaf(p, .5, "#54bb45", 6, r.random() * 6)])),
    "frost-fortress": dict(seed=15, deco=d_frost, sky=("#08204e", "#2a72b0", "#a8f0ec"), bg="aurora", sun=("#fff3e6", 2.9), fill=("#9fd0ff", .9), rim=("#9dffd8", 200), mirror=True,
        land=dict(top=("#f6fbff", "#dcecfa"), cliff="#9fc0dc", rocks=("#7fa6cc", "#5c83b0", "#b5d6ee"), pools=[(-.8, -.95, 1.15, .75, -.03, .12)], lip=.55, bumpy=.24, spikes=1.2),
        theme=dict(wall="#eef8ff", roof="#3f86e0", trim="#6fa8d8", accent="#ff5f8f", hut="igloo", tower="spire", castle="spire", wall2="#cfeeff", roof2="#6fc0ff", bridge="ice", plank="#bfeaff", stone="#dff2ff", flowers=fl("#8fd0ff", "#ffffff", "#ff9ac0") + [lambda p, r: crystal(p, .25, "#b6ecff", 4, 3, .4)])),
    "sunset-sands": dict(seed=17, deco=d_sands, sky=("#7a3a8f", "#ff7a4a", "#ffd88a"), bg="sunset", sun=("#ffd9a0", 3.7), fill=("#ffb9a0", .8), rim=("#ff8a5a", 200),
        land=dict(top=("#f5cf82", "#e6b25e"), cliff="#cf7f48", rocks=("#d98a50", "#b5623a", "#eeb070", "#c4714a"), pools=[(-.75, -.6, 1.05, .7, -.05)], height=dunes, bumpy=.14, spikes=.8),
        theme=dict(wall="#f2d6a4", roof="#d8433a", trim="#8a5230", accent="#3fd0e0", hut="tent", tower="lighthouse", castle="onion", wall2="#f7dfb4", roof2="#1fa5a8", plank="#b5783f", flowers=[lambda p, r: cactus(p, .28, r.randrange(9))] + fl("#ff5f9e", "#ffb02e", "#ff7a3d"))),
    "mushroom-moor": dict(seed=19, deco=d_mushroom, sky=("#1c0a40", "#5a2f9a", "#d076d8"), bg="stars", sun=("#f0dcff", 2.7), fill=("#a07cf0", .95), rim=("#7affd8", 220), mirror=True,
        land=dict(top=("#7a5fd0", "#5240a8"), cliff="#5a4580", rocks=("#5a4580", "#3d2e60", "#7c62a8"), pools=POOL, bumpy=.3, hills=[(-2.75, 1.35, 2.4, .5, .4)]),
        theme=dict(wall="#f6e9d2", roof="#e8354a", trim="#6a4436", accent="#7affc8", hut="mushroom", tower="tree", leaf="#b04fe8", castle="cap", wall2="#f3e6d8", roof2="#9a4fe8", plank="#8a6a9a", flowers=[lambda p, r, c=c: mushroom(p, .38, c, r.randrange(30), emit=.5) for c in ("#45e0e8", "#ff6fb5", "#ffb03d")])),
    "coral-kingdom": dict(seed=21, deco=d_coral, sky=("#06407e", "#1c9cc8", "#a6fff0"), bg="sea", sun=("#eaffff", 3.0), fill=("#8fe0f0", .9), rim=("#ffb0d0", 170),
        land=dict(top=("#ffe3b8", "#f7c79a"), cliff="#e08f8f", rocks=("#e87f8f", "#b5527a", "#ffb09a"), pools=[(-.95, -.65, 1.05, .7, -.05)], bumpy=.2, spikes=.8),
        theme=dict(wall="#ffe4ea", roof="#ff6f91", trim="#fff8ee", accent="#ffe08a", hut="shell", tower="lighthouse", castle="onion", wall2="#fff0e6", roof2="#ff7fa8", plank="#ffcfa8", stone="#fff0e0", flowers=[lambda p, r, c=c: coral(p, .48, c, r.randrange(40), r.randrange(3)) for c in ("#ff5f7a", "#ff9a3d", "#c05ff0", "#40d0c0")])),
    "thunder-tor": dict(seed=23, deco=d_thunder, sky=("#141a38", "#42528f", "#a7a6dc"), bg="storm", sun=("#e6ecff", 2.9), fill=("#8fa0e0", .85), rim=("#ffe94a", 240), mirror=True,
        land=dict(top=("#6f9a8a", "#4f7488"), cliff="#5b6584", rocks=("#5b6584", "#3d4566", "#7c88ac"), pools=POOL, bumpy=.3, spikes=1.5, depth=4.1),
        theme=dict(wall="#c9cfe2", roof="#3f4f9a", trim="#3a3f5c", accent="#ffe94a", glow="#fff08a", hut="cottage", tower="wizard", castle="cone", wall2="#a8b0cc", roof2="#4a3f9a", plank="#7a6a78", flowers=fl("#ffe94a", "#b9a4ff", "#8fd0ff"))),
    "rainbow-reef": dict(seed=25, deco=d_rainbow, sky=("#57b8ff", "#c6b0ff", "#ffe0f0"), bg="clouds", sun=("#fff6e6", 3.5), fill=("#f0dcff", .95), rim=("#ffd0f0", 110),
        land=dict(top=("#74df72", "#45c06e"), cliff="#ffd9a0", rocks=RB, pools=POOL, spikes=.5, hills=[(.75, 1.35, 2.6, .4, .7)]),
        theme=dict(wall="#fff6e6", roof="#ff5c8a", trim="#5f7cff", accent="#ffdf3f", hut="tent", tower="mill", castle="dome", wall2="#fff0fa", roof2="#a46bff", bridge="rainbow", flowers=tu(*RB))),
    "blossom-bay": dict(seed=27, deco=d_blossom, sky=("#7fc4f0", "#ffd0e0", "#fff3dc"), bg="sunset", sun=("#fff0dc", 3.4), fill=("#ffdcea", .9), rim=("#ffc0dc", 130), mirror=True,
        land=dict(top=("#8fc95f", "#6aa852"), cliff="#9a8f80", rocks=("#8f8474", "#6b6258", "#ada08c"), pools=[(-.9, -.6, 1.05, .7, -.05)]),
        theme=dict(wall="#fff6e6", roof="#3c4a66", trim="#c43a2c", accent="#ffb7d8", hut="cottage", tower="pagoda", castle="pagoda", roof2="#35506f", plank="#d8483a", lamp="#ffd88a", door="#c43a2c", stone="#b9b4a8", flowers=fl("#ff8abf", "#ffffff", "#c79bff", "#ffd0e4"))),
    "dino-valley": dict(seed=29, deco=d_dino, sky=("#3f9fd0", "#a8e0c0", "#fff0b8"), bg="clouds", sun=("#fff0c8", 3.6), fill=("#d0ecc8", .85), rim=("#fff0a0", 120),
        land=dict(top=("#8fbf48", "#5f9a3c"), cliff="#b58a58", rocks=("#b5834f", "#8a5c38", "#d4a870"), pools=POOL, bumpy=.3, hills=[(3.4, 2.2, 1.6, .9, .2)], depth=3.9),
        theme=dict(wall="#e6cfa0", roof="#8f6a3a", trim="#f6ecd6", accent="#ff8a3d", hut="round", tower="tree", castle="temple", wall2="#c9ac7c", roof2="#c8643a", plank="#a8743f", flowers=fl("#ff7a3d", "#ffd23f") + [lambda p, r: fern(p, .8, "#58b84a", r.random() * 6)])),
    "treasure-lagoon": dict(seed=31, deco=d_pirate, sky=("#1f8fe0", "#7fdcf4", "#fff6d8"), bg="sea", sun=("#fff3d0", 3.7), fill=("#c0ecff", .9), rim=("#fff0c0", 110), mirror=True,
        land=dict(top=("#8fcb5a", "#5fa84a"), cliff="#d9b884", rocks=("#c49a66", "#96704a", "#e0c08c"), beach="#f9e2a8", pools=[(-.35, -.7, 1.2, .78, -.05)]),
        plots=dict(castle=(-1.35, 1.35, 1.8), hero=(2.55, 1.5, 1.5)),
        theme=dict(wall="#b98552", roof="#3a8f8a", trim="#f2e0b8", accent="#ff4d4d", hut="cottage", tower="lighthouse", castle="cone", wall2="#e6d2a8", roof2="#d83b3b", plank="#9a6a3c", flowers=fl("#ff5f6e", "#ffd23f", "#ff9a3d"))),
    "clockwork-cay": dict(seed=33, deco=d_clock, sky=("#3f5f6a", "#c99a6a", "#ffe6b0"), bg="sunset", sun=("#ffe8c0", 3.5), fill=("#f0d0a8", .85), rim=("#7fe8d8", 160),
        land=dict(top=("#a9a852", "#7d8c42"), cliff="#8f6a4a", rocks=("#8f6444", "#64432e", "#b58a5c"), pools=POOL),
        plots=dict(castle=(-1.35, 1.35, 1.8), hero=(2.55, 1.5, 1.5)),
        theme=dict(wall="#e6c89a", roof="#2f8a84", trim="#b8763a", accent="#ffcf6a", hut="pod", tower="clock", castle="dome", wall2="#d9b88a", roof2="#c4693a", plank="#9a6234", flowers=[lambda p, r, c=c: (cyl((p[0], p[1], p[2] - .03), .012, .3, mat("#8a5a34", .3, metal=1), seg=6), gear((p[0], p[1], p[2] + .33), .12, mat(c, .3, metal=1), (0, 0, r.uniform(-.4, .4)), 8, .2)) for c in ("#d99a3c", "#c4693a", "#9aa0a8")] + fl("#ff9a3d"))),
    "autumn-hollow": dict(seed=35, deco=d_autumn, sky=("#5f7fb8", "#ffb878", "#ffeec0"), bg="sunset", sun=("#ffe2b0", 3.6), fill=("#ffd8b0", .85), rim=("#ffc060", 160), mirror=True,
        land=dict(top=("#b5a542", "#8f8a3a"), cliff="#8a6c4e", rocks=("#86654a", "#5e4434", "#a88860"), pools=POOL, bumpy=.26),
        plots=dict(castle=(-1.35, 1.35, 1.8), hero=(2.55, 1.5, 1.5)),
        theme=dict(wall="#f58a26", roof="#7a4a2a", trim="#fff0d0", accent="#ffc43a", hut="pumpkin", tower="mill", castle="cone", wall2="#d8c4a4", roof2="#c8502a", plank="#9a6a3f", flowers=fl("#e8622a", "#f7c43a", "#d63a2a", "#fff0d0"))),
    "moonbeam-base": dict(seed=37, deco=d_moon, sky=("#04061c", "#1a1a5a", "#5a3a9a"), bg="galaxy", sun=("#f4f2ff", 3.1), fill=("#8088d8", .7), rim=("#b07bff", 300),
        land=dict(top=("#c9cde2", "#a4a9c6"), cliff="#8389a8", rocks=("#8389a8", "#5c6184", "#a9afcb"), height=craters, bumpy=.14, spikes=1.3),
        plots=dict(castle=(-1.35, 1.35, 1.8), hero=(2.55, 1.5, 1.5)),
        theme=dict(wall="#f4f6ff", roof="#ff5f7a", trim="#aab2cc", accent="#5ff0ff", glow="#9ff6ff", hut="pod", tower="rocket", castle="moonbase", roof2="#7a5fff", bridge="ice", plank="#8fd8ff", stone="#aab2cc", flowers=[lambda p, r, c=c: (cyl((p[0], p[1], p[2] - .03), .012, .25, mat("#5a6ac0"), seg=6), ball((p[0], p[1], p[2] + .26), .065, mat(c, .2, emit=2.2), sub=2)) for c in ("#5ff0ff", "#c77bff", "#ff7fd0")])),
    "honey-meadow": dict(seed=39, deco=d_lavender, sky=("#5fa8f0", "#cfc4ff", "#ffeecb"), bg="clouds", sun=("#fff0cc", 3.6), fill=("#e6dcff", .9), rim=("#ffe6a0", 130), mirror=True,
        land=dict(top=("#9ccc5c", "#74ac4a"), cliff="#c4a470", rocks=("#bb9460", "#8f6c44", "#dab880"), pools=POOL, hills=[(.75, 1.35, 2.5, .4, .7)]),
        theme=dict(wall="#fff3d0", roof="#f0a020", trim="#8a5a34", accent="#a77bf0", hut="round", tower="mill", castle="cone", wall2="#fff0d4", roof2="#8a5fd8", plank="#c08a4c", flowers=fl("#ffd94a", "#ffffff", "#a77bf0", "#ff9ac0"))),
}

ISLANDS["toybox-isle"] = dict(seed=41, deco=d_toy, sky=("#3fa0ff", "#a5d8ff", "#fff0c8"), bg="clouds", sun=("#fff4e0", 3.5), fill=("#dcecff", .95), rim=("#ffd0e0", 110),
    land=dict(top=("#86dc62", "#5cc45a"), cliff="#ffd25f", rocks=("#ff6b6b", "#ffc93d", "#4fb8ff", "#62d07a"), pools=[(-.95, -.6, .9, .62, -.05)], spikes=.25, depth=2.9, bumpy=.1),
    theme=dict(wall="#ffe9a8", roof="#e8344f", trim="#3f8ff0", accent="#ffc928", hut="cottage", tower="rocket", castle="cone", wall2="#ffdf6b", roof2="#3f8ff0", bridge="rainbow", door="#4fc85a", flowers=tu(*RB)))


def build(slug):
    """Make the whole scene; build stages 1-6 land in collections s1..s6."""
    d = ISLANDS[slug]; S = Scene(d["seed"], d["land"], d.get("plots")); t = d["theme"]
    with layer("base"):
        S.L.build(); S.I.build()
        g = S.p["garden"]; e = (4.75, .35); S.keep += [(4.4, .35, .45), (-1.65, -1.95, .2)]
        d["deco"](S)
        if d["deco"] not in (d_moon, d_atoll): stones([(S.p["hut"][0] + .55, S.p["hut"][1] - .75), (-.75, -1.72), (1.7, -.75), (4.3, .3)], S.h, t.get("stone", "#d8cdb8"))
        ix, iy = ISLET; IH = S.I.h                                   # the little sister islet
        m = {"d_crystal": lambda: crystal((ix + .3, iy + .3, IH(ix + .3, iy + .3)), 1.1, "#ff7fe0", 7, 5), "d_moon": lambda: crystal((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.0, "#c77bff", 7, 5, 1.5), "d_candy": lambda: lollipop((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.4),
             "d_frost": lambda: pine((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.2, "#3d8a78", "#ffffff"), "d_mushroom": lambda: mushroom((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.5, "#3fc4e8", 4), "d_coral": lambda: coral((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.7, "#ff5f7a", 4),
             "d_sands": lambda: palm((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.1), "d_atoll": lambda: palm((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.1), "d_pirate": lambda: palm((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.1), "d_dino": lambda: palm((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.1, nuts=False), "d_jungle": lambda: palm((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.1),
             "d_dragon": lambda: pine((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.2, "#a83a22")}.get(d["deco"].__name__, lambda: tree((ix + .3, iy + .2, IH(ix + .3, iy + .2)), 1.1, {"d_blossom": "#ffa6cf", "d_autumn": "#e8622a", "d_rainbow": "#ff9a3c", "d_cloud": "#ffc1e3", "d_lavender": "#b79bf0", "d_clock": "#c98a3a", "d_thunder": "#4a7088", "d_toy": "#ff9ccf"}[d["deco"].__name__], petals=True))
        m()
        if d["deco"] is d_cloud: [cloudpuff((ix + 1.0 * math.cos(a), iy + .8 * math.sin(a), -.1 - .3 * (i % 2)), .7, i) for i, a in enumerate([k * .785 for k in range(8)])]
    with layer("s1"): hut(S.at("hut"), t)
    with layer("s2"): garden(S.at("garden"), t, S.h)
    with layer("s3"): tower(S.at("tower"), t)
    with layer("s4"):
        a = (S.L.R(0.07) * .93, .35); b = (ISLET[0] - .95, ISLET[1]); bridge(a, b, t, S.h(*a), IH(*b) + .02)
        flag((ix - .35, iy + .35, IH(ix - .35, iy + .35)), t["accent"], 1.7); lantern((ix + .1, iy - .5, IH(ix + .1, iy - .5)), 1.1)
    with layer("s5"): castle(S.at("castle"), t)
    with layer("s6"): finale(t, S.h)
    return d
