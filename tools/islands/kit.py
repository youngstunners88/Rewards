"""kit.py -- small modelling toolkit shared by the island scenes (Blender bpy).

Everything is procedural: no textures or models are read from disk. Objects are
placed through a transform stack:  `with at(x, y, z, rot, scale): box(...)`.
"""
import contextlib
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

TAU = math.tau
_mats, _meshes = {}, {}
_stack = [Matrix.Identity(4)]
_coll = [None]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _meshes.clear()
    _stack[:] = [Matrix.Identity(4)]


@contextlib.contextmanager
def at(x=0, y=0, z=0, rot=0, s=1, tilt=(0, 0)):
    sc = (s, s, s) if isinstance(s, (int, float)) else s
    m = Matrix.Translation((x, y, z)) @ Euler((tilt[0], tilt[1], rot)).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1))
    _stack.append(_stack[-1] @ m)
    try: yield
    finally: _stack.pop()


@contextlib.contextmanager
def layer(name):
    """Everything made inside goes to one collection (used for build stages)."""
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    _coll.append(c)
    try: yield c
    finally: _coll.pop()


# ------------------------------------------------------------------ colour
def lin(h):
    h = h.lstrip("#"); h = h if len(h) == 6 else ''.join(q * 2 for q in h); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


def mixc(a, b, t):
    t = max(0, min(1, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))) if a != b else float(x >= b)
    return t * t * (3 - 2 * t)


def mat(color, rough=.6, emit=0, metal=0, trans=0, alpha=1, var=0, bump=0, coat=0, sss=0, grain=0):
    """Cached Principled material. var = per-object colour variation,
    grain = soft colour mottling inside an object, bump = surface roughness."""
    key = (color, rough, emit, metal, trans, alpha, var, bump, coat, sss, grain)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new("m"); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = (*lin(color), 1)
    b.inputs["Base Color"].default_value = rgb
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Scale"].default_value = .15
    if emit:
        b.inputs["Emission Color"].default_value = rgb
        b.inputs["Emission Strength"].default_value = emit
    if var or grain:
        hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Color"].default_value = rgb
        info = nt.nodes.new("ShaderNodeObjectInfo")
        def rng(src, lo, hi, sock):
            r = nt.nodes.new("ShaderNodeMapRange")
            r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi
            nt.links.new(src, r.inputs["Value"]); nt.links.new(r.outputs["Result"], hsv.inputs[sock])
        if var: rng(info.outputs["Random"], .5 - var * .12, .5 + var * .12, "Hue")
        if grain:
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 5
            co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
            rng(nz.outputs[0], 1 - grain, 1 + grain, "Value")
        elif var: rng(info.outputs["Random"], 1 - var * .6, 1 + var * .5, "Value")
        nt.links.new(hsv.outputs[0], b.inputs["Base Color"])
    if bump: _bump(nt, b, bump)
    _mats[key] = m
    return m


def _bump(nt, b, strength, scale=9):
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6
    co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = .05
    nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])


def vcol_mat(rough=.85, bump=.5, emit=0, name="vcol"):
    """Material driven by the mesh's own "Col" vertex colours."""
    key = (name, rough, bump, emit)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
    nt.links.new(a.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(a.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if bump: _bump(nt, b, bump, 7)
    _mats[key] = m
    return m


def water_mat(shallow, deep, glow=0):
    key = ("water", shallow, deep, glow)
    if key in _mats: return _mats[key]
    m = mat(shallow, rough=.06, coat=1, emit=glow).copy(); nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    cin = [s for s in mx.inputs if s.type == "RGBA"]; cin[0].default_value = (*lin(deep), 1); cin[1].default_value = (*lin(shallow), 1)
    nt.links.new(a.outputs[0], mx.inputs[0])
    out = [s for s in mx.outputs if s.type == "RGBA"][0]
    nt.links.new(out, b.inputs["Base Color"])
    if glow: nt.links.new(out, b.inputs["Emission Color"])
    _bump(nt, b, .25, 5)
    _mats[key] = m
    return m


# ------------------------------------------------------------------ objects
def put(me, m, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    sc = (s, s, s) if isinstance(s, (int, float)) else s
    o = bpy.data.objects.new("o", me)
    o.matrix_world = _stack[-1] @ Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1))
    (_coll[-1] or bpy.context.scene.collection).objects.link(o)
    if m:
        if not me.materials: me.materials.append(None)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    return o


def mesh(key, build, shade=40):
    """Cached mesh. build(bm) fills a bmesh. shade = auto-smooth angle, 0 = faceted."""
    if key and key in _meshes: return _meshes[key]
    bm = bmesh.new(); build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("me"); bm.to_mesh(me); bm.free()
    if shade:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(shade))
    if key: _meshes[key] = me
    return me


def cyl(p, r, h, m, r2=None, seg=24, rot=(0, 0, 0), shade=40):
    """Cylinder / cone, base centre at p."""
    r2 = r if r2 is None else r2; k = round(r2 / r, 3)
    me = mesh(("cyl", seg, k, shade), lambda bm: bmesh.ops.create_cone(
        bm, cap_ends=True, segments=seg, radius1=1, radius2=k, depth=1, matrix=Matrix.Translation((0, 0, .5))), shade)
    return put(me, m, p, rot, (r, r, h))


def ball(p, r, m, s=(1, 1, 1), sub=3, rot=(0, 0, 0)):
    me = mesh(("ball", sub), lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1), 60)
    return put(me, m, p, rot, (r * s[0], r * s[1], r * s[2]))


def box(p, size, m, rot=(0, 0, 0), bevel=.03):
    """Box, centred on x/y with its base at p."""
    def b(bm):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, size[2] / 2)) @ Matrix.Diagonal((*size, 1)))
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .3), segments=2, affect="EDGES")
    return put(mesh(("box", *[round(v, 3) for v in size], bevel), b, 35), m, p, rot)


def lathe(prof, m, p=(0, 0, 0), seg=32, rot=(0, 0, 0), s=1, shade=50, ribs=0, rib=.08):
    """Spin a [(radius, z), ...] profile. ribs>0 makes pumpkin/dome-style lobes."""
    def b(bm):
        rings = []
        for r, z in prof:
            if r < 1e-4: rings.append([bm.verts.new((0, 0, z))]); continue
            ring = []
            for i in range(seg):
                a = TAU * i / seg; k = 1 - rib + rib * abs(math.cos(a * ribs / 2)) if ribs else 1
                ring.append(bm.verts.new((r * k * math.cos(a), r * k * math.sin(a), z)))
            rings.append(ring)
        for A, B in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                f = [A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]
                f = list(dict.fromkeys(f))
                if len(f) > 2: bm.faces.new(f)
    return put(mesh(("lathe", tuple(prof), seg, ribs, rib, shade), b, shade), m, p, rot, s)


def tube(pts, r, m, taper=None, res=3):
    """Round tube through points; taper = list of radius multipliers."""
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3; sp.resolution_u = 6
    for i, q in enumerate(pts):
        sp.points[i].co = (*q, 1); sp.points[i].radius = taper[i] if taper else 1
    o = bpy.data.objects.new("t", cu); o.matrix_world = _stack[-1].copy()
    (_coll[-1] or bpy.context.scene.collection).objects.link(o); cu.materials.append(m)
    return o


def torus(p, R, r, m, rot=(0, 0, 0), s=1, seg=36):
    def b(bm):
        vs = [[bm.verts.new(((R + r * math.cos(TAU * j / 10)) * math.cos(TAU * i / seg),
                             (R + r * math.cos(TAU * j / 10)) * math.sin(TAU * i / seg), r * math.sin(TAU * j / 10)))
               for j in range(10)] for i in range(seg)]
        for i in range(seg):
            for j in range(10):
                a, c = (i + 1) % seg, (j + 1) % 10
                bm.faces.new([vs[i][j], vs[a][j], vs[a][c], vs[i][c]])
    return put(mesh(("torus", R, r, seg), b, 60), m, p, rot, s)


def prism(poly, depth, m, p=(0, 0, 0), rot=(0, 0, 0), s=1, bevel=.015):
    """Extrude an x/z outline along y (stars, hearts, sails, gears, gables)."""
    def b(bm):
        f = bm.faces.new([bm.verts.new((x, -depth / 2, z)) for x, z in poly])
        g = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)])
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    return put(mesh(("prism", tuple(poly), depth, bevel), b, 35), m, p, rot, s)


def star_poly(n=5, r=1, k=.45):
    return [((r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n)) for i in range(2 * n)]


def rock(p, r, m, seed=0, s=(1, 1, .75), rot=0, shade=0, rough=.55):
    """Faceted boulder."""
    seed %= 7
    def b(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts:
            n = noise.noise(v.co * 1.1 + Vector((seed * 7.3, 2, 5))) ; c = noise.cell(v.co * 2.3 + Vector((seed, seed, 0)))
            v.co *= 1 + n * rough + (c - .5) * .1
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(14), verts=bm.verts, edges=bm.edges)
    return put(mesh(("rock", seed, shade, rough), b, shade), m, p, (0, 0, rot), (r * s[0], r * s[1], r * s[2]))


def leafball(p, r, m, seed=0, leaf=.2, n=520, s=(1, 1, .85), petals=False):
    """Fluffy foliage: a bumpy core covered by hundreds of little leaves."""
    seed %= 5
    def b(bm):
        rnd = random.Random(seed * 31 + n)
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.82)
        for v in bm.verts: v.co *= 1 + .35 * noise.noise(v.co * 1.7 + Vector((seed * 5, 0, 0)))
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z)
            d = Vector((q * math.cos(a), q * math.sin(a), z))
            c = d * (.86 + .3 * noise.noise(d * 1.7 + Vector((seed * 5, 0, 0))) + rnd.uniform(-.06, .1))
            t = (d + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * .75).normalized()
            u = t.orthogonal().normalized(); u.rotate(Matrix.Rotation(rnd.uniform(0, TAU), 3, t)); w = t.cross(u)
            L = leaf * rnd.uniform(.7, 1.3); W = L * (.85 if petals else .5)
            vs = [bm.verts.new(c + q2) for q2 in (-u * L, w * W + t * L * .15, u * L, -w * W + t * L * .15)]
            bm.faces.new(vs)
    me = _meshes.get(("leafball", seed, leaf, n, petals))
    if not me:
        bm = bmesh.new(); b(bm); me = bpy.data.meshes.new("leaf"); bm.to_mesh(me); bm.free(); me.shade_smooth()
        _meshes[("leafball", seed, leaf, n, petals)] = me
    return put(me, m, p, (0, 0, seed * 1.3), (r * s[0], r * s[1], r * s[2]))


def blade_tuft(p, m, s=1, seed=0, n=11, h=.26, w=.028, spread=.13):
    seed %= 6
    def b(bm):
        rnd = random.Random(seed)
        for i in range(n):
            a = rnd.uniform(0, TAU); o = Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0, spread)
            k = h * rnd.uniform(.6, 1.15); lean = Vector((math.cos(a), math.sin(a), 0)) * k * rnd.uniform(.1, .55)
            side = Vector((-math.sin(a), math.cos(a), 0)) * w
            v = [bm.verts.new(q) for q in (o - side, o + side, o + side * .7 + lean * .35 + Vector((0, 0, k * .6)), o - side * .7 + lean * .35 + Vector((0, 0, k * .6)), o + lean + Vector((0, 0, k)))]
            bm.faces.new(v[:4]); bm.faces.new([v[3], v[2], v[4]])
    return put(mesh(("tuft", seed, n, h, w, spread), b, 0), m, p, (0, 0, seed), s)


def frond(base, d, L, W, m, droop=.5, notch=True, n=12):
    """One big palm / fern / banana leaf, arching from base in direction d (angle)."""
    def b(bm):
        prev = None
        for i in range(n + 1):
            t = i / n; x = L * t; z = L * (.45 * t - droop * 1.35 * t * t)
            w = W * math.sin(math.pi * min(1, t * .93 + .07)) ** .7 * (1 if not notch or i % 2 else .55)
            row = [bm.verts.new(q) for q in ((x, -w, z - w * .35), (x, 0, z), (x, w, z - w * .35))]
            if prev:
                bm.faces.new([prev[0], row[0], row[1], prev[1]]); bm.faces.new([prev[1], row[1], row[2], prev[2]])
            prev = row
    return put(mesh(("frond", L, W, droop, notch, n), b, 60), m, base, (0, 0, d))


# ------------------------------------------------------------------ terrain
def fbm(x, y, z=0, o=4, f=1):
    v, a = 0, 1
    for _ in range(o): v += a * noise.noise((x * f, y * f, z)); a *= .5; f *= 2.03
    return v


class Land:
    """A floating island: organic outline, height field on top, rock below."""

    def __init__(self, seed=1, rx=5, ry=3.9, wob=.14, bumpy=.18, depth=3.6, hills=(), pools=(), plots=(), height=None, drop=0,
                 top=("#7ccf4a", "#4ea63a"), cliff="#8a6a4a", rocks=("#8a6242", "#5d3f2c", "#a67c52"), beach=None, paint=None,
                 under="rock", lip=.3, spikes=1.0, cx=0, cy=0, cz=0, res=(64, 200), smooth_top=True, steps=0, top_emit=0):
        self.__dict__.update(locals()); del self.self
        self._cache = {}; self.spout = None

    def R(self, a):
        n = noise.noise((math.cos(a) * 1.4, math.sin(a) * 1.4, self.seed * 3.7)) + .4 * noise.noise((math.cos(a) * 4, math.sin(a) * 4, self.seed * 5.1))
        k = 1 + self.wob * n * 1.6
        return k / math.sqrt((math.cos(a) / self.rx) ** 2 + (math.sin(a) / self.ry) ** 2)

    def rho(self, x, y):
        x -= self.cx; y -= self.cy
        return math.hypot(x, y) / self.R(math.atan2(y, x)) if (x or y) else 0

    def _raw(self, x, y):
        h = fbm(x, y, self.seed * 9.1, 3, .55) * self.bumpy
        for hx, hy, hr, hh, *flat in self.hills:
            d = math.hypot(x - hx, y - hy) / hr + .18 * noise.noise((x * .9, y * .9, self.seed + 4))
            h += hh * (1 - smooth(flat[0] if flat else .15, 1, d))
        if self.height: h += self.height(x, y)
        if self.steps: q = h / self.steps; h = self.steps * (math.floor(q) + smooth(.78, 1, q - math.floor(q)))
        return h

    def h(self, x, y):
        k = (round(x, 4), round(y, 4))
        if k in self._cache: return self._cache[k]
        h = self._raw(x, y)
        for px, py, pr in self.plots:                       # flatten building plots
            d = math.hypot(x - px, y - py) / pr
            if d < 1.35: h += (self._raw(px, py) - h) * (1 - smooth(.8, 1.35, d))
        for wx, wy, wrx, wry, lvl, *deep in self.pools:
            d = math.hypot((x - wx) / wrx, (y - wy) / wry) + .13 * noise.noise((x * 1.1, y * 1.1, self.seed + 8))
            bed = lvl - (deep[0] if deep else .5)
            t = 1 - smooth(.72, 1.12, d); h += (bed - h) * t
        h -= .34 * smooth(.9, 1.0, self.rho(x, y)) ** 2
        h += self.cz
        self._cache[k] = h
        return h

    def wet(self, x, y, pad=.1):
        return any(math.hypot((x - a) / (rx + pad), (y - b) / (ry + pad)) < 1.02 for a, b, rx, ry, *_ in self.pools)

    def slope(self, x, y):
        e = .06; return math.hypot(self.h(x + e, y) - self.h(x - e, y), self.h(x, y + e) - self.h(x, y - e)) / (2 * e)

    def build(self):
        nr, ns = self.res; bm = bmesh.new(); col = bm.loops.layers.color.new("Col") if False else None
        verts, cols = [], []
        c1, c2, cc = lin(self.top[0]), lin(self.top[1]), lin(self.cliff); bc = lin(self.beach) if self.beach else None
        top_rings = []
        for i in range(nr + 1):
            t = (i / nr) ** .9; ring = []
            for j in range(1 if i == 0 else ns):
                a = TAU * j / ns; r = self.R(a) * t; x, y = self.cx + r * math.cos(a), self.cy + r * math.sin(a); z = self.h(x, y)
                sl = self.slope(x, y) if t < .93 else 0
                c = mixc(c1, c2, .5 + 1.1 * fbm(x, y, 3.3, 4, .8))
                if bc: c = mixc(c, bc, smooth(.76, .9, t + .09 * noise.noise((x, y, 1))))
                for wx, wy, wrx, wry, *_ in self.pools:
                    d = math.hypot((x - wx) / wrx, (y - wy) / wry) + .1 * noise.noise((x * 1.6, y * 1.6, 2)); c = mixc(c, bc or cc, 1 - smooth(1.06, 1.3, d))
                c = mixc(c, mixc(cc, (0, 0, 0), .25 * (1 + noise.noise((x * 2, y * 2, z * 4)))), smooth(.75, 1.25, sl + .25 * noise.noise((x * 2, y * 2, 7))))
                if self.paint: c = self.paint(x, y, z - self.cz, t, c, sl)
                ring.append(bm.verts.new((x, y, z))); cols.append(c)
            top_rings.append(ring)
        rk = [lin(c) for c in self.rocks]; lipc = lin(self.top[1]); nb = nr // 2; prev = top_rings[-1]; under = []
        for i in range(1, nb + 1):
            t = 1 - (i / nb); ring = []
            for j in range(1 if i == nb else ns):
                a = TAU * j / ns; r = self.R(a) * max(t, 0) ** .8 * (1 + (.05 * noise.noise((math.cos(a) * 9, math.sin(a) * 9, i * .35)) if i > 1 else .012))
                x, y = self.cx + r * math.cos(a), self.cy + r * math.sin(a); rim = self.h(self.cx + self.R(a) * .995 * math.cos(a), self.cy + self.R(a) * .995 * math.sin(a))
                rr = max(t, 0) ** .8
                nz = noise.noise((x * .75, y * .75, self.seed * 2.2)); ridge = 1 - abs(noise.noise((x * 1.5, y * 1.5, self.seed * 4.4))) * 2
                z = rim - .1 - self.depth * (1 - rr ** 2.6) ** .85 * (.62 + .55 * nz * self.spikes + .28 * ridge * self.spikes)
                if self.under == "cloud": z = rim - .1 - self.depth * .55 * (1 - rr ** 2.4) ** .6
                band = (z - self.cz) * 2.1 + .5 * noise.noise((x * .8, y * .8, z)); k = band % 1
                idx = int(math.floor(band)); c = mixc(rk[idx % len(rk)], rk[(idx + 1) % len(rk)], smooth(.55, 1, k))
                c = mixc(c, (0, 0, 0), .12 + .25 * noise.noise((x * 3, y * 3, z * 3)))
                lipd = self.lip * (.55 + .9 * abs(noise.noise((math.cos(a) * 11, math.sin(a) * 11, 3))) + .5 * noise.noise((math.cos(a) * 3, math.sin(a) * 3, 9)))
                if rim - z < lipd + .1: c = bc or lipc
                ring.append(bm.verts.new((x, y, z))); cols.append(c)
            under.append(ring)
        def skin(rings, flip):
            fs = []
            for A, B in zip(rings, rings[1:]):
                for j in range(ns):
                    k = (j + 1) % ns; f = list(dict.fromkeys([A[j % len(A)], A[k % len(A)], B[k % len(B)], B[j % len(B)]]))
                    if len(f) > 2: fs.append(bm.faces.new(f))
            return fs
        t_f = skin(top_rings, 0); u_f = skin([top_rings[-1]] + under, 1)
        for f in t_f: f.smooth = self.smooth_top
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("land"); bm.to_mesh(me); bm.free()
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(cols): ca.data[i].color = (*[max(0, v) for v in c], 1)
        o = put(me, vcol_mat(emit=self.top_emit)); return o

    def water(self, shallow="#5fe3e0", deep="#1479b8", glow=0, only=None):
        for i, (wx, wy, rx, ry, lvl, *_) in enumerate(self.pools):
            if only is not None and i not in only: continue
            bm = bmesh.new(); cols = []; rings = []
            for a in range(15):
                t = a / 14; ring = []
                for j in range(1 if a == 0 else 64):
                    th = TAU * j / 64; x, y = wx + rx * 1.22 * t * math.cos(th), wy + ry * 1.22 * t * math.sin(th)
                    ring.append(bm.verts.new((x, y, lvl + self.cz))); k = smooth(0, .5, 1 - (lvl + self.cz - self.h(x, y)) / .5); cols.append((k, k, k))
                rings.append(ring)
            for A, B in zip(rings, rings[1:]):
                for j in range(64):
                    k = (j + 1) % 64; f = list(dict.fromkeys([A[j % len(A)], A[k % len(A)], B[k % len(B)], B[j % len(B)]])); bm.faces.new(f)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            # keep only what lies inside the outline
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if self.rho(*f.calc_center_median()[:2]) > .985], context="FACES_ONLY")
            bm.verts.index_update(); me = bpy.data.meshes.new("water"); bm.to_mesh(me); bm.free(); me.shade_smooth()
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            for q, c in zip(ca.data, cols): q.color = (*c, 1)
            put(me, water_mat(shallow, deep, glow))

    def fall(self, path, w=.45, drop=3.2, color="#bdf3ff", glow=.15, out=.55):
        """A stream along [(x, y), ...] that pours off the island edge."""
        path = list(path)
        if drop > .1:                                        # carry the last point right to the rim
            (ax, ay), (bx, by) = path[-2:]; d = math.dist(path[-1], path[-2]); ux, uy = (bx - ax) / d, (by - ay) / d; x, y = ax, ay
            while self.rho(x, y) < 1.0: x += ux * .02; y += uy * .02
            path[-1] = (x, y); self.spout = x
        pts = [Vector((x, y, self.h(x, y) + .05)) for x, y in path]
        fine = []
        for A, B in zip(pts, pts[1:]):
            for k in range(8): q = A.lerp(B, k / 8); q.z = self.h(q.x, q.y) + .05; fine.append(q)
        d = (pts[-1] - pts[-2]); d.z = 0; d.normalize(); e = fine[-1]
        for k in range(1, 26):
            t = k / 25; fine.append(Vector((e.x, e.y, e.z)) + d * (out * (1 - (1 - t) ** 2.5)) + Vector((0, 0, -.05 - drop * t ** 1.6)))
        bm = bmesh.new(); uv = bm.loops.layers.uv.new("uv"); rows = []; L = 0
        for i, q in enumerate(fine):
            tan = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]); side = Vector((-d.y, d.x, 0)) if i > len(fine) - 26 else Vector((-tan.y, tan.x, 0)).normalized()
            if i: L += (q - fine[i - 1]).length
            ww = w * (1 + .15 * noise.noise((i * .3, 0, self.seed))) * (1 + .25 * max(0, (i - len(fine) + 25) / 25))
            rows.append([(bm.verts.new(q + side * ww * (k / 6 - .5) + Vector((0, 0, .05 * math.cos((k / 6 - .5) * 2.6)))), k / 6, L) for k in range(7)])
        for A, B in zip(rows, rows[1:]):
            for k in range(6):
                vs = [A[k], A[k + 1], B[k + 1], B[k]]; f = bm.faces.new([v[0] for v in vs])
                for lo, v in zip(f.loops, vs): lo[uv].uv = (v[1], v[2])
        me = bpy.data.meshes.new("fall"); bm.to_mesh(me); bm.free(); me.shade_smooth()
        fade = me.color_attributes.new("Fade", "FLOAT_COLOR", "POINT")     # the water thins out to nothing
        for i in range(len(rows) * 7): v = smooth(0, 11, len(rows) - 1 - i // 7) if drop > .1 else 1; fade.data[i].color = (v, v, v, 1)
        key = ("fall", color, glow)
        if key not in _mats:
            m = mat(color, rough=.15, emit=glow).copy(); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            co = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, .7, 1)
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 3
            rp = nt.nodes.new("ShaderNodeValToRGB"); c = lin(color)
            rp.color_ramp.elements[0].position = .36; rp.color_ramp.elements[0].color = ((.62, .05, .004, 1) if glow >= .9 else (.27, .115, .045, 1) if max(c) < .3 else (*[v * .55 for v in c], 1))
            rp.color_ramp.elements[1].position = .6; rp.color_ramp.elements[1].color = ((1, .42, .04, 1) if glow >= .9 else (.4, .18, .075, 1) if max(c) < .3 else (*[min(1, v * .35 + .68) for v in c], 1))
            nt.links.new(co.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], rp.inputs[0])
            nt.links.new(rp.outputs[0], b.inputs["Base Color"]); nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
            fa = nt.nodes.new("ShaderNodeVertexColor"); fa.layer_name = "Fade"; nt.links.new(fa.outputs[0], b.inputs["Alpha"])
            _mats[key] = m
        put(me, _mats[key])
