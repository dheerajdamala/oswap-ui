"""
OWASP 3D Vulnerability Explorer — Module A04:2025 (Cryptographic Failures)
Procedural Blender Diorama & Mechanical-Precision Scene, PBR Materials, Lighting,
Timeline Markers, and Multi-Clip NLA Animation Generator (Blender 4.x and 5.3+).

Canonical Objects (9):
  - Sender_Alice
  - Attacker_Eavesdropper
  - Cipher_Engine_Weak
  - TLS_Tunnel_Bridge
  - Key_Vault_KMS
  - Secret_Database
  - TLS_Encrypt_Shield
  - Plaintext_Message
  - Encrypted_Ciphertext

Exports 5 independent NLA animation clips:
  1. Plaintext_Transmission
  2. Eavesdropper_Sniff
  3. Weak_Cipher_Crack
  4. TLS_AES_Encryption_Fix
  5. Verified_Encrypted_Transit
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
    ("Plaintext_Transmission", 1, 180, "Plaintext secret message travels across unencrypted open network"),
    ("Eavesdropper_Sniff", 201, 380, "Eavesdropper intercepts readable card data off open HTTP bridge"),
    ("Weak_Cipher_Crack", 401, 580, "Weak MD5/ECB cipher engine reveals patterns attacker easily cracks"),
    ("TLS_AES_Encryption_Fix", 601, 780, "Key Vault issues AES-GCM/TLS 1.3 keys and wraps tunnel & message"),
    ("Verified_Encrypted_Transit", 801, 980, "Eavesdropper probe bounces off encrypted capsule while DB stores safely"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Alice_Sends_Plaintext"),
    (65, "01_Open_Bridge_Transit"),
    (135, "01_DB_Receives_Raw"),
    (201, "02_Attacker_Listens_Wire"),
    (265, "02_Plaintext_Intercepted"),
    (340, "02_Card_Exposed"),
    (401, "03_Weak_MD5_ECB_Active"),
    (470, "03_Pattern_Collision_Leak"),
    (540, "03_Hash_Cracked"),
    (601, "04_KMS_Rotates_Keys"),
    (660, "04_TLS_Tunnel_Armored"),
    (730, "04_Sealed_Ciphertext"),
    (801, "05_Encrypted_Transit"),
    (885, "05_Sniffer_Defeated"),
    (950, "05_Argon2_Saved"),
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
    "mint": (0.06, 0.54, 0.26, 1.0),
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
        "stone_base": create_pbr_material("CRY_StoneBase", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("CRY_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("CRY_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("CRY_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("CRY_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("CRY_RoofSlate", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("CRY_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("CRY_DarkIron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("CRY_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("CRY_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("CRY_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("CRY_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("CRY_FoliageLt", PALETTE["foliage_light"], roughness=0.70),
        "skin": create_pbr_material("CRY_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material(
            "CRY_Glass", PALETTE["glass"], roughness=0.08, alpha=0.42, transmission=0.62,
            emission_color=PALETTE["sky_blue"], emission_strength=0.14
        ),
        "sky_blue": create_pbr_material("CRY_SkyBlue", PALETTE["sky_blue"], roughness=0.30, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "royal_blue": create_pbr_material("CRY_RoyalBlue", PALETTE["royal_blue"], roughness=0.30, emission_color=PALETTE["royal_blue"], emission_strength=0.08),
        "cyan": create_pbr_material("CRY_Cyan", PALETTE["cyan"], roughness=0.28, emission_color=PALETTE["cyan"], emission_strength=0.08),
        "emerald": create_pbr_material("CRY_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.08),
        "yellow": create_pbr_material("CRY_Yellow", PALETTE["yellow"], roughness=0.30, emission_color=PALETTE["yellow"], emission_strength=0.08),
        "orange": create_pbr_material("CRY_Orange", PALETTE["orange"], roughness=0.30, emission_color=PALETTE["orange"], emission_strength=0.08),
        "coral": create_pbr_material("CRY_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.08),
        "purple": create_pbr_material("CRY_Purple", PALETTE["purple"], roughness=0.30, emission_color=PALETTE["purple"], emission_strength=0.08),
        "white": create_pbr_material("CRY_White", PALETTE["white"], roughness=0.30, emission_color=PALETTE["white"], emission_strength=0.0),
        "ink": create_pbr_material("CRY_Ink", PALETTE["ink_navy"], roughness=0.35),
    }


def apply_bmesh_bevel(bm: bmesh.types.BMesh, width: float = 0.025, segments: int = 2) -> None:
    if width <= 0.0:
        return
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, affect="EDGES", clamp_overlap=True)


def create_sphere(name: str, radius: float, location: Tuple[float, float, float], material: bpy.types.Material, col: bpy.types.Collection, parent: Optional[bpy.types.Object] = None, scale: Tuple[float, float, float] = (1.0, 1.0, 1.0)) -> bpy.types.Object:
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


def create_box(name: str, size: Tuple[float, float, float], location: Tuple[float, float, float], material: bpy.types.Material, col: bpy.types.Collection, bevel: float = 0.025, parent: Optional[bpy.types.Object] = None, rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0)) -> bpy.types.Object:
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


def create_cylinder(name: str, radius: float, depth: float, location: Tuple[float, float, float], material: bpy.types.Material, col: bpy.types.Collection, vertices: int = 24, parent: Optional[bpy.types.Object] = None, rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0), bevel: float = 0.015, radius2: Optional[float] = None) -> bpy.types.Object:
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


def create_ring(name: str, major_radius: float, minor_radius: float, location: Tuple[float, float, float], material: bpy.types.Material, col: bpy.types.Collection, segments: int = 28, parent: Optional[bpy.types.Object] = None, rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    tube_steps = 10
    ring_verts: List[List[bmesh.types.BMVert]] = []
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


def create_text_mesh(name: str, text: str, size: float, location: Tuple[float, float, float], material: bpy.types.Material, col: bpy.types.Collection, parent: Optional[bpy.types.Object] = None, rotation: Tuple[float, float, float] = (math.radians(82.0), 0.0, 0.0), extrude: float = 0.022) -> bpy.types.Object:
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


def create_signboard(name: str, text: str, width: float, location: Tuple[float, float, float], board_mat: bpy.types.Material, text_mat: bpy.types.Material, frame_mat: bpy.types.Material, col: bpy.types.Collection, parent: Optional[bpy.types.Object] = None, text_size: float = 0.25) -> bpy.types.Object:
    frame = create_box(f"{name}_Frame", (width + 0.14, 0.12, 0.54), location, frame_mat, col, bevel=0.02, parent=parent)
    create_box(f"{name}_Plate", (width, 0.14, 0.42), (0.0, -0.01, 0.0), board_mat, col, bevel=0.01, parent=frame)
    create_text_mesh(f"{name}_Text", text, text_size, (0.0, -0.09, 0.0), text_mat, col, parent=frame, rotation=(math.radians(90.0), 0.0, 0.0), extrude=0.018)
    return frame


def create_pipe(name: str, start: Tuple[float, float, float], end: Tuple[float, float, float], radius: float, material: bpy.types.Material, col: bpy.types.Collection, parent: Optional[bpy.types.Object] = None) -> bpy.types.Object:
    v1, v2 = Vector(start), Vector(end)
    delta = v2 - v1
    mid = (v1 + v2) * 0.5
    rot = delta.normalized().to_track_quat("Z", "Y").to_euler()
    return create_cylinder(name, radius, delta.length, (mid.x, mid.y, mid.z), material, col, vertices=14, rotation=tuple(rot), bevel=0.0, parent=parent)


def create_copper_manifold(prefix: str, points: List[Tuple[float, float, float]], radius: float, pipe_mat: bpy.types.Material, flange_mat: bpy.types.Material, col: bpy.types.Collection, parent: Optional[bpy.types.Object] = None) -> None:
    for i in range(len(points) - 1):
        create_pipe(f"{prefix}_S{i}", points[i], points[i + 1], radius, pipe_mat, col, parent=parent)
    for i, pt in enumerate(points):
        create_sphere(f"{prefix}_J{i}", radius * 1.38, pt, flange_mat, col, parent=parent)


def create_awning(name: str, width: float, depth: float, location: Tuple[float, float, float], mat_a: bpy.types.Material, mat_b: bpy.types.Material, col: bpy.types.Collection, parent: Optional[bpy.types.Object] = None, stripes: int = 5) -> None:
    sw = width / stripes
    for i in range(stripes):
        sx = -width * 0.5 + sw * (i + 0.5)
        create_box(f"{name}_S{i}", (sw * 0.98, depth, 0.08), (location[0] + sx, location[1], location[2]), mat_a if i % 2 == 0 else mat_b, col, bevel=0.01, parent=parent, rotation=(math.radians(22.0), 0.0, 0.0))


def create_recessed_window(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection, parent: bpy.types.Object) -> None:
    create_box(f"{name}_Frame", (0.76, 0.08, 0.86), location, mats["white"], col, bevel=0.012, parent=parent)
    create_box(f"{name}_Glass", (0.64, 0.05, 0.74), (location[0], location[1] - 0.02, location[2]), mats["glass"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_MV", (0.04, 0.08, 0.78), (location[0], location[1] - 0.03, location[2]), mats["white"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_MH", (0.68, 0.08, 0.04), (location[0], location[1] - 0.03, location[2]), mats["white"], col, bevel=0.0, parent=parent)


def create_character(prefix: str, location: Tuple[float, float, float], shirt_mat: bpy.types.Material, mats: Dict[str, bpy.types.Material], col: bpy.types.Collection, parent: bpy.types.Object, is_attacker: bool = False) -> None:
    lx, ly, lz = location
    create_cylinder(f"{prefix}_Torso", 0.25, 0.54, (lx, ly, lz + 0.30), shirt_mat, col, vertices=20, parent=parent, bevel=0.05, radius2=0.21)
    create_cylinder(f"{prefix}_Collar", 0.22, 0.08, (lx, ly, lz + 0.56), mats["white"], col, vertices=20, parent=parent, bevel=0.02)
    create_cylinder(f"{prefix}_ArmL", 0.075, 0.44, (lx - 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(-18)), radius2=0.065)
    create_cylinder(f"{prefix}_ArmR", 0.075, 0.44, (lx + 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(18)), radius2=0.065)
    create_sphere(f"{prefix}_Head", 0.24, (lx, ly, lz + 0.85), mats["skin"], col, parent=parent)
    create_sphere(f"{prefix}_EyeL", 0.036, (lx - 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    create_sphere(f"{prefix}_EyeR", 0.036, (lx + 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    if is_attacker:
        create_box(f"{prefix}_Visor", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), mats["iron"], col, bevel=0.015, parent=parent)
        create_sphere(f"{prefix}_Beanie", 0.25, (lx, ly - 0.02, lz + 0.94), shirt_mat, col, parent=parent, scale=(1.0, 1.0, 0.72))
    else:
        create_sphere(f"{prefix}_Cap", 0.25, (lx, ly - 0.03, lz + 0.93), shirt_mat, col, parent=parent, scale=(1.02, 1.02, 0.78))
        create_box(f"{prefix}_CapBrim", (0.28, 0.18, 0.04), (lx, ly + 0.16, lz + 0.98), shirt_mat, col, bevel=0.015, parent=parent)


def create_tree(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder(f"{name}_Planter", 0.72, 0.22, (location[0], location[1], 0.11), mats["curb"], col, vertices=20, radius2=0.76)
    create_cylinder(f"{name}_Trunk", 0.16, 1.5, (location[0], location[1], 0.85), mats["wood"], col, vertices=12, radius2=0.11)
    for i, (dx, dy, dz, r, mk) in enumerate([(0.0, 0.0, 2.05, 0.78, "foliage"), (-0.42, 0.2, 1.82, 0.56, "foliage_lt"), (0.45, -0.15, 1.88, 0.58, "foliage")]):
        create_sphere(f"{name}_Leaf_{i}", r, (location[0] + dx, location[1] + dy, dz), mats[mk], col)


def create_streetlamp(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder(f"{name}_Base", 0.16, 0.35, (location[0], location[1], 0.18), mats["iron"], col, vertices=12, radius2=0.12)
    create_cylinder(f"{name}_Pole", 0.055, 2.2, (location[0], location[1], 1.35), mats["iron"], col, vertices=12, radius2=0.045)
    create_sphere(f"{name}_Bulb", 0.16, (location[0], location[1], 2.52), mats["yellow"], col)


def build_stage(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder("Stage_Turntable", 12.6, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06, radius2=12.2)
    create_cylinder("Stage_Plaza", 11.9, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb_Rim", 11.95, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)

    create_box("Zone_Sender_Sidewalk", (4.5, 4.2, 0.16), (-6.8, -4.2, 0.08), mats["curb"], col, bevel=0.03)
    create_box("Zone_Attacker_Sidewalk", (4.5, 4.2, 0.16), (0.0, -5.6, 0.08), mats["curb"], col, bevel=0.03)
    create_box("Zone_Vault_Sidewalk", (6.6, 4.2, 0.18), (6.5, 1.0, 0.09), mats["curb"], col, bevel=0.03)

    create_tree("Tree_NW", (-8.8, 4.8, 0.0), mats, col)
    create_tree("Tree_SE", (8.6, -5.2, 0.0), mats, col)
    for idx, pos in enumerate([(-4.6, -7.2, 0.0), (4.6, -7.2, 0.0), (-4.0, 5.2, 0.0), (4.0, 5.2, 0.0)]):
        create_streetlamp(f"Lamp_{idx}", pos, mats, col)


def build_scene_objects(mats: Dict[str, bpy.types.Material], cols: Dict[str, bpy.types.Collection]) -> Dict[str, bpy.types.Object]:
    # 1. Sender_Alice (-6.8, -4.2, 0.2)
    alice = create_box("Sender_Alice", (2.7, 1.8, 0.16), (-6.8, -4.2, 0.2), mats["curb"], cols["actors"], bevel=0.03)
    create_box("Alice_Wall", (2.4, 0.55, 2.2), (0.0, 0.62, 1.15), mats["plaster"], cols["actors"], bevel=0.03, parent=alice)
    create_cylinder("Alice_Roof", 1.55, 0.65, (0.0, 0.62, 2.55), mats["roof"], cols["actors"], vertices=4, parent=alice, rotation=(0.0, 0.0, math.radians(45)), radius2=1.05)
    create_recessed_window("Alice_Win", (0.0, 0.34, 1.55), mats, cols["actors"], alice)
    create_awning("Alice_Awning", 2.3, 0.72, (0.0, 0.05, 2.15), mats["sky_blue"], mats["white"], cols["actors"], parent=alice)
    create_box("Alice_Desk", (2.1, 0.95, 0.74), (0.0, -0.1, 0.42), mats["wood"], cols["actors"], bevel=0.03, parent=alice)
    create_character("Sender_Alice", (0.0, 0.22, 0.52), mats["sky_blue"], mats, cols["actors"], alice)
    create_signboard("Alice_Sign", "ALICE (SENDER)", 2.1, (0.0, -0.2, 2.8), mats["white"], mats["ink"], mats["sky_blue"], cols["actors"], parent=alice, text_size=0.22)

    # 2. Attacker_Eavesdropper (0.0, -5.6, 0.2)
    sniffer = create_box("Attacker_Eavesdropper", (2.8, 1.8, 0.16), (0.0, -5.6, 0.2), mats["curb"], cols["actors"], bevel=0.03)
    create_box("Sniffer_Van", (2.4, 1.2, 1.75), (0.0, -0.1, 1.05), mats["brick"], cols["actors"], bevel=0.04, parent=sniffer)
    create_awning("Sniffer_Awning", 2.3, 0.65, (0.0, -0.82, 1.75), mats["orange"], mats["white"], cols["actors"], parent=sniffer)
    create_cylinder("Sniffer_Dish", 0.58, 0.18, (0.0, 0.35, 2.25), mats["aluminum"], cols["actors"], vertices=20, parent=sniffer, rotation=(math.radians(-52), 0.0, 0.0), radius2=0.14)
    sniff_beam = create_cylinder("Sniff_Probe_Ray", 0.08, 2.4, (0.0, 1.6, 1.65), mats["orange"], cols["actors"], vertices=12, parent=sniffer, rotation=(math.radians(90), 0.0, 0.0))
    sniff_beam.scale = (0.001, 0.001, 0.001)
    create_character("Attacker_Eavesdropper", (0.0, -0.85, 0.48), mats["orange"], mats, cols["actors"], sniffer, is_attacker=True)
    create_signboard("Sniffer_Sign", "WIRE SNIFFER", 2.1, (0.0, -0.75, 2.45), mats["white"], mats["ink"], mats["orange"], cols["actors"], parent=sniffer, text_size=0.24)

    # 3. TLS_Tunnel_Bridge across center (-4.2..+4.2, y=0.0)
    bridge = create_box("TLS_Tunnel_Bridge", (9.2, 1.5, 0.22), (0.0, 0.0, 0.52), mats["iron"], cols["infra"], bevel=0.03)
    for px in (-3.6, 0.0, 3.6):
        create_box(f"Bridge_Pier_{px}", (0.4, 1.25, 0.5), (px, 0.0, -0.26), mats["curb"], cols["infra"], bevel=0.02, parent=bridge)
    create_pipe("Conduit_Alice_Bridge", (-6.8, -3.2, 0.12), (-4.4, 0.0, 0.12), 0.06, mats["copper"], cols["infra"])
    create_pipe("Conduit_Bridge_DB", (4.5, 0.0, 0.12), (6.5, 0.8, 0.12), 0.06, mats["royal_blue"], cols["infra"])
    create_signboard("Bridge_Sign", "NETWORK WIRE", 2.2, (0.0, -0.85, 0.72), mats["white"], mats["ink"], mats["sky_blue"], cols["infra"], parent=bridge, text_size=0.22)

    # 4. TLS_Encrypt_Shield (armored glass tube + emerald rings wrapping bridge, scaled down initially)
    tls_shield = create_cylinder("TLS_Encrypt_Shield", 1.15, 8.8, (0.0, 0.0, 1.35), mats["glass"], cols["infra"], vertices=24, rotation=(0.0, math.radians(90), 0.0))
    for rx in (-3.8, 0.0, 3.8):
        create_ring(f"TLS_ArmorRing_{rx}", 1.2, 0.06, (0.0, 0.0, rx), mats["emerald"], cols["infra"], segments=24, parent=tls_shield)
    tls_shield.scale = (0.001, 0.001, 0.001)

    # 5. Cipher_Engine_Weak (Image-2 mechanical engine block at (-3.2, 4.4))
    weak_eng = create_box("Cipher_Engine_Weak", (2.1, 1.6, 2.4), (-3.2, 4.4, 1.38), mats["aluminum"], cols["crypto"], bevel=0.05)
    create_box("WeakEng_Cover", (2.2, 1.7, 0.28), (0.0, 0.0, 1.24), mats["iron"], cols["crypto"], bevel=0.04, parent=weak_eng)
    create_box("WeakEng_Sump", (2.22, 1.72, 0.22), (0.0, 0.0, -1.14), mats["yellow"], cols["crypto"], bevel=0.03, parent=weak_eng)
    for idx, rx in enumerate((-0.7, -0.23, 0.23, 0.7)):
        create_box(f"WeakEng_Rib_{idx}", (0.14, 1.66, 1.6), (rx, 0.0, -0.04), mats["aluminum"], cols["crypto"], bevel=0.02, parent=weak_eng)
    create_copper_manifold("WeakEng_Pipe", [(-0.85, -0.88, 0.6), (0.85, -0.88, 0.6), (0.85, -0.88, -0.35)], 0.05, mats["copper"], mats["brass"], cols["crypto"], parent=weak_eng)
    weak_gear = create_cylinder("Weak_Cipher_Rotor", 0.42, 0.2, (0.0, -0.92, -0.5), mats["orange"], cols["crypto"], vertices=12, parent=weak_eng, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("WeakEng_Sign", "WEAK MD5 / ECB", 2.35, (0.0, -0.82, 1.92), mats["white"], mats["ink"], mats["orange"], cols["crypto"], parent=weak_eng, text_size=0.22)

    # 6. Key_Vault_KMS (3.2, 4.8)
    kms = create_cylinder("Key_Vault_KMS", 1.35, 2.5, (3.2, 4.8, 1.44), mats["aluminum"], cols["crypto"], vertices=16, bevel=0.04)
    create_sphere("KMS_Dome", 1.32, (0.0, 0.0, 1.25), mats["purple"], cols["crypto"], parent=kms, scale=(1.0, 1.0, 0.45))
    kms_ring = create_ring("KMS_Key_Ring", 1.55, 0.05, (0.0, 0.0, 0.3), mats["brass"], cols["crypto"], segments=24, parent=kms)
    create_signboard("KMS_Sign", "KMS KEY VAULT", 2.3, (0.0, -1.42, 2.02), mats["white"], mats["ink"], mats["purple"], cols["crypto"], parent=kms, text_size=0.23)

    # 7. Secret_Database (6.8, 0.4)
    db = create_cylinder("Secret_Database", 1.55, 2.6, (6.8, 0.4, 1.48), mats["aluminum"], cols["infra"], vertices=16, bevel=0.04)
    create_sphere("SecretDB_Dome", 1.52, (0.0, 0.0, 1.28), mats["roof"], cols["infra"], parent=db, scale=(1.0, 1.0, 0.45))
    create_copper_manifold("SecretDB_Line", [(-1.62, -0.4, 0.7), (-1.78, -0.4, 0.7), (-1.78, -0.4, -0.7)], 0.05, mats["copper"], mats["brass"], cols["infra"], parent=db)
    card_drawer = create_box("Card_Record_Box", (0.85, 0.56, 0.9), (-1.2, -1.55, -0.65), mats["plaster"], cols["infra"], bevel=0.03, parent=db)
    create_box("Card_Door", (0.64, 0.08, 0.66), (0.0, -0.28, 0.0), mats["sky_blue"], cols["infra"], bevel=0.02, parent=card_drawer)
    pwd_drawer = create_box("Password_Hash_Box", (0.85, 0.56, 0.9), (1.2, -1.55, -0.65), mats["plaster"], cols["infra"], bevel=0.03, parent=db)
    create_box("Pwd_Door", (0.64, 0.08, 0.66), (0.0, -0.28, 0.0), mats["emerald"], cols["infra"], bevel=0.02, parent=pwd_drawer)
    create_signboard("SecretDB_Sign", "SECRET VAULT", 2.3, (0.0, -1.6, 2.05), mats["white"], mats["ink"], mats["royal_blue"], cols["infra"], parent=db, text_size=0.25)

    # 8. Plaintext_Message & 9. Encrypted_Ciphertext
    plain_msg = create_box("Plaintext_Message", (0.72, 0.5, 0.52), (-5.2, -2.5, 1.15), mats["yellow"], cols["tokens"], bevel=0.03)
    create_box("Plain_GlassCover", (0.66, 0.46, 0.46), (0.0, 0.0, 0.02), mats["glass"], cols["tokens"], bevel=0.01, parent=plain_msg)
    create_text_mesh("Plaintext_Card_Label", "4111-SECRET", 0.24, (0.0, -0.3, 0.56), mats["coral"], cols["tokens"], parent=plain_msg)

    enc_msg = create_cylinder("Encrypted_Ciphertext", 0.44, 0.72, (-5.2, -2.5, 1.25), mats["purple"], cols["tokens"], vertices=8, bevel=0.03)
    create_ring("Encrypted_LockBand", 0.52, 0.04, (0.0, 0.0, 0.0), mats["brass"], cols["tokens"], segments=20, parent=enc_msg)
    create_text_mesh("Encrypted_Label", "AES-256-GCM", 0.24, (0.0, -0.48, 0.62), mats["emerald"], cols["tokens"], parent=enc_msg)
    enc_msg.scale = (0.001, 0.001, 0.001)

    crack_beacon = create_cylinder("Crack_Warning_Beacon", 0.35, 0.8, (0.0, 0.0, 2.4), mats["coral"], cols["tokens"], vertices=6, parent=sniffer)
    create_text_mesh("Crack_Text", "DATA LEAKED", 0.28, (0.0, -0.45, 0.7), mats["coral"], cols["tokens"], parent=crack_beacon)
    crack_beacon.scale = (0.001, 0.001, 0.001)

    return {
        "alice": alice,
        "sniffer": sniffer,
        "sniff_beam": sniff_beam,
        "tls_shield": tls_shield,
        "weak_gear": weak_gear,
        "kms_ring": kms_ring,
        "card_drawer": card_drawer,
        "pwd_drawer": pwd_drawer,
        "plain_msg": plain_msg,
        "enc_msg": enc_msg,
        "crack_beacon": crack_beacon,
    }


def setup_world_and_camera(col: bpy.types.Collection) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_Crypto_World")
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
    cam_obj.rotation_euler = (Vector((0.0, 0.3, 1.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980


def get_action_fcurves(action: bpy.types.Action, anim_data: bpy.types.AnimData):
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

    def key(self, obj: bpy.types.Object, frame_offset: int, location=None, rotation=None, scale=None) -> None:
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
    rec.key(actors["plain_msg"], f, location=(-5.6, -2.5, 1.15), scale=one)
    rec.key(actors["enc_msg"], f, location=(-5.6, -2.5, 1.25), scale=tiny)
    rec.key(actors["tls_shield"], f, scale=tiny)
    rec.key(actors["sniff_beam"], f, scale=tiny)
    rec.key(actors["crack_beacon"], f, scale=tiny, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["weak_gear"], f, rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["kms_ring"], f, scale=one, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["card_drawer"], f, location=(-1.2, -1.55, -0.65))
    rec.key(actors["pwd_drawer"], f, location=(1.2, -1.55, -0.65))


def animate_all(actors: Dict[str, bpy.types.Object]) -> None:
    # 1. Plaintext_Transmission (1..180)
    r1 = ClipRecorder("Plaintext_Transmission", 1, 180)
    reset_baseline(r1, actors, 0)
    p = actors["plain_msg"]
    r1.key(p, 15, location=(-4.2, 0.0, 1.15))
    r1.key(p, 85, location=(0.0, 0.0, 1.15))
    r1.key(p, 145, location=(5.2, 0.0, 1.15))
    r1.key(actors["card_drawer"], 140, location=(-1.2, -1.55, -0.65))
    r1.key(actors["card_drawer"], 162, location=(-1.2, -2.15, -0.35))
    r1.key(actors["card_drawer"], 179, location=(-1.2, -1.55, -0.65))
    r1.finalize()

    # 2. Eavesdropper_Sniff (201..380)
    r2 = ClipRecorder("Eavesdropper_Sniff", 201, 380)
    reset_baseline(r2, actors, 0)
    p = actors["plain_msg"]
    r2.key(p, 15, location=(-4.2, 0.0, 1.15))
    r2.key(p, 70, location=(0.0, 0.0, 1.15))
    r2.key(actors["sniff_beam"], 55, scale=(0.001, 0.001, 0.001))
    r2.key(actors["sniff_beam"], 80, scale=(1.0, 1.0, 1.0))
    r2.key(p, 125, location=(0.0, -4.0, 1.35))
    r2.key(actors["crack_beacon"], 120, scale=(0.001, 0.001, 0.001))
    r2.key(actors["crack_beacon"], 155, scale=(1.15, 1.15, 1.15), rotation=(0.0, 0.0, math.pi))
    r2.finalize()

    # 3. Weak_Cipher_Crack (401..580)
    r3 = ClipRecorder("Weak_Cipher_Crack", 401, 580)
    reset_baseline(r3, actors, 0)
    p = actors["plain_msg"]
    r3.key(p, 20, location=(-3.2, 3.0, 1.25))
    r3.key(actors["weak_gear"], 25, rotation=(math.radians(90), 0.0, 0.0))
    r3.key(actors["weak_gear"], 95, rotation=(math.radians(90), 0.0, math.tau * 2))
    r3.key(p, 85, location=(-3.2, 3.0, 1.25), scale=(1.15, 1.15, 1.15))
    r3.key(actors["pwd_drawer"], 95, location=(1.2, -1.55, -0.65))
    r3.key(actors["pwd_drawer"], 130, location=(1.2, -2.2, -0.2))
    r3.key(p, 145, location=(0.0, -4.0, 1.35))
    r3.key(actors["crack_beacon"], 135, scale=(0.001, 0.001, 0.001))
    r3.key(actors["crack_beacon"], 175, scale=(1.2, 1.2, 1.2), rotation=(0.0, 0.0, math.tau))
    r3.finalize()

    # 4. TLS_AES_Encryption_Fix (601..780)
    r4 = ClipRecorder("TLS_AES_Encryption_Fix", 601, 780)
    reset_baseline(r4, actors, 0)
    r4.key(actors["kms_ring"], 10, scale=(1.0, 1.0, 1.0), rotation=(0.0, 0.0, 0.0))
    r4.key(actors["kms_ring"], 65, scale=(1.25, 1.25, 1.25), rotation=(0.0, 0.0, math.tau))
    r4.key(actors["tls_shield"], 45, scale=(0.001, 0.001, 0.001))
    r4.key(actors["tls_shield"], 90, scale=(1.0, 1.0, 1.0))
    r4.key(actors["plain_msg"], 85, scale=(1.0, 1.0, 1.0))
    r4.key(actors["plain_msg"], 115, scale=(0.001, 0.001, 0.001))
    r4.key(actors["enc_msg"], 95, location=(-5.6, -2.5, 1.25), scale=(0.001, 0.001, 0.001))
    r4.key(actors["enc_msg"], 135, location=(-4.2, 0.0, 1.25), scale=(1.1, 1.1, 1.1))
    r4.key(actors["enc_msg"], 179, location=(0.0, 0.0, 1.25), scale=(1.0, 1.0, 1.0))
    r4.finalize()

    # 5. Verified_Encrypted_Transit (801..980)
    r5 = ClipRecorder("Verified_Encrypted_Transit", 801, 980)
    reset_baseline(r5, actors, 0)
    r5.key(actors["tls_shield"], 0, scale=(1.0, 1.0, 1.0))
    r5.key(actors["plain_msg"], 0, scale=(0.001, 0.001, 0.001))
    e = actors["enc_msg"]
    r5.key(e, 0, location=(-4.2, 0.0, 1.25), scale=(1.0, 1.0, 1.0))
    r5.key(e, 75, location=(0.0, 0.0, 1.25))
    r5.key(actors["sniff_beam"], 55, scale=(0.001, 0.001, 0.001))
    r5.key(actors["sniff_beam"], 78, scale=(1.0, 1.0, 1.0))
    r5.key(actors["sniff_beam"], 102, scale=(0.001, 0.001, 0.001))
    r5.key(e, 145, location=(5.2, 0.0, 1.25))
    r5.key(actors["pwd_drawer"], 140, location=(1.2, -1.55, -0.65))
    r5.key(actors["pwd_drawer"], 162, location=(1.2, -2.05, -0.45))
    r5.key(actors["pwd_drawer"], 179, location=(1.2, -1.55, -0.65))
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
        "actors": get_or_create_collection("02_Sender_And_Sniffer"),
        "crypto": get_or_create_collection("03_Crypto_Engines"),
        "infra": get_or_create_collection("04_Tunnel_And_Vault"),
        "tokens": get_or_create_collection("05_Messages"),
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
    blend_path = root / "blender" / "projects" / "cryptographic_failures.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OWASP-3D] Saved Crypto Failures project: {blend_path}")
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
        print(f"[OWASP-3D] Exported Crypto Failures GLB: {out_path}")
