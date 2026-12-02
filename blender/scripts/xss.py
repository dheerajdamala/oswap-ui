"""
OWASP 3D Explorer — Lesson 11: Cross-Site Scripting (XSS)
Procedural Rich-Color Blender Diorama & Multi-Clip NLA Generator (Blender 4.x / 5.3+).

Canonical Objects (9):
  - Commenter_User
  - Attacker_XSS
  - Web_Forum_Server
  - DOM_Browser_Viewport
  - Victim_Session_Jar
  - Script_Sanitizer_Shield
  - HTML_Comment_Post
  - Script_Injection_Payload
  - Stolen_Cookie_Exfil

Clips:
  1. Normal_Comment_Post (1..180)
  2. Stored_XSS_Injection (201..380)
  3. Victim_Browser_Execution (401..580)
  4. Escape_And_CSP_Fix (601..780)
  5. Verified_XSS_Neutralized (801..980)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy
from mathutils import Vector

try:
    from bpy_extras import anim_utils
except ImportError:
    anim_utils = None


FPS = 24

CLIP_DEFINITIONS: List[Tuple[str, int, int, str]] = [
    ("Normal_Comment_Post", 1, 180, "Commenter posts plain text displayed safely inside DOM viewport"),
    ("Stored_XSS_Injection", 201, 380, "Attacker stores <script> payload inside Web Forum database"),
    ("Victim_Browser_Execution", 401, 580, "Victim browser renders script tag, stealing session cookie jar"),
    ("Escape_And_CSP_Fix", 601, 780, "HTML encoding & Script Sanitizer Shield + CSP neutralize active tags"),
    ("Verified_XSS_Neutralized", 801, 980, "Payload renders harmlessly as plain text while Victim Session Jar stays safe"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Comment_Posted"),
    (75, "01_DOM_Rendered_Safe"),
    (201, "02_Script_Submitted"),
    (290, "02_Stored_In_Forum"),
    (401, "03_Victim_Opens_Page"),
    (480, "03_Cookie_Stolen"),
    (601, "04_Sanitizer_CSP_On"),
    (700, "04_Output_Encoded"),
    (801, "05_Tag_Treated_As_Text"),
    (920, "05_Session_Protected"),
]

PALETTE = {
    "sky_bg": (0.74, 0.84, 0.98, 1.0),
    "stone_base": (0.26, 0.29, 0.35, 1.0),
    "paving_warm": (0.62, 0.54, 0.44, 1.0),
    "curb_stone": (0.44, 0.41, 0.37, 1.0),
    "plaster_cream": (0.80, 0.69, 0.50, 1.0),
    "brick_warm": (0.52, 0.14, 0.08, 1.0),
    "roof_slate": (0.05, 0.08, 0.16, 1.0),
    "aluminum": (0.52, 0.56, 0.62, 1.0),
    "dark_iron": (0.04, 0.05, 0.07, 1.0),
    "copper": (0.72, 0.22, 0.06, 1.0),
    "brass": (0.76, 0.48, 0.08, 1.0),
    "wood_warm": (0.26, 0.12, 0.05, 1.0),
    "foliage": (0.05, 0.34, 0.10, 1.0),
    "foliage_lt": (0.12, 0.50, 0.15, 1.0),
    "skin_warm": (0.76, 0.45, 0.30, 1.0),
    "sky_blue": (0.04, 0.32, 0.78, 1.0),
    "royal_blue": (0.02, 0.13, 0.56, 1.0),
    "cyan": (0.02, 0.58, 0.68, 1.0),
    "emerald": (0.02, 0.42, 0.16, 1.0),
    "yellow": (0.88, 0.48, 0.02, 1.0),
    "orange": (0.86, 0.20, 0.02, 1.0),
    "coral": (0.76, 0.06, 0.08, 1.0),
    "purple": (0.22, 0.09, 0.58, 1.0),
    "white": (0.86, 0.84, 0.78, 1.0),
    "glass": (0.18, 0.62, 0.85, 1.0),
    "ink_navy": (0.02, 0.03, 0.06, 1.0),
}


def clear_scene() -> None:
    bpy.context.scene.timeline_markers.clear()
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for db in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for item in list(db):
            if item.users == 0:
                db.remove(item)


def get_or_create_collection(name: str) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj, col) -> None:
    for ex in list(obj.users_collection):
        ex.objects.unlink(obj)
    col.objects.link(obj)


def create_pbr_material(name: str, base_color, metallic: float = 0.0, roughness: float = 0.45, emission_color=None, emission_strength: float = 0.0, alpha: float = 1.0, transmission: float = 0.0) -> bpy.types.Material:
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    if getattr(mat, "node_tree", None) is None and hasattr(mat, "use_nodes"):
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if "Transmission Weight" in bsdf.inputs and transmission > 0.0:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Emission Color" in bsdf.inputs and emission_color is not None:
        bsdf.inputs["Emission Color"].default_value = emission_color
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0 and hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    return mat


def build_materials() -> Dict[str, bpy.types.Material]:
    return {
        "stone_base": create_pbr_material("XSS_StoneBase", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("XSS_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("XSS_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("XSS_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("XSS_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("XSS_Roof", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("XSS_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("XSS_Iron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("XSS_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("XSS_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("XSS_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("XSS_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("XSS_FoliageLt", PALETTE["foliage_lt"], roughness=0.70),
        "skin": create_pbr_material("XSS_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material("XSS_Glass", PALETTE["glass"], roughness=0.08, alpha=0.42, transmission=0.62),
        "sky_blue": create_pbr_material("XSS_SkyBlue", PALETTE["sky_blue"], roughness=0.32),
        "royal_blue": create_pbr_material("XSS_RoyalBlue", PALETTE["royal_blue"], roughness=0.30),
        "cyan": create_pbr_material("XSS_Cyan", PALETTE["cyan"], roughness=0.30),
        "emerald": create_pbr_material("XSS_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.12),
        "yellow": create_pbr_material("XSS_Yellow", PALETTE["yellow"], roughness=0.30),
        "orange": create_pbr_material("XSS_Orange", PALETTE["orange"], roughness=0.30),
        "coral": create_pbr_material("XSS_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.16),
        "purple": create_pbr_material("XSS_Purple", PALETTE["purple"], roughness=0.30),
        "white": create_pbr_material("XSS_White", PALETTE["white"], roughness=0.35),
        "ink": create_pbr_material("XSS_Ink", PALETTE["ink_navy"], roughness=0.35),
    }


def apply_bevel(bm, width: float = 0.025) -> None:
    if width > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=2, affect="EDGES", clamp_overlap=True)


def create_sphere(name: str, radius: float, loc, mat, col, parent=None, scale=(1.0, 1.0, 1.0)):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=radius)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = loc
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_box(name: str, size, loc, mat, col, bevel: float = 0.025, parent=None, rotation=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    apply_bevel(bm, bevel)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = loc
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_cylinder(name: str, radius: float, depth: float, loc, mat, col, vertices: int = 24, parent=None, rotation=(0.0, 0.0, 0.0), bevel: float = 0.015, radius2=None):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    r2 = radius if radius2 is None else radius2
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius, radius2=r2, depth=depth)
    apply_bevel(bm, bevel)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = loc
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_ring(name: str, maj: float, minr: float, loc, mat, col, segments: int = 28, parent=None, rotation=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    rv = []
    for i in range(segments):
        th = (math.tau * i) / segments
        lp = []
        for j in range(10):
            ph = (math.tau * j) / 10
            r = maj + math.cos(ph) * minr
            lp.append(bm.verts.new((math.cos(th) * r, math.sin(th) * r, math.sin(ph) * minr)))
        rv.append(lp)
    for i in range(segments):
        ni = (i + 1) % segments
        for j in range(10):
            nj = (j + 1) % 10
            bm.faces.new((rv[i][j], rv[ni][j], rv[ni][nj], rv[i][nj]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = loc
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_text_mesh(name: str, text: str, size: float, loc, mat, col, parent=None, rotation=(math.radians(82.0), 0.0, 0.0), extrude: float = 0.022):
    curve = bpy.data.curves.new(name=f"{name}_TempCurve", type="FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = extrude
    curve.resolution_u = 3
    tmp = bpy.data.objects.new(f"{name}_Temp", curve)
    col.objects.link(tmp)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    mesh.name = f"{name}_Mesh"
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(curve)
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = loc
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_signboard(name: str, text: str, width: float, loc, board_mat, text_mat, frame_mat, col, parent=None, text_size: float = 0.24):
    frame = create_box(f"{name}_Frame", (width + 0.14, 0.12, 0.54), loc, frame_mat, col, bevel=0.02, parent=parent)
    create_box(f"{name}_Plate", (width, 0.14, 0.42), (0.0, -0.01, 0.0), board_mat, col, bevel=0.01, parent=frame)
    create_text_mesh(f"{name}_Text", text, text_size, (0.0, -0.09, 0.0), text_mat, col, parent=frame, rotation=(math.radians(90.0), 0.0, 0.0), extrude=0.018)
    return frame


def create_pipe(name: str, s, e, radius: float, mat, col, parent=None):
    v1, v2 = Vector(s), Vector(e)
    d = v2 - v1
    m = (v1 + v2) * 0.5
    rot = d.normalized().to_track_quat("Z", "Y").to_euler()
    return create_cylinder(name, radius, d.length, (m.x, m.y, m.z), mat, col, vertices=14, rotation=tuple(rot), bevel=0.0, parent=parent)


def create_copper_manifold(prefix: str, pts, r: float, pm, fm, col, parent=None):
    for i in range(len(pts) - 1):
        create_pipe(f"{prefix}_S{i}", pts[i], pts[i + 1], r, pm, col, parent=parent)
    for i, pt in enumerate(pts):
        create_sphere(f"{prefix}_J{i}", r * 1.38, pt, fm, col, parent=parent)


def create_awning(name: str, w: float, d: float, loc, ma, mb, col, parent=None, stripes: int = 5):
    sw = w / stripes
    for i in range(stripes):
        sx = -w * 0.5 + sw * (i + 0.5)
        create_box(f"{name}_S{i}", (sw * 0.98, d, 0.08), (loc[0] + sx, loc[1], loc[2]), ma if i % 2 == 0 else mb, col, bevel=0.01, parent=parent, rotation=(math.radians(22.0), 0.0, 0.0))


def create_character(prefix: str, loc, smat, mats, col, parent, is_attacker: bool = False):
    lx, ly, lz = loc
    create_cylinder(f"{prefix}_Torso", 0.25, 0.54, (lx, ly, lz + 0.30), smat, col, vertices=20, parent=parent, bevel=0.05, radius2=0.21)
    create_cylinder(f"{prefix}_Collar", 0.22, 0.08, (lx, ly, lz + 0.56), mats["white"], col, vertices=20, parent=parent, bevel=0.02)
    create_sphere(f"{prefix}_Head", 0.24, (lx, ly, lz + 0.85), mats["skin"], col, parent=parent)
    create_sphere(f"{prefix}_EyeL", 0.036, (lx - 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    create_sphere(f"{prefix}_EyeR", 0.036, (lx + 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    if is_attacker:
        create_box(f"{prefix}_Visor", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), mats["iron"], col, bevel=0.015, parent=parent)
        create_sphere(f"{prefix}_Beanie", 0.25, (lx, ly - 0.02, lz + 0.94), smat, col, parent=parent, scale=(1.0, 1.0, 0.72))
    else:
        create_sphere(f"{prefix}_Cap", 0.25, (lx, ly - 0.03, lz + 0.93), smat, col, parent=parent, scale=(1.02, 1.02, 0.78))


def create_tree(name: str, loc, mats, col):
    create_cylinder(f"{name}_Planter", 0.72, 0.22, (loc[0], loc[1], 0.11), mats["curb"], col, vertices=20, radius2=0.76)
    create_cylinder(f"{name}_Trunk", 0.16, 1.5, (loc[0], loc[1], 0.85), mats["wood"], col, vertices=12, radius2=0.11)
    for i, (dx, dy, dz, r, mk) in enumerate([(0.0, 0.0, 2.05, 0.78, "foliage"), (-0.42, 0.2, 1.82, 0.56, "foliage_lt"), (0.45, -0.15, 1.88, 0.58, "foliage")]):
        create_sphere(f"{name}_Leaf_{i}", r, (loc[0] + dx, loc[1] + dy, dz), mats[mk], col)


def create_streetlamp(name: str, loc, mats, col):
    create_cylinder(f"{name}_Base", 0.16, 0.35, (loc[0], loc[1], 0.18), mats["iron"], col, vertices=12, radius2=0.12)
    create_cylinder(f"{name}_Pole", 0.055, 2.2, (loc[0], loc[1], 1.35), mats["iron"], col, vertices=12, radius2=0.045)
    create_sphere(f"{name}_Bulb", 0.16, (loc[0], loc[1], 2.52), mats["yellow"], col)


def build_stage(mats, col):
    create_cylinder("Stage_Turntable", 12.6, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06, radius2=12.2)
    create_cylinder("Stage_Plaza", 11.9, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb_Rim", 11.95, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)
    cz = 0.11
    for nm, p1, p2, m in [
        ("Path_User_Forum", (-4.8, -5.2, cz), (0.0, -0.4, cz), mats["sky_blue"]),
        ("Path_Attacker_Forum", (4.8, -5.2, cz), (0.0, -0.4, cz), mats["orange"]),
        ("Path_Forum_Browser", (0.0, 0.5, cz), (0.0, 5.2, cz), mats["purple"]),
        ("Path_Browser_Jar", (0.6, 5.4, cz), (4.6, 4.4, cz), mats["yellow"]),
    ]:
        create_pipe(nm, p1, p2, 0.06, m, col)
    create_tree("Tree_West", (-9.2, -1.2, 0.0), mats, col)
    create_tree("Tree_East", (9.2, 1.2, 0.0), mats, col)
    for i, pos in enumerate([(-7.2, -4.4, 0.0), (7.2, -4.4, 0.0), (-5.8, 4.4, 0.0), (5.8, 4.4, 0.0)]):
        create_streetlamp(f"Lamp_{i}", pos, mats, col)


def build_scene_objects(mats, cols) -> Dict[str, bpy.types.Object]:
    user = create_box("Commenter_User", (2.7, 1.8, 0.16), (-4.8, -5.8, 0.2), mats["curb"], cols["actors"], bevel=0.03)
    create_box("User_Wall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), mats["plaster"], cols["actors"], bevel=0.03, parent=user)
    create_awning("User_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), mats["sky_blue"], mats["white"], cols["actors"], parent=user)
    create_character("User", (0.0, -0.1, 0.52), mats["sky_blue"], mats, cols["actors"], user)
    create_signboard("User_Sign", "ALICE (USER)", 2.1, (0.0, -0.25, 2.75), mats["white"], mats["ink"], mats["sky_blue"], cols["actors"], parent=user, text_size=0.22)

    atk = create_box("Attacker_XSS", (2.7, 1.8, 0.16), (4.8, -5.8, 0.2), mats["curb"], cols["actors"], bevel=0.03)
    create_box("Atk_Wall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), mats["brick"], cols["actors"], bevel=0.03, parent=atk)
    create_awning("Atk_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), mats["orange"], mats["white"], cols["actors"], parent=atk)
    create_character("Atk_XSS", (0.0, -0.1, 0.52), mats["orange"], mats, cols["actors"], atk, is_attacker=True)
    create_signboard("Atk_Sign", "XSS ATTACKER", 2.1, (0.0, -0.25, 2.75), mats["white"], mats["ink"], mats["orange"], cols["actors"], parent=atk, text_size=0.22)

    forum = create_box("Web_Forum_Server", (2.6, 1.7, 2.6), (0.0, 0.0, 1.48), mats["aluminum"], cols["core"], bevel=0.05)
    create_box("Forum_Cover", (2.7, 1.8, 0.28), (0.0, 0.0, 1.32), mats["iron"], cols["core"], bevel=0.04, parent=forum)
    create_copper_manifold("Forum_Pipe", [(-1.05, -0.88, 0.65), (1.05, -0.88, 0.65), (1.05, -0.88, -0.4)], 0.048, mats["copper"], mats["brass"], cols["core"], parent=forum)
    create_signboard("Forum_Sign", "COMMENT FORUM", 2.45, (0.0, -0.88, 2.02), mats["white"], mats["ink"], mats["royal_blue"], cols["core"], parent=forum, text_size=0.22)

    shield = create_box("Script_Sanitizer_Shield", (3.2, 0.16, 1.85), (0.0, 2.6, 1.2), mats["emerald"], cols["core"], bevel=0.02)
    create_text_mesh("Sanitizer_Text", "ESCAPE + CSP", 0.28, (0.0, -0.12, 0.0), mats["white"], cols["core"], parent=shield, rotation=(math.radians(90), 0.0, 0.0))
    shield.scale = (0.001, 0.001, 0.001)

    dom = create_cylinder("DOM_Browser_Viewport", 1.65, 2.45, (0.0, 5.8, 1.44), mats["plaster"], cols["dom"], vertices=16, bevel=0.04)
    create_sphere("DOM_Roof", 1.62, (0.0, 0.0, 1.22), mats["roof"], cols["dom"], parent=dom, scale=(1.0, 1.0, 0.45))
    create_box("DOM_Screen", (2.1, 0.12, 1.2), (0.0, -1.62, 0.1), mats["cyan"], cols["dom"], bevel=0.02, parent=dom)
    create_signboard("DOM_Sign", "VICTIM BROWSER", 2.45, (0.0, -1.7, 2.02), mats["white"], mats["ink"], mats["purple"], cols["dom"], parent=dom, text_size=0.22)

    jar = create_cylinder("Victim_Session_Jar", 0.95, 1.75, (4.8, 4.6, 1.08), mats["glass"], cols["dom"], vertices=18, bevel=0.03)
    create_cylinder("Jar_Lid", 1.0, 0.24, (0.0, 0.0, 0.94), mats["brass"], cols["dom"], vertices=18, parent=jar)
    create_signboard("Jar_Sign", "COOKIE JAR", 2.0, (0.0, -1.05, 1.55), mats["white"], mats["ink"], mats["yellow"], cols["dom"], parent=jar, text_size=0.22)

    comment = create_box("HTML_Comment_Post", (0.68, 0.56, 0.48), (-4.8, -4.6, 1.2), mats["sky_blue"], cols["tokens"], bevel=0.03)
    script_pl = create_box("Script_Injection_Payload", (0.76, 0.62, 0.52), (4.8, -4.6, 1.25), mats["coral"], cols["tokens"], bevel=0.03)
    create_text_mesh("Script_Tag_Txt", "<script>", 0.24, (0.0, -0.35, 0.58), mats["coral"], cols["tokens"], parent=script_pl)
    script_pl.scale = (0.001, 0.001, 0.001)

    stolen = create_cylinder("Stolen_Cookie_Exfil", 0.34, 0.48, (4.8, 4.6, 1.15), mats["yellow"], cols["tokens"], vertices=10, bevel=0.02)
    stolen.scale = (0.001, 0.001, 0.001)

    return {"shield": shield, "comment": comment, "script_pl": script_pl, "stolen": stolen}


def setup_world_and_camera(col):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_XSS_World")
    scene.world = world
    if getattr(world, "node_tree", None) is None and hasattr(world, "use_nodes"):
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = PALETTE["sky_bg"]
        bg.inputs["Strength"].default_value = 1.1
    sun = bpy.data.lights.new(name="Sun_Key", type="SUN")
    sun.energy = 2.6
    sun.color = (1.0, 0.96, 0.90)
    so = bpy.data.objects.new("Sun_Key", sun)
    link_to_collection(so, col)
    so.rotation_euler = (math.radians(46.0), math.radians(18.0), math.radians(28.0))
    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 32.0
    co = bpy.data.objects.new("Main_Camera", cam_data)
    link_to_collection(co, col)
    co.location = (0.0, -18.8, 11.6)
    co.rotation_euler = (Vector((0.0, 0.2, 1.0)) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980


def get_action_fcurves(act, ad):
    if hasattr(act, "fcurves"):
        return act.fcurves
    if anim_utils is not None and getattr(ad, "action_slot", None) is not None:
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None:
            return cb.fcurves
    return []


class ClipRecorder:
    def __init__(self, clip_name: str, s: int, e: int):
        self.clip_name, self.start_frame, self.end_frame = clip_name, s, e
        self._actions = {}

    def _ensure(self, obj):
        ad = obj.animation_data or obj.animation_data_create()
        if obj not in self._actions:
            act = bpy.data.actions.new(name=f"{obj.name}__{self.clip_name}")
            ad.action = act
            if hasattr(act, "slots"):
                ad.action_slot = act.slots.new(id_type="OBJECT", name=obj.name)
            self._actions[obj] = act
        else:
            ad.action = self._actions[obj]
            if hasattr(ad.action, "slots") and ad.action.slots:
                ad.action_slot = ad.action.slots[0]

    def key(self, obj, off: int, location=None, rotation=None, scale=None):
        f = self.start_frame + off
        self._ensure(obj)
        if location is not None:
            obj.location = location
            obj.keyframe_insert(data_path="location", frame=f)
        if rotation is not None:
            obj.rotation_euler = rotation
            obj.keyframe_insert(data_path="rotation_euler", frame=f)
        if scale is not None:
            obj.scale = scale
            obj.keyframe_insert(data_path="scale", frame=f)

    def finalize(self):
        for obj, act in self._actions.items():
            ad = obj.animation_data
            for fc in get_action_fcurves(act, ad):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"
            tr = ad.nla_tracks.new()
            tr.name = self.clip_name
            st = tr.strips.new(self.clip_name, self.start_frame, act)
            st.action_frame_start, st.action_frame_end = self.start_frame, self.end_frame
            st.extrapolation = "NOTHING"
            ad.action = None


def reset_baseline(rec: ClipRecorder, actors, f: int = 0):
    tiny, one = (0.001, 0.001, 0.001), (1.0, 1.0, 1.0)
    rec.key(actors["shield"], f, scale=tiny)
    rec.key(actors["comment"], f, location=(-4.8, -4.6, 1.2), scale=one)
    rec.key(actors["script_pl"], f, location=(4.8, -4.6, 1.25), scale=tiny)
    rec.key(actors["stolen"], f, location=(4.8, 4.6, 1.15), scale=tiny)


def animate_all(actors):
    r1 = ClipRecorder("Normal_Comment_Post", 1, 180)
    reset_baseline(r1, actors, 0)
    r1.key(actors["comment"], 30, location=(0.0, 0.0, 1.25))
    r1.key(actors["comment"], 140, location=(0.0, 4.6, 1.35))
    r1.finalize()

    r2 = ClipRecorder("Stored_XSS_Injection", 201, 380)
    reset_baseline(r2, actors, 0)
    r2.key(actors["comment"], 0, scale=(0.001, 0.001, 0.001))
    r2.key(actors["script_pl"], 15, location=(4.8, -4.6, 1.25), scale=(1.05, 1.05, 1.05))
    r2.key(actors["script_pl"], 145, location=(0.0, 0.0, 1.35))
    r2.finalize()

    r3 = ClipRecorder("Victim_Browser_Execution", 401, 580)
    reset_baseline(r3, actors, 0)
    r3.key(actors["comment"], 0, scale=(0.001, 0.001, 0.001))
    r3.key(actors["script_pl"], 0, location=(0.0, 0.0, 1.35), scale=(1.05, 1.05, 1.05))
    r3.key(actors["script_pl"], 70, location=(0.0, 4.6, 1.35), scale=(1.2, 1.2, 1.2))
    r3.key(actors["stolen"], 75, location=(4.8, 4.6, 1.15), scale=(1.1, 1.1, 1.1))
    r3.key(actors["stolen"], 165, location=(4.8, -4.6, 1.35), scale=(1.15, 1.15, 1.15))
    r3.finalize()

    r4 = ClipRecorder("Escape_And_CSP_Fix", 601, 780)
    reset_baseline(r4, actors, 0)
    r4.key(actors["shield"], 15, scale=(0.001, 0.001, 0.001))
    r4.key(actors["shield"], 95, scale=(1.05, 1.05, 1.05))
    r4.finalize()

    r5 = ClipRecorder("Verified_XSS_Neutralized", 801, 980)
    reset_baseline(r5, actors, 0)
    r5.key(actors["shield"], 0, scale=(1.0, 1.0, 1.0))
    r5.key(actors["comment"], 0, scale=(0.001, 0.001, 0.001))
    r5.key(actors["script_pl"], 0, location=(0.0, 0.0, 1.35), scale=(1.0, 1.0, 1.0))
    r5.key(actors["script_pl"], 65, location=(0.0, 2.0, 1.25), scale=(0.9, 0.9, 0.9))
    r5.key(actors["script_pl"], 145, location=(0.0, 4.6, 1.25), scale=(0.6, 0.6, 0.6))
    r5.finalize()


def add_timeline_markers():
    sc = bpy.context.scene
    sc.timeline_markers.clear()
    for f, lbl in TIMELINE_MARKERS:
        sc.timeline_markers.new(name=lbl, frame=f)


def build_scene() -> Path:
    clear_scene()
    cols = {k: get_or_create_collection(n) for k, n in [("stage", "01_Stage"), ("actors", "02_Actors"), ("core", "03_Forum"), ("dom", "04_Browser"), ("tokens", "05_Payloads"), ("studio", "06_Studio")]}
    mats = build_materials()
    build_stage(mats, cols["stage"])
    actors = build_scene_objects(mats, cols)
    setup_world_and_camera(cols["studio"])
    animate_all(actors)
    add_timeline_markers()
    bpy.context.scene.frame_set(1)
    root = Path(r"d:\animation\owasp-3d-explorer")
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    bp = root / "blender" / "projects" / "xss.blend"
    bp.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(bp))
    return bp


if __name__ == "__main__":
    build_scene()
    if "--" in sys.argv and "--export-glb" in sys.argv[sys.argv.index("--") + 1 :]:
        ex = sys.argv[sys.argv.index("--") + 1 :]
        out = Path(ex[ex.index("--export-glb") + 1]).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_merge_animation="NLA_TRACK", export_anim_slide_to_zero=True, export_materials="EXPORT", export_cameras=True, export_apply=True, export_draco_mesh_compression_enable=False, export_draco_mesh_compression_level=6)
