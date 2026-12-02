"""
OWASP 3D Vulnerability Explorer — Module A05:2025 (Injection / SQL Injection)
Procedural Blender Diorama & Mechanical-Precision Scene, PBR Materials, Lighting,
Timeline Markers, and Multi-Clip NLA Animation Generator (Blender 4.x and 5.3+).

Exports 5 independent NLA clips synchronized with the Line-by-Line Code Execution Window:
  - Normal_Login_Query
  - SQL_Injection_Attack
  - Database_Dump_Impact
  - Parameterized_Query_Fix
  - Verified_Safe_Query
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
    ("Normal_Login_Query", 1, 180, "Legitimate username query flows safely through parser to Alice's row"),
    ("SQL_Injection_Attack", 201, 380, "String concatenation turns ' OR '1'='1' -- into executable SQL AST"),
    ("Database_Dump_Impact", 401, 580, "Tautology returns all user & admin rows to Attacker"),
    ("Parameterized_Query_Fix", 601, 780, "Prepared statement ($1) binds input strictly as literal data"),
    ("Verified_Safe_Query", 801, 980, "Legitimate login succeeds under parameterized query protection"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Client_Input_alice"),
    (45, "01_Concat_SQL_String"),
    (95, "01_Parser_Single_Row"),
    (135, "01_Row_Alice_Returned"),
    (201, "02_Attacker_Input_SQLi"),
    (245, "02_Concat_Breaks_Quotes"),
    (295, "02_Parser_OR_1_Eq_1"),
    (345, "02_Auth_Bypassed"),
    (401, "03_DB_Full_Table_Scan"),
    (455, "03_All_Rows_Extracted"),
    (520, "03_Exfiltration_To_Attacker"),
    (601, "04_Parameterized_Binder_Active"),
    (655, "04_Attacker_Payload_Bound_As_Text"),
    (715, "04_Parser_Treats_As_Literal"),
    (755, "04_Zero_Rows_Blocked"),
    (801, "05_Legit_User_Parameterized"),
    (880, "05_Safe_Lookup_Alice"),
    (940, "05_Clean_Login_Success"),
]

# Bright Storybook + Precision Mechanical Diorama Palette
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
    """Reset scene datablocks cleanly without disturbing Blender Text Editor buffers."""
    bpy.context.scene.timeline_markers.clear()
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.actions,
        bpy.data.lights,
        bpy.data.cameras,
        bpy.data.worlds,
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
        "stone_base": create_pbr_material("SQL_StoneBase", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("SQL_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("SQL_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("SQL_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("SQL_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("SQL_RoofSlate", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("SQL_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("SQL_DarkIron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("SQL_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("SQL_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("SQL_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("SQL_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("SQL_FoliageLt", PALETTE["foliage_light"], roughness=0.70),
        "skin": create_pbr_material("SQL_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material(
            "SQL_Glass", PALETTE["glass"], roughness=0.08, alpha=0.45, transmission=0.62,
            emission_color=PALETTE["sky_blue"], emission_strength=0.12
        ),
        "sky_blue": create_pbr_material("SQL_SkyBlue", PALETTE["sky_blue"], roughness=0.30, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "royal_blue": create_pbr_material("SQL_RoyalBlue", PALETTE["royal_blue"], roughness=0.30, emission_color=PALETTE["royal_blue"], emission_strength=0.08),
        "cyan": create_pbr_material("SQL_Cyan", PALETTE["cyan"], roughness=0.28, emission_color=PALETTE["cyan"], emission_strength=0.08),
        "mint": create_pbr_material("SQL_Mint", PALETTE["mint"], roughness=0.32, emission_color=PALETTE["mint"], emission_strength=0.08),
        "emerald": create_pbr_material("SQL_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.08),
        "yellow": create_pbr_material("SQL_Yellow", PALETTE["yellow"], roughness=0.30, emission_color=PALETTE["yellow"], emission_strength=0.08),
        "orange": create_pbr_material("SQL_Orange", PALETTE["orange"], roughness=0.30, emission_color=PALETTE["orange"], emission_strength=0.08),
        "coral": create_pbr_material("SQL_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.08),
        "purple": create_pbr_material("SQL_Purple", PALETTE["purple"], roughness=0.30, emission_color=PALETTE["purple"], emission_strength=0.08),
        "white": create_pbr_material("SQL_White", PALETTE["white"], roughness=0.30, emission_color=PALETTE["white"], emission_strength=0.0),
        "label_ink": create_pbr_material("SQL_Ink", PALETTE["ink_navy"], roughness=0.35),
        "screen_client": create_pbr_material("SQL_ScreenClient", PALETTE["sky_blue"], roughness=0.18, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "screen_attacker": create_pbr_material("SQL_ScreenAttacker", PALETTE["orange"], roughness=0.18, emission_color=PALETTE["orange"], emission_strength=0.08),
    }


# ---------------------------------------------------------------------------
# Procedural Craft Helpers (No bpy.ops context dependencies)
# ---------------------------------------------------------------------------

def apply_bmesh_bevel(bm: bmesh.types.BMesh, width: float = 0.025, segments: int = 2) -> None:
    if width <= 0.0:
        return
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, affect="EDGES", clamp_overlap=True)


def create_sphere(
    name: str,
    radius: float,
    location: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    parent: Optional[bpy.types.Object] = None,
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=14, radius=radius)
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


def create_box(
    name: str,
    size: Tuple[float, float, float],
    location: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    bevel: float = 0.025,
    parent: Optional[bpy.types.Object] = None,
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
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


def create_cylinder(
    name: str,
    radius: float,
    depth: float,
    location: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    vertices: int = 24,
    parent: Optional[bpy.types.Object] = None,
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.015,
    radius2: Optional[float] = None,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    r2 = radius if radius2 is None else radius2
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=vertices,
        radius1=radius,
        radius2=r2,
        depth=depth,
    )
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


def create_ring(
    name: str,
    major_radius: float,
    minor_radius: float,
    location: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    segments: int = 28,
    parent: Optional[bpy.types.Object] = None,
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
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


def create_text_mesh(
    name: str,
    text: str,
    size: float,
    location: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    parent: Optional[bpy.types.Object] = None,
    rotation: Tuple[float, float, float] = (math.radians(82.0), 0.0, 0.0),
    extrude: float = 0.022,
) -> bpy.types.Object:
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


def create_signboard(
    name: str,
    text: str,
    width: float,
    location: Tuple[float, float, float],
    board_mat: bpy.types.Material,
    text_mat: bpy.types.Material,
    frame_mat: bpy.types.Material,
    col: bpy.types.Collection,
    parent: Optional[bpy.types.Object] = None,
    text_size: float = 0.25,
) -> bpy.types.Object:
    """Create a framed diorama signboard plaque with raised lettering."""
    frame = create_box(f"{name}_Frame", (width + 0.14, 0.12, 0.54), location, frame_mat, col, bevel=0.02, parent=parent)
    create_box(f"{name}_Plate", (width, 0.14, 0.42), (0.0, -0.01, 0.0), board_mat, col, bevel=0.01, parent=frame)
    create_text_mesh(f"{name}_Text", text, text_size, (0.0, -0.09, 0.0), text_mat, col, parent=frame, rotation=(math.radians(90.0), 0.0, 0.0), extrude=0.018)
    return frame


def create_conduit(
    name: str,
    start: Tuple[float, float, float],
    end: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    radius: float = 0.055,
    parent: Optional[bpy.types.Object] = None,
) -> bpy.types.Object:
    v1 = Vector(start)
    v2 = Vector(end)
    delta = v2 - v1
    mid = (v1 + v2) * 0.5
    rot_quat = delta.normalized().to_track_quat("Z", "Y")
    return create_cylinder(
        name=name,
        radius=radius,
        depth=delta.length,
        location=(mid.x, mid.y, mid.z),
        material=material,
        col=col,
        vertices=14,
        rotation=tuple(rot_quat.to_euler()),
        bevel=0.0,
        parent=parent,
    )


def create_copper_manifold(
    prefix: str,
    points: List[Tuple[float, float, float]],
    radius: float,
    pipe_mat: bpy.types.Material,
    flange_mat: bpy.types.Material,
    col: bpy.types.Collection,
    parent: Optional[bpy.types.Object] = None,
) -> None:
    for i in range(len(points) - 1):
        create_conduit(f"{prefix}_Seg_{i}", points[i], points[i + 1], pipe_mat, col, radius=radius, parent=parent)
    for i, pt in enumerate(points):
        create_sphere(f"{prefix}_Joint_{i}", radius * 1.38, pt, flange_mat, col, parent=parent)


def create_awning(
    name: str,
    width: float,
    depth: float,
    location: Tuple[float, float, float],
    mat_a: bpy.types.Material,
    mat_b: bpy.types.Material,
    col: bpy.types.Collection,
    parent: Optional[bpy.types.Object] = None,
    stripes: int = 5,
) -> None:
    sw = width / stripes
    for i in range(stripes):
        sx = -width * 0.5 + sw * (i + 0.5)
        create_box(
            f"{name}_S{i}", (sw * 0.98, depth, 0.08),
            (location[0] + sx, location[1], location[2]),
            mat_a if i % 2 == 0 else mat_b, col, bevel=0.01, parent=parent, rotation=(math.radians(22.0), 0.0, 0.0)
        )


def create_recessed_window(
    name: str,
    location: Tuple[float, float, float],
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    parent: bpy.types.Object,
    width: float = 0.65,
    height: float = 0.85,
) -> None:
    create_box(f"{name}_Frame", (width + 0.1, 0.08, height + 0.1), location, mats["white"], col, bevel=0.012, parent=parent)
    create_box(f"{name}_Glass", (width - 0.04, 0.05, height - 0.04), (location[0], location[1] - 0.02, location[2]), mats["glass"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_MullionV", (0.04, 0.08, height), (location[0], location[1] - 0.03, location[2]), mats["white"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_MullionH", (width, 0.08, 0.04), (location[0], location[1] - 0.03, location[2]), mats["white"], col, bevel=0.0, parent=parent)
    create_box(f"{name}_Sill", (width + 0.18, 0.16, 0.06), (location[0], location[1] - 0.05, location[2] - height * 0.5 - 0.04), mats["curb"], col, bevel=0.01, parent=parent)


def create_stylized_character(
    prefix: str,
    location: Tuple[float, float, float],
    shirt_mat: bpy.types.Material,
    hat_mat: Optional[bpy.types.Material],
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    parent: bpy.types.Object,
    is_attacker: bool = False,
) -> None:
    lx, ly, lz = location
    create_cylinder(f"{prefix}_Torso", 0.25, 0.54, (lx, ly, lz + 0.30), shirt_mat, col, vertices=20, parent=parent, bevel=0.05, radius2=0.21)
    create_cylinder(f"{prefix}_Collar", 0.22, 0.08, (lx, ly, lz + 0.56), mats["white"], col, vertices=20, parent=parent, bevel=0.02)
    create_cylinder(f"{prefix}_ArmL", 0.075, 0.44, (lx - 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(-18)), radius2=0.065)
    create_cylinder(f"{prefix}_ArmR", 0.075, 0.44, (lx + 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(18)), radius2=0.065)
    create_cylinder(f"{prefix}_Neck", 0.09, 0.14, (lx, ly, lz + 0.62), mats["skin"], col, vertices=14, parent=parent, bevel=0.01)
    create_sphere(f"{prefix}_Head", 0.24, (lx, ly, lz + 0.85), mats["skin"], col, parent=parent)
    create_sphere(f"{prefix}_EyeL", 0.036, (lx - 0.085, ly + 0.21, lz + 0.87), mats["label_ink"], col, parent=parent)
    create_sphere(f"{prefix}_EyeR", 0.036, (lx + 0.085, ly + 0.21, lz + 0.87), mats["label_ink"], col, parent=parent)
    if is_attacker:
        create_box(f"{prefix}_Visor", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), mats["iron"], col, bevel=0.015, parent=parent)
        create_sphere(f"{prefix}_Beanie", 0.25, (lx, ly - 0.02, lz + 0.94), shirt_mat, col, parent=parent, scale=(1.0, 1.0, 0.72))
    elif hat_mat is not None:
        create_sphere(f"{prefix}_Cap", 0.25, (lx, ly - 0.03, lz + 0.93), hat_mat, col, parent=parent, scale=(1.02, 1.02, 0.78))
        create_box(f"{prefix}_CapBrim", (0.28, 0.18, 0.04), (lx, ly + 0.16, lz + 0.98), hat_mat, col, bevel=0.015, parent=parent)


def create_tree(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder(f"{name}_Planter", 0.72, 0.22, (location[0], location[1], 0.11), mats["curb"], col, vertices=20, radius2=0.76)
    create_cylinder(f"{name}_Trunk", 0.16, 1.5, (location[0], location[1], 0.85), mats["wood"], col, vertices=12, radius2=0.11)
    for i, (dx, dy, dz, r, mkey) in enumerate([
        (0.0, 0.0, 2.05, 0.78, "foliage"),
        (-0.42, 0.2, 1.82, 0.56, "foliage_lt"),
        (0.45, -0.15, 1.88, 0.58, "foliage"),
        (0.1, 0.38, 2.35, 0.52, "foliage_lt"),
    ]):
        create_sphere(f"{name}_Leaf_{i}", r, (location[0] + dx, location[1] + dy, dz), mats[mkey], col)


def create_streetlamp(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder(f"{name}_Base", 0.16, 0.35, (location[0], location[1], 0.18), mats["iron"], col, vertices=12, radius2=0.12)
    create_cylinder(f"{name}_Pole", 0.055, 2.2, (location[0], location[1], 1.35), mats["iron"], col, vertices=12, radius2=0.045)
    create_sphere(f"{name}_Bulb", 0.16, (location[0], location[1], 2.52), mats["yellow"], col)


# ---------------------------------------------------------------------------
# Diorama & Mechanical-Precision Scene Builders (A05:2025 SQL Injection)
# ---------------------------------------------------------------------------

def build_environment(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Create a circular diorama turntable plaza with curbs, raised zone sidewalks, trees, and lamps."""
    create_cylinder("Stage_Floor", 12.4, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06, radius2=12.0)
    create_cylinder("Stage_Plaza", 11.7, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb_Rim", 11.75, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)

    create_box("Tier_Client_Plinth", (14.4, 3.4, 0.16), (0.0, -6.8, 0.08), mats["curb"], col, bevel=0.03)
    create_box("Tier_App_Plinth", (13.0, 3.8, 0.18), (0.0, 0.1, 0.09), mats["curb"], col, bevel=0.03)
    create_box("Tier_Data_Plinth", (8.5, 3.8, 0.2), (0.0, 6.6, 0.1), mats["curb"], col, bevel=0.03)

    cz = 0.11
    paths = [
        ("Conduit_Client_API", (-4.8, -6.4, cz), (-0.5, -0.5, cz), mats["sky_blue"]),
        ("Conduit_Attacker_API", (4.8, -6.4, cz), (0.5, -0.5, cz), mats["orange"]),
        ("Conduit_API_Builder", (-0.8, 0.1, cz), (-3.8, 0.5, cz), mats["yellow"]),
        ("Conduit_API_Binder", (0.8, 0.1, cz), (3.8, 0.5, cz), mats["purple"]),
        ("Conduit_Builder_Parser", (-3.5, 0.8, cz), (-0.7, 3.0, cz), mats["copper"]),
        ("Conduit_Binder_Parser", (3.5, 0.8, cz), (0.7, 3.0, cz), mats["emerald"]),
        ("Conduit_Parser_DB", (0.0, 3.4, cz), (0.0, 6.0, cz), mats["royal_blue"]),
    ]
    for cname, p1, p2, m in paths:
        create_conduit(cname, p1, p2, m, col, radius=0.055)

    create_tree("Tree_West", (-9.0, -2.5, 0.0), mats, col)
    create_tree("Tree_East", (9.0, 2.2, 0.0), mats, col)
    for idx, pos in enumerate([(-7.4, -4.6, 0.0), (7.4, -4.6, 0.0), (-5.6, 4.4, 0.0), (5.6, 4.4, 0.0)]):
        create_streetlamp(f"Lamp_{idx}", pos, mats, col)


def build_workstation(
    name: str,
    location: Tuple[float, float, float],
    accent_mat: bpy.types.Material,
    screen_mat: bpy.types.Material,
    wall_mat: bpy.types.Material,
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    label_text: str,
    is_attacker: bool = False,
) -> bpy.types.Object:
    """Build a French-Quarter-inspired user kiosk + detailed desk + articulated character."""
    root = create_box(name, (2.7, 1.8, 0.16), (location[0], location[1], 0.2), mats["curb"], col, bevel=0.03)
    create_box(f"{name}_BoothWall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), wall_mat, col, bevel=0.03, parent=root)
    create_cylinder(f"{name}_Roof", 1.55, 0.65, (0.0, -0.58, 2.55), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)), radius2=1.05)
    create_recessed_window(f"{name}_Win", (0.0, -0.3, 1.55), mats, col, root, width=0.85, height=0.72)
    create_awning(f"{name}_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), accent_mat, mats["white"], col, parent=root, stripes=5)

    create_box(f"{name}_Pedestal", (1.85, 0.9, 0.72), (0.0, 0.26, 0.42), mats["wood"], col, bevel=0.025, parent=root)
    create_box(f"{name}_Desk", (2.2, 1.08, 0.07), (0.0, 0.26, 0.82), mats["plaster"], col, bevel=0.02, parent=root)
    create_box(f"{name}_MonitorFrame", (1.28, 0.07, 0.68), (0.0, 0.5, 1.24), mats["iron"], col, bevel=0.02, parent=root)
    create_box(f"{name}_MonitorScreen", (1.18, 0.04, 0.58), (0.0, 0.46, 1.24), screen_mat, col, bevel=0.006, parent=root)
    create_cylinder(f"{name}_Mug", 0.06, 0.11, (0.72, 0.2, 0.91), accent_mat, col, vertices=12, parent=root)

    create_stylized_character(name, (0.0, -0.15, 0.52), accent_mat, accent_mat, mats, col, root, is_attacker=is_attacker)
    create_signboard(f"{name}_Label", label_text, 2.1, (0.0, -0.25, 2.75), mats["white"], mats["label_ink"], accent_mat, col, parent=root, text_size=0.25)
    return root


def build_web_api_hall(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    """Build Web_API_Server as a cozy architectural hall with copper side manifold and exhaust fan."""
    root = create_box("Web_API_Server", (2.2, 1.65, 2.8), (0.0, -0.2, 1.56), mats["plaster"], col, bevel=0.05)
    create_box("Web_API_Base", (2.4, 1.85, 0.25), (0.0, 0.0, -1.28), mats["brick"], col, bevel=0.03, parent=root)
    create_cylinder("Web_API_Roof", 1.8, 0.82, (0.0, 0.0, 1.82), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)), radius2=1.2)
    create_recessed_window("WebAPI_WinL", (-0.54, -0.84, 0.58), mats, col, root)
    create_recessed_window("WebAPI_WinR", (0.54, -0.84, 0.58), mats, col, root)
    create_awning("WebAPI_Awning", 1.95, 0.58, (0.0, -1.06, -0.05), mats["royal_blue"], mats["white"], col, parent=root, stripes=5)
    create_copper_manifold("WebAPI_Pipe", [(1.14, -0.35, 0.85), (1.3, -0.35, 0.85), (1.3, -0.35, -0.85)], 0.055, mats["copper"], mats["brass"], col, parent=root)
    create_cylinder("WebAPI_Fan", 0.34, 0.22, (-1.14, 0.0, 0.35), mats["aluminum"], col, vertices=18, parent=root, rotation=(0.0, math.radians(90), 0.0))
    create_signboard("Web_API_Server_Label", "WEB API SERVER", 2.25, (0.0, -0.85, 2.42), mats["white"], mats["label_ink"], mats["royal_blue"], col, parent=root, text_size=0.25)
    return root


def build_mechanical_query_engine(
    name: str,
    location: Tuple[float, float, float],
    accent_mat: bpy.types.Material,
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    label_text: str,
) -> bpy.types.Object:
    """Build SQL_Query_Builder / Parameter_Binder with Image-2-inspired ribs, copper rails, plugs, and pulley."""
    root = create_box(name, (1.85, 1.5, 2.45), (location[0], location[1], 1.4), mats["aluminum"], col, bevel=0.05)
    create_box(f"{name}_ValveCover", (1.98, 1.62, 0.28), (0.0, 0.0, 1.24), mats["iron"], col, bevel=0.04, parent=root)
    create_box(f"{name}_SumpPan", (2.0, 1.64, 0.22), (0.0, 0.0, -1.14), accent_mat, col, bevel=0.03, parent=root)
    for idx, rx in enumerate((-0.62, -0.21, 0.21, 0.62)):
        create_box(f"{name}_Rib_{idx}", (0.14, 1.58, 1.62), (rx, 0.0, -0.04), mats["aluminum"], col, bevel=0.02, parent=root)
    create_copper_manifold(
        f"{name}_CopperRail",
        [(-0.76, -0.82, 0.62), (0.76, -0.82, 0.62), (0.76, -0.82, -0.35)],
        0.045, mats["copper"], mats["brass"], col, parent=root,
    )
    for idx, px in enumerate((-0.44, 0.0, 0.44)):
        create_cylinder(f"{name}_FreezePlug_{idx}", 0.11, 0.14, (px, -0.78, 0.14), mats["brass"], col, vertices=16, parent=root, rotation=(math.radians(90), 0.0, 0.0))
    create_cylinder(f"{name}_Pulley", 0.34, 0.18, (0.0, -0.84, -0.52), mats["iron"], col, vertices=20, parent=root, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard(f"{name}_Label", label_text, 2.25, (0.0, -0.75, 1.92), mats["white"], mats["label_ink"], accent_mat, col, parent=root, text_size=0.23)
    return root


def build_waf_filter(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    """Build WAF_Filter as a brick-pier checkpoint with glass panels and yellow caution bollards."""
    root = create_box("WAF_Filter", (12.8, 0.42, 0.2), (0.0, -3.5, 0.11), mats["curb"], col, bevel=0.03)
    for idx, px in enumerate([-4.4, -2.0, 2.0, 4.4]):
        create_box(f"WAF_Glass_{idx}", (1.8, 0.08, 1.3), (px, 0.0, 0.76), mats["glass"], col, bevel=0.01, parent=root)
        create_box(f"WAF_Pylon_{idx}", (0.32, 0.4, 1.62), (px - 0.95, 0.0, 0.86), mats["brick"], col, bevel=0.025, parent=root)
        create_box(f"WAF_Cap_{idx}", (0.4, 0.46, 0.11), (px - 0.95, 0.0, 1.68), mats["curb"], col, bevel=0.02, parent=root)
        create_cylinder(f"WAF_Bollard_{idx}", 0.1, 0.62, (px, -0.35, 0.36), mats["yellow"], col, vertices=14, parent=root)
    create_box("WAF_TopRail", (12.6, 0.18, 0.14), (0.0, 0.0, 1.64), mats["purple"], col, bevel=0.015, parent=root)
    create_signboard("WAF_Label", "WAF FILTER", 2.05, (-4.4, -0.25, 2.02), mats["white"], mats["label_ink"], mats["purple"], col, parent=root, text_size=0.26)
    return root


def build_sql_parser_engine(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build SQL_Parser_Engine as a brick-and-iron mechanical gatehouse with sliding doors and alerts."""
    root = create_box("SQL_Parser_Engine", (4.0, 0.64, 0.2), (0.0, 3.0, 0.12), mats["curb"], col, bevel=0.03)
    create_box("SQL_Parser_Pillar_L", (0.42, 0.56, 2.4), (-1.8, 0.0, 1.28), mats["brick"], col, bevel=0.03, parent=root)
    create_box("SQL_Parser_Pillar_R", (0.42, 0.56, 2.4), (1.8, 0.0, 1.28), mats["brick"], col, bevel=0.03, parent=root)
    create_box("SQL_Parser_Header", (4.15, 0.62, 0.34), (0.0, 0.0, 2.54), mats["roof"], col, bevel=0.04, parent=root)
    create_awning("SQL_Parser_Awning", 3.4, 0.52, (0.0, -0.45, 2.34), mats["purple"], mats["white"], col, parent=root, stripes=7)

    gate_l = create_box("Parser_Gate_L", (1.55, 0.14, 2.05), (-0.82, 0.0, 1.12), mats["glass"], col, bevel=0.015, parent=root)
    create_box("Parser_Gate_L_Bar", (1.58, 0.18, 0.14), (0.0, 0.0, 0.9), mats["iron"], col, bevel=0.01, parent=gate_l)
    gate_r = create_box("Parser_Gate_R", (1.55, 0.14, 2.05), (0.82, 0.0, 1.12), mats["glass"], col, bevel=0.015, parent=root)
    create_box("Parser_Gate_R_Bar", (1.58, 0.18, 0.14), (0.0, 0.0, 0.9), mats["iron"], col, bevel=0.01, parent=gate_r)

    ast_bypass = create_box("AST_Bypass_Alert", (3.2, 0.12, 0.58), (0.0, -0.35, 1.7), mats["coral"], col, bevel=0.01, parent=root)
    create_text_mesh("AST_Bypass_Text", "AST: 1=1 TRUE", 0.32, (0.0, -0.1, 0.0), mats["white"], col, parent=ast_bypass, rotation=(math.radians(90.0), 0.0, 0.0))
    ast_bypass.scale = (0.001, 0.001, 0.001)

    prep_shield = create_box("Prepared_Barrier", (3.1, 0.08, 1.75), (0.0, -0.22, 1.15), mats["emerald"], col, bevel=0.01, parent=root)
    create_text_mesh("Prepared_Barrier_Text", "SAFE PARAM $1", 0.32, (0.0, -0.1, 0.0), mats["white"], col, parent=prep_shield, rotation=(math.radians(90.0), 0.0, 0.0))
    prep_shield.scale = (0.001, 0.001, 0.001)

    create_signboard("SQL_Parser_Label", "SQL PARSER", 2.35, (0.0, -0.35, 3.0), mats["white"], mats["label_ink"], mats["purple"], col, parent=root, text_size=0.26)
    return {
        "parser_root": root,
        "gate_l": gate_l,
        "gate_r": gate_r,
        "ast_bypass": ast_bypass,
        "prep_shield": prep_shield,
    }


def build_database_engine(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Database_Engine as a domed Bank Vault with copper piping and sliding drawers alice/bob/admin."""
    root = create_cylinder("Database_Engine", 1.55, 2.55, (0.0, 6.6, 1.5), mats["aluminum"], col, vertices=16, bevel=0.04)
    create_sphere("Database_Dome", 1.52, (0.0, 0.0, 1.25), mats["roof"], col, parent=root, scale=(1.0, 1.0, 0.45))
    for i, z_off in enumerate((-0.75, 0.0, 0.75)):
        create_ring(f"DB_Platter_{i}", 1.6, 0.05, (0.0, 0.0, z_off), mats["brass"], col, segments=28, parent=root)
    create_copper_manifold("DB_CopperLine", [(-1.62, -0.4, 0.7), (-1.78, -0.4, 0.7), (-1.78, -0.4, -0.7)], 0.05, mats["copper"], mats["brass"], col, parent=root)

    row_alice = create_box("Row_Alice", (0.78, 0.54, 0.85), (-2.35, -0.65, -0.68), mats["plaster"], col, bevel=0.03, parent=root)
    create_box("Row_Alice_Core", (0.56, 0.08, 0.62), (0.0, -0.28, 0.0), mats["cyan"], col, bevel=0.015, parent=row_alice)
    create_cylinder("Row_Alice_Wheel", 0.14, 0.08, (0.0, -0.34, 0.0), mats["brass"], col, vertices=12, parent=row_alice, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("Row_Alice_Sign", "alice", 0.88, (0.0, -0.25, 0.68), mats["white"], mats["label_ink"], mats["cyan"], col, parent=row_alice, text_size=0.2)

    row_bob = create_box("Row_Bob", (0.78, 0.54, 0.85), (0.0, -1.65, -0.68), mats["plaster"], col, bevel=0.03, parent=root)
    create_box("Row_Bob_Core", (0.56, 0.08, 0.62), (0.0, -0.28, 0.0), mats["emerald"], col, bevel=0.015, parent=row_bob)
    create_cylinder("Row_Bob_Wheel", 0.14, 0.08, (0.0, -0.34, 0.0), mats["brass"], col, vertices=12, parent=row_bob, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("Row_Bob_Sign", "bob", 0.88, (0.0, -0.25, 0.68), mats["white"], mats["label_ink"], mats["emerald"], col, parent=row_bob, text_size=0.2)

    row_admin = create_box("Row_Admin", (0.78, 0.54, 0.85), (2.35, -0.65, -0.68), mats["plaster"], col, bevel=0.03, parent=root)
    create_box("Row_Admin_Core", (0.56, 0.08, 0.62), (0.0, -0.28, 0.0), mats["coral"], col, bevel=0.015, parent=row_admin)
    create_cylinder("Row_Admin_Wheel", 0.14, 0.08, (0.0, -0.34, 0.0), mats["brass"], col, vertices=12, parent=row_admin, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("Row_Admin_Sign", "admin", 0.88, (0.0, -0.25, 0.68), mats["white"], mats["label_ink"], mats["coral"], col, parent=row_admin, text_size=0.2)

    create_signboard("Database_Engine_Label", "SQL DATABASE", 2.35, (0.0, -1.5, 2.02), mats["white"], mats["label_ink"], mats["royal_blue"], col, parent=root, text_size=0.26)
    return {
        "db_root": root,
        "row_alice": row_alice,
        "row_bob": row_bob,
        "row_admin": row_admin,
    }


def build_dynamic_tokens(
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    builder_srv: bpy.types.Object,
    binder_srv: bpy.types.Object,
    attacker: bpy.types.Object,
) -> Dict[str, bpy.types.Object]:
    packet = create_cylinder("Data_Packet", 0.3, 0.5, (-4.8, -5.8, 1.15), mats["cyan"], col, vertices=12, bevel=0.03)
    create_ring("Data_Packet_Halo", 0.44, 0.028, (0.0, 0.0, 0.0), mats["brass"], col, segments=20, parent=packet)

    payload_safe = create_box("Payload_Safe", (1.6, 0.08, 0.48), (0.0, 0.0, 0.72), mats["plaster"], col, bevel=0.015, parent=packet)
    create_text_mesh("Payload_Safe_Text", "'alice'", 0.26, (0.0, -0.06, 0.0), mats["label_ink"], col, parent=payload_safe, rotation=(math.radians(90.0), 0.0, 0.0))

    payload_sqli = create_box("Payload_SQLi", (2.3, 0.08, 0.48), (0.0, 0.0, 0.72), mats["coral"], col, bevel=0.015, parent=packet)
    create_text_mesh("Payload_SQLi_Text", "' OR 1=1--", 0.25, (0.0, -0.06, 0.0), mats["white"], col, parent=payload_sqli, rotation=(math.radians(90.0), 0.0, 0.0))
    payload_sqli.scale = (0.001, 0.001, 0.001)

    leaked_rows = create_box("Leaked_Rows_Cluster", (0.52, 0.52, 0.44), (0.0, 0.0, -0.54), mats["coral"], col, bevel=0.03, parent=packet)
    create_box("Leaked_Rows_Band", (0.56, 0.56, 0.09), (0.0, 0.0, 0.0), mats["brass"], col, bevel=0.01, parent=leaked_rows)
    leaked_rows.scale = (0.001, 0.001, 0.001)

    builder_ring = create_ring("Builder_Ring", 1.28, 0.045, (0.0, 0.0, 0.4), mats["yellow"], col, segments=28, parent=builder_srv)
    builder_ring.scale = (0.65, 0.65, 0.65)

    binder_ring = create_ring("Binder_Ring", 1.28, 0.045, (0.0, 0.0, 0.4), mats["emerald"], col, segments=28, parent=binder_srv)
    binder_ring.scale = (0.65, 0.65, 0.65)

    binder_shield = create_cylinder("Binder_Shield", 1.1, 0.24, (0.0, -0.95, 0.1), mats["emerald"], col, vertices=6, parent=binder_srv, rotation=(math.radians(90), 0.0, 0.0))
    binder_shield.scale = (0.001, 0.001, 0.001)

    dump_beacon = create_cylinder("Dump_Warning_Beacon", 0.36, 0.78, (0.0, 0.0, 2.35), mats["coral"], col, vertices=6, parent=attacker)
    create_text_mesh("Dump_Beacon_Text", "TABLE DUMP", 0.3, (0.0, -0.45, 0.72), mats["coral"], col, parent=dump_beacon)
    dump_beacon.scale = (0.001, 0.001, 0.001)

    return {
        "packet": packet,
        "payload_safe": payload_safe,
        "payload_sqli": payload_sqli,
        "leaked_rows": leaked_rows,
        "builder_ring": builder_ring,
        "binder_ring": binder_ring,
        "binder_shield": binder_shield,
        "dump_beacon": dump_beacon,
    }


def setup_lighting_and_world(col: bpy.types.Collection) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_SQLi_World")
    scene.world = world
    if getattr(world, "node_tree", None) is None and hasattr(world, "use_nodes"):
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = PALETTE["sky_bg"]
        bg.inputs["Strength"].default_value = 1.25

    sun = bpy.data.lights.new(name="Sun_WarmKey", type="SUN")
    sun.energy = 2.5
    sun.color = (1.0, 0.97, 0.92)
    sun_obj = bpy.data.objects.new("Sun_WarmKey", sun)
    link_to_collection(sun_obj, col)
    sun_obj.rotation_euler = (math.radians(46.0), math.radians(18.0), math.radians(28.0))

    fill = bpy.data.lights.new(name="Sky_SoftFill", type="AREA")
    fill.energy = 160.0
    fill.size = 18.0
    fill.color = (0.86, 0.94, 1.0)
    fill_obj = bpy.data.objects.new("Sky_SoftFill", fill)
    link_to_collection(fill_obj, col)
    fill_obj.location = (0.0, 2.0, 14.0)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 34.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    link_to_collection(cam_obj, col)
    cam_obj.location = (0.0, -18.5, 11.4)
    cam_obj.rotation_euler = (Vector((0.0, 0.5, 1.1)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980


def get_action_fcurves(action: bpy.types.Action, anim_data: bpy.types.AnimData):
    if hasattr(action, "fcurves"):
        return action.fcurves
    if anim_utils is not None and getattr(anim_data, "action_slot", None) is not None:
        channelbag = anim_utils.action_get_channelbag_for_slot(action, anim_data.action_slot)
        if channelbag is not None:
            return channelbag.fcurves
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

    def key(
        self,
        obj: bpy.types.Object,
        frame_offset: int,
        location: Optional[Tuple[float, float, float]] = None,
        rotation: Optional[Tuple[float, float, float]] = None,
        scale: Optional[Tuple[float, float, float]] = None,
    ) -> None:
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
            for fcurve in get_action_fcurves(act, ad):
                for kp in fcurve.keyframe_points:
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
    rec.key(actors["gate_l"], f, location=(-0.82, 0.0, 1.12))
    rec.key(actors["gate_r"], f, location=(0.82, 0.0, 1.12))
    rec.key(actors["ast_bypass"], f, scale=tiny)
    rec.key(actors["prep_shield"], f, scale=tiny)
    rec.key(actors["payload_safe"], f, scale=one)
    rec.key(actors["payload_sqli"], f, scale=tiny)
    rec.key(actors["leaked_rows"], f, scale=tiny)
    rec.key(actors["builder_ring"], f, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["binder_ring"], f, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["binder_shield"], f, scale=tiny, rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["dump_beacon"], f, scale=tiny, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["row_alice"], f, location=(-2.35, -0.65, -0.68))
    rec.key(actors["row_bob"], f, location=(0.0, -1.65, -0.68))
    rec.key(actors["row_admin"], f, location=(2.35, -0.65, -0.68))


def animate_normal_login(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Normal_Login_Query", 1, 180)
    reset_baseline(rec, actors, 0)
    p = actors["packet"]
    rec.key(p, 0, location=(-4.8, -5.8, 1.15), scale=(0.9, 0.9, 0.9))
    rec.key(p, 22, location=(-2.6, -3.5, 1.15), scale=(1.0, 1.0, 1.0))
    rec.key(p, 42, location=(0.0, -0.8, 1.25))
    rec.key(p, 68, location=(-3.8, -0.4, 1.25))
    rec.key(actors["builder_ring"], 60, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["builder_ring"], 82, scale=(1.1, 1.1, 1.1), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["gate_l"], 86, location=(-0.82, 0.0, 1.12))
    rec.key(actors["gate_r"], 86, location=(0.82, 0.0, 1.12))
    rec.key(actors["gate_l"], 106, location=(-2.0, 0.0, 1.12))
    rec.key(actors["gate_r"], 106, location=(2.0, 0.0, 1.12))
    rec.key(p, 102, location=(0.0, 2.4, 1.25))
    rec.key(p, 128, location=(-2.35, 5.2, 1.25))
    rec.key(actors["row_alice"], 120, location=(-2.35, -0.65, -0.68))
    rec.key(actors["row_alice"], 136, location=(-2.35, -1.15, -0.22))
    rec.key(actors["row_alice"], 152, location=(-2.35, -0.65, -0.68))
    rec.key(p, 152, location=(0.0, 0.0, 1.25))
    rec.key(p, 176, location=(-4.8, -5.8, 1.15), scale=(0.9, 0.9, 0.9))
    rec.key(actors["gate_l"], 158, location=(-2.0, 0.0, 1.12))
    rec.key(actors["gate_r"], 158, location=(2.0, 0.0, 1.12))
    rec.key(actors["gate_l"], 179, location=(-0.82, 0.0, 1.12))
    rec.key(actors["gate_r"], 179, location=(0.82, 0.0, 1.12))
    rec.finalize()


def animate_sqli_attack(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("SQL_Injection_Attack", 201, 380)
    reset_baseline(rec, actors, 0)
    rec.key(actors["payload_safe"], 0, scale=(0.001, 0.001, 0.001))
    rec.key(actors["payload_sqli"], 0, scale=(1.0, 1.0, 1.0))

    p = actors["packet"]
    rec.key(p, 0, location=(4.8, -5.8, 1.15), scale=(0.9, 0.9, 0.9))
    rec.key(p, 26, location=(2.6, -3.5, 1.15), scale=(1.05, 1.05, 1.05))
    rec.key(p, 48, location=(0.0, -0.8, 1.25))

    rec.key(p, 78, location=(-3.8, -0.4, 1.25))
    rec.key(actors["builder_ring"], 70, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["builder_ring"], 94, scale=(1.25, 1.25, 1.25), rotation=(0.25, -0.25, math.pi))

    rec.key(p, 118, location=(0.0, 2.3, 1.25))
    rec.key(actors["ast_bypass"], 108, scale=(0.001, 0.001, 0.001))
    rec.key(actors["ast_bypass"], 126, scale=(1.15, 1.15, 1.15))
    rec.key(actors["gate_l"], 120, location=(-0.82, 0.0, 1.12))
    rec.key(actors["gate_r"], 120, location=(0.82, 0.0, 1.12))
    rec.key(actors["gate_l"], 144, location=(-2.05, 0.0, 1.12))
    rec.key(actors["gate_r"], 144, location=(2.05, 0.0, 1.12))
    rec.key(p, 178, location=(0.0, 5.1, 1.25))
    rec.finalize()


def animate_db_dump(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Database_Dump_Impact", 401, 580)
    reset_baseline(rec, actors, 0)
    rec.key(actors["payload_safe"], 0, scale=(0.001, 0.001, 0.001))
    rec.key(actors["payload_sqli"], 0, scale=(1.0, 1.0, 1.0))
    rec.key(actors["ast_bypass"], 0, scale=(1.0, 1.0, 1.0))
    rec.key(actors["gate_l"], 0, location=(-2.05, 0.0, 1.12))
    rec.key(actors["gate_r"], 0, location=(2.05, 0.0, 1.12))

    p = actors["packet"]
    rec.key(p, 0, location=(0.0, 5.1, 1.25))

    rec.key(actors["row_alice"], 20, location=(-2.35, -0.65, -0.68))
    rec.key(actors["row_bob"], 20, location=(0.0, -1.65, -0.68))
    rec.key(actors["row_admin"], 20, location=(2.35, -0.65, -0.68))
    rec.key(actors["row_alice"], 48, location=(-2.35, -1.25, -0.15))
    rec.key(actors["row_bob"], 48, location=(0.0, -2.2, -0.15))
    rec.key(actors["row_admin"], 48, location=(2.35, -1.25, -0.15))

    rec.key(actors["leaked_rows"], 36, scale=(0.001, 0.001, 0.001))
    rec.key(actors["leaked_rows"], 56, scale=(1.25, 1.25, 1.25))

    rec.key(p, 82, location=(0.0, 2.4, 1.3))
    rec.key(p, 112, location=(0.0, -0.5, 1.3))
    rec.key(p, 145, location=(4.8, -5.8, 1.25))

    rec.key(actors["dump_beacon"], 130, scale=(0.001, 0.001, 0.001), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["dump_beacon"], 154, scale=(1.25, 1.25, 1.25), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["dump_beacon"], 179, scale=(1.1, 1.1, 1.1), rotation=(0.0, 0.0, math.tau))
    rec.finalize()


def animate_parameterized_fix(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Parameterized_Query_Fix", 601, 780)
    reset_baseline(rec, actors, 0)
    rec.key(actors["payload_safe"], 0, scale=(0.001, 0.001, 0.001))
    rec.key(actors["payload_sqli"], 0, scale=(1.0, 1.0, 1.0))

    rec.key(actors["binder_shield"], 0, scale=(0.001, 0.001, 0.001), rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["binder_shield"], 32, scale=(1.15, 1.15, 1.15), rotation=(math.radians(90), 0.0, math.pi))
    rec.key(actors["binder_shield"], 48, scale=(1.0, 1.0, 1.0), rotation=(math.radians(90), 0.0, math.tau))

    p = actors["packet"]
    rec.key(p, 24, location=(4.8, -5.8, 1.15), scale=(0.9, 0.9, 0.9))
    rec.key(p, 52, location=(2.6, -3.5, 1.15))
    rec.key(p, 74, location=(0.0, -0.8, 1.25))

    rec.key(p, 102, location=(3.8, -0.4, 1.25))
    rec.key(actors["binder_ring"], 92, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["binder_ring"], 116, scale=(1.2, 1.2, 1.2), rotation=(0.0, 0.0, math.pi))

    rec.key(p, 136, location=(0.0, 2.2, 1.25))
    rec.key(actors["prep_shield"], 124, scale=(0.001, 0.001, 0.001))
    rec.key(actors["prep_shield"], 140, scale=(1.08, 1.08, 1.08))
    rec.key(actors["prep_shield"], 156, scale=(1.0, 1.0, 1.0))

    rec.key(p, 160, location=(0.0, -0.4, 1.25), scale=(0.8, 0.8, 0.8))
    rec.key(p, 179, location=(4.8, -5.8, 1.15), scale=(0.7, 0.7, 0.7))
    rec.finalize()


def animate_verified_safe_query(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Verified_Safe_Query", 801, 980)
    reset_baseline(rec, actors, 0)
    rec.key(actors["binder_shield"], 0, scale=(1.0, 1.0, 1.0), rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["binder_shield"], 179, scale=(1.0, 1.0, 1.0), rotation=(math.radians(90), 0.0, math.tau))

    p = actors["packet"]
    rec.key(p, 0, location=(-4.8, -5.8, 1.15), scale=(0.9, 0.9, 0.9))
    rec.key(p, 26, location=(-2.6, -3.5, 1.15), scale=(1.0, 1.0, 1.0))
    rec.key(p, 48, location=(0.0, -0.8, 1.25))
    rec.key(p, 76, location=(3.8, -0.4, 1.25))
    rec.key(actors["binder_ring"], 68, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["binder_ring"], 92, scale=(1.15, 1.15, 1.15), rotation=(0.0, 0.0, math.pi))

    rec.key(actors["gate_l"], 94, location=(-0.82, 0.0, 1.12))
    rec.key(actors["gate_r"], 94, location=(0.82, 0.0, 1.12))
    rec.key(actors["gate_l"], 114, location=(-2.0, 0.0, 1.12))
    rec.key(actors["gate_r"], 114, location=(2.0, 0.0, 1.12))

    rec.key(p, 110, location=(0.0, 2.5, 1.25))
    rec.key(p, 132, location=(-2.35, 5.2, 1.25))
    rec.key(actors["row_alice"], 124, location=(-2.35, -0.65, -0.68))
    rec.key(actors["row_alice"], 140, location=(-2.35, -1.15, -0.22))
    rec.key(actors["row_alice"], 156, location=(-2.35, -0.65, -0.68))

    rec.key(p, 154, location=(0.0, 0.0, 1.25))
    rec.key(p, 177, location=(-4.8, -5.8, 1.15), scale=(0.9, 0.9, 0.9))
    rec.key(actors["gate_l"], 158, location=(-2.0, 0.0, 1.12))
    rec.key(actors["gate_r"], 158, location=(2.0, 0.0, 1.12))
    rec.key(actors["gate_l"], 179, location=(-0.82, 0.0, 1.12))
    rec.key(actors["gate_r"], 179, location=(0.82, 0.0, 1.12))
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
    col_env = get_or_create_collection("01_Environment")
    col_clients = get_or_create_collection("02_Clients")
    col_waf = get_or_create_collection("03_WAF_Perimeter")
    col_app = get_or_create_collection("04_Application_And_Parser")
    col_db = get_or_create_collection("05_SQL_Database")
    col_dyn = get_or_create_collection("06_Packets_And_Signals")
    col_studio = get_or_create_collection("07_Lighting_And_Camera")

    mats = build_materials()
    build_environment(mats, col_env)

    build_workstation("Client_User", (-4.8, -6.8, 0.0), mats["sky_blue"], mats["screen_client"], mats["plaster"], mats, col_clients, "CLIENT (ALICE)")
    attacker = build_workstation("Attacker", (4.8, -6.8, 0.0), mats["orange"], mats["screen_attacker"], mats["brick"], mats, col_clients, "ATTACKER (SQLi)", is_attacker=True)

    build_waf_filter(mats, col_waf)
    build_web_api_hall(mats, col_app)
    builder_srv = build_mechanical_query_engine("SQL_Query_Builder", (-3.8, 0.5, 0.0), mats["yellow"], mats, col_app, "STRING CONCAT")
    binder_srv = build_mechanical_query_engine("Parameter_Binder", (3.8, 0.5, 0.0), mats["purple"], mats, col_app, "PARAM BINDER ($1)")

    parser_parts = build_sql_parser_engine(mats, col_app)
    db_parts = build_database_engine(mats, col_db)
    dyn_parts = build_dynamic_tokens(mats, col_dyn, builder_srv, binder_srv, attacker)

    setup_lighting_and_world(col_studio)

    actors = {
        "attacker": attacker,
        **parser_parts,
        **db_parts,
        **dyn_parts,
    }

    animate_normal_login(actors)
    animate_sqli_attack(actors)
    animate_db_dump(actors)
    animate_parameterized_fix(actors)
    animate_verified_safe_query(actors)
    add_timeline_markers()
    bpy.context.scene.frame_set(1)

    root = get_project_root()
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    blend_path = root / "blender" / "projects" / "sql_injection.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OWASP-3D] Saved SQL Injection project: {blend_path}")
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
        print(f"[OWASP-3D] Exported SQL Injection GLB: {out_path}")
