"""Build TIDEWORKS from empty factory settings. Run with Blender 5.3 in background."""

import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(1709)
sin, cos, pi = math.sin, math.cos, math.pi
TAU = 2 * pi
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
materials, buckets, parents = {}, {}, {}
group = "01 · Quayside"


def collection(name):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    return col


def material(name, base, dark=None, rough=0.55, metal=0, scale=2, bump=0.045, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*base, 1)
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if glow:
        p.inputs["Emission Color"].default_value = (*base, 1)
        p.inputs["Emission Strength"].default_value = glow
    if dark:
        coord = tree.nodes.new("ShaderNodeTexCoord")
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 4
        tree.links.new(coord.outputs["Object"], n.inputs[0])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        for el, val, rgb in zip(ramp.color_ramp.elements, (0.23, 0.79), (dark, base)):
            el.position = val
            el.color = (*rgb, 1)
        tree.links.new(n.outputs["Fac"], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
        if bump:
            b = tree.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = 0.23
            b.inputs["Distance"].default_value = bump
            tree.links.new(n.outputs["Fac"], b.inputs["Height"])
            tree.links.new(b.outputs[0], p.inputs["Normal"])
    materials[name] = m
    return name


iron = material("Pitch iron", (0.092, 0.123, 0.119), (0.019, 0.032, 0.036), 0.44, 0.68, 5)
teal = material("Verdigris", (0.145, 0.38, 0.32), (0.03, 0.113, 0.108), 0.52, 0.53, 2.1)
gold = material("Brushed brass", (0.79, 0.46, 0.165), (0.26, 0.108, 0.031), 0.31, 0.78, 9, 0.014)
copper = material("Rainwashed copper", (0.44, 0.205, 0.095), (0.13, 0.057, 0.032), 0.42, 0.65, 2.8)
stone = material("Shell limestone", (0.61, 0.52, 0.39), (0.25, 0.21, 0.176), 0.78, 0, 2.6, 0.09)
edge = material("Cut sandstone", (0.77, 0.61, 0.41), (0.42, 0.34, 0.25), 0.65, 0, 3)
brick = material("Fired umber", (0.39, 0.184, 0.111), (0.164, 0.084, 0.057), 0.83, 0, 3)
slate = material("Midnight slate", (0.14, 0.192, 0.204), (0.046, 0.068, 0.081), 0.53, 0.1, 3)
glass = material("Bottle glass", (0.105, 0.232, 0.203), (0.021, 0.071, 0.074), 0.17, 0.54, 3, 0)
light = material("Honey glass", (1, 0.49, 0.125), rough=0.25, metal=0.12, glow=3.0)
ivory = material("Dial ivory", (0.94, 0.80, 0.52), rough=0.53, glow=0.12)
enamel = material("Marine enamel", (0.03, 0.135, 0.145), rough=0.32, metal=0.38)
wood = material("Tarred oak", (0.253, 0.145, 0.077), (0.059, 0.046, 0.039), 0.55, 0, 6)
rope = material("Weathered hemp", (0.32, 0.244, 0.139), rough=0.91)
haze = material("Distant escarpment", (0.20, 0.27, 0.29), (0.115, 0.17, 0.19), 0.94, 0, 0.2)
pavers = [
    material(
        "Wet setts %d" % i,
        (0.165 + i * 0.029, 0.17 + i * 0.026, 0.167 + i * 0.022),
        (0.06 + i * 0.009, 0.069 + i * 0.009, 0.071 + i * 0.009),
        0.22 + i * 0.035,
        0.12,
        3,
        0.023,
    )
    for i in range(5)
]


def mesh(part, mat, verts, faces):
    key = (group, part, mat)
    vs, fs = buckets.setdefault(key, ([], []))
    k = len(vs)
    vs.extend(verts)
    fs.extend(tuple(k + i for i in face) for face in faces)


def box(part, mat, c, size, axes=None):
    x, y, z = (s * 0.5 for s in size)
    vs = [
        (-x, -y, -z),
        (x, -y, -z),
        (x, y, -z),
        (-x, y, -z),
        (-x, -y, z),
        (x, -y, z),
        (x, y, z),
        (-x, y, z),
    ]
    if axes:
        a, b, d = axes
        vs = [Vector(c) + a * i + b * j + d * k for i, j, k in vs]
    else:
        vs = [(c[0] + i, c[1] + j, c[2] + k) for i, j, k in vs]
    mesh(
        part,
        mat,
        vs,
        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
    )


def rod(part, mat, start, end, r, r2=None, n=10):
    a, b = Vector(start), Vector(end)
    axis = (b - a).normalized()
    u = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((0, 1, 0))).normalized()
    v = axis.cross(u)
    vs = [
        p + (u * cos(TAU * i / n) + v * sin(TAU * i / n)) * s
        for p, s in ((a, r), (b, r if r2 is None else r2))
        for i in range(n)
    ]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mesh(part, mat, vs, fs + [tuple(reversed(range(n))), tuple(range(n, 2 * n))])


def torus(part, mat, c, R, r, plane="XZ", n=72, m=8):
    vs, fs = [], []
    for i in range(n):
        a = TAU * i / n
        for j in range(m):
            t = TAU * j / m
            q = R + r * cos(t)
            x, y, z = (
                (q * cos(a), -r * sin(t), q * sin(a))
                if plane == "XZ"
                else (q * cos(a), q * sin(a), r * sin(t))
            )
            vs.append((c[0] + x, c[1] + y, c[2] + z))
            fs.append(
                (
                    i * m + j,
                    ((i + 1) % n) * m + j,
                    ((i + 1) % n) * m + (j + 1) % m,
                    i * m + (j + 1) % m,
                )
            )
    mesh(part, mat, vs, fs)


def line(part, mat, pts, r, n=7):
    for a, b in zip(pts, pts[1:]):
        rod(part, mat, a, b, r, n=n)


def text_obj(body, loc, size, mat, rotation=(pi / 2, 0, 0)):
    txt = bpy.data.curves.new(body, "FONT")
    txt.body = body
    txt.align_x = "CENTER"
    txt.align_y = "CENTER"
    txt.size = size
    txt.extrude = 0.003
    obj = bpy.data.objects.new(body, txt)
    collection(group).objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rotation
    txt.materials.append(materials[mat])


def empty(name, loc):
    obj = bpy.data.objects.new(name, None)
    collection(group).objects.link(obj)
    obj.location = loc
    return obj


def arch(part, mat, c, r, width, depth, plane="XZ", segments=21):
    x, y, z = c
    for i in range(segments):
        t0 = pi * i / segments + 0.007
        t1 = pi * (i + 1) / segments - 0.007
        vs = []
        for d in (-depth / 2, depth / 2):
            for rad, t in [(r, t0), (r + width, t0), (r + width, t1), (r, t1)]:
                v = rad * cos(t)
                h = z + rad * sin(t)
                vs.append((x + v, y + d, h) if plane == "XZ" else (x + d, y + v, h))
        mesh(
            part,
            mat,
            vs,
            [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)],
        )


def dome(part, x, y, z, r, h):
    curve = [
        (r, 0),
        (r * 1.03, 0.05 * h),
        (r * 0.98, 0.13 * h),
        (r * 0.92, 0.28 * h),
        (r * 0.77, 0.53 * h),
        (r * 0.55, 0.76 * h),
        (r * 0.25, 0.94 * h),
        (r * 0.08, h),
    ]
    for (r1, h1), (r2, h2) in zip(curve, curve[1:]):
        rod(part, teal, (x, y, z + h1), (x, y, z + h2), r1, r2, 48)
    for i in range(16):
        a = TAU * i / 16
        line(part, gold, [(x + rr * cos(a), y + rr * sin(a), z + hh) for rr, hh in curve], 0.038)
    rod(part, gold, (x, y, z + h), (x, y, z + h + 1.4), 0.15, 0.016)


def lantern(x, y, z, scale=1):
    def upright(mat, lo, hi, r1, r2):
        rod(
            "Quay lanterns",
            mat,
            (x, y, z + lo * scale),
            (x, y, z + hi * scale),
            r1 * scale,
            r2 * scale,
            8,
        )

    for mat, lo, hi, r1, r2 in [
        (iron, 0, 0.14, 0.22, 0.21),
        (gold, 0.14, 0.21, 0.17, 0.15),
        (iron, 0.21, 2.04, 0.11, 0.06),
        (gold, 1.89, 2.03, 0.105, 0.105),
        (iron, 2.03, 2.22, 0.08, 0.23),
        (light, 2.22, 2.59, 0.18, 0.23),
        (iron, 2.59, 2.68, 0.29, 0.26),
        (teal, 2.68, 2.88, 0.27, 0.05),
        (gold, 2.88, 2.98, 0.053, 0.012),
    ]:
        upright(mat, lo, hi, r1, r2)
    for i in range(6):
        a = TAU * i / 6
        rod(
            "Lantern glazing bars",
            iron,
            (x + 0.18 * scale * cos(a), y + 0.18 * scale * sin(a), z + 2.21 * scale),
            (x + 0.23 * scale * cos(a), y + 0.23 * scale * sin(a), z + 2.61 * scale),
            0.019 * scale,
        )


# Hand-laid wet setts on the promenade. Each stone has a raised bevel and irregular shoulders.
box("Quay wall", stone, (-5, 6, -1.34), (9.5, 72, 2.62))
for row in range(117):
    y = -21 + row * 0.43
    for k in range(12):
        x = -9.15 + k * 0.78 + (0.39 if row % 2 else 0)
        if x > -0.52:
            continue
        w = 0.372 + rng.uniform(-0.015, 0.014)
        d = 0.204
        cut = rng.uniform(0.034, 0.079)
        rim = [
            (-w + cut, -d),
            (w - cut, -d),
            (w, -d + cut),
            (w, d - cut),
            (w - cut, d),
            (-w + cut, d),
            (-w, d - cut),
            (-w, -d + cut),
        ]
        h = rng.uniform(0.004, 0.029)
        vs = [
            (x + a * s, y + b * s, z)
            for z, s in [(-0.04, 1), (h, 1), (h + 0.018, 0.955)]
            for a, b in rim
        ]
        fs = [tuple(range(16, 24))] + [
            (j + i, j + (i + 1) % 8, j + 8 + (i + 1) % 8, j + 8 + i)
            for j in (0, 8)
            for i in range(8)
        ]
        mesh("Promenade setts", rng.choice(pavers), vs, fs)
for i in range(59):
    y = -22 + i * 1.0
    box("Quay capstones", edge, (-0.28, y, 0.023), (0.58, 0.982, 0.20))
    box("Waterline coping", slate, (-0.17, y, -1.02), (0.31, 0.993, 0.19))
for y in range(-19, 34, 4):
    rod("Chain bollards", iron, (-0.61, y, 0.11), (-0.61, y, 0.98), 0.095, 0.071)
    rod("Chain bollards", gold, (-0.61, y, 0.91), (-0.61, y, 1.04), 0.108, 0.085)
    if y + 4 <= 33:
        line(
            "Hanging harbour chains",
            iron,
            [(-0.61, y + i / 4, 0.82 - 0.23 * sin(pi * i / 16)) for i in range(17)],
            0.024,
        )
for y in (-15, -7, 7, 23):
    lantern(-0.87, y, 0.09)

# Canal surface, crossed wavelets in world scale.
water = material("Green tidal water", (0.045, 0.15, 0.145), rough=0.145, metal=0.39)
wt = materials[water].node_tree
coord = wt.nodes.new("ShaderNodeTexCoord")
mapping = wt.nodes.new("ShaderNodeVectorMath")
mapping.operation = "MULTIPLY"
mapping.inputs[1].default_value = (2.7, 0.65, 1)
wt.links.new(coord.outputs["Object"], mapping.inputs[0])
wave = wt.nodes.new("ShaderNodeTexNoise")
wave.inputs["Scale"].default_value = 1.65
wave.inputs["Detail"].default_value = 4.5
wt.links.new(mapping.outputs[0], wave.inputs[0])
bump = wt.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.31
bump.inputs["Distance"].default_value = 0.095
wt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
wt.links.new(bump.outputs[0], wt.nodes.get("Principled BSDF").inputs["Normal"])
wave.noise_dimensions = "4D"
for f, val in [(1, 0.1), (312, 0.96)]:
    wave.inputs["W"].default_value = val
    wave.inputs["W"].keyframe_insert("default_value", frame=f)
box("Tidal basin", water, (11, 16, -1.34), (25, 99, 0.13))

# Bank buildings: tiled pilasters, cast-iron arched fanlights, seam roofs and cornices.
group = "02 · Waterfront architecture"


def facade(x, y, w, h, story=2):
    depth = 3.6
    box("Masonry", brick, (x, y + depth / 2, h / 2 - 0.65), (w, depth, h + 1.3))
    for xx in (x - w / 2 + 0.18, x + w / 2 - 0.18):
        for j in range(int(h / 0.58)):
            box(
                "Quoins",
                stone,
                (xx, y - 0.065, 0.28 + 0.58 * j),
                (0.47 if j % 2 == 0 else 0.60, 0.23, 0.55),
            )
    for zh in (0.16, h - 0.29, h, h + 0.19):
        box(
            "Projecting cornices",
            edge,
            (x, y + 0.03, zh),
            (w + 0.3, 0.56, 0.14 if zh != h else 0.26),
        )
    roofh = 1.05
    mesh(
        "Mansard",
        slate,
        [
            (x + a, y + b, z)
            for a, b, z in [
                (-w / 2, -0.18, h + 0.25),
                (w / 2, -0.18, h + 0.25),
                (w / 2, depth + 0.2, h + 0.25),
                (-w / 2, depth + 0.2, h + 0.25),
                (-w * 0.43, 0.72, h + roofh),
                (w * 0.43, 0.72, h + roofh),
                (w * 0.43, depth - 0.5, h + roofh),
                (-w * 0.43, depth - 0.5, h + roofh),
            ]
        ],
        [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)],
    )
    bays = max(2, int(w / 2))
    bw = (w - 0.75) / bays
    for k in range(bays):
        xx = x + (k - (bays - 1) / 2) * bw
        for j in range(story):
            bottom = 0.42 + j * (h - 0.55) / story
            wh = (h - 0.72) / story - 0.47
            wid = bw * 0.65
            rad = wid * 0.5
            spring = bottom + wh - rad
            box(
                "Recessed casements",
                iron,
                (xx, y - 0.024, bottom + wh / 2),
                (wid + 0.17, 0.11, wh + 0.1),
            )
            pane = glass if (k + j) % 4 else light
            box(
                "Glazing",
                pane,
                (xx, y - 0.114, (bottom + spring) / 2),
                (wid, 0.04, spring - bottom),
            )
            fan = [(xx, y - 0.135, spring)] + [
                (xx + rad * cos(pi * i / 20), y - 0.135, spring + rad * sin(pi * i / 20))
                for i in range(21)
            ]
            mesh("Fanlight glazing", pane, fan, [(0, i + 1, i + 2) for i in range(20)])
            for a in range(1, 6):
                ang = a * pi / 6
                rod(
                    "Fanlight bars",
                    iron,
                    (xx, y - 0.18, spring),
                    (xx + rad * cos(ang), y - 0.18, spring + rad * sin(ang)),
                    0.024,
                )
            arch("Arched lintels", edge, (xx, y - 0.16, spring), rad, 0.13, 0.19, segments=11)
            for dx in (-rad, 0, rad):
                box(
                    "Mullions",
                    iron,
                    (xx + dx, y - 0.19, (spring + bottom) / 2),
                    (0.07, 0.10, spring - bottom),
                )
            for z in (bottom + 0.04, (spring + bottom) / 2, spring):
                box("Transoms", iron, (xx, y - 0.19, z), (wid, 0.11, 0.066))
            box("Sills", stone, (xx, y - 0.16, bottom - 0.09), (wid + 0.37, 0.43, 0.14))


for xx, yy, w, h in [
    (-8, -2, 5.4, 6.6),
    (-9, 6.5, 5.9, 8.0),
    (-8.9, 15, 7.2, 9.0),
    (-5.4, 24, 7.5, 8.1),
    (13.7, 7, 5.5, 6.4),
    (13.8, 14, 7, 9.9),
    (10.9, 23, 5.7, 8.0),
    (18.2, 25, 7.6, 10.6),
    (-14, 29, 6.3, 11.4),
    (-8, 35, 6.8, 12),
    (1, 41, 7.8, 10),
    (10, 45, 9, 12.5),
]:
    facade(xx, yy, w, h, 3 if h > 9 else 2)

# Floodgate towers and fluted observatory above the wheel.
for x, y, z, r in [
    (8.3, 24, 11.1, 2.37),
    (-4.0, 33, 12.6, 1.72),
    (16, 38, 12.1, 1.35),
    (-12, 39, 14.4, 2.0),
]:
    rod("Lighthouse drums", stone, (x, y, -1.4), (x, y, z), r, r * 0.87, 32)
    for height in (1, 3.8, z - 3.1, z - 2.7, z - 0.68, z - 0.40, z):
        rod("Drum mouldings", edge, (x, y, height), (x, y, height + 0.14), r * 1.02, r * 1.01, 40)
    for i in range(16):
        a = TAU * i / 16
        xx = x + r * 0.90 * cos(a)
        yy = y + r * 0.90 * sin(a)
        rod("Drum colonnade", teal, (xx, yy, z - 2.63), (xx, yy, z - 0.44), 0.073, n=8)
    rod("Beacon galleries", glass, (x, y, z - 2.68), (x, y, z - 0.43), r * 0.92, n=32)
    dome("Ribbed copper cupola", x, y, z + 0.08, r * 1.07, r * 1.28)

# Foundry smokestacks with hoops, brick lip and ladder.
for x, y, h, r in [
    (-13, 19, 15, 0.55),
    (11.8, 37, 17, 0.75),
    (16, 31, 14, 0.62),
    (-9, 41, 17, 0.59),
    (-11, 44, 19, 0.51),
]:
    rod("Kiln stacks", brick, (x, y, 1), (x, y, h), r * 1.52, r, 24)
    for i in range(1, 7):
        z = h * i / 7
        torus("Stack bands", iron, (x, y, z), r * (1.52 - 0.52 * z / h), 0.047, "XY", 32, 6)
    rod("Chimney crowns", stone, (x, y, h - 0.28), (x, y, h + 0.12), r * 1.18, n=24)

# Raised aqueduct with actual open spans.
for i in range(8):
    x = -18 + i * 5.25
    box("Sea viaduct piers", stone, (x, 32, 0.8), (1.0, 2.0, 7.0))
    arch("Sea viaduct voussoirs", edge, (x + 2.625, 32, 3.55), 2.13, 0.53, 1.95)
    box("Viaduct parapet", slate, (x + 2.625, 32, 6.22), (5.27, 2.2, 0.43))
    for j in range(7):
        box("Viaduct ironwork", iron, (x + j * 0.75, 31, 6.77), (0.065, 0.065, 0.75))
    rod("Viaduct handrail", gold, (x, 31, 7.14), (x + 5.25, 31, 7.14), 0.046)

# The wheel assembly lives in local coordinates; its vertical face reads across the canal.
group = "03 · Meridian wheel"
C = (3.55, 12.4, 2.88)
wheel = empty("01 | Meridian rotor · animated", C)
parents["Rotor"] = wheel


def W(a, r, y=0):
    return (r * cos(a), y, r * sin(a))


for offset in (-0.68, 0.68):
    for radius, thickness, mat in [
        (4.18, 0.15, teal),
        (3.92, 0.095, gold),
        (3.45, 0.075, copper),
        (1.0, 0.13, teal),
        (0.7, 0.12, gold),
    ]:
        torus("Rotor", mat, (0, offset, 0), radius, thickness)
for i in range(32):
    a = TAU * i / 32
    radial = Vector(W(a, 1))
    tang = Vector((-sin(a), 0, cos(a)))
    axis = Vector((0, 1, 0))
    box("Rotor", teal, W(a, 4.0), (0.48, 1.49, 0.18), (tang, axis, radial))
    box("Rotor", gold, W(a, 4.23), (0.11, 1.56, 0.09), (tang, axis, radial))
    for y in (-0.82, 0.82):
        rod("Rotor", gold, W(a, 3.83, y), W(a, 4.14, y), 0.038)
    if i % 2 == 0:
        for off in (-0.66, 0.66):
            rod("Rotor", teal, W(a + 0.07, 0.72, off), W(a - 0.09, 4, off), 0.102, 0.067)
            rod("Rotor", gold, W(a - 0.08, 0.95, off), W(a + 0.105, 3.56, off), 0.047)
        rod("Rotor", copper, W(a, 3.88, -0.72), W(a, 3.88, 0.72), 0.111)
for y in (-0.87, 0.87):
    rod("Rotor", gold, (0, y - 0.06, 0), (0, y + 0.06, 0), 0.63, n=40)
rod("Rotor", iron, (0, -1.29, 0), (0, 1.48, 0), 0.35, n=32)
for f, val in ((1, 0), (312, 1.56)):
    wheel.rotation_euler.y = val
    wheel.keyframe_insert("rotation_euler", frame=f)
for x in (0.12, 6.98):
    box("Cast footings", stone, (x, 12.4, -0.78), (1.22, 2.98, 1.88))
for y in (11.32, 13.50):
    for x in (0.12, 6.98):
        rod("Bearing trestles", teal, (x, y, -0.19), (C[0], y, C[2]), 0.22, 0.13, 8)
        rod("Trestle edge brass", gold, (x, y - 0.16, -0.16), (C[0], y - 0.16, C[2]), 0.044)
    rod("Bearing bosses", copper, (C[0], y - 0.17, C[2]), (C[0], y + 0.17, C[2]), 0.45, n=36)
# A stationary engraved tidal scale: sweeping arc, divisions, stamped numerals.
for i in range(72):
    a = pi * 0.07 + i * pi * 0.86 / 72
    b = pi * 0.07 + (i + 1) * pi * 0.86 / 72
    for r, mat, width in [(4.64, teal, 0.094), (4.86, gold, 0.045)]:
        rod(
            "Tide scale",
            mat,
            (C[0] + r * cos(a), 11.38, C[2] + r * sin(a)),
            (C[0] + r * cos(b), 11.38, C[2] + r * sin(b)),
            width,
        )
for i in range(37):
    a = pi * 0.07 + i * pi * 0.86 / 36
    ra = 4.55 if i % 3 == 0 else 4.65
    rod(
        "Scale graduations",
        ivory,
        (C[0] + ra * cos(a), 11.36, C[2] + ra * sin(a)),
        (C[0] + 4.83 * cos(a), 11.36, C[2] + 4.83 * sin(a)),
        0.026,
    )
for j, label in enumerate(("VI", "V", "IV", "III", "II", "I", "0")):
    a = pi * (0.10 + j * 0.80 / 6)
    text_obj(label, (C[0] + 5.10 * cos(a), 11.34, C[2] + 5.10 * sin(a)), 0.31, ivory)

# A fixed tide clock over the front bearing; the brass pointer travels with the rotor.
dial_y = 10.82
cx, _, cz = C
rod("Gauge housing", gold, (cx, dial_y, cz), (cx, dial_y + 0.19, cz), 1.08, n=96)
rod("Porcelain dial", enamel, (cx, dial_y - 0.034, cz), (cx, dial_y + 0.012, cz), 0.995, n=96)
for rr in (0.947, 0.711, 0.30):
    torus("Dial chapter rings", gold, (cx, dial_y - 0.055, cz), rr, 0.014, n=96)
for j in range(60):
    a = TAU * j / 60
    r1 = 0.822 if j % 5 == 0 else 0.90
    rod(
        "Minute index",
        ivory,
        (cx + r1 * cos(a), dial_y - 0.06, cz + r1 * sin(a)),
        (cx + 0.943 * cos(a), dial_y - 0.06, cz + 0.943 * sin(a)),
        0.016 if j % 5 == 0 else 0.008,
        n=6,
    )
text_obj("M E R I D I A N", (cx, dial_y - 0.07, cz + 0.47), 0.13, ivory)
text_obj("T I D E   /   0 7", (cx, dial_y - 0.07, cz - 0.48), 0.103, ivory)
for j, label in enumerate(("E", "H", "W", "L")):
    a = j * pi / 2
    text_obj(label, (cx + 0.77 * cos(a), dial_y - 0.07, cz + 0.77 * sin(a)), 0.10, ivory)
pointer_y = dial_y - C[1] - 0.12
mesh(
    "Rotor",
    gold,
    [
        (-0.16, pointer_y, 0.04),
        (0.658, pointer_y, 0.44),
        (0.033, pointer_y, -0.107),
        (-0.30, pointer_y, -0.20),
    ],
    [(0, 1, 2, 3)],
)
rod("Rotor", copper, (0, pointer_y - 0.07, 0), (0, pointer_y + 0.03, 0), 0.127, n=36)
for j in range(32):
    a = j * TAU / 32
    for rr in (1.0, 3.92):
        rod("Rotor", gold, W(a, rr, -0.82), W(a, rr, -0.88), 0.052, n=8)

# Salt foam traces the turning paddles at the waterline in short broken arcs.
foam = material("Sea foam", (0.44, 0.55, 0.49), rough=0.45)
for j in range(260):
    x = cx + rng.gauss(0, 0.84)
    y = C[1] - 0.35 + rng.gauss(0, 1.08)
    if x < 0.2:
        continue
    z = -1.263 + rng.random() * 0.013
    rod(
        "Tide ripples",
        foam,
        (x, y, z),
        (x + rng.uniform(0.033, 0.22), y + rng.uniform(-0.043, 0.043), z),
        rng.uniform(0.005, 0.016),
        0.002,
        n=5,
    )

group = "04 · Dock furniture"
# Numbered enamel station plates, cable looms, bronze elbow bends.
for x, y, z, w, body in [
    (-7.93, -2.36, 3.31, 4.3, "T I D E W O R K S"),
    (-5.4, 23.60, 5.9, 5.2, "M E R I D I A N   /   0 7"),
    (13.7, 6.63, 3.15, 3.6, "E A S T   L O C K"),
]:
    box("Maker plates", gold, (x, y, z), (w, 0.14, 0.63))
    box("Maker plates", enamel, (x, y - 0.08, z), (w - 0.095, 0.062, 0.54))
    text_obj(body, (x, y - 0.124, z), 0.267, ivory)
for x, y, height in [
    (-6.02, -1.94, 6.4),
    (-6.53, 6.44, 7.5),
    (10.98, 7.15, 6.0),
    (10.15, 14.1, 9.3),
]:
    line(
        "Rain leaders",
        copper,
        [
            (x, y - 0.20, height),
            (x, y - 0.4, height - 0.2),
            (x, y - 0.4, 0.65),
            (x + 0.25, y - 0.4, 0.35),
            (x + 0.65, y - 0.4, 0.35),
        ],
        0.12,
    )
    for z in (1.2, 2.9, 4.8):
        torus("Pipe clips", gold, (x, y - 0.4, z), 0.13, 0.025, "XY", 16)
for y, z in [(13.3, 8.3), (21, 9.7), (27, 10.6)]:
    line(
        "Messenger lines",
        iron,
        [(-8 + i, y + i * 0.065, z - 1.6 * sin(pi * i / 21)) for i in range(22)],
        0.019,
    )
    for i in range(3, 19, 3):
        x = -8 + i
        h = z - 1.6 * sin(pi * i / 21)
        rod("Pendant lamps", iron, (x, y + i * 0.065, h), (x, y + i * 0.065, h - 0.23), 0.019)
        rod(
            "Pendant lamps",
            light,
            (x, y + i * 0.065, h - 0.33),
            (x, y + i * 0.065, h - 0.22),
            0.056,
            0.08,
        )


# A riveted harbour launch moored to the right bank.
def launch(cx, cy):
    rings = []
    for dy, w in [
        (-3.4, 0.03),
        (-2.7, 0.82),
        (-1.6, 1.02),
        (1.4, 1.01),
        (2.65, 0.68),
        (3.05, 0.10),
    ]:
        rings.append(
            [
                (cx + w * k, cy + dy, z + 0.10 * (abs(dy) / 3.4) ** 3)
                for k, z in [
                    (-1, -0.60),
                    (-0.83, -1.11),
                    (-0.42, -1.45),
                    (0.42, -1.45),
                    (0.83, -1.11),
                    (1, -0.60),
                ]
            ]
        )
    for a, b in zip(rings, rings[1:]):
        for j in range(5):
            mesh("Harbour launch hull", enamel, [a[j], a[j + 1], b[j + 1], b[j]], [(0, 1, 2, 3)])
        mesh("Harbour launch deck", wood, [a[0], a[-1], b[-1], b[0]], [(0, 1, 2, 3)])
        for j in (0, 5):
            rod("Launch brightwork", gold, a[j], b[j], 0.055)
    box("Launch cabin", teal, (cx, cy + 0.25, -0.08), (1.27, 2.26, 1.02))
    box("Launch roof", wood, (cx, cy + 0.25, 0.52), (1.59, 2.53, 0.16))
    for xx in (-0.32, 0.32):
        box("Launch windscreens", glass, (cx + xx, cy - 0.897, 0.14), (0.48, 0.045, 0.45))
    for yy in (-0.4, 0.25, 0.90):
        box("Launch side glazing", glass, (cx - 0.65, cy + yy, 0.13), (0.035, 0.48, 0.42))
    rod("Launch funnel", copper, (cx, cy - 1.40, -0.58), (cx, cy - 1.4, 0.38), 0.19, 0.15, 16)


launch(7.7, 4.5)

# Stone foundations meet the water. Relief bondwork runs around the end walls.
box("Opposite quay", slate, (16.1, 17, -1.18), (12.1, 49, 1.35))
for j in range(47):
    y = -6 + j * 0.99
    box("Opposite quay coping", stone, (10.13, y, -0.47), (0.38, 0.962, 0.20))
for x, y, w, h in [
    (-8, -2, 5.4, 6.6),
    (-9, 6.5, 5.9, 8),
    (-8.9, 15, 7.2, 9),
    (-5.4, 24, 7.5, 8.1),
    (13.7, 7, 5.5, 6.4),
    (13.8, 14, 7, 9.9),
    (10.9, 23, 5.7, 8),
    (18.2, 25, 7.6, 10.6),
]:
    box("Damp plinth", slate, (x, y + 1.79, -0.41), (w + 0.11, 3.73, 1.0))
    for side in (-1, 1):
        xx = x + side * (w / 2 + 0.011)
        for row in range(int(h / 0.28)):
            for col in range(5):
                by = y + 0.32 + col * 0.70 + (row % 2) * 0.28
                if by > y + 3.46:
                    continue
                box("Brick bond", brick, (xx, by, row * 0.28 + 0.15), (0.064, 0.666, 0.252))
        for z in (0.26, h * 0.48, h - 0.21):
            box("Stringcourses", edge, (xx, y + 1.79, z), (0.23, 3.67, 0.12))
    for row in range(int(h / 0.30)):
        for k in range(int(w / 0.82)):
            xx = x - w / 2 + 0.44 + k * 0.82 + (row % 2) * 0.28
            if xx > x + w / 2 - 0.25:
                continue
            box(
                "Face brick texture",
                brick,
                (xx, y - 0.033, row * 0.30 + 0.15),
                (0.785, 0.059, 0.276),
            )
    # Articulated mansard seams and cast-iron snow fences make the roof edge readable.
    for k in range(int(w / 0.43)):
        xx = x - w / 2 + 0.2 + k * 0.43
        line(
            "Standing seams",
            copper,
            [(xx, y - 0.19, h + 0.245), (x + (xx - x) * 0.86, y + 0.72, h + 1.055)],
            0.018,
        )
    for xx in (x - w / 2 + 0.34, x + w / 2 - 0.34):
        for z in (h + 0.3, h + 0.8):
            rod("Roof cresting", iron, (xx, y - 0.03, h + 0.28), (xx, y - 0.03, z + 0.28), 0.026)
    rod(
        "Roof cresting",
        iron,
        (x - w / 2 + 0.32, y - 0.03, h + 0.67),
        (x + w / 2 - 0.32, y - 0.03, h + 0.67),
        0.026,
    )

# Navigation pennants, cut with a swallow tail and modelled with a wind-filled profile.
ochre = material("Cinnabar canvas", (0.55, 0.103, 0.035), (0.25, 0.041, 0.018), 0.84, 0, 9, 0.025)
for x, y, z in [(-5.05, 0.36, 5.45), (-5.25, 8.3, 6.2), (10.31, 11.0, 6.23)]:
    side = 1 if x < 0 else -1
    rod(
        "Flagstaff",
        gold,
        (x - 0.24 * side, y, z - 0.28),
        (x + side * 1.71, y, z + 0.12),
        0.046,
        0.028,
    )
    for j in range(12):
        a = j / 12
        b = (j + 1) / 12

        def flag(u, v):
            tip = 0.39 * max(0, 1 - abs(u - 0.5) * 2)
            return (
                x + side * (0.14 + u * 1.48) + 0.09 * sin(v * 2),
                y + 0.16 * sin(7 * u + v * 1.1),
                z + 0.04 + u * 0.19 - v * (1.68 - tip),
            )

        for k in range(6):
            lo = k / 6
            hi = (k + 1) / 6
            mesh(
                "Signal flags",
                ivory if k == 1 else ochre,
                [flag(a, lo), flag(b, lo), flag(b, hi), flag(a, hi)],
                [(0, 1, 2, 3)],
            )

# Cast iron wall brackets carry warm lamps over the darker stretch of paving.
for x, y, z in [(-5.18, 1.0, 3.5), (-5.81, 8.6, 3.7), (-5.1, 15.7, 4.0)]:
    rod("Swan neck brackets", iron, (x - 0.3, y, z), (x + 0.87, y, z + 0.12), 0.058)
    line(
        "Swan neck brackets",
        gold,
        [(x - 0.24, y, z - 0.47), (x + 0.46, y, z - 0.12), (x + 0.71, y, z + 0.10)],
        0.036,
    )
    rod("Workshop lamps", teal, (x + 0.78, y, z - 0.06), (x + 0.78, y, z + 0.13), 0.30, 0.07, 24)
    rod("Workshop lamps", light, (x + 0.78, y, z - 0.22), (x + 0.78, y, z - 0.05), 0.09, 0.135, 16)


# Each plume has a soft density envelope and a noise field that drifts during the walk.
def plume(name, loc, dimensions, density):
    global group
    part = "Steam / " + name
    m = bpy.data.materials.new(part)
    m.use_nodes = True
    materials[part] = m
    t = m.node_tree
    t.nodes.remove(t.nodes.get("Principled BSDF"))
    ns = t.nodes

    def connect(n, idx, value):
        if isinstance(value, bpy.types.NodeSocket):
            t.links.new(value, n.inputs[idx])
        else:
            n.inputs[idx].default_value = value

    def mathnode(op, a, b):
        n = ns.new("ShaderNodeMath")
        n.operation = op
        connect(n, 0, a)
        connect(n, 1, b)
        return n.outputs[0]

    tc = ns.new("ShaderNodeTexCoord").outputs["Generated"]
    sep = ns.new("ShaderNodeSeparateXYZ")
    connect(sep, 0, tc)
    z = sep.outputs["Z"]
    dx = mathnode(
        "SUBTRACT", sep.outputs["X"], mathnode("ADD", 0.26, mathnode("MULTIPLY", z, 0.45))
    )
    dy = mathnode("SUBTRACT", sep.outputs["Y"], 0.5)
    dist = mathnode("ADD", mathnode("MULTIPLY", dx, dx), mathnode("MULTIPLY", dy, dy))
    shape = mathnode(
        "MAXIMUM",
        0,
        mathnode(
            "SUBTRACT",
            1,
            mathnode("DIVIDE", dist, mathnode("ADD", 0.013, mathnode("MULTIPLY", z, 0.12))),
        ),
    )
    noise = ns.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    connect(noise, 0, tc)
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 4
    for f, val in ((1, 0), (312, 1.2)):
        noise.inputs["W"].default_value = val
        noise.inputs["W"].keyframe_insert("default_value", frame=f)
    fleck = mathnode("MAXIMUM", 0, mathnode("SUBTRACT", noise.outputs["Fac"], 0.36))
    ds = mathnode(
        "MULTIPLY",
        density,
        mathnode("MULTIPLY", mathnode("MULTIPLY", shape, fleck), mathnode("SUBTRACT", 1, z)),
    )
    vol = ns.new("ShaderNodeVolumeScatter")
    vol.inputs["Color"].default_value = (0.85, 0.85, 0.82, 1)
    connect(vol, "Density", ds)
    vol.inputs["Anisotropy"].default_value = 0.28
    t.links.new(vol.outputs[0], ns.get("Material Output").inputs["Volume"])
    box(part, part, loc, dimensions)


plume("Pressure vent", (5.98, 14.4, 2.15), (3.1, 2.4, 6.1), 2.2)
plume("East stack", (12.3, 37, 19.5), (4.5, 3.4, 5.5), 1.3)
plume("Boathouse flue", (-12.4, 19, 17.1), (3.4, 2.5, 4.5), 1.45)

# Secondary toothed drive and access platform on the far pier.
for xx, zz, rr, teeth in [(7.49, 2.52, 1.08, 36), (9.08, 2.83, 0.56, 19)]:
    yy = 13.92
    for zoff in (-0.12, 0.12):
        torus("Pinion wheels", copper, (xx, yy + zoff, zz), rr, 0.095, n=96)
    for j in range(teeth):
        a = TAU * j / teeth
        axis = Vector((0, 1, 0))
        radial = Vector((cos(a), 0, sin(a)))
        tan = Vector((-sin(a), 0, cos(a)))
        box(
            "Cut pinion teeth",
            gold,
            (xx + rr * cos(a), yy, zz + rr * sin(a)),
            (0.108, 0.34, 0.29),
            (tan, axis, radial),
        )
        if j % 5 == 0:
            rod(
                "Pinion spokes", teal, (xx, yy, zz), (xx + rr * cos(a), yy, zz + rr * sin(a)), 0.067
            )
    rod("Pinion hubs", gold, (xx, yy - 0.24, zz), (xx, yy + 0.58, zz), 0.18, n=24)
    rod("Far jack stand", iron, (xx, yy + 0.38, -0.80), (xx, yy + 0.38, zz), 0.13, n=12)
box("Service gantry", wood, (8.24, 14.7, 0.22), (4.1, 1.4, 0.21))
for xx in (6.28, 7.58, 8.88, 10.18):
    rod("Gantry rails", iron, (xx, 15.2, 0.30), (xx, 15.2, 1.38), 0.044)
rod("Gantry rails", gold, (6.25, 15.2, 1.37), (10.2, 15.2, 1.37), 0.05)

# Small metal inlays and puddles interrupt broad stretches of wet stone.
pool = material("Still rainwater", (0.10, 0.135, 0.141), rough=0.09, metal=0.50)
for j in range(38):
    x = rng.uniform(-5.6, -1.02)
    y = rng.uniform(-16, 18)
    a = rng.uniform(0.25, 0.97)
    b = rng.uniform(0.12, 0.38)
    ring = []
    for k in range(35):
        ang = TAU * k / 35
        n = 1 + 0.14 * sin(ang * 3 + j) + 0.11 * cos(ang * 7 - j)
        ring.append((x + a * n * cos(ang), y + b * n * sin(ang), 0.034))
    mesh("Rain puddles", pool, ring, [tuple(range(35))])
for y in (-10.2, 3.8, 18.3):
    x = -3.20
    rod("Inspection ports", iron, (x, y, 0.043), (x, y, 0.051), 0.52, n=64)
    for rr in (0.46, 0.36, 0.15):
        torus("Inspection ports", copper, (x, y, 0.058), rr, 0.012, "XY", 64, 6)
    for k in range(12):
        a = k * TAU / 12
        rod(
            "Inspection ports",
            gold,
            (x + 0.34 * cos(a), y + 0.34 * sin(a), 0.059),
            (x + 0.43 * cos(a), y + 0.43 * sin(a), 0.059),
            0.015,
            n=6,
        )

leaf = material("Salt ivy", (0.111, 0.188, 0.095), (0.029, 0.069, 0.047), 0.62, 0, 9)
for bx, by, h in [
    (-5.31, -0.9, 5.3),
    (-5.32, 0.56, 5.9),
    (-6.0, 7.9, 5.1),
    (10.90, 7.3, 4.2),
    (-5.32, 14.85, 5.7),
]:
    for stem in range(7):
        x = bx + rng.uniform(-0.11, 0.12)
        y = by + rng.uniform(-0.58, 0.58)
        length = rng.uniform(0.28, 1.8)
        for k in range(19):
            u = k / 18
            yy = y + 0.12 * sin(5 * u + stem)
            zz = h - length * u
            off = rng.choice((-1, 1))
            size = rng.uniform(0.035, 0.091)
            mesh(
                "Ivy sprays",
                leaf,
                [
                    (x, yy, zz),
                    (x + 0.022, yy + off * size * 0.66, zz + size * 0.46),
                    (x + 0.07, yy + off * size * 1.56, zz + 0.03),
                    (x + 0.035, yy + off * size * 0.73, zz - size * 0.4),
                ],
                [(0, 1, 2), (0, 2, 3)],
            )

# Stepped distant sea cliffs and architectural silhouettes.
group = "05 · Outer harbour"
for i in range(62):
    x = -100 + i * 3.35
    y = rng.uniform(58, 85)
    h = rng.uniform(3.2, 7.8) + 2.5 * sin(x * 0.13)
    rod(
        "Basalt horizon",
        haze,
        (x, y, -2),
        (x + 0.6, y, h),
        rng.uniform(4.5, 7.4),
        rng.uniform(2, 4.5),
        9,
    )
for i in range(34):
    x = rng.uniform(-58, 55)
    y = rng.uniform(47, 64)
    h = rng.uniform(6, 14)
    box("Skyline warehouses", slate, (x, y, h / 2), (rng.uniform(1.7, 4.3), 3.7, h))
    if i % 3 == 0:
        rod("Skyline turrets", teal, (x, y, h), (x, y, h + 2.8), 1.25, 0, 8)

# Small gliding terns carry the eye along the canal.
group = "06 · Harbour terns"
for i in range(7):
    name = "Tern %02d" % i
    bird = empty(name + " | flight", (0, 0, 0))
    parents[name] = bird
    for s in (-1, 1):
        mesh(
            name,
            ivory,
            [
                (0, -0.16, 0),
                (s * 0.39, 0.04, 0.16),
                (s * 0.82, 0.23, 0.09),
                (s * 0.35, 0.19, 0.085),
                (0, 0.12, -0.02),
            ],
            [(0, 1, 3), (1, 2, 3), (0, 3, 4)],
        )
    for f in (1, 105, 210, 312):
        t = (f - 1) / 24
        bird.location = (
            -8 + i * 1.24 + t * 0.91 + 1.62 * sin(i * 3.1),
            22 + i * 1.28 - t * 0.34,
            9 + 0.92 * sin(i * 1.97) + 0.37 * sin(t * 0.71 + i),
        )
        bird.rotation_euler = (0.08 * sin(t + i), 0.16 * sin(t * 0.72 + i), -0.42)
        bird.keyframe_insert("location", frame=f)
        bird.keyframe_insert("rotation_euler", frame=f)

for (coll, part, mat), (vs, fs) in buckets.items():
    data = bpy.data.meshes.new(part + " / " + mat)
    data.from_pydata(vs, [], fs)
    data.materials.append(materials[mat])
    data.update()
    ob = bpy.data.objects.new(data.name, data)
    collection(coll).objects.link(ob)
    if part in parents:
        ob.parent = parents[part]
    if part in {
        "Meridian rotor",
        "Bearing bosses",
        "Rotor",
        "Stack bands",
        "Lantern glazing bars",
        "Tide scale",
        "Scale graduations",
    }:
        for poly in data.polygons:
            if len(poly.vertices) == 4:
                poly.use_smooth = True

# Directional painted sky with a warm solar aureole, striated clouds and cool zenith.
world = bpy.data.worlds.new("Estuary · evening sky")
scene.world = world
world.use_nodes = True
tree = world.node_tree
nodes = tree.nodes
link = tree.links.new


def node(kind):
    return nodes.new(kind)


def wire(socket, value):
    if isinstance(value, bpy.types.NodeSocket):
        link(value, socket)
    else:
        socket.default_value = value


def calc(op, a, b):
    n = node("ShaderNodeMath")
    n.operation = op
    wire(n.inputs[0], a)
    wire(n.inputs[1], b)
    return n.outputs[0]


def mix(f, a, b):
    n = node("ShaderNodeMixRGB")
    wire(n.inputs[0], f)
    wire(n.inputs[1], a)
    wire(n.inputs[2], b)
    return n.outputs[0]


def ramp(inp, stops):
    n = node("ShaderNodeValToRGB")
    wire(n.inputs[0], inp)
    cr = n.color_ramp
    cr.elements.remove(cr.elements[1])
    for i, (p, c) in enumerate(stops):
        el = cr.elements[0] if i == 0 else cr.elements.new(p)
        el.position = p
        el.color = (*c, 1)
    return n.outputs[0]


direction = node("ShaderNodeTexCoord").outputs["Generated"]
sep = node("ShaderNodeSeparateXYZ")
wire(sep.inputs[0], direction)
elev = sep.outputs["Z"]
sky = ramp(
    elev,
    [
        (0, (1.25, 0.67, 0.37)),
        (0.12, (1.10, 0.61, 0.36)),
        (0.32, (0.53, 0.61, 0.66)),
        (0.60, (0.20, 0.36, 0.53)),
        (1, (0.085, 0.19, 0.32)),
    ],
)
scale = node("ShaderNodeVectorMath")
scale.operation = "MULTIPLY"
wire(scale.inputs[0], direction)
scale.inputs[1].default_value = (3.9, 5.4, 11.5)
noise = node("ShaderNodeTexNoise")
wire(noise.inputs[0], scale.outputs[0])
noise.inputs["Scale"].default_value = 1.7
noise.inputs["Detail"].default_value = 5.5
noise.inputs["Distortion"].default_value = 0.36
cloud = ramp(
    noise.outputs["Fac"],
    [
        (0.36, (0, 0, 0)),
        (0.51, (0.07, 0.07, 0.07)),
        (0.64, (0.58, 0.58, 0.58)),
        (0.75, (0.84, 0.84, 0.84)),
    ],
)
sky = mix(cloud, sky, (0.34, 0.32, 0.34, 1))
sunvec = Vector((0.12, 1, 0.237)).normalized()
dot = node("ShaderNodeVectorMath")
dot.operation = "DOT_PRODUCT"
wire(dot.inputs[0], direction)
dot.inputs[1].default_value = sunvec
halo = calc("POWER", calc("MAXIMUM", dot.outputs["Value"], 0), 85)
sky = mix(calc("MULTIPLY", halo, 0.62), sky, (2.6, 1.36, 0.54, 1))
disc = calc("GREATER_THAN", dot.outputs["Value"], 0.99991)
sky = mix(disc, sky, (19, 12, 5, 1))
bg = nodes.get("Background")
wire(bg.inputs["Color"], sky)
bg.inputs["Strength"].default_value = 0.68
sun = bpy.data.lights.new("Late sun", "SUN")
sun.energy = 3.4
sun.angle = 0.041
sun.color = (1, 0.76, 0.53)
ob = bpy.data.objects.new("Late sun", sun)
collection("07 · Light and camera").objects.link(ob)
ob.rotation_euler = (-sunvec).to_track_quat("-Z", "Y").to_euler()
for name, pos, target, energy, color, size in [
    ("Reflected sky · canal", (5, -3, 9), (3, 12, 3), 1950, (0.58, 0.78, 1), 10),
    ("Sunlit quay bounce", (-3, 6, 6), (3.5, 12, 3), 1150, (1, 0.70, 0.38), 6),
]:
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    collection("07 · Light and camera").objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

# Modest aerial perspective using the Cycles mist pass, then photographic halation.
scene.view_layers[0].use_pass_mist = True
world.mist_settings.start = 4
world.mist_settings.depth = 96
world.mist_settings.falloff = "LINEAR"
nt = bpy.data.node_groups.new("Estuary · atmospheric finish", "CompositorNodeTree")
scene.compositing_node_group = nt
nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = nt.nodes.new("CompositorNodeRLayers")
out = nt.nodes.new("NodeGroupOutput")
fog = nt.nodes.new("ShaderNodeMath")
fog.operation = "MULTIPLY"
fog.inputs[1].default_value = 0.27
nt.links.new(rl.outputs["Mist"], fog.inputs[0])
blend = nt.nodes.new("ShaderNodeMix")
blend.data_type = "RGBA"
nt.links.new(fog.outputs[0], blend.inputs[0])
nt.links.new(rl.outputs["Image"], blend.inputs[6])
blend.inputs[7].default_value = (0.73, 0.55, 0.42, 1)
glare = nt.nodes.new("CompositorNodeGlare")
glare.inputs["Type"].default_value = "Fog Glow"
glare.inputs["Strength"].default_value = 0.18
nt.links.new(blend.outputs[2], glare.inputs["Image"])
nt.links.new(glare.outputs["Image"], out.inputs["Image"])
for idx, n in enumerate((rl, fog, blend, glare, out)):
    n.location = (idx * 225, 0)

cam = bpy.data.cameras.new("Promenade · 26 mm")
cam.lens = 26
cam.sensor_width = 36
cam.clip_end = 220
camera = bpy.data.objects.new("Walking camera", cam)
collection("07 · Light and camera").objects.link(camera)
scene.camera = camera
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 312
for f in range(1, 313):
    t = (f - 1) / 24
    u = t / 13
    step = TAU * 1.67 * t
    pos = Vector(
        (
            -3.34 + 0.42 * sin(u * pi) + 0.027 * sin(step * 0.5),
            -12.5 + 1.12 * t,
            1.67 - 0.025 * cos(step),
        )
    )
    aim = Vector((2.3 + 1.36 * u, 13.5, 3.75 + 0.70 * u))
    camera.location = pos
    rot = (aim - pos).to_track_quat("-Z", "Y").to_euler()
    rot.z += 0.003 * sin(step * 0.5)
    rot.x += 0.002 * cos(step)
    camera.rotation_euler = rot
    camera.keyframe_insert("location", frame=f)
    camera.keyframe_insert("rotation_euler", frame=f)
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
except RuntimeError:
    scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 3
scene.render.use_persistent_data = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 20
scene.view_settings.view_transform = "AgX"
scene.render.filepath = "//../work/frames/"
scene.frame_set(1)
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
bpy.context.preferences.filepaths.save_version = 0
(ROOT / "scene").mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "scene" / "Tideworks_01.blend"), compress=True)
print("TIDEWORKS READY", len(scene.objects), scene.cycles.device, flush=True)
