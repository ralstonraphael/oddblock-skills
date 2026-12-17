"""Closed, textured mesh primitives with explicit anatomical ownership."""

import json
import math
import re
from contextlib import contextmanager
from math import copysign, cos, pi, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler
from mathutils import Matrix as M
from mathutils import Vector as V

P = Path(__file__).resolve().parent
AT = json.loads((P.parent / "assets" / "atlas.json").read_text())


def pixel(name, u, v):
    if name not in AT["tiles"]:
        raise ValueError(f"No tile {name!r}. See references/tiles.png")
    if not (0 <= u <= 1 and 0 <= v <= 1):
        raise ValueError(f"UV outside {name}: {(u, v)}")
    corner = AT["tiles"][name]
    return tuple(
        (origin + 0.2 + (AT["tile"] - 0.4) * c) / n
        for origin, c, n in zip(corner, (u, v), AT["size"])
    )


def select(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


octa = [
    (-0.56, -1),
    (0.56, -1),
    (1, -0.51),
    (1, 0.51),
    (0.60, 1),
    (-0.60, 1),
    (-1, 0.51),
    (-1, -0.51),
]
eyeform = [
    (-0.94, -0.44),
    (-0.62, -0.9),
    (0.51, -0.9),
    (1, -0.33),
    (1, 0.66),
    (0.67, 0.97),
    (-0.48, 0.91),
    (-1, 0.45),
]
diamond = [(0, -1), (1, 0), (0, 1), (-1, 0)]


def rot(angles):
    return Euler([radians(a) for a in angles]).to_matrix()


def flat(t):
    return t if isinstance(t, str) else t[0]


class Model:
    def __init__(self, name):
        self.name = name
        self.points = []
        self.faces = []
        self.uv = []
        self.groups = []
        self.xf = M.Identity(4)
        self.bones = {"Root": (V((0, 0, 0)), None), "Body": (V((0, 0, 1.5)), "Root")}
        self.curr = "Body"
        self.remap = {}
        self.used = set()
        self.targets = {}

    def body_pivot(self, point):
        self.bones["Body"] = (self.xf @ V(point), "Root")

    @contextmanager
    def part(self, name, pivot, parent=None, tip=None):
        """Bind geometry in the block to a new joint. Nest blocks to parent automatically."""
        prior = self.curr
        self.use(self.bone(name, pivot, parent or prior))
        if tip is not None:
            self.targets[name] = self.xf @ V(tip)
        try:
            yield name
        finally:
            self.curr = prior

    def chain(self, prefix, path, radii, colors, n=8, axis=(1, 0, 0), stride=2):
        """Rig a curved mesh with linked pivots every stride rings. Return owner per ring."""
        if stride < 1 or len(path) < 2:
            raise ValueError("A chain needs positive stride and two or more centers")
        owner = self.curr
        groups = []
        for i, pt in enumerate(path):
            if i % stride == 0 and i < len(path) - 1:
                owner = self.bone(f"{prefix}_{i // stride + 1:02}", pt, owner)
                self.targets[owner] = self.xf @ V(path[min(i + stride, len(path) - 1)])
            groups.append(owner)
        self.sweep(path, radii, colors, n, axis, weights=groups)
        return groups

    @contextmanager
    def bind(self, name):
        prior = self.curr
        self.use(name)
        try:
            yield name
        finally:
            self.curr = prior

    def twins(self):
        """Loop over two reflected frames. Use positive X coordinates in both."""
        start = self.xf.copy()
        try:
            for sign, tag in [(1, "L"), (-1, "R")]:
                self.xf = start @ M.Diagonal((sign, 1, 1, 1))
                yield tag
        finally:
            self.xf = start

    def bone(self, name, pivot, parent="Body"):
        if (
            parent not in self.bones
            or name in self.bones
            or not re.fullmatch("[A-Za-z][A-Za-z0-9_]{0,47}", name)
        ):
            raise ValueError(f"Check name, uniqueness and parent: {name!r} under {parent!r}")
        self.bones[name] = (self.xf @ V(pivot), parent)
        return name

    def use(self, name):
        assert name in self.bones, name
        self.curr = name

    def verts(self, points):
        ids = []
        for p in points:
            ids.append(len(self.points))
            self.points.append(self.xf @ V(p))
            self.groups.append(self.curr)
        return ids

    def face(self, indices, tile, uvs):
        assert len(uvs) == len(indices) and len(indices) <= 4
        self.faces.append(indices)
        self.used.add(tile)
        self.uv.extend(pixel(self.remap.get(tile, tile), u, v) for u, v in uvs)

    def cap(self, a, tile, uv=None):
        if uv is None:
            uv = [
                (0.5 + 0.49 * cos(i * 2 * pi / len(a)), 0.5 + 0.49 * sin(i * 2 * pi / len(a)))
                for i in range(len(a))
            ]
        if len(a) <= 4:
            self.face(a, tile, uv)
        else:
            for j in range(1, len(a) - 1):
                self.face([a[0], a[j], a[j + 1]], tile, [uv[0], uv[j], uv[j + 1]])

    def join(self, a, b, tileset, full=False, band=None):
        for j in range(len(a)):
            k = (j + 1) % len(a)
            tile = tileset if isinstance(tileset, str) else tileset[j]
            length = lambda i, j: (self.points[i] - self.points[j]).length
            w = min(1, (length(a[j], a[k]) + length(b[j], b[k])) * 0.59)
            h = min(1, (length(a[j], b[j]) + length(a[k], b[k])) * 0.59)
            if (
                full
                or tile.endswith(("Plate", "Blade", "Gem"))
                or tile in ("gilt", "belly", "gem", "plate", "band", "vent", "forehead")
            ):
                w = h = 1
            u = 0.5 - w * 0.5
            v, t = band or (0.5 - h * 0.5, 0.5 + h * 0.5)
            self.face([a[j], a[k], b[k], b[j]], tile, [(u, v), (1 - u, v), (1 - u, t), (u, t)])

    def sweep(
        self, path, r, tileset, n=8, axis=(1, 0, 0), prof=None, caps=None, full=False, weights=None
    ):
        path = list(map(V, path))
        rings = []
        x = V(axis)
        old = self.curr
        assert len(path) > 1 and all((b - a).length > 1e-6 for a, b in zip(path, path[1:])), (
            "Repeated or missing sweep center"
        )
        assert len(path) == len(r) and (isinstance(tileset, str) or len(tileset) == len(path) - 1), (
            len(path),
            r,
            tileset,
        )
        shape = prof or [(cos((j + 0.5) * 2 * pi / n), sin((j + 0.5) * 2 * pi / n)) for j in range(n)]
        for i, (o, s) in enumerate(zip(path, r)):
            if weights:
                self.curr = weights[i]
            tangent = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
            if abs(x.normalized().dot(tangent)) > 0.996:
                x = tangent.orthogonal()
            z = x.cross(tangent).normalized()
            x = tangent.cross(z).normalized()
            if isinstance(s, (int, float)):
                s = (s, s)
            assert min(s) > 0 and x.length > 0.5
            a = self.verts([o + x * (u * s[0]) + z * (v * s[1]) for u, v in shape])
            rings.append(a)
            if i:
                self.join(rings[-2], a, tileset if isinstance(tileset, str) else tileset[i - 1], full)
        caps = caps or (
            flat(flat(tileset)),
            flat(tileset[-1]) if not isinstance(tileset, str) else tileset,
        )
        self.cap(rings[0], caps[0])
        self.cap(rings[-1], caps[1])
        self.curr = old
        return rings

    def loft(self, levels, sides, shape=octa, cap=None):
        rings = []
        for i, (x, y, z, s, t) in enumerate(levels):
            a = self.verts([(x + u * s, y + v * t, z) for u, v in shape])
            rings.append(a)
            if i:
                self.join(rings[-2], a, sides if isinstance(sides, str) else sides[i - 1])
        cap = cap or (flat(flat(sides)), flat(sides[-1]) if not isinstance(sides, str) else sides)
        self.cap(rings[0], cap[0])
        self.cap(rings[-1], cap[1])
        return rings

    def plate(self, center, right, up, shape, depth, top, edge, back="edge", taper=0.92):
        c = V(center)
        x, y = V(right), V(up)
        z = x.cross(y).normalized() * depth
        if depth <= 0 or z.length == 0 or taper <= 0:
            raise ValueError("Plate needs positive depth and taper and independent right/up axes")
        a = self.verts([c + x * i + y * j for i, j in shape])
        b = self.verts([c + z + (x * i + y * j) * taper for i, j in shape])
        uv = [((i + 1) / 2, (j + 1) / 2) for i, j in shape]
        self.join(a, b, edge)
        self.cap(a, back, uv)
        self.cap(b, top, uv)

    def eye(self, pos, r, yaw=0, kind="eye"):
        q = rot((0, 0, yaw))
        self.plate(pos, q @ V((r * 1.13, 0, 0)), (0, 0, r), eyeform, r * 0.155, kind, "ink", "ink", 1)

    def rod(self, a, b, r1, r2, tile, n=8):
        self.sweep([a, b], [r1, r2], tile, n)

    def box(self, pos, halfsizes, tile, rot=(0, 0, 0)):
        q = globals()["rot"](rot)
        x, y, z = halfsizes
        self.plate(
            V(pos) - q @ V((0, 0, z)),
            q @ V((x, 0, 0)),
            q @ V((0, y, 0)),
            [(-1, -1), (1, -1), (1, 1), (-1, 1)],
            2 * z,
            tile,
            tile,
            tile,
            1,
        )

    def ball(self, pos, radii, tile, rot=(0, 0, 0), power=0.75, n=12, rings=6):
        q = globals()["rot"](rot)
        p = V(pos)

        def g(t):
            return copysign(abs(t) ** power, t) if abs(t) > 0.000001 else 0.0

        def v(x, y, z):
            return p + q @ V((radii[0] * x, radii[1] * y, radii[2] * z))

        if n < 3 or rings < 3 or len(radii) != 3 or min(radii) <= 0 or power <= 0:
            raise ValueError("Use n and rings of at least 3, three positive radii and positive power")
        initial = last = None
        low, high = self.verts([v(0, 0, -1), v(0, 0, 1)])
        for i in range(1, rings):
            h = i * pi / rings - pi / 2
            w = g(cos(h))
            a = self.verts(
                [
                    v(w * g(cos(j * 2 * pi / n)), w * g(sin(j * 2 * pi / n)), g(sin(h)))
                    for j in range(n)
                ]
            )
            if i == 1:
                initial = a
            else:
                self.join(last, a, tile)
            last = a
        for a, pole in [(initial, low), (last, high)]:
            for j in range(n):
                self.face([a[j - 1], a[j], pole], tile, [(0.36, 0.36), (0.64, 0.36), (0.5, 0.64)])

    def leaf(self, a, b, w, d, tile, normal=(0, -1, 0), edge=None):
        a, b = V(a), V(b)
        direction = (b - a).normalized()
        x = direction.cross(V(normal)).normalized()
        if x.length < 0.01:
            x = direction.orthogonal().normalized()
        self.plate(
            a.lerp(b, 0.5),
            x * w,
            (b - a) * 0.5,
            [
                (0, -1),
                (0.71, -0.72),
                (1, -0.25),
                (0.83, 0.28),
                (0.36, 0.79),
                (0, 1),
                (-0.36, 0.79),
                (-0.83, 0.28),
                (-1, -0.25),
                (-0.71, -0.72),
            ],
            d,
            tile,
            edge or tile,
            tile,
            0.87,
        )

    def finish(self, mat):
        name = self.name
        if not self.points or len(self.bones) < 3:
            raise ValueError("Build geometry and at least one child joint under Body")
        if set(self.groups) - self.bones.keys() or "Root" in self.groups:
            raise ValueError("Missing joint or geometry bound to Root")
        if self.remap.keys() - self.used:
            raise ValueError(f"Unused tile remaps: {self.remap.keys() - self.used}")
        if any(not math.isfinite(t) for p in self.points for t in p):
            raise ValueError("Nonfinite vertex")
        unused = set(self.bones) - set(self.groups) - {p for _, p in self.bones.values()}
        if unused:
            raise ValueError(
                f"Empty end joints: {sorted(unused)}. Add their geometry in m.part() or remove them."
            )
        col = bpy.data.collections.new("COL_" + name)
        bpy.context.scene.collection.children.link(col)
        floor = min(p.z for p in self.points)
        for p in self.points:
            p.z -= floor
        me = bpy.data.meshes.new("Geo_" + name)
        me.from_pydata(self.points, [], self.faces)
        me.update()
        assert not me.validate(), name
        uv = me.uv_layers.new(name="UVMap")
        assert len(uv.data) == len(self.uv)
        for loop, p in zip(uv.data, self.uv):
            loop.uv = p
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(f.calc_area() > 1e-10 for f in bm.faces), (
            "Degenerate face, check profile, depth and radii"
        )
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = bpy.data.objects.new("SM_" + name, me)
        col.objects.link(ob)
        me.materials.append(mat)
        select(ob)
        bpy.ops.object.shade_flat()
        data = bpy.data.armatures.new("Skeleton_" + name)
        arm = bpy.data.objects.new("ARM_" + name, data)
        col.objects.link(arm)
        data.display_type = "OCTAHEDRAL"
        arm.show_in_front = True
        select(arm)
        bpy.ops.object.mode_set(mode="EDIT")
        for nm, (pt, par) in self.bones.items():
            b = data.edit_bones.new(nm)
            b.head = pt - V((0, 0, floor if par else 0))
            b.tail = (
                self.targets[nm] - V((0, 0, floor))
                if nm in self.targets
                else b.head + V((0, 0, 0.34 if not par else 0.23))
            )
            if (b.tail - b.head).length < 0.0001:
                raise ValueError(f"Zero length joint {nm}")
            if par:
                b.parent = data.edit_bones[par]
        bpy.ops.object.mode_set(mode="OBJECT")
        for nm in self.bones:
            ix = [i for i, g in enumerate(self.groups) if g == nm]
            if ix:
                ob.vertex_groups.new(name=nm).add(ix, 1, "REPLACE")
        ob.parent = arm
        ob.modifiers.new("Skin", "ARMATURE").object = arm
        select(ob)
        arm.select_set(True)
        bpy.context.view_layer.update()
        if len(data.bones) != len(self.bones):
            raise ValueError("Blender discarded a bone")
        return ob, arm
