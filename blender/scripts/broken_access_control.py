"""
OWASP 3D Vulnerability Explorer — Module A01:2025 (Broken Access Control)
Rich Diorama & Mechanical-Precision Blender Scene (Blender 4.x / 5.3+).

Combines an architectural circular cutaway diorama (curbs, trees, streetlamps,
framed windows, awnings, signboards, articulated characters) with precision
mechanical piping, ribbed housings, copper conduits, and vault hardware.

Canonical Interactive Objects (10):
  User_Alice, User_Bob, Attacker, Web_Server, Authentication_Server,
  Authorization_Server, Database_Server, Firewall, Data_Packet, Security_Gate

NLA Animation Clips (5):
  Normal_Authorized_Access, Unauthorized_Access_Attempt, Data_Exposure,
  Access_Control_Fix, Secure_Access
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
    ("Normal_Authorized_Access", 1, 180, "Legitimate Alice request verified by AuthN + AuthZ"),
    ("Unauthorized_Access_Attempt", 201, 380, "Attacker tampers /101 -> /102; AuthZ check missing"),
    ("Data_Exposure", 401, 580, "Bob's protected profile #102 exfiltrated to Attacker"),
    ("Access_Control_Fix", 601, 780, "Ownership validation enforced -> HTTP 403 Forbidden"),
    ("Secure_Access", 801, 980, "Alice accesses her own /101 profile after fix"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Alice_Request_101"),
    (40, "01_AuthN_Verified"),
    (75, "01_AuthZ_Approved"),
    (115, "01_DB_Access_101"),
    (145, "01_Response_To_Alice"),
    (201, "02_Attacker_Request_101"),
    (245, "02_IDOR_Tamper_101_to_102"),
    (275, "02_AuthN_Valid_Session"),
    (315, "02_Missing_AuthZ_Bypass"),
    (350, "02_Gate_Opens_Improperly"),
    (401, "03_DB_Receives_Unauthorized"),
    (445, "03_Bob_Record_102_Extracted"),
    (500, "03_Data_Sent_To_Attacker"),
    (545, "03_Security_Breach_Alert"),
    (601, "04_AuthZ_Fix_Deployed"),
    (650, "04_Attacker_Requests_102"),
    (715, "04_Ownership_Check_Fails"),
    (735, "04_HTTP_403_Forbidden"),
    (801, "05_Alice_PostFix_Request"),
    (860, "05_Ownership_Verified"),
    (920, "05_Secure_Data_Returned"),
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
    "foliage_light": (0.12, 0.50, 0.15, 1.0),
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
        "stone_base": create_pbr_material("BAC_StoneBase", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("BAC_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("BAC_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("BAC_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("BAC_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("BAC_RoofSlate", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("BAC_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("BAC_DarkIron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("BAC_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("BAC_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("BAC_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("BAC_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("BAC_FoliageLt", PALETTE["foliage_light"], roughness=0.70),
        "skin": create_pbr_material("BAC_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material(
            "BAC_Glass", PALETTE["glass"], roughness=0.08, alpha=0.45, transmission=0.62,
            emission_color=PALETTE["sky_blue"], emission_strength=0.12
        ),
        "sky_blue": create_pbr_material("BAC_SkyBlue", PALETTE["sky_blue"], roughness=0.32, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "royal_blue": create_pbr_material("BAC_RoyalBlue", PALETTE["royal_blue"], roughness=0.30, emission_color=PALETTE["royal_blue"], emission_strength=0.3),
        "mint": create_pbr_material("BAC_Mint", PALETTE["mint"], roughness=0.32, emission_color=PALETTE["mint"], emission_strength=0.08),
        "emerald": create_pbr_material("BAC_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.08),
        "yellow": create_pbr_material("BAC_Yellow", PALETTE["yellow"], roughness=0.30, emission_color=PALETTE["yellow"], emission_strength=0.08),
        "orange": create_pbr_material("BAC_Orange", PALETTE["orange"], roughness=0.32, emission_color=PALETTE["orange"], emission_strength=0.08),
        "coral": create_pbr_material("BAC_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.08),
        "purple": create_pbr_material("BAC_Purple", PALETTE["purple"], roughness=0.30, emission_color=PALETTE["purple"], emission_strength=0.08),
        "white": create_pbr_material("BAC_White", PALETTE["white"], roughness=0.30, emission_color=PALETTE["white"], emission_strength=0.0),
        "ink": create_pbr_material("BAC_Ink", PALETTE["ink_navy"], roughness=0.35),
    }


# ---------------------------------------------------------------------------
# Procedural Craft Helpers (No bpy.ops context dependencies)
# ---------------------------------------------------------------------------

def apply_bmesh_bevel(bm: bmesh.types.BMesh, width: float = 0.025, segments: int = 2) -> None:
    if width <= 0.0:
        return
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, affect="EDGES", clamp_overlap=True)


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
    radius1: float,
    radius2: float,
    depth: float,
    location: Tuple[float, float, float],
    material: bpy.types.Material,
    col: bpy.types.Collection,
    vertices: int = 24,
    parent: Optional[bpy.types.Object] = None,
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.015,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius1, radius2=radius2, depth=depth)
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
    text_size: float = 0.28,
) -> bpy.types.Object:
    """Create a Parisian/museum framed signboard plaque with raised lettering."""
    frame = create_box(f"{name}_Frame", (width + 0.14, 0.12, 0.56), location, frame_mat, col, bevel=0.02, parent=parent)
    create_box(f"{name}_Plate", (width, 0.14, 0.44), (0.0, -0.01, 0.0), board_mat, col, bevel=0.01, parent=frame)
    create_text_mesh(f"{name}_Text", text, text_size, (0.0, -0.09, 0.0), text_mat, col, parent=frame, rotation=(math.radians(90.0), 0.0, 0.0), extrude=0.018)
    return frame


def create_pipe_segment(
    name: str,
    start: Tuple[float, float, float],
    end: Tuple[float, float, float],
    radius: float,
    material: bpy.types.Material,
    col: bpy.types.Collection,
    parent: Optional[bpy.types.Object] = None,
) -> bpy.types.Object:
    v1 = Vector(start)
    v2 = Vector(end)
    delta = v2 - v1
    mid = (v1 + v2) * 0.5
    rot_quat = delta.normalized().to_track_quat("Z", "Y")
    return create_cylinder(
        name=name, radius1=radius, radius2=radius, depth=delta.length,
        location=(mid.x, mid.y, mid.z), material=material, col=col, vertices=14,
        rotation=tuple(rot_quat.to_euler()), bevel=0.0, parent=parent,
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
    """Create mechanical curved-feel multi-segment copper piping with elbow joints."""
    for i in range(len(points) - 1):
        create_pipe_segment(f"{prefix}_Seg_{i}", points[i], points[i + 1], radius, pipe_mat, col, parent=parent)
    for i, pt in enumerate(points):
        create_sphere(f"{prefix}_Joint_{i}", radius * 1.35, pt, flange_mat, col, parent=parent)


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
    """Create a striped cafe-style architectural awning."""
    sw = width / stripes
    for i in range(stripes):
        sx = -width * 0.5 + sw * (i + 0.5)
        create_box(
            f"{name}_S{i}", (sw * 0.98, depth, 0.08),
            (location[0] + sx, location[1], location[2]),
            mat_a if i % 2 == 0 else mat_b, col, bevel=0.01, parent=parent, rotation=(math.radians(24.0), 0.0, 0.0)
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
    """Create a detailed window with frame, sill, muntin crossbars, and glass."""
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
    """Build an expressive, friendly Pixar-inspired character with arms, head, eyes, and cap/visor."""
    lx, ly, lz = location
    # Torso & jacket collar
    create_cylinder(f"{prefix}_Torso", 0.25, 0.21, 0.54, (lx, ly, lz + 0.30), shirt_mat, col, vertices=20, parent=parent, bevel=0.05)
    create_cylinder(f"{prefix}_Collar", 0.22, 0.22, 0.08, (lx, ly, lz + 0.56), mats["white"], col, vertices=20, parent=parent, bevel=0.02)
    # Articulated arms reaching desk
    create_cylinder(f"{prefix}_ArmL", 0.075, 0.065, 0.44, (lx - 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(-18)))
    create_cylinder(f"{prefix}_ArmR", 0.075, 0.065, 0.44, (lx + 0.28, ly + 0.15, lz + 0.35), shirt_mat, col, vertices=12, parent=parent, rotation=(math.radians(55), 0.0, math.radians(18)))
    # Neck & head
    create_cylinder(f"{prefix}_Neck", 0.09, 0.09, 0.14, (lx, ly, lz + 0.62), mats["skin"], col, vertices=14, parent=parent, bevel=0.01)
    create_sphere(f"{prefix}_Head", 0.24, (lx, ly, lz + 0.85), mats["skin"], col, parent=parent)
    # Expressive eyes
    create_sphere(f"{prefix}_EyeL", 0.036, (lx - 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    create_sphere(f"{prefix}_EyeR", 0.036, (lx + 0.085, ly + 0.21, lz + 0.87), mats["ink"], col, parent=parent)
    if is_attacker:
        # Cool dark sunglasses/visor + beanie cap
        create_box(f"{prefix}_Visor", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), mats["iron"], col, bevel=0.015, parent=parent)
        create_sphere(f"{prefix}_Beanie", 0.25, (lx, ly - 0.02, lz + 0.94), shirt_mat, col, parent=parent, scale=(1.0, 1.0, 0.72))
    elif hat_mat is not None:
        create_sphere(f"{prefix}_HairCap", 0.25, (lx, ly - 0.03, lz + 0.93), hat_mat, col, parent=parent, scale=(1.02, 1.02, 0.78))
        create_box(f"{prefix}_CapBrim", (0.28, 0.18, 0.04), (lx, ly + 0.16, lz + 0.98), hat_mat, col, bevel=0.015, parent=parent)


def create_tree(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Create a cozy diorama tree with tapered trunk, planter curb, and clustered foliage."""
    create_cylinder(f"{name}_Planter", 0.72, 0.76, 0.22, (location[0], location[1], 0.11), mats["curb"], col, vertices=20)
    create_cylinder(f"{name}_Trunk", 0.16, 0.11, 1.5, (location[0], location[1], 0.85), mats["wood"], col, vertices=12)
    for i, (dx, dy, dz, r, mkey) in enumerate([
        (0.0, 0.0, 2.05, 0.78, "foliage"),
        (-0.42, 0.2, 1.82, 0.56, "foliage_lt"),
        (0.45, -0.15, 1.88, 0.58, "foliage"),
        (0.1, 0.38, 2.35, 0.52, "foliage_lt"),
    ]):
        create_sphere(f"{name}_Leaf_{i}", r, (location[0] + dx, location[1] + dy, dz), mats[mkey], col)


def create_streetlamp(name: str, location: Tuple[float, float, float], mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    create_cylinder(f"{name}_Base", 0.16, 0.12, 0.35, (location[0], location[1], 0.18), mats["iron"], col, vertices=12)
    create_cylinder(f"{name}_Pole", 0.055, 0.045, 2.2, (location[0], location[1], 1.35), mats["iron"], col, vertices=12)
    create_sphere(f"{name}_Bulb", 0.16, (location[0], location[1], 2.52), mats["yellow"], col)


# ---------------------------------------------------------------------------
# Diorama Scene Builders (A01:2025 Broken Access Control)
# ---------------------------------------------------------------------------

def build_diorama_stage(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Create a thick circular diorama turntable plaza with stone curbs, trees, lamps, and pathways."""
    create_cylinder("Stage_Turntable", 12.6, 12.2, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06)
    create_cylinder("Stage_Plaza", 11.9, 11.9, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb_Rim", 11.95, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)

    # Raised architectural zone sidewalks
    create_box("Plaza_Client_Sidewalk", (15.4, 3.6, 0.18), (0.0, -6.8, 0.09), mats["curb"], col, bevel=0.04)
    create_box("Plaza_App_Sidewalk", (13.2, 4.0, 0.2), (0.0, 0.2, 0.1), mats["curb"], col, bevel=0.04)
    create_box("Plaza_Vault_Sidewalk", (7.4, 3.8, 0.22), (0.0, 6.6, 0.11), mats["curb"], col, bevel=0.04)

    # Cobblestone / brass-edged data pathways
    cz = 0.12
    for cname, p1, p2, m in [
        ("Path_Alice_Web", (-5.5, -5.6, cz), (-0.7, -0.5, cz), mats["sky_blue"]),
        ("Path_Bob_Web", (0.0, -5.6, cz), (0.0, -0.5, cz), mats["mint"]),
        ("Path_Attacker_Web", (5.5, -5.6, cz), (0.7, -0.5, cz), mats["orange"]),
        ("Path_Web_AuthN", (-0.9, 0.2, cz), (-3.8, 0.5, cz), mats["sky_blue"]),
        ("Path_Web_AuthZ", (0.9, 0.2, cz), (3.8, 0.5, cz), mats["purple"]),
        ("Path_Web_DB", (0.0, 0.8, cz), (0.0, 5.8, cz), mats["royal_blue"]),
    ]:
        create_pipe_segment(cname, p1, p2, 0.06, m, col)

    # Diorama trees & streetlamps framing the village plaza
    create_tree("Tree_West", (-9.4, -2.5, 0.0), mats, col)
    create_tree("Tree_East", (9.2, 2.2, 0.0), mats, col)
    for idx, pos in enumerate([(-7.8, -4.6, 0.0), (7.8, -4.6, 0.0), (-5.8, 4.2, 0.0), (5.8, 4.2, 0.0)]):
        create_streetlamp(f"Lamp_{idx}", pos, mats, col)


def build_kiosk_station(
    name: str,
    location: Tuple[float, float, float],
    accent_mat: bpy.types.Material,
    wall_mat: bpy.types.Material,
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    sign_text: str,
    is_attacker: bool = False,
) -> bpy.types.Object:
    """Build a cozy French-Quarter-inspired user kiosk + detailed desk + articulated character."""
    root = create_box(name, (2.7, 1.8, 0.16), (location[0], location[1], 0.22), mats["curb"], col, bevel=0.03)
    # Kiosk backdrop house wall with pitched roof & recessed window
    create_box(f"{name}_BoothWall", (2.4, 0.55, 2.2), (0.0, -0.58, 1.15), wall_mat, col, bevel=0.03, parent=root)
    create_cylinder(f"{name}_Roof", 1.55, 1.05, 0.65, (0.0, -0.58, 2.55), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)))
    create_recessed_window(f"{name}_Win", (0.0, -0.3, 1.55), mats, col, root, width=0.85, height=0.72)
    create_awning(f"{name}_Awning", 2.3, 0.72, (0.0, -0.05, 2.15), accent_mat, mats["white"], col, parent=root, stripes=5)
    create_signboard(f"{name}_Sign", sign_text, 1.95, (0.0, -0.25, 2.75), mats["white"], mats["ink"], accent_mat, col, parent=root, text_size=0.26)

    # Workstation counter & props
    create_box(f"{name}_Desk", (2.1, 0.95, 0.74), (0.0, 0.28, 0.44), mats["wood"], col, bevel=0.03, parent=root)
    create_box(f"{name}_DeskTop", (2.25, 1.08, 0.07), (0.0, 0.28, 0.83), mats["plaster"], col, bevel=0.02, parent=root)
    create_box(f"{name}_Monitor", (1.15, 0.07, 0.65), (0.0, 0.52, 1.24), mats["iron"], col, bevel=0.02, parent=root)
    create_box(f"{name}_Screen", (1.03, 0.04, 0.53), (0.0, 0.48, 1.24), accent_mat, col, bevel=0.008, parent=root)
    create_cylinder(f"{name}_Mug", 0.06, 0.06, 0.11, (0.72, 0.22, 0.92), accent_mat, col, vertices=12, parent=root)

    create_stylized_character(name, (0.0, -0.15, 0.52), accent_mat, accent_mat, mats, col, root, is_attacker=is_attacker)
    return root


def build_firewall(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    """Build a detailed Perimeter Security Checkpoint with stone piers, glass barriers, and caution bollards."""
    root = create_box("Firewall", (13.6, 0.45, 0.2), (0.0, -3.2, 0.12), mats["curb"], col, bevel=0.03)
    for idx, px in enumerate([-4.8, -2.2, 2.2, 4.8]):
        create_box(f"Firewall_Glass_{idx}", (1.9, 0.08, 1.35), (px, 0.0, 0.78), mats["glass"], col, bevel=0.01, parent=root)
        create_box(f"Firewall_Pier_{idx}", (0.34, 0.42, 1.65), (px - 1.05, 0.0, 0.88), mats["brick"], col, bevel=0.03, parent=root)
        create_box(f"Firewall_PierCap_{idx}", (0.42, 0.48, 0.12), (px - 1.05, 0.0, 1.72), mats["curb"], col, bevel=0.02, parent=root)
        create_cylinder(f"Firewall_Bollard_{idx}", 0.11, 0.09, 0.65, (px, -0.35, 0.38), mats["yellow"], col, vertices=14, parent=root)

    create_box("Firewall_Beam", (13.4, 0.2, 0.14), (0.0, 0.0, 1.68), mats["purple"], col, bevel=0.02, parent=root)
    create_signboard("Firewall_Sign", "FIREWALL", 2.1, (-4.5, -0.25, 2.05), mats["white"], mats["ink"], mats["purple"], col, parent=root, text_size=0.28)
    return root


def build_web_hall(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    """Build Web_Server as an ornate two-story architectural hall + copper manifold piping."""
    root = create_box("Web_Server", (2.4, 1.8, 3.0), (0.0, -0.2, 1.68), mats["plaster"], col, bevel=0.05)
    create_box("Web_Server_Base", (2.6, 2.0, 0.25), (0.0, 0.0, -1.38), mats["brick"], col, bevel=0.03, parent=root)
    create_cylinder("Web_Server_Roof", 1.95, 1.3, 0.9, (0.0, 0.0, 1.95), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)))
    # Recessed upper windows + front entrance awning
    create_recessed_window("Web_Win_L", (-0.58, -0.92, 0.65), mats, col, root)
    create_recessed_window("Web_Win_R", (0.58, -0.92, 0.65), mats, col, root)
    create_awning("Web_Awning", 2.1, 0.6, (0.0, -1.15, -0.05), mats["royal_blue"], mats["white"], col, parent=root, stripes=5)
    # Mechanical side copper piping & exhaust fan
    create_copper_manifold("Web_CopperPipe", [(1.25, -0.4, 0.9), (1.42, -0.4, 0.9), (1.42, -0.4, -0.9), (1.25, -0.4, -0.9)], 0.06, mats["copper"], mats["brass"], col, parent=root)
    create_cylinder("Web_FanHousing", 0.38, 0.38, 0.22, (-1.25, 0.0, 0.4), mats["aluminum"], col, vertices=18, parent=root, rotation=(0.0, math.radians(90), 0.0))
    create_signboard("Web_Server_Sign", "WEB SERVER", 2.2, (0.0, -0.95, 2.55), mats["white"], mats["ink"], mats["royal_blue"], col, parent=root, text_size=0.28)
    return root


def build_mechanical_engine_tower(
    name: str,
    location: Tuple[float, float, float],
    accent_mat: bpy.types.Material,
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    sign_text: str,
) -> bpy.types.Object:
    """Build AuthN / AuthZ servers with Image-2-inspired mechanical ribs, cooling fans, and copper rails."""
    root = create_box(name, (1.85, 1.55, 2.5), (location[0], location[1], 1.44), mats["aluminum"], col, bevel=0.05)
    create_box(f"{name}_TopCover", (1.98, 1.68, 0.28), (0.0, 0.0, 1.28), mats["iron"], col, bevel=0.04, parent=root)
    create_box(f"{name}_Pan", (2.0, 1.7, 0.22), (0.0, 0.0, -1.18), accent_mat, col, bevel=0.03, parent=root)
    # Cast vertical block ribs (engine-block aesthetic)
    for idx, rx in enumerate((-0.62, -0.21, 0.21, 0.62)):
        create_box(f"{name}_Rib_{idx}", (0.14, 1.64, 1.65), (rx, 0.0, -0.05), mats["aluminum"], col, bevel=0.02, parent=root)
    # Copper injector rail & brass plugs across the front
    create_copper_manifold(
        f"{name}_Rail",
        [(-0.78, -0.85, 0.65), (0.78, -0.85, 0.65), (0.78, -0.85, -0.35)],
        0.045, mats["copper"], mats["brass"], col, parent=root,
    )
    for idx, px in enumerate((-0.45, 0.0, 0.45)):
        create_cylinder(f"{name}_Plug_{idx}", 0.11, 0.11, 0.14, (px, -0.82, 0.15), mats["brass"], col, vertices=16, parent=root, rotation=(math.radians(90), 0.0, 0.0))
    # Front belt pulley / cooling wheel
    create_cylinder(f"{name}_Pulley", 0.36, 0.36, 0.18, (0.0, -0.88, -0.55), mats["iron"], col, vertices=20, parent=root, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard(f"{name}_Sign", sign_text, 2.1, (0.0, -0.78, 1.95), mats["white"], mats["ink"], accent_mat, col, parent=root, text_size=0.25)
    return root


def build_security_gate(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Security_Gate as a brick-and-iron mechanical portal with sliding doors and 403 barrier."""
    root = create_box("Security_Gate", (3.8, 0.65, 0.2), (0.0, 3.2, 0.14), mats["curb"], col, bevel=0.03)
    create_box("Security_Gate_Pillar_L", (0.42, 0.56, 2.45), (-1.7, 0.0, 1.3), mats["brick"], col, bevel=0.03, parent=root)
    create_box("Security_Gate_Pillar_R", (0.42, 0.56, 2.45), (1.7, 0.0, 1.3), mats["brick"], col, bevel=0.03, parent=root)
    create_box("Security_Gate_Header", (3.9, 0.62, 0.36), (0.0, 0.0, 2.58), mats["roof"], col, bevel=0.04, parent=root)
    create_awning("Security_Gate_Awning", 3.3, 0.55, (0.0, -0.45, 2.38), mats["purple"], mats["white"], col, parent=root, stripes=7)

    door_l = create_box("Security_Gate_Door_L", (1.45, 0.14, 2.05), (-0.74, 0.0, 1.15), mats["glass"], col, bevel=0.015, parent=root)
    create_box("Door_L_Frame", (1.48, 0.18, 0.14), (0.0, 0.0, 0.9), mats["iron"], col, bevel=0.01, parent=door_l)
    door_r = create_box("Security_Gate_Door_R", (1.45, 0.14, 2.05), (0.74, 0.0, 1.15), mats["glass"], col, bevel=0.015, parent=root)
    create_box("Door_R_Frame", (1.48, 0.18, 0.14), (0.0, 0.0, 0.9), mats["iron"], col, bevel=0.01, parent=door_r)

    barrier_403 = create_box("HTTP_403_Barrier", (2.9, 0.12, 1.65), (0.0, -0.25, 1.18), mats["coral"], col, bevel=0.02, parent=root)
    create_text_mesh("HTTP_403_Text", "403 FORBIDDEN", 0.32, (0.0, -0.1, 0.0), mats["white"], col, parent=barrier_403, rotation=(math.radians(90.0), 0.0, 0.0))
    barrier_403.scale = (0.001, 0.001, 0.001)

    create_signboard("Security_Gate_Sign", "ACCESS GATE", 2.3, (0.0, -0.35, 3.05), mats["white"], mats["ink"], mats["purple"], col, parent=root, text_size=0.28)
    return {"root": root, "door_l": door_l, "door_r": door_r, "barrier_403": barrier_403}


def build_database_server(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Database_Server as a domed Bank Vault with copper piping & safe-deposit drawers 101 / 102."""
    root = create_cylinder("Database_Server", 1.55, 1.55, 2.5, (0.0, 6.6, 1.48), mats["aluminum"], col, vertices=16, bevel=0.04)
    create_sphere("Database_Dome", 1.52, (0.0, 0.0, 1.25), mats["roof"], col, parent=root, scale=(1.0, 1.0, 0.45))
    for i, z_off in enumerate((-0.7, 0.0, 0.7)):
        create_ring(f"Database_BrassRing_{i}", 1.6, 0.05, (0.0, 0.0, z_off), mats["brass"], col, segments=28, parent=root)
    create_copper_manifold("DB_CopperLine", [(-1.62, -0.4, 0.7), (-1.75, -0.4, 0.7), (-1.75, -0.4, -0.7)], 0.05, mats["copper"], mats["brass"], col, parent=root)

    # Vault 101 (Alice - Sky Blue safe drawer)
    vault_101 = create_box("Vault_101_Alice", (0.85, 0.62, 1.05), (-2.1, -0.5, -0.65), mats["plaster"], col, bevel=0.03, parent=root)
    create_box("Vault_101_Door", (0.64, 0.08, 0.78), (0.0, -0.32, 0.0), mats["sky_blue"], col, bevel=0.02, parent=vault_101)
    create_cylinder("Vault_101_Wheel", 0.16, 0.16, 0.08, (0.0, -0.38, 0.0), mats["brass"], col, vertices=12, parent=vault_101, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("Vault_101_Sign", "ID 101", 0.95, (0.0, -0.28, 0.8), mats["white"], mats["ink"], mats["sky_blue"], col, parent=vault_101, text_size=0.2)

    # Vault 102 (Bob - Mint Green safe drawer)
    vault_102 = create_box("Vault_102_Bob", (0.85, 0.62, 1.05), (2.1, -0.5, -0.65), mats["plaster"], col, bevel=0.03, parent=root)
    create_box("Vault_102_Door", (0.64, 0.08, 0.78), (0.0, -0.32, 0.0), mats["mint"], col, bevel=0.02, parent=vault_102)
    create_cylinder("Vault_102_Wheel", 0.16, 0.16, 0.08, (0.0, -0.38, 0.0), mats["brass"], col, vertices=12, parent=vault_102, rotation=(math.radians(90), 0.0, 0.0))
    create_signboard("Vault_102_Sign", "ID 102", 0.95, (0.0, -0.28, 0.8), mats["white"], mats["ink"], mats["mint"], col, parent=vault_102, text_size=0.2)

    create_signboard("Database_Server_Sign", "DATABASE VAULT", 2.4, (0.0, -1.55, 1.85), mats["white"], mats["ink"], mats["royal_blue"], col, parent=root, text_size=0.28)
    return {"root": root, "vault_101": vault_101, "vault_102": vault_102}


def build_dynamic_packets_and_indicators(
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    authn_server: bpy.types.Object,
    authz_server: bpy.types.Object,
    attacker: bpy.types.Object,
    bob: bpy.types.Object,
) -> Dict[str, bpy.types.Object]:
    packet = create_cylinder("Data_Packet", 0.3, 0.3, 0.52, (-5.5, -5.8, 1.25), mats["sky_blue"], col, vertices=12, bevel=0.04)
    create_ring("Data_Packet_Halo", 0.44, 0.03, (0.0, 0.0, 0.0), mats["white"], col, segments=20, parent=packet)

    badge_101 = create_box("Badge_101", (1.75, 0.08, 0.48), (0.0, 0.0, 0.72), mats["white"], col, bevel=0.015, parent=packet)
    create_text_mesh("Badge_101_Text", "/users/101", 0.25, (0.0, -0.06, 0.0), mats["ink"], col, parent=badge_101, rotation=(math.radians(90.0), 0.0, 0.0))

    badge_102 = create_box("Badge_102", (1.75, 0.08, 0.48), (0.0, 0.0, 0.72), mats["coral"], col, bevel=0.015, parent=packet)
    create_text_mesh("Badge_102_Text", "/users/102", 0.25, (0.0, -0.06, 0.0), mats["white"], col, parent=badge_102, rotation=(math.radians(90.0), 0.0, 0.0))
    badge_102.scale = (0.001, 0.001, 0.001)

    exposed_payload = create_box("Exposed_Payload_Core", (0.38, 0.38, 0.38), (0.0, 0.0, -0.52), mats["coral"], col, bevel=0.05, parent=packet)
    exposed_payload.scale = (0.001, 0.001, 0.001)

    authn_ring = create_ring("AuthN_Ring", 1.35, 0.055, (0.0, 0.0, 0.35), mats["sky_blue"], col, segments=28, parent=authn_server)
    authn_ring.scale = (0.65, 0.65, 0.65)

    authz_ring = create_ring("AuthZ_Ring", 1.35, 0.055, (0.0, 0.0, 0.35), mats["purple"], col, segments=28, parent=authz_server)
    authz_ring.scale = (0.65, 0.65, 0.65)

    authz_shield = create_cylinder("AuthZ_Shield", 1.15, 1.15, 0.24, (0.0, -1.05, 0.1), mats["emerald"], col, vertices=6, parent=authz_server, rotation=(math.radians(90), 0.0, 0.0))
    authz_shield.scale = (0.001, 0.001, 0.001)

    warning_beacon = create_cylinder("Warning_Beacon", 0.36, 0.36, 0.75, (0.0, 0.0, 3.2), mats["coral"], col, vertices=6, parent=attacker)
    create_text_mesh("Warning_Beacon_Text", "DATA LEAK", 0.3, (0.0, -0.45, 0.68), mats["coral"], col, parent=warning_beacon)
    warning_beacon.scale = (0.001, 0.001, 0.001)

    bob_alert = create_ring("Bob_Alert_Ring", 1.55, 0.06, (0.0, 0.0, 0.2), mats["coral"], col, segments=28, parent=bob)
    bob_alert.scale = (0.001, 0.001, 0.001)

    return {
        "packet": packet, "badge_101": badge_101, "badge_102": badge_102,
        "exposed_payload": exposed_payload, "authn_ring": authn_ring,
        "authz_ring": authz_ring, "authz_shield": authz_shield,
        "warning_beacon": warning_beacon, "bob_alert": bob_alert,
    }


def setup_lighting_and_world(col: bpy.types.Collection) -> bpy.types.Object:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_Diorama_World")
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
    key_obj.location = (-9.0, -9.5, 13.0)
    key_obj.rotation_euler = (math.radians(42.0), 0.0, math.radians(-38.0))

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 33.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    link_to_collection(cam_obj, col)
    cam_obj.location = (0.0, -18.5, 11.4)
    cam_obj.rotation_euler = (Vector((0.0, 0.2, 1.1)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980
    return cam_obj


# ---------------------------------------------------------------------------
# Keyframe & NLA Track Helpers
# ---------------------------------------------------------------------------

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

    def _ensure_object_action(self, obj: bpy.types.Object) -> None:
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
        self._ensure_object_action(obj)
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


def reset_dynamic_baseline(rec: ClipRecorder, actors: Dict[str, bpy.types.Object], frame_offset: int = 0) -> None:
    tiny = (0.001, 0.001, 0.001)
    one = (1.0, 1.0, 1.0)
    rec.key(actors["door_l"], frame_offset, location=(-0.74, 0.0, 1.15))
    rec.key(actors["door_r"], frame_offset, location=(0.74, 0.0, 1.15))
    rec.key(actors["barrier_403"], frame_offset, scale=tiny)
    rec.key(actors["badge_101"], frame_offset, scale=one)
    rec.key(actors["badge_102"], frame_offset, scale=tiny)
    rec.key(actors["exposed_payload"], frame_offset, scale=tiny)
    rec.key(actors["authn_ring"], frame_offset, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authz_ring"], frame_offset, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authz_shield"], frame_offset, scale=tiny, rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["warning_beacon"], frame_offset, scale=tiny, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["bob_alert"], frame_offset, scale=tiny)
    rec.key(actors["vault_101"], frame_offset, location=(-2.1, -0.5, -0.65))
    rec.key(actors["vault_102"], frame_offset, location=(2.1, -0.5, -0.65))


def animate_normal_authorized_access(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Normal_Authorized_Access", 1, 180)
    reset_dynamic_baseline(rec, actors, 0)
    p = actors["packet"]
    rec.key(p, 0, location=(-5.5, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 18, location=(-3.2, -3.2, 1.25), scale=(1.0, 1.0, 1.0))
    rec.key(p, 35, location=(0.0, -0.9, 1.3))
    rec.key(p, 52, location=(-4.2, -0.4, 1.3))
    rec.key(actors["authn_ring"], 42, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authn_ring"], 62, scale=(1.15, 1.15, 1.15), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["authn_ring"], 76, scale=(0.75, 0.75, 0.75), rotation=(0.0, 0.0, math.tau))
    rec.key(p, 74, location=(0.0, 0.0, 1.3))
    rec.key(p, 92, location=(4.2, -0.4, 1.3))
    rec.key(actors["authz_ring"], 82, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authz_ring"], 100, scale=(1.15, 1.15, 1.15), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["authz_ring"], 114, scale=(0.75, 0.75, 0.75), rotation=(0.0, 0.0, math.tau))
    rec.key(actors["door_l"], 98, location=(-0.74, 0.0, 1.15))
    rec.key(actors["door_r"], 98, location=(0.74, 0.0, 1.15))
    rec.key(actors["door_l"], 114, location=(-1.92, 0.0, 1.15))
    rec.key(actors["door_r"], 114, location=(1.92, 0.0, 1.15))
    rec.key(p, 110, location=(0.0, 2.2, 1.3))
    rec.key(p, 128, location=(-2.1, 5.2, 1.3))
    rec.key(actors["vault_101"], 120, location=(-2.1, -0.5, -0.65))
    rec.key(actors["vault_101"], 134, location=(-2.1, -1.0, -0.25))
    rec.key(actors["vault_101"], 150, location=(-2.1, -0.5, -0.65))
    rec.key(p, 150, location=(0.0, 0.0, 1.3))
    rec.key(p, 174, location=(-5.5, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(actors["door_l"], 158, location=(-1.92, 0.0, 1.15))
    rec.key(actors["door_r"], 158, location=(1.92, 0.0, 1.15))
    rec.key(actors["door_l"], 179, location=(-0.74, 0.0, 1.15))
    rec.key(actors["door_r"], 179, location=(0.74, 0.0, 1.15))
    rec.finalize()


def animate_unauthorized_access_attempt(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Unauthorized_Access_Attempt", 201, 380)
    reset_dynamic_baseline(rec, actors, 0)
    p = actors["packet"]
    rec.key(p, 0, location=(5.5, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 24, location=(3.2, -3.2, 1.25), scale=(1.05, 1.05, 1.05))
    rec.key(actors["badge_101"], 34, scale=(1.0, 1.0, 1.0))
    rec.key(actors["badge_101"], 44, scale=(0.001, 0.001, 0.001))
    rec.key(actors["badge_102"], 36, scale=(0.001, 0.001, 0.001))
    rec.key(actors["badge_102"], 48, scale=(1.15, 1.15, 1.15))
    rec.key(actors["badge_102"], 60, scale=(1.0, 1.0, 1.0))
    rec.key(p, 52, location=(0.0, -0.9, 1.3))
    rec.key(p, 74, location=(-4.2, -0.4, 1.3))
    rec.key(actors["authn_ring"], 68, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authn_ring"], 86, scale=(1.1, 1.1, 1.1), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["authn_ring"], 100, scale=(0.7, 0.7, 0.7), rotation=(0.0, 0.0, math.tau))
    rec.key(p, 102, location=(0.0, 0.0, 1.3))
    rec.key(p, 122, location=(4.2, -0.4, 1.3))
    rec.key(actors["authz_ring"], 115, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authz_ring"], 128, scale=(0.85, 0.85, 0.85), rotation=(0.25, -0.2, 0.4))
    rec.key(actors["authz_ring"], 140, scale=(0.55, 0.55, 0.55), rotation=(-0.2, 0.25, -0.4))
    rec.key(actors["door_l"], 136, location=(-0.74, 0.0, 1.15))
    rec.key(actors["door_r"], 136, location=(0.74, 0.0, 1.15))
    rec.key(actors["door_l"], 156, location=(-1.92, 0.0, 1.15))
    rec.key(actors["door_r"], 156, location=(1.92, 0.0, 1.15))
    rec.key(p, 152, location=(0.0, 2.5, 1.3))
    rec.key(p, 179, location=(0.9, 4.6, 1.3))
    rec.finalize()


def animate_data_exposure(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Data_Exposure", 401, 580)
    reset_dynamic_baseline(rec, actors, 0)
    rec.key(actors["badge_101"], 0, scale=(0.001, 0.001, 0.001))
    rec.key(actors["badge_102"], 0, scale=(1.0, 1.0, 1.0))
    rec.key(actors["door_l"], 0, location=(-1.92, 0.0, 1.15))
    rec.key(actors["door_r"], 0, location=(1.92, 0.0, 1.15))
    p = actors["packet"]
    rec.key(p, 0, location=(0.9, 4.6, 1.3))
    rec.key(p, 28, location=(2.1, 5.2, 1.3))
    rec.key(actors["vault_102"], 22, location=(2.1, -0.5, -0.65))
    rec.key(actors["vault_102"], 42, location=(2.1, -1.05, -0.2))
    rec.key(actors["exposed_payload"], 32, scale=(0.001, 0.001, 0.001))
    rec.key(actors["exposed_payload"], 48, scale=(1.2, 1.2, 1.2))
    rec.key(p, 65, location=(0.0, 2.8, 1.3))
    rec.key(p, 92, location=(0.0, -0.5, 1.3))
    rec.key(p, 118, location=(3.2, -3.2, 1.3))
    rec.key(p, 142, location=(5.5, -5.5, 1.25))
    rec.key(actors["warning_beacon"], 125, scale=(0.001, 0.001, 0.001), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["warning_beacon"], 145, scale=(1.2, 1.2, 1.2), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["warning_beacon"], 179, scale=(1.1, 1.1, 1.1), rotation=(0.0, 0.0, math.tau))
    rec.key(actors["bob_alert"], 128, scale=(0.001, 0.001, 0.001))
    rec.key(actors["bob_alert"], 150, scale=(1.2, 1.2, 1.2))
    rec.key(actors["bob_alert"], 179, scale=(1.0, 1.0, 1.0))
    rec.finalize()


def animate_access_control_fix(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Access_Control_Fix", 601, 780)
    reset_dynamic_baseline(rec, actors, 0)
    rec.key(actors["badge_101"], 0, scale=(0.001, 0.001, 0.001))
    rec.key(actors["badge_102"], 0, scale=(1.0, 1.0, 1.0))
    rec.key(actors["authz_shield"], 0, scale=(0.001, 0.001, 0.001), rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["authz_shield"], 32, scale=(1.1, 1.1, 1.1), rotation=(math.radians(90), 0.0, math.pi))
    rec.key(actors["authz_shield"], 45, scale=(1.0, 1.0, 1.0), rotation=(math.radians(90), 0.0, math.tau))
    p = actors["packet"]
    rec.key(p, 25, location=(5.5, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 52, location=(3.2, -3.2, 1.25))
    rec.key(p, 72, location=(0.0, -0.9, 1.3))
    rec.key(p, 92, location=(-4.2, -0.4, 1.3))
    rec.key(actors["authn_ring"], 84, scale=(0.65, 0.65, 0.65))
    rec.key(actors["authn_ring"], 100, scale=(1.05, 1.05, 1.05))
    rec.key(actors["authn_ring"], 112, scale=(0.7, 0.7, 0.7))
    rec.key(p, 116, location=(4.2, -0.4, 1.3))
    rec.key(actors["authz_shield"], 114, scale=(1.0, 1.0, 1.0))
    rec.key(actors["authz_shield"], 126, scale=(1.35, 1.35, 1.35))
    rec.key(actors["authz_shield"], 140, scale=(1.05, 1.05, 1.05))
    rec.key(p, 134, location=(0.0, 2.3, 1.3))
    rec.key(actors["barrier_403"], 122, scale=(0.001, 0.001, 0.001))
    rec.key(actors["barrier_403"], 136, scale=(1.1, 1.1, 1.1))
    rec.key(actors["barrier_403"], 150, scale=(1.0, 1.0, 1.0))
    rec.key(p, 152, location=(0.0, -0.5, 1.3), scale=(0.8, 0.8, 0.8))
    rec.key(p, 179, location=(5.5, -5.5, 1.25), scale=(0.65, 0.65, 0.65))
    rec.finalize()


def animate_secure_access(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Secure_Access", 801, 980)
    reset_dynamic_baseline(rec, actors, 0)
    rec.key(actors["authz_shield"], 0, scale=(1.0, 1.0, 1.0), rotation=(math.radians(90), 0.0, 0.0))
    rec.key(actors["authz_shield"], 179, scale=(1.0, 1.0, 1.0), rotation=(math.radians(90), 0.0, math.tau))
    p = actors["packet"]
    rec.key(p, 0, location=(-5.5, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(p, 24, location=(-3.2, -3.2, 1.25), scale=(1.0, 1.0, 1.0))
    rec.key(p, 44, location=(0.0, -0.9, 1.3))
    rec.key(p, 66, location=(-4.2, -0.4, 1.3))
    rec.key(actors["authn_ring"], 58, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authn_ring"], 74, scale=(1.1, 1.1, 1.1), rotation=(0.0, 0.0, math.pi))
    rec.key(p, 92, location=(4.2, -0.4, 1.3))
    rec.key(actors["authz_ring"], 82, scale=(0.65, 0.65, 0.65), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["authz_ring"], 102, scale=(1.15, 1.15, 1.15), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["door_l"], 100, location=(-0.74, 0.0, 1.15))
    rec.key(actors["door_r"], 100, location=(0.74, 0.0, 1.15))
    rec.key(actors["door_l"], 118, location=(-1.92, 0.0, 1.15))
    rec.key(actors["door_r"], 118, location=(1.92, 0.0, 1.15))
    rec.key(p, 114, location=(0.0, 2.4, 1.3))
    rec.key(p, 132, location=(-2.1, 5.2, 1.3))
    rec.key(actors["vault_101"], 124, location=(-2.1, -0.5, -0.65))
    rec.key(actors["vault_101"], 138, location=(-2.1, -1.0, -0.25))
    rec.key(actors["vault_101"], 154, location=(-2.1, -0.5, -0.65))
    rec.key(p, 152, location=(0.0, 0.0, 1.3))
    rec.key(p, 176, location=(-5.5, -5.5, 1.25), scale=(0.9, 0.9, 0.9))
    rec.key(actors["door_l"], 158, location=(-1.92, 0.0, 1.15))
    rec.key(actors["door_r"], 158, location=(1.92, 0.0, 1.15))
    rec.key(actors["door_l"], 179, location=(-0.74, 0.0, 1.15))
    rec.key(actors["door_r"], 179, location=(0.74, 0.0, 1.15))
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
    col_clients = get_or_create_collection("02_User_Kiosks")
    col_sec = get_or_create_collection("03_Security_Perimeter")
    col_srv = get_or_create_collection("04_Engine_And_Vaults")
    col_dyn = get_or_create_collection("05_Packets_And_Signals")
    col_studio = get_or_create_collection("06_Camera_And_Lighting")

    mats = build_materials()
    build_diorama_stage(mats, col_env)

    build_kiosk_station("User_Alice", (-5.5, -6.8, 0.0), mats["sky_blue"], mats["plaster"], mats, col_clients, "ALICE · 101")
    bob = build_kiosk_station("User_Bob", (0.0, -6.8, 0.0), mats["mint"], mats["plaster"], mats, col_clients, "BOB · 102")
    attacker = build_kiosk_station("Attacker", (5.5, -6.8, 0.0), mats["orange"], mats["brick"], mats, col_clients, "ATTACKER", is_attacker=True)

    build_firewall(mats, col_sec)
    gate_parts = build_security_gate(mats, col_sec)
    build_web_hall(mats, col_srv)
    authn_server = build_mechanical_engine_tower("Authentication_Server", (-4.2, 0.5, 0.0), mats["sky_blue"], mats, col_srv, "AUTHN ENGINE")
    authz_server = build_mechanical_engine_tower("Authorization_Server", (4.2, 0.5, 0.0), mats["purple"], mats, col_srv, "AUTHZ ENGINE")
    db_parts = build_database_server(mats, col_srv)
    dyn_parts = build_dynamic_packets_and_indicators(mats, col_dyn, authn_server, authz_server, attacker, bob)

    setup_lighting_and_world(col_studio)

    actors = {"attacker": attacker, "bob": bob, **gate_parts, **db_parts, **dyn_parts}
    animate_normal_authorized_access(actors)
    animate_unauthorized_access_attempt(actors)
    animate_data_exposure(actors)
    animate_access_control_fix(actors)
    animate_secure_access(actors)
    add_timeline_markers()
    bpy.context.scene.frame_set(1)

    root = get_project_root()
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    blend_path = root / "blender" / "projects" / "broken_access_control.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OWASP-3D] Saved Diorama project: {blend_path}")
    return blend_path


def parse_cli_args() -> Optional[str]:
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
    glb_out = parse_cli_args()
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
