"""Create exact sRGB tiles, including gutters, from optional per-recipe color ramps."""

import re
import shutil
from pathlib import Path

import bpy
from kit import AT


def color(text):
    if not re.fullmatch("[0-9a-fA-F]{6}", text):
        raise ValueError("Colors are 6-digit RGB, e.g. 8fffb3")
    # This byte-backed PNG uses encoded channel samples in Blender's pixel buffer.
    return tuple(v / 255 for v in bytes.fromhex(text)) + (1.0,)


def paint(out, ramps, pixels):
    """Ramps preserve the existing pixel clusters. Pixel patches have their top row first."""
    source = Path(__file__).resolve().parents[1] / "assets" / "atlas.png"
    dest = out / "atlas.png"
    if not ramps and not pixels:
        shutil.copyfile(source, dest)
    else:
        im = bpy.data.images.load(str(source))
        buf = list(im.pixels[:])
        width = im.size[0]
        for name in sorted(set(ramps) | set(pixels)):
            if name not in AT["tiles"]:
                raise ValueError(f"No tile named {name!r}")
            x, y = AT["tiles"][name]

            def offset(i, j, x=x, y=y):
                return 4 * ((y + j) * width + x + i)

            ids = [offset(i, j) for j in range(16) for i in range(16)]
            colors = {tuple(buf[i : i + 4]) for i in ids}
            ordered = sorted(colors, key=lambda c: (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], c))
            if name in ramps:
                ramp = [color(c) for c in ramps[name].split()]
                if not ramp:
                    raise ValueError(f"Empty ramp for {name}")
                lut = {
                    c: ramp[
                        round((len(ramp) - 1) * i / (len(ordered) - 1))
                        if len(ordered) > 1
                        else len(ramp) // 2
                    ]
                    for i, c in enumerate(ordered)
                }
                for k in ids:
                    buf[k : k + 4] = lut[tuple(buf[k : k + 4])]
            if name in pixels:
                key, rows = pixels[name]
                if len(rows) != 16 or any(len(line) != 16 for line in rows):
                    raise ValueError(f"{name} must be 16 by 16")
                for j, line in enumerate(reversed(rows)):
                    for i, v in enumerate(line):
                        if v != ".":
                            k = offset(i, j)
                            buf[k : k + 4] = color(key[v])
            for j in range(-2, 18):
                for i in range(-2, 18):
                    k = offset(i, j)
                    q = offset(min(15, max(0, i)), min(15, max(0, j)))
                    buf[k : k + 4] = buf[q : q + 4]
        im.pixels[:] = buf
        im.filepath_raw = str(dest)
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
    img = bpy.data.images.load(str(dest))
    img.name = "T_Runehide_BC"
    img.pack()
    assert tuple(img.size) == (256, 256)
    mat = bpy.data.materials.new("MAT_Runehide")
    mat.use_nodes = True
    mat.use_backface_culling = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.location = (-350, 245)
    tex.interpolation = "Closest"
    tex.image = img
    bs = mat.node_tree.nodes.get("Principled BSDF")
    mat.node_tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.89
    bs.inputs["Specular IOR Level"].default_value = 0.15
    return mat, img
