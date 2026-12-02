"""
OWASP 3D Vulnerability Explorer — Module A06:2025 (Insecure Design)
Procedural Blender Diorama & Mechanical-Precision Scene, PBR Materials, Lighting,
Timeline Markers, and Multi-Clip NLA Animation Generator (Blender 4.x and 5.3+).

Canonical Objects (9):
  - Customer_Kiosk
  - Bot_Attacker_Swarm
  - Checkout_Bypass_Door
  - Password_Reset_Counter
  - Security_Questions_Wheel
  - Rate_Limiter_Turnstile
  - Threat_Model_Blueprint
  - Business_Vault
  - Design_Request_Token

Exports 5 independent NLA animation clips:
  1. Valid_User_Workflow
  2. Workflow_Bypass_Flaw
  3. Unlimited_Guess_Abuse
  4. Threat_Model_Redesign
  5. Verified_Secure_Design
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
    ("Valid_User_Workflow", 1, 180, "Customer follows intended multi-step verification to Business Vault"),
    ("Workflow_Bypass_Flaw", 201, 380, "Bot skips verification via unguarded side-alley Checkout Bypass Door"),
    ("Unlimited_Guess_Abuse", 401, 580, "Missing rate-limit design lets bot spin security questions endlessly"),
    ("Threat_Model_Redesign", 601, 780, "Threat Model Blueprint seals bypass alley and enables Rate Limiter Turnstile"),
    ("Verified_Secure_Design", 801, 980, "Rate-limited turnstile blocks bot flood while customer completes safe flow"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Customer_Starts_Flow"),
    (65, "01_Verification_Counter"),
    (135, "01_Vault_Approved"),
    (201, "02_Bot_Finds_Alley"),
    (270, "02_Bypass_Door_Opens"),
    (345, "02_Step_Skipped"),
    (401, "03_Wheel_Spins_Fast"),
    (475, "03_No_Rate_Limit"),
    (545, "03_Credits_Drained"),
    (601, "04_Blueprint_Active"),
    (670, "04_Bypass_Sealed"),
    (735, "04_Turnstile_Armed"),
    (801, "05_Bot_Blocked_429"),
    (895, "05_Customer_Verified"),
    (955, "05_Architecture_Safe"),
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
    "foliage_light": (0.12, 0.50, 0.15, 1.0),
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
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for item in list(datablocks):
            if item.users == 0:
                datablocks.remove(item)


def get_or_create_collection(name: str) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj: bpy.types.Object, col: bpy.types.Collection) -> None:
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    col.objects.link(obj)


def create_pbr_material(name: str, base_color: Tuple[float, float, float, float], metallic: float = 0.0, roughness: float = 0.45, emission_color=None, emission_strength: float = 0.0, alpha: float = 1.0, transmission: float = 0.0) -> bpy.types.Material:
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
        "stone_base": create_pbr_material("DES_StoneBase", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("DES_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("DES_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("DES_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("DES_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("DES_RoofSlate", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("DES_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("DES_DarkIron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("DES_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("DES_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("DES_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("DES_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("DES_FoliageLt", PALETTE["foliage_light"], roughness=0.70),
        "skin": create_pbr_material("DES_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material("DES_Glass", PALETTE["glass"], roughness=0.08, alpha=0.42, transmission=0.62, emission_color=PALETTE["sky_blue"], emission_strength=0.14),
        "sky_blue": create_pbr_material("DES_SkyBlue", PALETTE["sky_blue"], roughness=0.30, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "royal_blue": create_pbr_material("DES_RoyalBlue", PALETTE["royal_blue"], roughness=0.30, emission_color=PALETTE["royal_blue"], emission_strength=0.08),
        "cyan": create_pbr_material("DES_Cyan", PALETTE["cyan"], roughness=0.28, emission_color=PALETTE["cyan"], emission_strength=0.08),
        "emerald": create_pbr_material("DES_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.08),
        "yellow": create_pbr_material("DES_Yellow", PALETTE["yellow"], roughness=0.30, emission_color=PALETTE["yellow"], emission_strength=0.08),
        "orange": create_pbr_material("DES_Orange", PALETTE["orange"], roughness=0.30, emission_color=PALETTE["orange"], emission_strength=0.08),
        "coral": create_pbr_material("DES_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.08),
        "purple": create_pbr_material("DES_Purple", PALETTE["purple"], roughness=0.30, emission_color=PALETTE["purple"], emission_strength=0.08),
        "white": create_pbr_material("DES_White", PALETTE["white"], roughness=0.30, emission_color=PALETTE["white"], emission_strength=0.0),
        "ink": create_pbr_material("DES_Ink", PALETTE["ink_navy"], roughness=0.35),
    }


def apply_bmesh_bevel(bm: bmesh.types.BMesh, width: float = 0.025, segments: int = 2) -> None:
    if width <= 0.0:
        return
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, affect="EDGES", clamp_overlap=True)


def create_sphere(name: str, radius: float, location, material, col, parent=None, scale=(1.0, 1.0, 1.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=radius)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = location
    obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    return obj


def create_box(name: str, size, location, material, col, bevel: float = 0.025, parent=None, rotation=(0.0, 0.0, 0.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    apply_bmesh_bevel(bm, width=bevel, segments=2)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    return obj


def create_cylinder(name: str, radius: float, depth: float, location, material, col, vertices: int = 24, parent=None, rotation=(0.0, 0.0, 0.0), bevel: float = 0.015, radius2=None) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    r2 = radius if radius2 is None else radius2
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius, radius2=r2, depth=depth)
    apply_bmesh_bevel(bm, width=bevel, segments=2)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    return obj


def create_ring(name: str, major_radius: float, minor_radius: float, location, material, col, segments: int = 28, parent=None, rotation=(0.0, 0.0, 0.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    tube_steps = 10
    ring_verts = []
    for i in range(segments):
        theta = (2.0 * math.pi * i) / segments
        loop = []
        for j in range(tube_steps):
            phi = (2.0 * math.pi * j) / tube_steps
            r = major_radius + math.cos(phi) * minor_radius
            loop.append(bm.verts.new((math.cos(theta) * r, math.sin(theta) * r, math.sin(phi) * minor_radius)))
        ring_verts.append(loop)
    for i in range(segments):
        ni = (i + 1) % segments
        for j in range(tube_steps):
            nj = (j + 1) % tube_steps
            bm.faces.new((ring_verts[i][j], ring_verts[ni][j], ring_verts[ni][nj], ring_verts[i][nj]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    return obj


def create_text_mesh(name: str, text: str, size: float, location, material, col, parent=None, rotation=(math.radians(82.0), 0.0, 0.0), extrude: float = 0.022) -> bpy.types.Object:
    curve = bpy.data.curves.new(name=f"{name}_TempCurve", type="FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = extrude
    curve.resolution_u = 3
    temp_obj = bpy.data.objects.new(f"{name}_Temp", curve)
    col.objects.link(temp_obj)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = temp_obj.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=False, depsgraph=depsgraph)
    mesh.name = f"{name}_Mesh"
    bpy.data.objects.remove(temp_obj, do_unlink=True)
    bpy.data.curves.remove(curve)
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    return obj


def create_signboard(name: str, text: str, width: float, location, board_mat, text_mat, frame_mat, col, parent=None, text_size: float = 0.24) -> bpy.types.Object:
    frame = create_box(f"{name}_Frame", (width + 0.14, 0.12, 0.54), location, frame_mat, col, bevel=0.02, parent=parent)
    create_box(f"{name}_Plate", (width, 0.14, 0.42), (0.0, -0.01, 0.0), board_mat, col, bevel=0.01, parent=frame)
    create_text_mesh(f"{name}_Text", text, text_size, (0.0, -0.09, 0.0), text_mat, col, parent=frame, rotation=(math.radians(90.0), 0.0, 0.0), extrude=0.018)
    return frame


def create_pipe(name: str, start, end, radius: float, material, col, parent=None) -> bpy.types.Object:
    v1, v2 = Vector(start), Vector(end)
    delta = v2 - v1
    mid = (v1 + v2) * 0.5
    rot = delta.normalized().to_track_quat("Z", "Y").to_euler()
    return create_cylinder(name, radius, delta.length, (mid.x, mid.y, mid.z), material, col, vertices=14, rotation=tuple(rot), bevel=0.0, parent=parent)


def create_copper_manifold(prefix: str, points, radius: float, pipe_mat, flange_mat, col, parent=None) -> None:
    for i in range(len(points) - 1):
        create_pipe(f"{prefix}_S{i}", points[i], points[i + 1], radius, pipe_mat, col, parent=parent)
    for i, pt in enumerate(points):
        create_sphere(f"{prefix}_J{i}", radius * 1.38, pt, flange_mat, col, parent=parent)


def create_awning(name: str, width: float, depth: float, location, mat_a, mat_b, col, parent=None, stripes: int = 5) -> None:
    sw = width / stripes
    for i in range(stripes):
        sx = -width * 0.5 + sw * (i + 0.5)
        create_box(f"{name}_S{i}", (sw * 0.98, depth, 0.08), (location[0] + sx, location[1], location[2]), mat_a if i % 2 == 0 else mat_b, col, bevel=0.01, parent=parent, rotation=(math.radians(22.0), 0.0, 0.0))


def create_character(prefix: str, location, shirt_mat, mats, col, parent, is_attacker: bool = False) -> None:
    lx, ly, lz = location
    create_cylinder(f"{prefix}_Torso", 0.25, 0.54, (lx, ly, lz + 0.30), shirt_mat, col, vertices=20, parent=parent, bevel=0.05, radius2=0.21)
    create_cylinder(f"{prefix}_Collar", 0.22, 0.08, (lx, ly, lz + 0.56), mats["white"], col, vertices=20, parent=parent, bevel=0.02)
    create_sphere(f"{prefix}_Head", 0.24, (lx, ly, lz + 0.85), mats["skin"], col, parent=parent)
    create_sphere(f"{prefix}_EyeL", 0.036, (lx - 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    create_sphere(f"{prefix}_EyeR", 0.036, (lx + 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    if is_attacker:
        create_box(f"{prefix}_Visor", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), mats["iron"], col, bevel=0.015, parent=parent)
        create_sphere(f"{prefix}_Beanie", 0.25, (lx, ly - 0.02, lz + 0.94), shirt_mat, col, parent=parent, scale=(1.0, 1.0, 0.72))
    else:
        create_sphere(f"{prefix}_Cap", 0.25, (lx, ly - 0.03, lz + 0.93), shirt_mat, col, parent=parent, scale=(1.02, 1.02, 0.78))


def create_tree(name: str, location, mats, col) -> None:
    create_cylinder(f"{name}_Planter", 0.72, 0.22, (location[0], location[1], 0.11), mats["curb"], col, vertices=20, radius2=0.76)
    create_cylinder(f"{name}_Trunk", 0.16, 1.5, (location[0], location[1], 0.85), mats["wood"], col, vertices=12, radius2=0.11)
    for i, (dx, dy, dz, r, mk) in enumerate([(0.0, 0.0, 2.05, 0.78, "foliage"), (-0.42, 0.2, 1.82, 0.56, "foliage_lt"), (0.45, -0.15, 1.88, 0.58, "foliage")]):
        create_sphere(f"{name}_Leaf_{i}", r, (location[0] + dx, location[1] + dy, dz), mats[mk], col)


def create_streetlamp(name: str, location, mats, col) -> None:
    create_cylinder(f"{name}_Base", 0.16, 0.35, (location[0], location[1], 0.18), mats["iron"], col, vertices=12, radius2=0.12)
    create_cylinder(f"{name}_Pole", 0.055, 2.2, (location[0], location[1], 1.35), mats["iron"], col, vertices=12, radius2=0.045)
    create_sphere(f"{name}_Bulb", 0.16, (location[0], location[1], 2.52), mats["yellow"], col)


def build_stage(mats, col) -> None:
    create_cylinder("Stage_Turntable", 12.6, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06, radius2=12.2)
    create_cylinder("Stage_Plaza", 11.9, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb_Rim", 11.95, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)

    create_box("Zone_Users_Sidewalk", (13.6, 3.6, 0.16), (0.0, -6.2, 0.08), mats["curb"], col, bevel=0.03)
    create_box("Zone_Design_Sidewalk", (12.0, 3.8, 0.18), (0.0, 0.0, 0.09), mats["curb"], col, bevel=0.03)
    create_box("Zone_Vault_Sidewalk", (7.4, 3.8, 0.2), (0.0, 6.2, 0.1), mats["curb"], col, bevel=0.03)

    cz = 0.11
    for nm, p1, p2, mt in [
        ("Path_Customer_Counter", (-4.8, -5.6, cz), (-3.2, -0.4, cz), mats["sky_blue"]),
        ("Path_Bot_Bypass", (4.8, -5.6, cz), (4.0, 0.0, cz), mats["orange"]),
        ("Path_Counter_Vault", (-2.6, 0.4, cz), (-0.6, 5.4, cz), mats["emerald"]),
        ("Path_Alley_Vault", (4.0, 0.6, cz), (0.8, 5.4, cz), mats["coral"]),
    ]:
        create_pipe(nm, p1, p2, 0.06, mt, col)

    create_tree("Tree_West", (-9.4, -1.2, 0.0), mats, col)
    create_tree("Tree_East", (9.4, 1.2, 0.0), mats, col)
    for idx, pos in enumerate([(-7.4, -4.6, 0.0), (7.4, -4.6, 0.0), (-5.8, 4.4, 0.0), (5.8, 4.4, 0.0)]):
        create_streetlamp(f"Lamp_{idx}", pos, mats, col)


def build_scene_objects(mats, cols) -> Dict[str, bpy.types.Object]:
    # 1. Customer_Kiosk (-4.8, -6.2)
    cust = create_box("Customer_Kiosk", (2.7, 1.8, 0.16), (-4.8, -6.2, 0.2), mats["curb"], cols["actors"], bevel=0.03)
    create_box("Customer_Wall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), mats["plaster"], cols["actors"], bevel=0.03, parent=cust)
    create_cylinder("Customer_Roof", 1.55, 0.65, (0.0, -0.58, 2.55), mats["roof"], cols["actors"], vertices=4, parent=cust, rotation=(0.0, 0.0, math.radians(45)), radius2=1.05)
    create_awning("Customer_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), mats["sky_blue"], mats["white"], cols["actors"], parent=cust)
    create_character("Customer", (0.0, -0.1, 0.52), mats["sky_blue"], mats, cols["actors"], cust)
    create_signboard("Customer_Sign", "CUSTOMER", 2.0, (0.0, -0.25, 2.75), mats["white"], mats["ink"], mats["sky_blue"], cols["actors"], parent=cust)

    # 2. Bot_Attacker_Swarm (4.8, -6.2)
    bot = create_box("Bot_Attacker_Swarm", (2.7, 1.8, 0.16), (4.8, -6.2, 0.2), mats["curb"], cols["actors"], bevel=0.03)
    create_box("Bot_Wall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), mats["brick"], cols["actors"], bevel=0.03, parent=bot)
    create_cylinder("Bot_Cannon", 0.34, 1.35, (0.0, 0.35, 1.15), mats["iron"], cols["actors"], vertices=16, parent=bot, rotation=(math.radians(78), 0.0, 0.0))
    create_awning("Bot_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), mats["orange"], mats["white"], cols["actors"], parent=bot)
    create_character("Bot_Attacker", (0.0, -0.1, 0.52), mats["orange"], mats, cols["actors"], bot, is_attacker=True)
    create_signboard("Bot_Sign", "BOT SWARM", 2.0, (0.0, -0.25, 2.75), mats["white"], mats["ink"], mats["orange"], cols["actors"], parent=bot)

    # 3. Password_Reset_Counter (-3.2, 0.0)
    counter = create_box("Password_Reset_Counter", (2.8, 1.8, 2.4), (-3.2, 0.0, 1.38), mats["plaster"], cols["design"], bevel=0.05)
    create_box("Counter_Base", (3.0, 2.0, 0.24), (0.0, 0.0, -1.12), mats["brick"], cols["design"], bevel=0.03, parent=counter)
    create_cylinder("Counter_Roof", 2.1, 0.75, (0.0, 0.0, 1.56), mats["roof"], cols["design"], vertices=4, parent=counter, rotation=(0.0, 0.0, math.radians(45)), radius2=1.4)
    create_awning("Counter_Awning", 2.5, 0.6, (0.0, -1.02, 0.55), mats["royal_blue"], mats["white"], cols["design"], parent=counter)
    create_signboard("Counter_Sign", "VERIFY STEP", 2.2, (0.0, -0.95, 2.18), mats["white"], mats["ink"], mats["royal_blue"], cols["design"], parent=counter)

    # 4. Security_Questions_Wheel (mounted above Password_Reset_Counter / center-left)
    wheel = create_cylinder("Security_Questions_Wheel", 0.95, 0.24, (0.0, 0.0, 2.8), mats["yellow"], cols["design"], vertices=16, parent=counter, rotation=(math.radians(90), 0.0, 0.0))
    for i in range(6):
        ang = (math.tau * i) / 6.0
        create_box(f"Wheel_Spoke_{i}", (0.1, 1.82, 0.26), (0.0, 0.0, 0.0), mats["brass"], cols["design"], bevel=0.01, parent=wheel, rotation=(0.0, 0.0, ang))
    create_text_mesh("Wheel_Label", "PET / CITY?", 0.28, (0.0, -0.18, 0.0), mats["ink"], cols["design"], parent=wheel, rotation=(0.0, 0.0, 0.0))

    # 5. Checkout_Bypass_Door (4.0, 0.0) - unguarded side alley door
    bypass = create_box("Checkout_Bypass_Door", (2.6, 0.55, 0.2), (4.0, 0.0, 0.14), mats["curb"], cols["design"], bevel=0.03)
    create_box("Bypass_Pillar_L", (0.36, 0.48, 2.3), (-1.1, 0.0, 1.2), mats["brick"], cols["design"], bevel=0.03, parent=bypass)
    create_box("Bypass_Pillar_R", (0.36, 0.48, 2.3), (1.1, 0.0, 1.2), mats["brick"], cols["design"], bevel=0.03, parent=bypass)
    create_box("Bypass_Arch", (2.7, 0.55, 0.34), (0.0, 0.0, 2.42), mats["roof"], cols["design"], bevel=0.04, parent=bypass)
    bypass_leaf = create_box("Bypass_Leaf", (1.8, 0.14, 1.95), (0.0, 0.0, 1.1), mats["coral"], cols["design"], bevel=0.02, parent=bypass)
    bypass_seal = create_box("Bypass_Sealed_BrickWall", (1.9, 0.32, 2.05), (0.0, 0.0, 1.1), mats["purple"], cols["design"], bevel=0.02, parent=bypass)
    bypass_seal.scale = (0.001, 0.001, 0.001)
    create_signboard("Bypass_Sign", "BYPASS ALLEY", 2.2, (0.0, -0.32, 2.88), mats["white"], mats["ink"], mats["coral"], cols["design"], parent=bypass, text_size=0.22)

    # 6. Rate_Limiter_Turnstile (Image-2 mechanical engine turnstile in front of alley at (4.0, -2.5))
    turnstile = create_box("Rate_Limiter_Turnstile", (2.2, 1.35, 1.85), (4.0, -2.6, 1.08), mats["aluminum"], cols["design"], bevel=0.04)
    create_box("Turnstile_Cover", (2.3, 1.45, 0.24), (0.0, 0.0, 0.96), mats["iron"], cols["design"], bevel=0.03, parent=turnstile)
    create_box("Turnstile_Sump", (2.32, 1.48, 0.2), (0.0, 0.0, -0.88), mats["purple"], cols["design"], bevel=0.02, parent=turnstile)
    create_copper_manifold("Turnstile_Pipe", [(-0.85, -0.74, 0.45), (0.85, -0.74, 0.45), (0.85, -0.74, -0.3)], 0.045, mats["copper"], mats["brass"], cols["design"], parent=turnstile)
    turnstile_arm = create_box("Rate_Limiter_Arm", (2.4, 0.18, 0.24), (0.0, -0.85, 0.35), mats["emerald"], cols["design"], bevel=0.02, parent=turnstile)
    turnstile_arm.scale = (0.001, 0.001, 0.001)
    create_signboard("Turnstile_Sign", "RATE LIMITER", 2.2, (0.0, -0.7, 1.45), mats["white"], mats["ink"], mats["purple"], cols["design"], parent=turnstile, text_size=0.22)

    # 7. Threat_Model_Blueprint (0.0, 2.8)
    blueprint = create_box("Threat_Model_Blueprint", (3.2, 0.26, 2.2), (0.0, 2.8, 1.45), mats["royal_blue"], cols["design"], bevel=0.03)
    create_box("Blueprint_Frame", (3.4, 0.2, 2.4), (0.0, 0.02, 0.0), mats["white"], cols["design"], bevel=0.02, parent=blueprint)
    blueprint_ring = create_ring("State_Machine_Guard", 1.8, 0.05, (0.0, 0.0, 0.0), mats["emerald"], cols["design"], segments=24, parent=blueprint)
    blueprint_ring.scale = (0.001, 0.001, 0.001)
    create_signboard("Blueprint_Sign", "THREAT MODEL", 2.4, (0.0, -0.18, 1.5), mats["white"], mats["ink"], mats["purple"], cols["design"], parent=blueprint, text_size=0.24)

    # 8. Business_Vault (0.0, 6.2)
    vault = create_cylinder("Business_Vault", 1.55, 2.5, (0.0, 6.2, 1.48), mats["aluminum"], cols["vault"], vertices=16, bevel=0.04)
    create_sphere("Vault_Dome", 1.52, (0.0, 0.0, 1.25), mats["roof"], cols["vault"], parent=vault, scale=(1.0, 1.0, 0.45))
    promo_stack = create_box("Promo_Credit_Stack", (0.85, 0.56, 0.92), (-1.4, -1.45, -0.65), mats["emerald"], cols["vault"], bevel=0.03, parent=vault)
    create_signboard("Promo_Sign", "CREDITS", 0.95, (0.0, -0.28, 0.72), mats["white"], mats["ink"], mats["emerald"], cols["vault"], parent=promo_stack, text_size=0.19)
    create_signboard("Vault_Sign", "BUSINESS VAULT", 2.4, (0.0, -1.62, 2.02), mats["white"], mats["ink"], mats["emerald"], cols["vault"], parent=vault, text_size=0.24)

    # 9. Design_Request_Token
    token = create_cylinder("Design_Request_Token", 0.36, 0.56, (-4.8, -5.2, 1.2), mats["cyan"], cols["tokens"], vertices=8, bevel=0.03)
    create_ring("Token_Ring", 0.5, 0.03, (0.0, 0.0, 0.0), mats["brass"], cols["tokens"], segments=18, parent=token)

    rate_alert = create_cylinder("Rate_Alert_Beacon", 0.35, 0.78, (0.0, 0.0, 2.4), mats["coral"], cols["tokens"], vertices=6, parent=bot)
    create_text_mesh("Rate_Alert_Text", "429 BLOCKED", 0.28, (0.0, -0.45, 0.7), mats["coral"], cols["tokens"], parent=rate_alert)
    rate_alert.scale = (0.001, 0.001, 0.001)

    return {
        "wheel": wheel,
        "bypass_leaf": bypass_leaf,
        "bypass_seal": bypass_seal,
        "turnstile_arm": turnstile_arm,
        "blueprint_ring": blueprint_ring,
        "promo_stack": promo_stack,
        "token": token,
        "rate_alert": rate_alert,
    }


def setup_world_and_camera(col) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_Design_World")
    scene.world = world
    if getattr(world, "node_tree", None) is None and hasattr(world, "use_nodes"):
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = PALETTE["sky_bg"]
        bg.inputs["Strength"].default_value = 1.25

    sun = bpy.data.lights.new(name="Sun_Key", type="SUN")
    sun.energy = 2.5
    sun.color = (1.0, 0.97, 0.92)
    sun_obj = bpy.data.objects.new("Sun_Key", sun)
    link_to_collection(sun_obj, col)
    sun_obj.rotation_euler = (math.radians(46.0), math.radians(18.0), math.radians(28.0))

    fill = bpy.data.lights.new(name="Sky_Fill", type="AREA")
    fill.energy = 160.0
    fill.size = 18.0
    fill.color = (0.86, 0.94, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill)
    link_to_collection(fill_obj, col)
    fill_obj.location = (0.0, 2.0, 14.0)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 32.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    link_to_collection(cam_obj, col)
    cam_obj.location = (0.0, -18.8, 11.6)
    cam_obj.rotation_euler = (Vector((0.0, 0.2, 1.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980


def get_action_fcurves(action, anim_data):
    if hasattr(action, "fcurves"):
        return action.fcurves
    if anim_utils is not None and getattr(anim_data, "action_slot", None) is not None:
        cb = anim_utils.action_get_channelbag_for_slot(action, anim_data.action_slot)
        if cb is not None:
            return cb.fcurves
    return []


class ClipRecorder:
    def __init__(self, clip_name: str, start_frame: int, end_frame: int) -> None:
        self.clip_name = clip_name
        self.start_frame = start_frame
        self.end_frame = end_frame
        self._actions: Dict[bpy.types.Object, bpy.types.Action] = {}

    def _ensure_action(self, obj) -> None:
        ad = obj.animation_data or obj.animation_data_create()
        if obj not in self._actions:
            act = bpy.data.actions.new(name=f"{obj.name}__{self.clip_name}")
            ad.action = act
            if hasattr(act, "slots"):
                slot = act.slots.new(id_type="OBJECT", name=obj.name)
                ad.action_slot = slot
            self._actions[obj] = act
        else:
            ad.action = self._actions[obj]
            if hasattr(ad.action, "slots") and ad.action.slots:
                ad.action_slot = ad.action.slots[0]

    def key(self, obj, frame_offset: int, location=None, rotation=None, scale=None) -> None:
        frame = self.start_frame + frame_offset
        self._ensure_action(obj)
        if location is not None:
            obj.location = location
            obj.keyframe_insert(data_path="location", frame=frame)
        if rotation is not None:
            obj.rotation_euler = rotation
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        if scale is not None:
            obj.scale = scale
            obj.keyframe_insert(data_path="scale", frame=frame)

    def finalize(self) -> None:
        for obj, act in self._actions.items():
            ad = obj.animation_data
            for fc in get_action_fcurves(act, ad):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"
            track = ad.nla_tracks.new()
            track.name = self.clip_name
            strip = track.strips.new(self.clip_name, self.start_frame, act)
            strip.action_frame_start = self.start_frame
            strip.action_frame_end = self.end_frame
            strip.extrapolation = "NOTHING"
            ad.action = None


def reset_baseline(rec: ClipRecorder, actors: Dict[str, bpy.types.Object], f: int = 0) -> None:
    tiny = (0.001, 0.001, 0.001)
    one = (1.0, 1.0, 1.0)
    rec.key(actors["wheel"], f, rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["bypass_leaf"], f, location=(0.0, 0.0, 1.1), scale=one)
    rec.key(actors["bypass_seal"], f, scale=tiny)
    rec.key(actors["turnstile_arm"], f, scale=tiny)
    rec.key(actors["blueprint_ring"], f, scale=tiny, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["promo_stack"], f, location=(-1.4, -1.45, -0.65))
    rec.key(actors["token"], f, location=(-4.8, -5.2, 1.2), scale=one)
    rec.key(actors["rate_alert"], f, scale=tiny)


def animate_all(actors: Dict[str, bpy.types.Object]) -> None:
    # 1. Valid_User_Workflow
    r1 = ClipRecorder("Valid_User_Workflow", 1, 180)
    reset_baseline(r1, actors, 0)
    t = actors["token"]
    r1.key(t, 20, location=(-3.2, -1.5, 1.2))
    r1.key(t, 75, location=(-3.2, 0.2, 1.25))
    r1.key(t, 145, location=(-0.5, 5.2, 1.25))
    r1.key(actors["promo_stack"], 140, location=(-1.4, -1.45, -0.65))
    r1.key(actors["promo_stack"], 162, location=(-1.4, -2.05, -0.35))
    r1.key(actors["promo_stack"], 179, location=(-1.4, -1.45, -0.65))
    r1.finalize()

    # 2. Workflow_Bypass_Flaw
    r2 = ClipRecorder("Workflow_Bypass_Flaw", 201, 380)
    reset_baseline(r2, actors, 0)
    t = actors["token"]
    r2.key(t, 0, location=(4.8, -5.2, 1.2))
    r2.key(t, 45, location=(4.0, -2.5, 1.2))
    r2.key(actors["bypass_leaf"], 50, location=(0.0, 0.0, 1.1))
    r2.key(actors["bypass_leaf"], 90, location=(1.45, 0.0, 1.1))
    r2.key(t, 100, location=(4.0, 0.5, 1.25))
    r2.key(t, 165, location=(0.5, 5.2, 1.25))
    r2.finalize()

    # 3. Unlimited_Guess_Abuse
    r3 = ClipRecorder("Unlimited_Guess_Abuse", 401, 580)
    reset_baseline(r3, actors, 0)
    t = actors["token"]
    r3.key(t, 0, location=(4.8, -5.2, 1.2))
    r3.key(t, 45, location=(-2.0, -2.0, 1.3))
    r3.key(actors["wheel"], 30, rotation=(math.radians(90), 0.0, 0.0))
    r3.key(actors["wheel"], 120, rotation=(math.radians(90), 0.0, math.tau * 3))
    r3.key(t, 115, location=(-0.5, 5.2, 1.25))
    r3.key(actors["promo_stack"], 100, location=(-1.4, -1.45, -0.65))
    r3.key(actors["promo_stack"], 155, location=(-1.4, -2.35, -0.1))
    r3.finalize()

    # 4. Threat_Model_Redesign
    r4 = ClipRecorder("Threat_Model_Redesign", 601, 780)
    reset_baseline(r4, actors, 0)
    r4.key(actors["blueprint_ring"], 10, scale=(0.001, 0.001, 0.001))
    r4.key(actors["blueprint_ring"], 65, scale=(1.15, 1.15, 1.15), rotation=(0.0, 0.0, math.pi))
    r4.key(actors["bypass_seal"], 55, scale=(0.001, 0.001, 0.001))
    r4.key(actors["bypass_seal"], 105, scale=(1.0, 1.0, 1.0))
    r4.key(actors["turnstile_arm"], 85, scale=(0.001, 0.001, 0.001))
    r4.key(actors["turnstile_arm"], 145, scale=(1.0, 1.0, 1.0))
    r4.finalize()

    # 5. Verified_Secure_Design
    r5 = ClipRecorder("Verified_Secure_Design", 801, 980)
    reset_baseline(r5, actors, 0)
    r5.key(actors["blueprint_ring"], 0, scale=(1.0, 1.0, 1.0))
    r5.key(actors["bypass_seal"], 0, scale=(1.0, 1.0, 1.0))
    r5.key(actors["turnstile_arm"], 0, scale=(1.0, 1.0, 1.0))
    t = actors["token"]
    r5.key(t, 0, location=(4.8, -5.2, 1.2))
    r5.key(t, 45, location=(4.0, -3.5, 1.2))
    r5.key(actors["rate_alert"], 40, scale=(0.001, 0.001, 0.001))
    r5.key(actors["rate_alert"], 68, scale=(1.15, 1.15, 1.15))
    r5.key(t, 82, location=(4.8, -5.2, 1.2))
    r5.key(t, 105, location=(-4.8, -5.2, 1.2))
    r5.key(t, 145, location=(-3.2, 0.2, 1.25))
    r5.key(t, 178, location=(-0.5, 5.2, 1.25))
    r5.finalize()


def add_timeline_markers() -> None:
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    for frame, label in TIMELINE_MARKERS:
        scene.timeline_markers.new(name=label, frame=frame)


def get_project_root() -> Path:
    if "__file__" in globals():
        candidate = Path(__file__).resolve()
        if candidate.is_file():
            return candidate.parent.parent.parent
    return Path(r"d:\animation\owasp-3d-explorer")


def build_scene() -> Path:
    clear_scene()
    cols = {
        "stage": get_or_create_collection("01_Stage"),
        "actors": get_or_create_collection("02_Customer_And_Bot"),
        "design": get_or_create_collection("03_Architecture_And_Controls"),
        "vault": get_or_create_collection("04_Vault"),
        "tokens": get_or_create_collection("05_Tokens"),
        "studio": get_or_create_collection("06_Camera_And_World"),
    }
    mats = build_materials()
    build_stage(mats, cols["stage"])
    actors = build_scene_objects(mats, cols)
    setup_world_and_camera(cols["studio"])
    animate_all(actors)
    add_timeline_markers()
    bpy.context.scene.frame_set(1)

    root = get_project_root()
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    blend_path = root / "blender" / "projects" / "insecure_design.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OWASP-3D] Saved Insecure Design project: {blend_path}")
    return blend_path


def parse_export_arg() -> Optional[str]:
    if "--" not in sys.argv:
        return None
    extra = sys.argv[sys.argv.index("--") + 1 :]
    if "--export-glb" in extra:
        idx = extra.index("--export-glb")
        if idx + 1 < len(extra):
            return extra[idx + 1]
    return None


if __name__ == "__main__":
    build_scene()
    glb_out = parse_export_arg()
    if glb_out:
        out_path = Path(glb_out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(
            filepath=str(out_path),
            export_format="GLB",
            export_animations=True,
            export_animation_mode="NLA_TRACKS",
            export_merge_animation="NLA_TRACK",
            export_anim_slide_to_zero=True,
            export_materials="EXPORT",
            export_cameras=True,
            export_apply=True,
            export_draco_mesh_compression_enable=False,
            export_draco_mesh_compression_level=6,
        )
        print(f"[OWASP-3D] Exported Insecure Design GLB: {out_path}")
