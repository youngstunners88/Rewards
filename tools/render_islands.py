#!/usr/bin/env python3
"""render_islands.py -- renders the magical-island art for the Rewards app.

    pip install bpy numpy pillow          # Blender as a Python module
    python tools/render_islands.py        # everything (under an hour on 4 cores)
    python tools/render_islands.py dragon-peak            # one island
    python tools/render_islands.py dragon-peak --preview --stages 0,6 --out /tmp/x

For each island it writes to src/assets/islands/:
    <slug>-sky.webp        the sky, drawn behind the island
    <slug>-0.webp ... -6   the island on a transparent background, one picture
                           per build stage, so the app can make it float
    <slug>-thumb.webp      small finished picture for cards and badges

Scenes live in tools/islands/scenes.py. All output is procedural (CC0).
"""
import argparse
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "islands"))
import bpy
import numpy as np
from PIL import Image, ImageFilter

import kit
import scenes

ap = argparse.ArgumentParser(); ap.add_argument("slugs", nargs="*"); ap.add_argument("--preview", action="store_true"); ap.add_argument("--stages", default="0,1,2,3,4,5,6"); ap.add_argument("--out", default=os.path.join(HERE, "..", "src", "assets", "islands")); ap.add_argument("--skip-done", action="store_true")
A = ap.parse_args(); W, H = (720, 540) if A.preview else (1200, 900); SAMPLES = 24 if A.preview else 30
os.makedirs(A.out, exist_ok=True)


def setup(d):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = SAMPLES; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False
    sc.render.film_transparent = True; sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "32"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); col, k = d["fill"]; bg.inputs[0].default_value = (*kit.lin(col), 1); bg.inputs[1].default_value = k * .62
    def light(kind, loc, col, e, size, tgt=(0, 0, 0)):
        l = bpy.data.lights.new("l", kind); l.energy = e; l.color = kit.lin(col)
        if kind == "SUN": l.angle = size
        else: l.size = size
        o = bpy.data.objects.new("l", l); o.location = loc; o.rotation_euler = (kit.Vector(tgt) - kit.Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    light("SUN", (-6, -7, 9), d["sun"][0], d["sun"][1] * 1.15, math.radians(5))
    light("AREA", (7, 8, 6), d["rim"][0], d["rim"][1] * 3.2, 5); light("AREA", (1, -12, -5), d["rim"][0], d["rim"][1] * 1.5, 7, (0, 0, -1.5))
    cam = bpy.data.cameras.new("c"); cam.lens = 60.5; o = bpy.data.objects.new("c", cam); o.location = (1.1, -25.2, 12.3); tgt = kit.Vector((1.1, 0, 1.15)); o.rotation_euler = (tgt - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o


# ------------------------------------------------------------------ colour
def tonemap(c):
    """Khronos PBR-Neutral: keeps toy-bright colours while rolling off highlights."""
    x = c.min(-1, keepdims=True); off = np.where(x < .08, x - 6.25 * x * x, .04); c = c - off; pk = c.max(-1, keepdims=True); st = .76
    d = 1 - st; npk = 1 - d * d / (pk + d - st); c2 = c * npk / np.maximum(pk, 1e-6); g = 1 - 1 / (.15 * (pk - npk) + 1); c2 = c2 * (1 - g) + npk * g
    return np.where(pk < st, c, c2)


def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def blur(a, r):
    """Gaussian blur for float images (separable, edge-padded)."""
    k = np.arange(-int(3 * r), int(3 * r) + 1); g = np.exp(-k * k / (2 * r * r)); g /= g.sum(); n = len(k) // 2
    for ax in (0, 1):
        p = np.pad(a, [(n, n) if i == ax else (0, 0) for i in range(a.ndim)]); f = np.fft.rfft(p, axis=ax); L = p.shape[ax]; kk = np.zeros(L); kk[:len(g)] = g; kk = np.roll(kk, -n); s = [1] * a.ndim; s[ax] = -1
        q = np.fft.irfft(f * np.fft.rfft(kk).reshape(s), L, axis=ax); a = np.take(q, range(n, L - n), axis=ax)
    return a


def render(d):
    path = os.path.join(tempfile.mkdtemp(), "r.exr"); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); im.colorspace_settings.name = "Non-Color"; buf = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(buf); bpy.data.images.remove(im); os.remove(path)
    a = buf.reshape(H, W, 4)[::-1].astype(np.float64); rgb, al = a[..., :3], a[..., 3:]
    hot = np.maximum(rgb - 1.25, 0); hot = np.minimum(hot, 4); glow = sum(blur(hot, r * W / 1200) * k for r, k in ((5, .22), (16, .2), (46, .2)))
    col = tonemap(np.maximum(rgb / np.maximum(al, 1e-4) * 1.0, 0)) * al + np.minimum(glow, .9); na = np.clip(np.maximum(al, glow.max(-1, keepdims=True)), 0, 1)
    out = np.concatenate([srgb(np.clip(col / np.maximum(na, 1e-4), 0, 1)), na], -1)
    return out[:, ::-1] if d.get("mirror") else out


# ------------------------------------------------------------------ skies
def fbm(w, h, sx, sy, seed, oct=6, gain=.52):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for i in range(oct):
        nx, ny = max(2, int(sx * 2 ** i)) + 2, max(2, int(sy * 2 ** i)) + 2
        out += amp * np.asarray(Image.fromarray(r.random((ny, nx)).astype(np.float32)).resize((w, h), Image.BICUBIC)); tot += amp; amp *= gain
    return out / tot


def sky(d, slug):
    W, H = 1200, 900; c = [np.array(kit.lin(x)) for x in d["sky"]]; seed = d["seed"]; rnd = np.random.default_rng(seed); kind = d["bg"]
    yy, xx = np.mgrid[0:H, 0:W]; v = (yy / H)[..., None]; im = np.where(v < .55, c[0] + (c[1] - c[0]) * (v / .55), c[1] + (c[2] - c[1]) * ((v - .55) / .45))
    dist = np.hypot((xx - 600) / 720, (yy - 520) / 480)[..., None]; im = im + (c[2] * .9 + .08) * np.exp(-dist ** 2 * 3.2) * .55
    def add(col, m, k=1.0):
        nonlocal im; im = im + np.array(col) * m[..., None] * k
    def over(col, m):
        nonlocal im; m = np.clip(m, 0, 1)[..., None]; im = im * (1 - m) + np.array(col) * m
    def dot(x, y, r, col, k): add(col, np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)), k)
    def stars(n, hmax=.85):
        for _ in range(n):
            x, y, r, k = rnd.uniform(0, W), rnd.uniform(0, H * hmax) , rnd.choice([.8, 1.1, 1.6], p=[.6, .3, .1]), rnd.uniform(.25, 1.1); x0, x1, y0, y1 = int(max(0, x - 9)), int(min(W, x + 10)), int(max(0, y - 9)), int(min(H, y + 10)); g = np.exp(-((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (2 * r * r))
            im[y0:y1, x0:x1] += g[..., None] * k * np.array(rnd.choice([(1, 1, 1), (.8, .88, 1), (1, .9, .75)]))
        for _ in range(9):                                       # a few sparkling ones
            x, y = rnd.uniform(40, W - 40), rnd.uniform(20, H * .5); dx, dy = np.abs(xx - x), np.abs(yy - y); add((1, 1, 1), np.exp(-dx / 9 - dy / 1.1) + np.exp(-dy / 9 - dx / 1.1), .7)
    def clouds(y0, amount, lit, shade, sc=3, sd=0, soft=.2):
        n = fbm(W, H, sc * 1.1, sc * 1.9, seed + sd, 7); band = np.exp(-((yy / H - y0) / .17) ** 2); m = np.clip((n - (.66 - amount * band)) / soft, 0, 1); m = m * m * (3 - 2 * m)
        up = np.pad(n, ((14, 0), (0, 0)), 'edge')[:-14]; light = np.clip(.5 + (n - up) * 5.5, 0, 1)[..., None]; col = np.array(shade) * (1 - light) + np.array(lit) * light; im[:] = im * (1 - m[..., None] * .92) + col * m[..., None] * .92
    lit = np.clip(c[2] * .45 + .58, 0, 1); shd = c[1] * .55 + c[2] * .38
    if kind in ("stars", "galaxy", "aurora"): stars(420 if kind == "galaxy" else 240)
    if kind == "galaxy":
        t = (yy - H * .32 + (xx - W / 2) * .42) / 150; n = fbm(W, H, 4, 3, seed, 7); m = np.exp(-t * t) * np.clip(n * 2.1 - .55, 0, 1); add((.55, .35, 1), m, .6); add((.2, .6, 1), m * n, .6); add((1, .5, .8), np.exp(-t * t * 4) * np.clip(n - .4, 0, 1), .9); stars(160, .6)
    if kind in ("stars", "galaxy"):
        mx, my, mr = 965, 150, 58; r = np.hypot(xx - mx, yy - my); n = fbm(W, H, 20, 15, seed + 3, 4); disc = np.clip((mr - r) / 1.5, 0, 1); sh = np.clip(1.05 - np.hypot(xx - mx + 26, yy - my + 20) / mr * .55, 0, 1); dot(mx, my, 110, lit, .28); over(np.array((1, .96, .86)) , disc); im[:] = np.where(disc[..., None] > .5, im * (sh * (.72 + .5 * n))[..., None], im)
        clouds(.86, .22, lit * .75, shd, 3, 2, .3)
    if kind == "aurora":
        for i, (col, y0) in enumerate((((.1, 1, .6), .3), ((.1, .8, 1), .4), ((.7, .35, 1), .22))):
            wave = y0 * H + 60 * np.sin(xx / (150 + 40 * i) + i * 2) + 30 * np.sin(xx / 61 + i); t = (wave - yy); ray = .55 + .45 * np.asarray(Image.fromarray(rnd.random((1, 130)).astype(np.float32)).resize((W, H), Image.BICUBIC)); add(col, np.where(t > 0, np.exp(-t / 120), np.exp(t / 14)) * ray, .55)
        clouds(.9, .2, lit * .9, shd, 3, 2, .3)
    if kind == "clouds": dot(215, 130, 190, (1, .95, .75), .35); dot(215, 130, 44, (1, .97, .85), .9); clouds(.3, .13, (1, 1, 1), shd, 3, 1); clouds(.84, .3, (1, 1, 1), shd, 2.4, 2)
    if kind == "sunset": dot(600, 560, 260, (1, .75, .4), .35); dot(905, 330, 130, (1, .8, .5), .4); dot(905, 330, 36, (1, .95, .8), 1.1); clouds(.28, .15, lit, shd, 2.6, 1); clouds(.84, .28, lit, shd, 2.4, 2)
    if kind == "embers":
        clouds(.2, .24, c[1] * .9 + .05, c[0] * .8, 2.6, 1); clouds(.85, .26, c[2] * .8, c[0] * .7 + c[1] * .2, 2.4, 2)
        for _ in range(150): dot(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 2.6), (1, .5, .12), rnd.uniform(.4, 1.3))
    if kind == "storm":
        clouds(.16, .34, c[2] * .55, c[0] * .9, 2.2, 1, .28); clouds(.85, .28, c[2] * .8, c[0] * .8 + c[1] * .2, 2.4, 2)
        for x0 in (150, 1060):
            x, y, pts = x0, 130, []
            while y < 480: pts.append((x, y)); x += rnd.uniform(-34, 34); y += rnd.uniform(18, 40)
            m = Image.new("L", (W, H)); 
            from PIL import ImageDraw
            ImageDraw.Draw(m).line(pts, fill=255, width=4, joint="curve"); m = np.asarray(m, float) / 255; add((1, .95, .6), m, 1); add((.7, .75, 1), blur(m, 12), 3.2); add((.6, .65, 1), blur(m, 50), 5)
    if kind == "sea":
        if slug == "coral-kingdom":                              # underwater light shafts
            for i in range(9): x0 = 60 + i * 135; t = (xx - x0 - (yy * .28)) / (26 + 12 * (i % 3) + yy * .05); add(c[2], np.exp(-t * t) * np.clip(1 - yy / H * .95, 0, 1), .22)
            for _ in range(70): x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(4, 15); q = np.hypot(xx - x, yy - y); add((.8, 1, 1), np.exp(-((q - r) / 1.3) ** 2), .22)
        else:
            dot(235, 130, 170, (1, .95, .75), .35); dot(235, 130, 42, (1, .97, .85), .9); clouds(.28, .16, (1, 1, 1), shd, 3, 1)
            hz = 585; m = np.clip((yy - hz) / 3, 0, 1); dep = np.clip((yy - hz) / (H - hz), 0, 1); col = np.array(kit.lin("#5fe0e0")) * (1 - dep[..., None]) + np.array(kit.lin("#0f7fc0")) * dep[..., None]; rip = fbm(W, H, 6, 90, seed + 5, 4); col = col * (.85 + .5 * rip[..., None]) + np.clip(rip - .62, 0, 1)[..., None] * 2; im[:] = im * (1 - m[..., None]) + col * m[..., None]
    g = rnd.random((H, W, 1)) * .012 - .006                       # dither: no banding
    return np.clip(srgb(tonemap(np.maximum(im, 0))) + g, 0, 1)


def save(a, path, q): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(path, quality=q, method=6, alpha_quality=92)


for slug in A.slugs or scenes.ISLANDS:
    stages = [int(s) for s in A.stages.split(",")]; f = lambda s: os.path.join(A.out, f"{slug}-{s}.webp")
    if A.skip_done and all(os.path.exists(f(s)) for s in (*stages, "thumb")): continue
    kit.reset(); d = scenes.build(slug); setup(d); bg = sky(d, slug); save(bg, f("sky"), 82)
    cols = bpy.data.collections; empties = {"hut": 1, "garden": 2, "tower": 3, "castle": 5}
    for s in stages:
        for k in range(1, 7): cols[f"s{k}"].hide_render = k > s
        for n, k in empties.items():
            if "empty_" + n in cols: cols["empty_" + n].hide_render = s >= k
        im = render(d); save(im, f(s), 84)
        if s == 0 or A.preview:
            b = np.asarray(Image.fromarray((bg * 255).astype(np.uint8)).resize((W, H))) / 255.; flat = b * (1 - im[..., 3:]) + im[..., :3] * im[..., 3:]
            if A.preview: save(flat, os.path.join(A.out, f"{slug}-flat{s}.png"), 90)
            if s == 0: Image.fromarray((flat * 255).astype(np.uint8)).resize((560, 420), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 2)).save(f("thumb"), quality=84, method=6)
        print("DONE", slug, s, flush=True)
