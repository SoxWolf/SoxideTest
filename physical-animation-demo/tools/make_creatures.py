#!/usr/bin/env python3
"""Writes the demo's creatures: skinned .glb files with an idle animation.

    python3 tools/make_creatures.py

Needs numpy. Every creature is a list of bones with a tapered capsule each;
change the numbers and run it again to get another creature.
"""
import json
import struct
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "contents" / "meshes"
UP = np.array([0.0, 1.0, 0.0])


def turn(axis, degrees):
    a = np.radians(degrees) / 2
    axis = np.asarray(axis, float)
    return np.array([*(axis / np.linalg.norm(axis) * np.sin(a)), np.cos(a)])


def mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    ])


def inverse(q):
    return q * np.array([-1, -1, -1, 1])


def matrix(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def along(d):
    """The turn that points +Y along `d`, as modelling tools lay bones."""
    d = d / np.linalg.norm(d)
    if d[1] < -0.9999:
        return turn([1, 0, 0], 180)
    q = np.array([*np.cross(UP, d), 1 + d[1]])
    return q / np.linalg.norm(q)


class Creature:
    def __init__(self, name, colors):
        self.name, self.colors = name, colors
        self.bones, self.index = [], {}
        self.vertices = {c: ([], [], [], [], []) for c in colors}
        self.sway = []

    def bone(self, name, parent, at, to, r0=None, r1=None, color="body", flat=1.0, near=0.18):
        at, to = np.array(at, float), np.array(to, float)
        up = self.index.get(parent)
        self.index[name] = len(self.bones)
        self.bones.append((name, up, at, along(to - at)))
        if r0 is not None:
            self.capsule(len(self.bones) - 1, up, at, to, r0, r0 if r1 is None else r1, color, flat, near)

    def capsule(self, bone, up, a, b, r0, r1, color, flat, near):
        P, N, J, W, I = self.vertices[color]
        q = along(b - a)
        m, long = matrix(q), np.linalg.norm(b - a)
        # The section is `flat` times as deep as it is wide, front to back.
        front = np.array([0.0, 0.0, 1.0])
        rings, around, start = [], 20, len(P)
        for k in range(7):
            t = np.pi / 2 * k / 6
            rings.append((-np.cos(t) * r0, np.sin(t) * r0, -np.cos(t)))
        for k in range(1, 6):
            t = k / 6
            rings.append((long * t, r0 + (r1 - r0) * t, (r0 - r1) / max(long, 1e-6)))
        for k in range(7):
            t = np.pi / 2 * k / 6
            rings.append((long + np.sin(t) * r1, np.cos(t) * r1, np.sin(t)))
        for y, r, ny in rings:
            for i in range(around):
                t = 2 * np.pi * i / around
                out = m @ np.array([np.cos(t), 0, np.sin(t)])
                n = out * np.sqrt(max(0, 1 - min(1, ny * ny))) + m @ UP * ny
                p = out * r
                p = p + front * (p @ front) * (flat - 1)
                n = n + front * (n @ front) * (1 / flat - 1)
                P.append(a + m @ UP * y + p)
                N.append(n / max(np.linalg.norm(n), 1e-9))
                part = np.clip(0.5 - y / max(long, 1e-6) / near * 0.5, 0, 0.5) if up is not None else 0
                J.append([bone, up or 0, 0, 0])
                W.append([1 - part, part, 0, 0])
        for k in range(len(rings) - 1):
            for i in range(around):
                a0, a1 = start + k * around + i, start + k * around + (i + 1) % around
                b0, b1 = a0 + around, a1 + around
                I.extend([a0, b0, a1, a1, b0, b1])

    def idle(self, name, axis, degrees, speed=1, phase=0.0):
        """Sway a bone about a world axis, `speed` times per loop."""
        self.sway.append((name, axis, degrees, speed, phase))

    def write(self, seconds=4.0, keys=33):
        blob, views, accessors = bytearray(), [], []

        def put(array, kind, component, target=None, bounds=False):
            data = array.tobytes()
            while len(blob) % 4:
                blob.append(0)
            view = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)}
            if target:
                view["target"] = target
            views.append(view)
            blob.extend(data)
            item = {"bufferView": len(views) - 1, "componentType": component,
                    "count": len(array), "type": kind}
            if bounds:
                flat = array.reshape(len(array), -1)
                item["min"], item["max"] = flat.min(0).tolist(), flat.max(0).tolist()
            accessors.append(item)
            return len(accessors) - 1

        nodes, binds = [], []
        for name, up, at, q in self.bones:
            if up is None:
                t, r = at, q
            else:
                _, _, pat, pq = self.bones[up]
                t, r = matrix(pq).T @ (at - pat), mul(inverse(pq), q)
            nodes.append({"name": name, "translation": t.tolist(), "rotation": r.tolist()})
            m = np.eye(4)
            m[:3, :3] = matrix(q).T
            m[:3, 3] = -matrix(q).T @ at
            binds.append(m.T)
        for i, (_, up, _, _) in enumerate(self.bones):
            if up is not None:
                nodes[up].setdefault("children", []).append(i)
        nodes.append({"name": self.name, "mesh": 0, "skin": 0})
        primitives, materials = [], []
        for name, (P, N, J, W, I) in self.vertices.items():
            if not P:
                continue
            color, rough, metal = self.colors[name]
            materials.append({"name": name, "pbrMetallicRoughness": {
                "baseColorFactor": [*color, 1.0], "metallicFactor": metal, "roughnessFactor": rough}})
            primitives.append({"material": len(materials) - 1, "attributes": {
                "POSITION": put(np.array(P, "<f4"), "VEC3", 5126, 34962, True),
                "NORMAL": put(np.array(N, "<f4"), "VEC3", 5126, 34962),
                "JOINTS_0": put(np.array(J, "<u2"), "VEC4", 5123, 34962),
                "WEIGHTS_0": put(np.array(W, "<f4"), "VEC4", 5126, 34962),
            }, "indices": put(np.array(I, "<u4"), "SCALAR", 5125, 34963)})
        times = np.linspace(0, seconds, keys, dtype="<f4")
        clock = put(times, "SCALAR", 5126, None, True)
        samplers, channels = [], []
        for name in dict.fromkeys(s[0] for s in self.sway):
            i = self.index[name]
            _, up, _, q = self.bones[i]
            above = self.bones[up][3] if up is not None else np.array([0, 0, 0, 1.0])
            frames = []
            for t in times:
                world = q
                for s, axis, degrees, speed, phase in self.sway:
                    if s == name:
                        angle = degrees * np.sin(2 * np.pi * (speed * t / seconds + phase))
                        world = mul(turn(axis, angle), world)
                frames.append(mul(inverse(above), world))
            samplers.append({"input": clock, "output": put(np.array(frames, "<f4"), "VEC4", 5126)})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": i, "path": "rotation"}})
        gltf = {
            "asset": {"version": "2.0", "generator": "make_creatures.py"},
            "scene": 0,
            "scenes": [{"nodes": [0, len(nodes) - 1]}],
            "nodes": nodes,
            "meshes": [{"name": self.name, "primitives": primitives}],
            "materials": materials,
            "skins": [{"joints": list(range(len(self.bones))), "skeleton": 0,
                       "inverseBindMatrices": put(np.array(binds, "<f4").reshape(-1, 16), "MAT4", 5126)}],
            "animations": [{"name": "idle", "samplers": samplers, "channels": channels}],
            "accessors": accessors,
            "bufferViews": views,
            "buffers": [{"byteLength": len(blob)}],
        }
        while len(blob) % 4:
            blob.append(0)
        text = json.dumps(gltf, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        OUT.mkdir(parents=True, exist_ok=True)
        with open(OUT / f"{self.name}.glb", "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
            f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
            f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
        print(f"{self.name}.glb: {len(self.bones)} joints, {sum(len(v[0]) for v in self.vertices.values())} vertices")


def person():
    c = Creature("person", {"body": ((0.78, 0.36, 0.14), 0.55, 0.0), "joint": ((0.08, 0.08, 0.1), 0.35, 0.2)})
    c.bone("root", None, [0, 0, 0], [0, 0.1, 0])
    c.bone("pelvis", "root", [0, 0.95, 0], [0, 1.06, 0], 0.135, 0.115, "joint", 0.8)
    c.bone("spine_01", "pelvis", [0, 1.08, 0], [0, 1.22, 0], 0.112, 0.125, "body", 0.75)
    c.bone("spine_02", "spine_01", [0, 1.24, 0], [0, 1.4, 0], 0.14, 0.15, "body", 0.72)
    c.bone("neck", "spine_02", [0, 1.5, 0], [0, 1.6, 0.01], 0.05, 0.05, "joint")
    c.bone("head", "neck", [0, 1.62, 0.01], [0, 1.72, 0.02], 0.085, 0.1, "body", 1.1)
    for n, s in (("l", 1), ("r", -1)):
        c.bone(f"clavicle_{n}", "spine_02", [0.03 * s, 1.45, 0], [0.17 * s, 1.45, 0], 0.05, 0.06, "body")
        c.bone(f"upperarm_{n}", f"clavicle_{n}", [0.2 * s, 1.45, 0], [0.25 * s, 1.19, 0], 0.056, 0.044, "body")
        c.bone(f"lowerarm_{n}", f"upperarm_{n}", [0.255 * s, 1.17, 0], [0.275 * s, 0.94, 0.03], 0.042, 0.032, "joint")
        c.bone(f"hand_{n}", f"lowerarm_{n}", [0.277 * s, 0.91, 0.033], [0.28 * s, 0.84, 0.04], 0.036, 0.034, "body")
        for i, z in enumerate((-0.02, 0.0, 0.02)):
            at = [0.281 * s, 0.82, 0.04 + z]
            c.bone(f"finger_{i}_{n}", f"hand_{n}", at, [at[0], 0.75, at[2] + 0.01], 0.011, 0.009, "joint")
        c.bone(f"thigh_{n}", "pelvis", [0.1 * s, 0.93, 0], [0.105 * s, 0.53, 0.01], 0.08, 0.06, "body")
        c.bone(f"calf_{n}", f"thigh_{n}", [0.105 * s, 0.5, 0.01], [0.105 * s, 0.12, -0.01], 0.056, 0.04, "joint")
        c.bone(f"foot_{n}", f"calf_{n}", [0.105 * s, 0.085, -0.02], [0.11 * s, 0.045, 0.1], 0.044, 0.04, "body")
        c.bone(f"ball_{n}", f"foot_{n}", [0.11 * s, 0.035, 0.13], [0.112 * s, 0.032, 0.17], 0.034, 0.03, "joint")
        c.idle(f"upperarm_{n}", [0, 0, 1], 2 * s, 1, 0.1)
        c.idle(f"lowerarm_{n}", [1, 0, 0], -4, 1, 0.2)
    c.idle("spine_02", [1, 0, 0], 1.5, 1)
    c.idle("head", [0, 1, 0], 14, 1, 0.3)
    c.write()


def dog():
    c = Creature("dog", {"body": ((0.34, 0.2, 0.1), 0.7, 0.0), "joint": ((0.8, 0.68, 0.5), 0.7, 0.0)})
    c.bone("root", None, [0, 0, 0], [0, 0.1, 0])
    c.bone("pelvis", "root", [0, 0.55, -0.26], [0, 0.56, -0.12], 0.1, 0.1)
    c.bone("spine", "pelvis", [0, 0.56, -0.08], [0, 0.56, 0.08], 0.1, 0.115)
    c.bone("chest", "spine", [0, 0.56, 0.12], [0, 0.55, 0.26], 0.125, 0.115)
    c.bone("neck", "chest", [0, 0.62, 0.32], [0, 0.74, 0.42], 0.075, 0.065)
    c.bone("head", "neck", [0, 0.78, 0.45], [0, 0.77, 0.52], 0.08, 0.075)
    c.bone("jaw", "head", [0, 0.745, 0.56], [0, 0.735, 0.66], 0.045, 0.035, "joint")
    c.bone("tail_01", "pelvis", [0, 0.6, -0.36], [0, 0.68, -0.48], 0.03, 0.026)
    c.bone("tail_02", "tail_01", [0, 0.7, -0.5], [0, 0.82, -0.58], 0.025, 0.018, "joint")
    for n, s in (("l", 1), ("r", -1)):
        c.bone(f"ear_{n}", "head", [0.055 * s, 0.84, 0.44], [0.085 * s, 0.89, 0.42], 0.022, 0.014, "joint")
        c.bone(f"front_upper_{n}", "chest", [0.1 * s, 0.5, 0.26], [0.1 * s, 0.31, 0.235], 0.052, 0.036)
        c.bone(f"front_lower_{n}", f"front_upper_{n}", [0.1 * s, 0.29, 0.235], [0.1 * s, 0.09, 0.26], 0.032, 0.024)
        c.bone(f"front_paw_{n}", f"front_lower_{n}", [0.1 * s, 0.05, 0.265], [0.1 * s, 0.034, 0.31], 0.034, 0.032, "joint")
        c.bone(f"hind_upper_{n}", "pelvis", [0.09 * s, 0.5, -0.27], [0.1 * s, 0.32, -0.235], 0.065, 0.042)
        c.bone(f"hind_lower_{n}", f"hind_upper_{n}", [0.1 * s, 0.3, -0.23], [0.1 * s, 0.09, -0.29], 0.036, 0.024)
        c.bone(f"hind_paw_{n}", f"hind_lower_{n}", [0.1 * s, 0.05, -0.29], [0.1 * s, 0.034, -0.24], 0.034, 0.032, "joint")
        c.idle(f"ear_{n}", [0, 0, 1], 8 * s, 2, 0.2)
    c.idle("tail_01", [0, 1, 0], 22, 6)
    c.idle("tail_02", [0, 1, 0], 34, 6, 0.95)
    c.idle("head", [0, 1, 0], 12, 1)
    c.idle("neck", [1, 0, 0], 3, 1, 0.3)
    c.write()


def spider():
    c = Creature("spider", {"body": ((0.12, 0.13, 0.3), 0.35, 0.1), "joint": ((0.75, 0.6, 0.12), 0.5, 0.0)})
    c.bone("root", None, [0, 0, 0], [0, 0.1, 0])
    c.bone("thorax", "root", [0, 0.42, -0.04], [0, 0.42, 0.12], 0.13, 0.12)
    c.bone("abdomen", "thorax", [0, 0.46, -0.18], [0, 0.54, -0.42], 0.13, 0.2)
    c.bone("head", "thorax", [0, 0.42, 0.24], [0, 0.4, 0.3], 0.085, 0.07, "joint")
    for i, (angle, z) in enumerate(((58, 0.13), (20, 0.05), (-20, -0.03), (-58, -0.1))):
        for n, s in (("l", 1), ("r", -1)):
            d = np.array([np.cos(np.radians(angle)) * s, 0, np.sin(np.radians(angle))])
            hip = np.array([0.1 * s, 0.42, z])
            knee, ankle, tip = hip + d * 0.28 + UP * 0.2, hip + d * 0.6 - UP * 0.12, hip + d * 0.72 - UP * 0.395
            c.bone(f"leg_{i}_{n}_a", "thorax", hip, knee, 0.032, 0.026)
            c.bone(f"leg_{i}_{n}_b", f"leg_{i}_{n}_a", knee, ankle, 0.026, 0.02, "joint")
            c.bone(f"leg_{i}_{n}_c", f"leg_{i}_{n}_b", ankle, tip, 0.02, 0.022)
    c.idle("abdomen", [1, 0, 0], 4, 2)
    c.idle("head", [0, 1, 0], 9, 1)
    c.write()


if __name__ == "__main__":
    person()
    dog()
    spider()
