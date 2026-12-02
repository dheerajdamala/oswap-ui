"""
OWASP 3D Vulnerability Explorer — Module A02:2025 (Security Misconfiguration)
Rich Diorama & Mechanical-Precision Blender Scene (Blender 4.x / 5.3+).

Canonical Objects (10):
  Admin_User, Attacker, Configuration_Panel, Web_App_Server,
  Admin_Console_Door, Cloud_Storage_Bucket, Debug_Error_Screen,
  Sensitive_Config_Vault, Security_Hardening_Shield, Request_Probe

NLA Clips (5):
  Default_Insecure_Setup, Default_Credentials_Access, Error_Stack_Exposure,
  Hardened_Configuration, Verified_Hardened_Access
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
    ("Default_Insecure_Setup", 1, 180, "Admin deploys server with factory defaults, debug mode ON, and public bucket"),
    ("Default_Credentials_Access", 201, 380, "Attacker unlocks Admin_Console_Door using default admin/1234"),
    ("Error_Stack_Exposure", 401, 580, "Debug_Error_Screen broadcasts .env secrets and stack traces"),
    ("Hardened_Configuration", 601, 780, "Purple Security_Hardening_Shield flips switches to locked and private"),
    ("Verified_Hardened_Access", 801, 980, "Attacker blocked while Admin accesses hardened server safely"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Admin_Deploys_Default"),
    (55, "01_Default_Switches_Left_On"),
    (125, "01_Bucket_Public_Exposed"),
    (201, "02_Attacker_Probes_Admin"),
    (260, "02_Tries_Default_admin_1234"),
    (320, "02_Admin_Door_Opens"),
    (401, "03_Attacker_Triggers_Error"),
    (455, "03_Debug_Screen_Broadcasts"),
    (525, "03_Secrets_Leaked"),
    (601, "04_Hardening_Shield_Active"),
    (660, "04_Switches_Flipped_Safe"),
    (730, "04_Admin_Door_Locked"),
    (801, "05_Attacker_Retries_Default"),
    (860, "05_Blocked_By_Hardening"),
    (930, "05_Admin_Verified_Access"),
]

PALETTE = {
    "bg_sky": (0.74, 0.84, 0.98, 1.0),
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
    "sky_blue": (0.04, 0.32, 0.78, 1.0),
    "royal_blue": (0.02, 0.13, 0.56, 1.0),
    "mint": (0.06, 0.54, 0.26, 1.0),
    "emerald": (0.02, 0.42, 0.16, 1.0),
    "yellow": (0.88, 0.48, 0.02, 1.0),
    "orange": (0.86, 0.20, 0.02, 1.0),
    "coral": (0.76, 0.06, 0.08, 1.0),
    "purple": (0.22, 0.09, 0.58, 1.0),
    "glass": (0.18, 0.62, 0.85, 1.0),
    "skin_warm": (0.76, 0.45, 0.30, 1.0),
    "white": (0.86, 0.84, 0.78, 1.0),
    "ink_navy": (0.02, 0.03, 0.06, 1.0),
}


def clear_scene() -> None:
    bpy.context.scene.timeline_markers.clear()
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for datablocks in (
        bpy.data.meshes, bpy.data.curves, bpy.data.materials,
        bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds,
    ):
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


def create_pbr_material(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.45,
    emission_color: Optional[Tuple[float, float, float, float]] = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
    transmission: float = 0.0,
) -> bpy.types.Material:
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
        "stone_base": create_pbr_material("MSC_Stone", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("MSC_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("MSC_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("MSC_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("MSC_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("MSC_Roof", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("MSC_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("MSC_Iron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("MSC_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("MSC_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("MSC_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("MSC_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("MSC_FoliageLt", PALETTE["foliage_lt"], roughness=0.70),
        "skin": create_pbr_material("MSC_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material("MSC_Glass", PALETTE["glass"], roughness=0.08, alpha=0.45, transmission=0.62, emission_color=PALETTE["sky_blue"], emission_strength=0.12),
        "sky_blue": create_pbr_material("MSC_SkyBlue", PALETTE["sky_blue"], roughness=0.32, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "royal_blue": create_pbr_material("MSC_RoyalBlue", PALETTE["royal_blue"], roughness=0.30, emission_color=PALETTE["royal_blue"], emission_strength=0.3),
        "mint": create_pbr_material("MSC_Mint", PALETTE["mint"], roughness=0.32, emission_color=PALETTE["mint"], emission_strength=0.08),
        "emerald": create_pbr_material("MSC_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.08),
        "yellow": create_pbr_material("MSC_Yellow", PALETTE["yellow"], roughness=0.30, emission_color=PALETTE["yellow"], emission_strength=0.08),
        "orange": create_pbr_material("MSC_Orange", PALETTE["orange"], roughness=0.32, emission_color=PALETTE["orange"], emission_strength=0.08),
        "coral": create_pbr_material("MSC_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.08),
        "purple": create_pbr_material("MSC_Purple", PALETTE["purple"], roughness=0.30, emission_color=PALETTE["purple"], emission_strength=0.08),
        "white": create_pbr_material("MSC_White", PALETTE["white"], roughness=0.30, emission_color=PALETTE["white"], emission_strength=0.0),
        "ink": create_pbr_material("MSC_Ink", PALETTE["ink_navy"], roughness=0.35),
    }


def apply_bmesh_bevel(bm: bmesh.types.BMesh, width: float = 0.025, segments: int = 2) -> None:
    if width <= 0.0:
        return
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, affect="EDGES", clamp_overlap=True)


def create_box(name, size, location, material, col, bevel=0.025, parent=None, rotation=(0.0, 0.0, 0.0)):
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


def create_cylinder(name, r1, r2, depth, location, material, col, vertices=24, parent=None, rotation=(0.0, 0.0, 0.0), bevel=0.015):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=r1, radius2=r2, depth=depth)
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


def create_sphere(name, radius, location, material, col, parent=None, scale=(1.0, 1.0, 1.0)):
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


def create_ring(name, major_r, minor_r, location, material, col, segments=28, parent=None, rotation=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    tube_steps = 10
    ring_verts = []
    for i in range(segments):
        theta = (2.0 * math.pi * i) / segments
        loop = []
        for j in range(tube_steps):
            phi = (2.0 * math.pi * j) / tube_steps
            r = major_r + math.cos(phi) * minor_r
            loop.append(bm.verts.new((math.cos(theta) * r, math.sin(theta) * r, math.sin(phi) * minor_r)))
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


def create_text_mesh(name, text, size, location, material, col, parent=None, rotation=(math.radians(82.0), 0.0, 0.0), extrude=0.022):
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
    mesh = bpy.data.meshes.new_from_object(temp_obj.evaluated_get(depsgraph), preserve_all_data_layers=False, depsgraph=depsgraph)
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


def create_signboard(name, text, width, location, board_mat, text_mat, frame_mat, col, parent=None, text_size=0.26):
    frame = create_box(f"{name}_Frame", (width + 0.14, 0.12, 0.56), location, frame_mat, col, bevel=0.02, parent=parent)
    create_box(f"{name}_Plate", (width, 0.14, 0.44), (0.0, -0.01, 0.0), board_mat, col, bevel=0.01, parent=frame)
    create_text_mesh(f"{name}_Text", text, text_size, (0.0, -0.09, 0.0), text_mat, col, parent=frame, rotation=(math.radians(90.0), 0.0, 0.0), extrude=0.018)
    return frame


def create_pipe_segment(name, start, end, radius, material, col, parent=None):
    v1, v2 = Vector(start), Vector(end)
    delta = v2 - v1
    mid = (v1 + v2) * 0.5
    rot = delta.normalized().to_track_quat("Z", "Y").to_euler()
    return create_cylinder(name, radius, radius, delta.length, (mid.x, mid.y, mid.z), material, col, vertices=14, rotation=tuple(rot), bevel=0.0, parent=parent)


def create_copper_manifold(prefix, points, radius, pipe_mat, flange_mat, col, parent=None):
    for i in range(len(points) - 1):
        create_pipe_segment(f"{prefix}_S{i}", points[i], points[i + 1], radius, pipe_mat, col, parent=parent)
    for i, pt in enumerate(points):
        create_sphere(f"{prefix}_J{i}", radius * 1.35, pt, flange_mat, col, parent=parent)


def create_awning(name, width, depth, location, mat_a, mat_b, col, parent=None, stripes=5):
    sw = width / stripes
    for i in range(stripes):
        sx = -width * 0.5 + sw * (i + 0.5)
        create_box(f"{name}_S{i}", (sw * 0.98, depth, 0.08), (location[0] + sx, location[1], location[2]), mat_a if i % 2 == 0 else mat_b, col, bevel=0.01, parent=parent, rotation=(math.radians(24.0), 0.0, 0.0))


def create_recessed_window(name, location, mats, col, parent, width=0.65, height=0.82):
    create_box(f"{name}_Frame", (width + 0.1, 0.08, height + 0.1), location, mats["white"], col, bevel=0.012, parent=parent)
    create_box(f"{name}_Glass", (width - 0.04, 0.05, height - 0.04), (location[0], location[1] - 0.02, location[2]), mats["glass"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_MullionV", (0.04, 0.08, height), (location[0], location[1] - 0.03, location[2]), mats["white"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_Sill", (width + 0.18, 0.16, 0.06), (location[0], location[1] - 0.05, location[2] - height * 0.5 - 0.04), mats["curb"], col, bevel=0.01, parent=parent)


def create_stylized_character(prefix, location, shirt_mat, hat_mat, mats, col, parent, is_attacker=False):
    lx, ly, lz = location
    create_cylinder(f"{prefix}_Torso", 0.25, 0.21, 0.54, (lx, ly, lz + 0.30), shirt_mat, col, vertices=20, parent=parent, bevel=0.05)
    create_cylinder(f"{prefix}_Collar", 0.22, 0.22, 0.08, (lx, ly, lz + 0.56), mats["white"], col, vertices=20, parent=parent, bevel=0.02)
    create_cylinder(f"{prefix}_ArmL", 0.075, 0.065, 0.44, (lx - 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(-18)))
    create_cylinder(f"{prefix}_ArmR", 0.075, 0.065, 0.44, (lx + 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(18)))
    create_cylinder(f"{prefix}_Neck", 0.09, 0.09, 0.14, (lx, ly, lz + 0.62), mats["skin"], col, vertices=14, parent=parent)
    create_sphere(f"{prefix}_Head", 0.24, (lx, ly, lz + 0.85), mats["skin"], col, parent=parent)
    create_sphere(f"{prefix}_EyeL", 0.036, (lx - 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    create_sphere(f"{prefix}_EyeR", 0.036, (lx + 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    if is_attacker:
        create_box(f"{prefix}_Visor", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), mats["iron"], col, bevel=0.015, parent=parent)
        create_sphere(f"{prefix}_Beanie", 0.25, (lx, ly - 0.02, lz + 0.94), shirt_mat, col, parent=parent, scale=(1.0, 1.0, 0.72))
    else:
        create_sphere(f"{prefix}_Cap", 0.25, (lx, ly - 0.03, lz + 0.93), hat_mat, col, parent=parent, scale=(1.02, 1.02, 0.78))
        create_box(f"{prefix}_Brim", (0.28, 0.18, 0.04), (lx, ly + 0.16, lz + 0.98), hat_mat, col, bevel=0.015, parent=parent)


def create_tree(name, location, mats, col):
    create_cylinder(f"{name}_Planter", 0.72, 0.76, 0.22, (location[0], location[1], 0.11), mats["curb"], col, vertices=20)
    create_cylinder(f"{name}_Trunk", 0.16, 0.11, 1.5, (location[0], location[1], 0.85), mats["wood"], col, vertices=12)
    for i, (dx, dy, dz, r, mkey) in enumerate([
        (0.0, 0.0, 2.05, 0.78, "foliage"),
        (-0.42, 0.2, 1.82, 0.56, "foliage_lt"),
        (0.45, -0.15, 1.88, 0.58, "foliage"),
    ]):
        create_sphere(f"{name}_Leaf_{i}", r, (location[0] + dx, location[1] + dy, dz), mats[mkey], col)


def build_environment(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder("Stage_Turntable", 12.6, 12.2, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06)
    create_cylinder("Stage_Plaza", 11.9, 11.9, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb", 11.95, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)

    create_box("Zone_Users_Sidewalk", (15.2, 3.6, 0.18), (0.0, -6.5, 0.09), mats["curb"], col, bevel=0.04)
    create_box("Zone_Cloud_Sidewalk", (13.8, 4.4, 0.2), (0.0, 0.0, 0.1), mats["curb"], col, bevel=0.04)
    create_box("Zone_Vault_Sidewalk", (6.8, 3.6, 0.22), (0.0, 5.8, 0.11), mats["curb"], col, bevel=0.04)

    cz = 0.12
    for pname, p1, p2, m in [
        ("Path_Admin_Config", (-5.4, -5.6, cz), (-4.4, -0.8, cz), mats["sky_blue"]),
        ("Path_Admin_Server", (-4.8, -5.6, cz), (-0.7, -2.0, cz), mats["mint"]),
        ("Path_Attacker_Door", (5.4, -5.6, cz), (0.7, -2.0, cz), mats["orange"]),
        ("Path_Config_Server", (-3.3, 0.2, cz), (-1.4, 0.0, cz), mats["purple"]),
        ("Path_Server_Bucket", (1.4, 0.0, cz), (3.4, 0.2, cz), mats["sky_blue"]),
        ("Path_Server_Vault", (0.0, 1.0, cz), (0.0, 5.0, cz), mats["royal_blue"]),
    ]:
        create_pipe_segment(pname, p1, p2, 0.06, m, col)

    create_tree("Tree_West", (-9.0, -2.0, 0.0), mats, col)
    create_tree("Tree_East", (9.0, -2.0, 0.0), mats, col)


def build_character_station(name, location, accent_mat, wall_mat, mats, col, sign_text, is_attacker=False):
    root = create_box(name, (2.7, 1.8, 0.16), (location[0], location[1], 0.22), mats["curb"], col, bevel=0.03)
    create_box(f"{name}_BoothWall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), wall_mat, col, bevel=0.03, parent=root)
    create_cylinder(f"{name}_Roof", 1.55, 1.05, 0.65, (0.0, -0.58, 2.55), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)))
    create_recessed_window(f"{name}_Win", (0.0, -0.3, 1.55), mats, col, root, width=0.85, height=0.72)
    create_awning(f"{name}_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), accent_mat, mats["white"], col, parent=root, stripes=5)
    create_signboard(f"{name}_Sign", sign_text, 1.9, (0.0, -0.25, 2.75), mats["white"], mats["ink"], accent_mat, col, parent=root, text_size=0.26)
    create_box(f"{name}_Desk", (2.1, 0.95, 0.74), (0.0, 0.28, 0.44), mats["wood"], col, bevel=0.03, parent=root)
    create_box(f"{name}_DeskTop", (2.25, 1.08, 0.07), (0.0, 0.28, 0.83), mats["plaster"], col, bevel=0.02, parent=root)
    create_box(f"{name}_Monitor", (1.15, 0.07, 0.65), (0.0, 0.52, 1.24), mats["iron"], col, bevel=0.02, parent=root)
    create_box(f"{name}_Screen", (1.03, 0.04, 0.53), (0.0, 0.48, 1.24), accent_mat, col, bevel=0.008, parent=root)
    create_stylized_character(name, (0.0, -0.15, 0.52), accent_mat, accent_mat, mats, col, root, is_attacker=is_attacker)
    return root


def build_configuration_panel(mats, col) -> Dict[str, bpy.types.Object]:
    """Build a detailed mechanical control board with arched hood, pressure gauges, copper pipes, and 3 levers."""
    root = create_box("Configuration_Panel", (2.4, 1.3, 2.5), (-4.4, 0.2, 1.42), mats["aluminum"], col, bevel=0.05)
    create_box("Config_Hood", (2.55, 1.45, 0.28), (0.0, 0.0, 1.32), mats["roof"], col, bevel=0.04, parent=root)
    create_box("Config_Faceplate", (2.1, 0.14, 1.95), (0.0, -0.62, 0.02), mats["plaster"], col, bevel=0.02, parent=root)
    create_box("Config_BaseTrim", (2.55, 1.45, 0.18), (0.0, 0.0, -1.18), mats["purple"], col, bevel=0.02, parent=root)
    create_copper_manifold("Config_Pipe", [(1.25, -0.35, 0.8), (1.42, -0.35, 0.8), (1.42, -0.35, -0.8)], 0.045, mats["copper"], mats["brass"], col, parent=root)

    # 3 recessed gauge dials above 3 physical toggle levers
    for idx, gx in enumerate((-0.62, 0.0, 0.62)):
        create_cylinder(f"Config_Gauge_{idx}", 0.2, 0.2, 0.12, (gx, -0.7, 0.72), mats["brass"], col, vertices=18, parent=root, rotation=(math.radians(90), 0.0, 0.0))
        create_cylinder(f"Config_Dial_{idx}", 0.15, 0.15, 0.14, (gx, -0.71, 0.72), mats["white"], col, vertices=18, parent=root, rotation=(math.radians(90), 0.0, 0.0))

    lever_pass = create_box("Toggle_Default_Password", (0.28, 0.55, 0.14), (-0.62, -0.78, 0.15), mats["yellow"], col, bevel=0.03, parent=root)
    create_sphere("Lever_Pass_Ball", 0.12, (0.0, -0.28, 0.0), mats["yellow"], col, parent=lever_pass)
    lever_debug = create_box("Toggle_Debug_Mode", (0.28, 0.55, 0.14), (0.0, -0.78, 0.15), mats["coral"], col, bevel=0.03, parent=root)
    create_sphere("Lever_Debug_Ball", 0.12, (0.0, -0.28, 0.0), mats["coral"], col, parent=lever_debug)
    lever_bucket = create_box("Toggle_Public_Bucket", (0.28, 0.55, 0.14), (0.62, -0.78, 0.15), mats["orange"], col, bevel=0.03, parent=root)
    create_sphere("Lever_Bucket_Ball", 0.12, (0.0, -0.28, 0.0), mats["orange"], col, parent=lever_bucket)

    create_signboard("Configuration_Panel_Sign", "CONFIG PANEL", 2.2, (0.0, -0.6, 1.8), mats["white"], mats["ink"], mats["purple"], col, parent=root, text_size=0.25)
    return {"config_root": root, "lever_pass": lever_pass, "lever_debug": lever_debug, "lever_bucket": lever_bucket}


def build_web_app_server(mats, col) -> Dict[str, bpy.types.Object]:
    """Build Web_App_Server as a cozy architectural Cloud House + striped awning + copper pipes + hinged door."""
    root = create_box("Web_App_Server", (2.9, 1.9, 2.9), (0.0, -0.2, 1.62), mats["plaster"], col, bevel=0.05)
    create_cylinder("Web_App_Roof", 2.25, 1.5, 0.95, (0.0, 0.0, 1.92), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)))
    create_box("Web_App_Base", (3.1, 2.1, 0.22), (0.0, 0.0, -1.36), mats["brick"], col, bevel=0.03, parent=root)
    create_recessed_window("App_Win_L", (-0.82, -0.98, 0.72), mats, col, root)
    create_recessed_window("App_Win_R", (0.82, -0.98, 0.72), mats, col, root)
    create_awning("App_Door_Awning", 1.8, 0.65, (0.0, -1.25, 0.02), mats["sky_blue"], mats["white"], col, parent=root, stripes=5)
    create_copper_manifold("App_SidePipe", [(1.5, -0.4, 0.8), (1.7, -0.4, 0.8), (1.7, -0.4, -0.8)], 0.055, mats["copper"], mats["brass"], col, parent=root)
    create_signboard("Web_App_Server_Sign", "CLOUD APP SERVER", 2.4, (0.0, -0.98, 2.55), mats["white"], mats["ink"], mats["royal_blue"], col, parent=root, text_size=0.25)

    # Hinged Admin Console Door with brass handle
    door = create_box("Admin_Console_Door", (1.28, 0.18, 1.8), (0.0, -1.95, 1.06), mats["yellow"], col, bevel=0.03)
    create_box("Admin_Door_Panel", (0.95, 0.2, 1.45), (0.0, -0.01, 0.0), mats["plaster"], col, bevel=0.015, parent=door)
    create_sphere("Admin_Door_Knob", 0.08, (0.42, -0.14, -0.05), mats["brass"], col, parent=door)
    create_signboard("Admin_Door_Sign", "ADMIN DOOR", 1.35, (0.0, -0.14, 0.55), mats["yellow"], mats["ink"], mats["iron"], col, parent=door, text_size=0.18)

    debug_screen = create_box("Debug_Error_Screen", (2.95, 0.14, 1.35), (0.0, -1.45, 3.4), mats["coral"], col, bevel=0.04)
    create_text_mesh("Debug_Error_Text", "DEBUG: DB_PASS=...", 0.26, (0.0, -0.12, 0.0), mats["white"], col, parent=debug_screen, rotation=(math.radians(90.0), 0.0, 0.0))
    debug_screen.scale = (0.001, 0.001, 0.001)
    return {"app_root": root, "admin_door": door, "debug_screen": debug_screen}


def build_storage_and_vault(mats, col) -> Dict[str, bpy.types.Object]:
    """Build mechanical Cloud_Storage_Bucket silo tank + bank-vault Sensitive_Config_Vault + Hardening Shield."""
    bucket = create_cylinder("Cloud_Storage_Bucket", 1.1, 1.1, 2.2, (4.4, 0.2, 1.3), mats["aluminum"], col, vertices=24, bevel=0.04)
    create_sphere("Bucket_Dome", 1.08, (0.0, 0.0, 1.1), mats["sky_blue"], col, parent=bucket, scale=(1.0, 1.0, 0.42))
    create_cylinder("Bucket_ValveWheel", 0.28, 0.28, 0.1, (0.0, -1.16, 0.2), mats["brass"], col, vertices=14, parent=bucket, rotation=(math.radians(90), 0.0, 0.0))
    bucket_ring = create_ring("Bucket_Public_Ring", 1.24, 0.06, (0.0, 0.0, -0.25), mats["orange"], col, segments=28, parent=bucket)
    create_signboard("Cloud_Storage_Bucket_Sign", "CLOUD BUCKET", 2.1, (0.0, -1.05, 1.75), mats["white"], mats["ink"], mats["sky_blue"], col, parent=bucket, text_size=0.24)

    vault = create_cylinder("Sensitive_Config_Vault", 1.4, 1.4, 2.4, (0.0, 5.8, 1.42), mats["aluminum"], col, vertices=16, bevel=0.04)
    create_sphere("Vault_Dome", 1.36, (0.0, 0.0, 1.2), mats["roof"], col, parent=vault, scale=(1.0, 1.0, 0.42))
    create_ring("Vault_BrassBand", 1.46, 0.055, (0.0, 0.0, 0.5), mats["brass"], col, segments=28, parent=vault)
    create_cylinder("Vault_DoorWheel", 0.34, 0.34, 0.12, (0.0, -1.42, 0.0), mats["brass"], col, vertices=16, parent=vault, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("Sensitive_Config_Vault_Sign", ".ENV & SECRETS", 2.2, (0.0, -1.3, 1.85), mats["white"], mats["ink"], mats["royal_blue"], col, parent=vault, text_size=0.25)

    shield = create_box("Security_Hardening_Shield", (3.2, 0.22, 2.1), (0.0, -2.5, 1.28), mats["purple"], col, bevel=0.05)
    create_text_mesh("Security_Hardening_Text", "HARDENED LOCK", 0.3, (0.0, -0.16, 0.0), mats["white"], col, parent=shield, rotation=(math.radians(90.0), 0.0, 0.0))
    shield.scale = (0.001, 0.001, 0.001)

    probe = create_cylinder("Request_Probe", 0.3, 0.3, 0.5, (-5.4, -5.6, 1.25), mats["sky_blue"], col, vertices=16, bevel=0.04)
    create_ring("Request_Probe_Halo", 0.45, 0.03, (0.0, 0.0, 0.0), mats["white"], col, segments=20, parent=probe)
    create_signboard("Request_Probe_Badge", "admin/1234", 1.45, (0.0, 0.0, 0.68), mats["white"], mats["ink"], mats["sky_blue"], col, parent=probe, text_size=0.2)
    return {"bucket": bucket, "bucket_ring": bucket_ring, "vault": vault, "shield": shield, "probe": probe}


def setup_lighting_and_camera(col: bpy.types.Collection) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_Misconfig_Diorama")
    scene.world = world
    if getattr(world, "node_tree", None) is None and hasattr(world, "use_nodes"):
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = PALETTE["bg_sky"]
        bg.inputs["Strength"].default_value = 1.2

    key_data = bpy.data.lights.new("Sun_Key", type="AREA")
    key_data.energy = 3400.0
    key_data.size = 12.0
    key_data.color = (1.0, 0.97, 0.92)
    key_obj = bpy.data.objects.new("Sun_Key", key_data)
    link_to_collection(key_obj, col)
    key_obj.location = (-8.5, -9.5, 13.0)
    key_obj.rotation_euler = (math.radians(42.0), 0.0, math.radians(-35.0))

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 33.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    link_to_collection(cam_obj, col)
    cam_obj.location = (0.0, -18.2, 11.2)
    cam_obj.rotation_euler = (Vector((0.0, 0.2, 1.1)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980


# ---------------------------------------------------------------------------
# Keyframes & NLA Clips (Identical Names & Semantics)
# ---------------------------------------------------------------------------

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

    def _ensure_action(self, obj: bpy.types.Object) -> None:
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

    def key(self, obj, frame_offset, location=None, rotation=None, scale=None):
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


def reset_baseline(rec, actors, f=0):
    tiny = (0.001, 0.001, 0.001)
    one = (1.0, 1.0, 1.0)
    rec.key(actors["admin_door"], f, location=(0.0, -1.95, 1.06), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["debug_screen"], f, scale=tiny)
    rec.key(actors["shield"], f, scale=tiny)
    rec.key(actors["lever_pass"], f, rotation=(math.radians(-30), 0.0, 0.0))
    rec.key(actors["lever_debug"], f, rotation=(math.radians(-30), 0.0, 0.0))
    rec.key(actors["lever_bucket"], f, rotation=(math.radians(-30), 0.0, 0.0))
    rec.key(actors["bucket_ring"], f, scale=one)


def animate_default_insecure_setup(actors):
    rec = ClipRecorder("Default_Insecure_Setup", 1, 180)
    reset_baseline(rec, actors, 0)
    p = actors["probe"]
    rec.key(p, 0, location=(-5.6, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 48, location=(-4.4, -0.9, 1.35))
    rec.key(actors["lever_pass"], 55, rotation=(math.radians(-35), 0.0, 0.0))
    rec.key(actors["lever_debug"], 72, rotation=(math.radians(-35), 0.0, 0.0))
    rec.key(actors["lever_bucket"], 90, rotation=(math.radians(-35), 0.0, 0.0))
    rec.key(p, 110, location=(0.0, -1.6, 1.35))
    rec.key(p, 155, location=(4.4, -0.9, 1.35))
    rec.key(actors["bucket_ring"], 140, scale=(1.0, 1.0, 1.0))
    rec.key(actors["bucket_ring"], 175, scale=(1.22, 1.22, 1.22))
    rec.finalize()


def animate_default_credentials_access(actors):
    rec = ClipRecorder("Default_Credentials_Access", 201, 380)
    reset_baseline(rec, actors, 0)
    p = actors["probe"]
    rec.key(p, 0, location=(5.6, -5.5, 1.25), scale=(0.95, 0.95, 0.95))
    rec.key(p, 55, location=(0.0, -2.5, 1.25))
    rec.key(actors["admin_door"], 62, location=(0.0, -1.95, 1.06), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["admin_door"], 110, location=(-1.2, -2.3, 1.06), rotation=(0.0, 0.0, math.radians(-85)))
    rec.key(p, 128, location=(0.0, -0.2, 1.4))
    rec.key(p, 175, location=(0.0, 4.4, 1.4))
    rec.finalize()


def animate_error_stack_exposure(actors):
    rec = ClipRecorder("Error_Stack_Exposure", 401, 580)
    reset_baseline(rec, actors, 0)
    rec.key(actors["admin_door"], 0, location=(-1.2, -2.3, 1.06), rotation=(0.0, 0.0, math.radians(-85)))
    p = actors["probe"]
    rec.key(p, 0, location=(0.0, 4.4, 1.4), scale=(1.0, 1.0, 1.0))
    rec.key(actors["debug_screen"], 30, scale=(0.001, 0.001, 0.001))
    rec.key(actors["debug_screen"], 68, scale=(1.15, 1.15, 1.15))
    rec.key(actors["debug_screen"], 140, scale=(1.05, 1.05, 1.05))
    rec.key(p, 95, location=(0.0, -1.4, 1.4), scale=(1.2, 1.2, 1.2))
    rec.key(p, 165, location=(5.6, -5.5, 1.25), scale=(1.1, 1.1, 1.1))
    rec.finalize()


def animate_hardened_configuration(actors):
    rec = ClipRecorder("Hardened_Configuration", 601, 780)
    reset_baseline(rec, actors, 0)
    p = actors["probe"]
    rec.key(p, 0, location=(-5.6, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 42, location=(-4.4, -0.9, 1.35))
    rec.key(actors["lever_pass"], 45, rotation=(math.radians(-30), 0.0, 0.0))
    rec.key(actors["lever_pass"], 75, rotation=(math.radians(35), 0.0, 0.0))
    rec.key(actors["lever_debug"], 65, rotation=(math.radians(-30), 0.0, 0.0))
    rec.key(actors["lever_debug"], 95, rotation=(math.radians(35), 0.0, 0.0))
    rec.key(actors["lever_bucket"], 85, rotation=(math.radians(-30), 0.0, 0.0))
    rec.key(actors["lever_bucket"], 115, rotation=(math.radians(35), 0.0, 0.0))
    rec.key(actors["shield"], 110, scale=(0.001, 0.001, 0.001))
    rec.key(actors["shield"], 150, scale=(1.08, 1.08, 1.08))
    rec.key(actors["shield"], 175, scale=(1.0, 1.0, 1.0))
    rec.key(actors["bucket_ring"], 120, scale=(1.0, 1.0, 1.0))
    rec.key(actors["bucket_ring"], 165, scale=(0.82, 0.82, 0.82))
    rec.finalize()


def animate_verified_hardened_access(actors):
    rec = ClipRecorder("Verified_Hardened_Access", 801, 980)
    reset_baseline(rec, actors, 0)
    rec.key(actors["lever_pass"], 0, rotation=(math.radians(35), 0.0, 0.0))
    rec.key(actors["lever_debug"], 0, rotation=(math.radians(35), 0.0, 0.0))
    rec.key(actors["lever_bucket"], 0, rotation=(math.radians(35), 0.0, 0.0))
    rec.key(actors["shield"], 0, scale=(1.0, 1.0, 1.0))
    p = actors["probe"]
    rec.key(p, 0, location=(5.6, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 52, location=(0.4, -2.9, 1.25))
    rec.key(actors["shield"], 45, scale=(1.0, 1.0, 1.0))
    rec.key(actors["shield"], 65, scale=(1.2, 1.2, 1.2))
    rec.key(actors["shield"], 85, scale=(1.0, 1.0, 1.0))
    rec.key(p, 95, location=(5.6, -5.5, 1.25), scale=(0.75, 0.75, 0.75))
    rec.key(p, 110, location=(-5.6, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 148, location=(-0.6, -1.8, 1.25))
    rec.key(p, 179, location=(-5.6, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.finalize()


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
    default_workspace = Path(r"d:\animation\owasp-3d-explorer")
    if default_workspace.exists():
        return default_workspace
    return Path.home() / "owasp-3d-explorer"


def build_scene() -> Path:
    clear_scene()
    col_env = get_or_create_collection("01_Diorama_Stage")
    col_users = get_or_create_collection("02_User_Kiosks")
    col_cloud = get_or_create_collection("03_Cloud_Server_Config")
    col_vault = get_or_create_collection("04_Vault_And_Shield")
    col_studio = get_or_create_collection("05_Camera_And_Lighting")

    mats = build_materials()
    build_environment(mats, col_env)

    build_character_station("Admin_User", (-5.6, -6.5, 0.0), mats["mint"], mats["plaster"], mats, col_users, "ADMIN")
    build_character_station("Attacker", (5.6, -6.5, 0.0), mats["orange"], mats["brick"], mats, col_users, "ATTACKER", is_attacker=True)

    cfg_parts = build_configuration_panel(mats, col_cloud)
    app_parts = build_web_app_server(mats, col_cloud)
    vault_parts = build_storage_and_vault(mats, col_vault)
    setup_lighting_and_camera(col_studio)

    actors = {**cfg_parts, **app_parts, **vault_parts}
    animate_default_insecure_setup(actors)
    animate_default_credentials_access(actors)
    animate_error_stack_exposure(actors)
    animate_hardened_configuration(actors)
    animate_verified_hardened_access(actors)
    add_timeline_markers()
    bpy.context.scene.frame_set(1)

    root = get_project_root()
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    blend_path = root / "blender" / "projects" / "security_misconfiguration.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OWASP-3D] Saved Diorama project: {blend_path}")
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
        print(f"[OWASP-3D] Exported Diorama GLB: {out_path}")
