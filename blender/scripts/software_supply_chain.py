"""
OWASP 3D Vulnerability Explorer — Module A03:2025 (Software Supply Chain Failures)
Procedural Blender Diorama & Mechanical-Precision Scene, PBR Materials, Lighting,
Timeline Markers, and Multi-Clip NLA Animation Generator (Blender 4.x and 5.3+).

Creates an independent CI/CD & Package Supply Chain 3D diorama with:
  - Developer_Workstation
  - Source_Repository
  - Package_Registry
  - Trusted_Dependency
  - Compromised_Dependency
  - Build_Server
  - CI_CD_Pipeline
  - Application_Server
  - Security_Verification_System
  - Malicious_Payload

Exports 5 independent NLA animation clips:
  1. Normal_Dependency_Installation
  2. Package_Compromise
  3. Malicious_Dependency_Installation
  4. Malicious_Code_Execution
  5. Supply_Chain_Defense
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
    ("Normal_Dependency_Installation", 1, 180, "Trusted dependency installed, built, and deployed cleanly"),
    ("Package_Compromise", 201, 380, "Adversary injects malicious payload into upstream package registry"),
    ("Malicious_Dependency_Installation", 401, 580, "Unverified build pipeline pulls compromised dependency"),
    ("Malicious_Code_Execution", 601, 780, "Poisoned artifact deploys and executes simulated payload in app server"),
    ("Supply_Chain_Defense", 801, 980, "SBOM, signature, and provenance checks reject compromised package"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Developer_Selects_Package"),
    (45, "01_Registry_Delivers_Trusted"),
    (95, "01_Pipeline_Builds_Artifact"),
    (145, "01_Deployed_To_AppServer"),
    (201, "02_Upstream_Account_Target"),
    (255, "02_Malicious_Code_Injected"),
    (320, "02_Compromised_Pkg_Published"),
    (401, "03_Dev_Build_Triggered"),
    (455, "03_Pipeline_Pulls_Poisoned"),
    (520, "03_Build_Bundles_Payload"),
    (601, "04_Artifact_Deployed"),
    (660, "04_Payload_Executes_Runtime"),
    (725, "04_Simulated_Exfil_Alert"),
    (801, "05_Security_Checks_Enabled"),
    (855, "05_Signature_SBOM_Mismatch"),
    (905, "05_Compromised_Rejected"),
    (945, "05_Trusted_Pkg_Verified"),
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
        "stone_base": create_pbr_material("SSC_StoneBase", PALETTE["stone_base"], roughness=0.78),
        "paving": create_pbr_material("SSC_Paving", PALETTE["paving_warm"], roughness=0.72),
        "curb": create_pbr_material("SSC_Curb", PALETTE["curb_stone"], roughness=0.65),
        "plaster": create_pbr_material("SSC_Plaster", PALETTE["plaster_cream"], roughness=0.68),
        "brick": create_pbr_material("SSC_Brick", PALETTE["brick_warm"], roughness=0.76),
        "roof": create_pbr_material("SSC_RoofSlate", PALETTE["roof_slate"], metallic=0.15, roughness=0.45),
        "aluminum": create_pbr_material("SSC_Aluminum", PALETTE["aluminum"], metallic=0.82, roughness=0.28),
        "iron": create_pbr_material("SSC_DarkIron", PALETTE["dark_iron"], metallic=0.65, roughness=0.38),
        "copper": create_pbr_material("SSC_Copper", PALETTE["copper"], metallic=0.90, roughness=0.22),
        "brass": create_pbr_material("SSC_Brass", PALETTE["brass"], metallic=0.88, roughness=0.24),
        "wood": create_pbr_material("SSC_Wood", PALETTE["wood_warm"], roughness=0.70),
        "foliage": create_pbr_material("SSC_Foliage", PALETTE["foliage"], roughness=0.75),
        "foliage_lt": create_pbr_material("SSC_FoliageLt", PALETTE["foliage_light"], roughness=0.70),
        "skin": create_pbr_material("SSC_Skin", PALETTE["skin_warm"], roughness=0.52),
        "glass": create_pbr_material(
            "SSC_Glass", PALETTE["glass"], roughness=0.08, alpha=0.45, transmission=0.62,
            emission_color=PALETTE["sky_blue"], emission_strength=0.12
        ),
        "ice": create_pbr_material("SSC_SkyBlue", PALETTE["sky_blue"], roughness=0.30, emission_color=PALETTE["sky_blue"], emission_strength=0.08),
        "royal_blue": create_pbr_material("SSC_RoyalBlue", PALETTE["royal_blue"], roughness=0.30, emission_color=PALETTE["royal_blue"], emission_strength=0.08),
        "mint": create_pbr_material("SSC_Mint", PALETTE["mint"], roughness=0.32, emission_color=PALETTE["mint"], emission_strength=0.08),
        "emerald": create_pbr_material("SSC_Emerald", PALETTE["emerald"], roughness=0.28, emission_color=PALETTE["emerald"], emission_strength=0.08),
        "amber": create_pbr_material("SSC_Yellow", PALETTE["yellow"], roughness=0.30, emission_color=PALETTE["yellow"], emission_strength=0.08),
        "orange": create_pbr_material("SSC_Orange", PALETTE["orange"], roughness=0.30, emission_color=PALETTE["orange"], emission_strength=0.08),
        "crimson": create_pbr_material("SSC_Coral", PALETTE["coral"], roughness=0.26, emission_color=PALETTE["coral"], emission_strength=0.08),
        "purple": create_pbr_material("SSC_Purple", PALETTE["purple"], roughness=0.30, emission_color=PALETTE["purple"], emission_strength=0.08),
        "white": create_pbr_material("SSC_White", PALETTE["white"], roughness=0.30, emission_color=PALETTE["white"], emission_strength=0.0),
        "label_ink": create_pbr_material("SSC_Ink", PALETTE["ink_navy"], roughness=0.35),
        "screen_dev": create_pbr_material("SSC_ScreenDev", PALETTE["cyan"], roughness=0.18, emission_color=PALETTE["cyan"], emission_strength=0.08),
        "screen_prod": create_pbr_material("SSC_ScreenProd", PALETTE["emerald"], roughness=0.18, emission_color=PALETTE["emerald"], emission_strength=0.08),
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
    hat_mat: bpy.types.Material,
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    parent: bpy.types.Object,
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
    create_sphere(f"{name}_Bulb", 0.16, (location[0], location[1], 2.52), mats["amber"], col)


# ---------------------------------------------------------------------------
# Unique Supply-Chain Diorama & Mechanical Architecture Builders
# ---------------------------------------------------------------------------

def build_environment(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Create the circular diorama plaza, curbs, cobblestone walkways, trees, and lamps."""
    create_cylinder("Stage_Floor", 12.6, 0.9, (0.0, 0.0, -0.45), mats["stone_base"], col, vertices=64, bevel=0.06, radius2=12.2)
    create_cylinder("Stage_Plaza", 11.9, 0.14, (0.0, 0.0, 0.03), mats["paving"], col, vertices=64, bevel=0.02)
    create_ring("Stage_Curb_Rim", 11.95, 0.14, (0.0, 0.0, 0.08), mats["curb"], col, segments=64)

    create_box("Zone_Dev_Platform", (4.6, 9.5, 0.16), (-6.8, -2.0, 0.08), mats["curb"], col, bevel=0.03)
    create_box("Zone_Registry_Platform", (9.2, 4.0, 0.18), (0.0, 5.4, 0.09), mats["curb"], col, bevel=0.03)
    create_box("Zone_Prod_Platform", (4.6, 4.6, 0.18), (6.8, -5.0, 0.09), mats["curb"], col, bevel=0.03)

    create_tree("Tree_West", (-9.6, -2.5, 0.0), mats, col)
    create_tree("Tree_North", (-7.6, 5.8, 0.0), mats, col)
    create_tree("Tree_East", (9.6, 1.8, 0.0), mats, col)
    for idx, pos in enumerate([(-4.2, -7.8, 0.0), (4.2, -7.8, 0.0), (-5.4, 3.6, 0.0), (5.4, 3.6, 0.0)]):
        create_streetlamp(f"Lamp_{idx}", pos, mats, col)


def build_developer_workstation(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    """Build Developer_Workstation as a cozy studio kiosk + dual monitors + developer character."""
    root = create_box("Developer_Workstation", (2.7, 1.7, 0.16), (-6.8, -5.2, 0.2), mats["curb"], col, bevel=0.03)
    create_box("Dev_CabinWall", (2.5, 0.55, 2.2), (0.0, 0.62, 1.15), mats["plaster"], col, bevel=0.03, parent=root)
    create_cylinder("Dev_CabinRoof", 1.65, 0.72, (0.0, 0.62, 2.58), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)), radius2=1.1)
    create_recessed_window("Dev_Win", (0.0, 0.34, 1.55), mats, col, root, width=0.85, height=0.72)
    create_awning("Dev_Awning", 2.4, 0.72, (0.0, 0.05, 2.15), mats["ice"], mats["white"], col, parent=root, stripes=5)

    create_box("Developer_Pedestal", (1.9, 0.85, 0.72), (0.0, 0.0, 0.42), mats["wood"], col, bevel=0.025, parent=root)
    create_box("Developer_Desk", (2.35, 1.15, 0.08), (0.0, 0.0, 0.80), mats["plaster"], col, bevel=0.02, parent=root)
    create_box("Developer_Monitor_L", (0.95, 0.07, 0.65), (-0.52, 0.25, 1.24), mats["iron"], col, bevel=0.015, parent=root, rotation=(0.0, 0.0, math.radians(-10)))
    create_box("Developer_Screen_L", (0.86, 0.03, 0.56), (-0.52, 0.21, 1.24), mats["screen_dev"], col, bevel=0.005, parent=root, rotation=(0.0, 0.0, math.radians(-10)))
    create_box("Developer_Monitor_R", (0.95, 0.07, 0.65), (0.52, 0.25, 1.24), mats["iron"], col, bevel=0.015, parent=root, rotation=(0.0, 0.0, math.radians(10)))
    create_box("Developer_Screen_R", (0.86, 0.03, 0.56), (0.52, 0.21, 1.24), mats["screen_dev"], col, bevel=0.005, parent=root, rotation=(0.0, 0.0, math.radians(10)))
    create_cylinder("Dev_CoffeeMug", 0.06, 0.11, (0.75, -0.25, 0.89), mats["ice"], col, vertices=12, parent=root)

    create_stylized_character("Developer", (0.0, -0.48, 0.58), mats["ice"], mats["royal_blue"], mats, col, root)
    create_signboard("Developer_Workstation_Label", "DEVELOPER", 2.0, (0.0, -0.2, 2.8), mats["white"], mats["label_ink"], mats["ice"], col, parent=root, text_size=0.26)
    return root


def build_source_repository(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Source_Repository as a brick Git Archive House with branch readout & Commit_Pulse_Ring."""
    root = create_box("Source_Repository", (2.0, 1.55, 2.4), (-6.8, 0.5, 1.36), mats["brick"], col, bevel=0.04)
    create_box("Source_Repo_Base", (2.2, 1.75, 0.24), (0.0, 0.0, -1.08), mats["curb"], col, bevel=0.03, parent=root)
    create_cylinder("Source_Repo_Roof", 1.75, 0.78, (0.0, 0.0, 1.55), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)), radius2=1.15)
    create_box("Git_Recessed_Display", (1.45, 0.12, 1.55), (0.0, -0.76, -0.05), mats["iron"], col, bevel=0.02, parent=root)
    create_box("Git_Branch_Main", (0.11, 0.06, 1.25), (-0.32, -0.82, -0.05), mats["ice"], col, bevel=0.008, parent=root)
    create_box("Git_Branch_Feat", (0.11, 0.06, 0.85), (0.32, -0.82, 0.12), mats["emerald"], col, bevel=0.008, parent=root)
    create_copper_manifold("Git_Pipe", [(1.02, -0.2, 0.7), (1.18, -0.2, 0.7), (1.18, -0.2, -0.7)], 0.05, mats["copper"], mats["brass"], col, parent=root)

    commit_ring = create_ring("Commit_Pulse_Ring", 1.25, 0.04, (0.0, 0.0, 0.2), mats["ice"], col, segments=24, parent=root)
    commit_ring.scale = (0.7, 0.7, 0.7)
    create_signboard("Source_Repository_Label", "GIT REPO", 1.85, (0.0, -0.78, 2.08), mats["white"], mats["label_ink"], mats["ice"], col, parent=root, text_size=0.25)
    return {"repo_root": root, "commit_ring": commit_ring}


def build_package_registry(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Package_Registry as a Parisian storefront package emporium with striped awning & shelves."""
    root = create_box("Package_Registry", (3.5, 1.85, 2.8), (-1.5, 5.4, 1.56), mats["plaster"], col, bevel=0.04)
    create_box("Registry_BaseTrim", (3.72, 2.05, 0.26), (0.0, 0.0, -1.28), mats["brick"], col, bevel=0.03, parent=root)
    create_cylinder("Registry_Mansard", 2.7, 0.9, (0.0, 0.0, 1.82), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)), radius2=1.95)
    create_box("Registry_Window", (2.8, 0.12, 1.55), (0.0, -0.9, -0.15), mats["glass"], col, bevel=0.015, parent=root)
    for sx in (-0.85, 0.0, 0.85):
        create_box(f"Registry_ShelfCrate_T_{sx}", (0.52, 0.36, 0.38), (sx, -0.55, 0.25), mats["ice"], col, bevel=0.02, parent=root)
        create_box(f"Registry_ShelfCrate_B_{sx}", (0.52, 0.36, 0.38), (sx, -0.55, -0.45), mats["amber"], col, bevel=0.02, parent=root)
    create_awning("Registry_Awning", 3.3, 0.72, (0.0, -1.12, 0.85), mats["amber"], mats["white"], col, parent=root, stripes=7)

    alert_ring = create_ring("Registry_Alert_Ring", 2.1, 0.05, (0.0, 0.0, 0.2), mats["crimson"], col, segments=28, parent=root)
    alert_ring.scale = (0.001, 0.001, 0.001)
    create_signboard("Package_Registry_Label", "PACKAGE REGISTRY", 2.95, (0.0, -0.95, 2.42), mats["white"], mats["label_ink"], mats["amber"], col, parent=root, text_size=0.25)
    return {"registry_root": root, "registry_alert": alert_ring}


def build_cicd_pipeline(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    """Build CI_CD_Pipeline as a precision steel conveyor truss bridge with rollers & copper conduits."""
    root = create_box("CI_CD_Pipeline", (9.2, 1.45, 0.22), (0.2, -0.6, 0.52), mats["iron"], col, bevel=0.03)
    create_box("Pipeline_Rail_Front", (9.0, 0.09, 0.16), (0.0, -0.66, 0.17), mats["amber"], col, bevel=0.015, parent=root)
    create_box("Pipeline_Rail_Back", (9.0, 0.09, 0.16), (0.0, 0.66, 0.17), mats["amber"], col, bevel=0.015, parent=root)
    for idx in range(-8, 9, 2):
        create_cylinder(f"Pipeline_Roller_{idx}", 0.075, 1.15, (idx * 0.5, 0.0, 0.11), mats["aluminum"], col, vertices=12, parent=root, rotation=(math.radians(90), 0.0, 0.0))
    for idx, px in enumerate((-3.8, 0.0, 3.8)):
        create_box(f"Pipeline_Pillar_{idx}", (0.38, 1.25, 0.48), (px, 0.0, -0.26), mats["curb"], col, bevel=0.02, parent=root)

    cz = 0.12
    create_conduit("Conduit_Dev_Repo", (-6.8, -4.4, cz), (-6.8, -0.4, cz), mats["copper"], col, radius=0.06)
    create_conduit("Conduit_Repo_Pipeline", (-5.8, 0.5, cz), (-4.4, -0.6, cz), mats["copper"], col, radius=0.06)
    create_conduit("Conduit_Registry_Pipeline", (-1.5, 4.4, cz), (-0.5, 0.2, cz), mats["copper"], col, radius=0.06)
    create_conduit("Conduit_Build_App", (4.8, -1.6, cz), (6.5, -4.2, cz), mats["emerald"], col, radius=0.06)

    create_signboard("CI_CD_Pipeline_Label", "CI/CD PIPELINE", 2.2, (-2.3, -0.78, 0.72), mats["white"], mats["label_ink"], mats["amber"], col, parent=root, text_size=0.22)
    return root


def build_security_verification(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Security_Verification_System as a brick-and-iron SBOM/Signature inspection gantry."""
    root = create_box("Security_Verification_System", (1.65, 2.3, 0.22), (-0.4, -0.6, 0.65), mats["curb"], col, bevel=0.03)
    create_box("SecVerify_Pillar_F", (0.36, 0.36, 2.45), (0.0, -0.95, 1.3), mats["brick"], col, bevel=0.03, parent=root)
    create_box("SecVerify_Pillar_B", (0.36, 0.36, 2.45), (0.0, 0.95, 1.3), mats["brick"], col, bevel=0.03, parent=root)
    create_box("SecVerify_Arch", (0.55, 2.45, 0.36), (0.0, 0.0, 2.58), mats["roof"], col, bevel=0.04, parent=root)
    create_box("SecVerify_PurpleBand", (0.6, 2.5, 0.14), (0.0, 0.0, 2.35), mats["purple"], col, bevel=0.02, parent=root)
    create_copper_manifold("SecVerify_Pipe", [(-0.22, -0.95, 2.1), (-0.36, -0.95, 2.1), (-0.36, -0.95, 0.5)], 0.045, mats["copper"], mats["brass"], col, parent=root)

    scanner_ring = create_ring("Verifier_Scanner_Ring", 0.95, 0.045, (0.0, 0.0, 1.35), mats["emerald"], col, segments=28, parent=root, rotation=(0.0, math.radians(90), 0.0))
    scanner_ring.scale = (0.001, 0.001, 0.001)

    sbom_holo = create_box("SBOM_Sig_Shield", (0.12, 1.55, 1.8), (-0.18, 0.0, 1.35), mats["emerald"], col, bevel=0.01, parent=root)
    create_text_mesh("SBOM_Shield_Text", "SBOM + SIG", 0.26, (-0.1, -0.05, 0.35), mats["white"], col, parent=sbom_holo, rotation=(math.radians(90.0), 0.0, math.radians(-90.0)))
    sbom_holo.scale = (0.001, 0.001, 0.001)

    reject_barrier = create_box("Reject_Untrusted_Barrier", (0.14, 1.65, 1.85), (0.2, 0.0, 1.35), mats["crimson"], col, bevel=0.01, parent=root)
    create_text_mesh("Reject_Text", "BLOCKED", 0.28, (0.1, 0.0, 0.0), mats["white"], col, parent=reject_barrier, rotation=(math.radians(90.0), 0.0, math.radians(-90.0)))
    reject_barrier.scale = (0.001, 0.001, 0.001)

    create_signboard("Security_Verification_Label", "SBOM VERIFY", 2.1, (0.0, -0.35, 3.05), mats["white"], mats["label_ink"], mats["purple"], col, parent=root, text_size=0.25)
    return {
        "sec_root": root,
        "scanner_ring": scanner_ring,
        "sbom_holo": sbom_holo,
        "reject_barrier": reject_barrier,
    }


def build_build_server(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Build_Server as an Image-2-inspired mechanical engine block (cast ribs, copper manifold, fan & sump)."""
    root = create_cylinder("Build_Server", 1.3, 2.5, (5.4, -0.6, 1.48), mats["aluminum"], col, vertices=12, bevel=0.04)
    create_box("Build_ValveCover", (1.95, 1.85, 0.34), (0.0, 0.0, 1.32), mats["iron"], col, bevel=0.04, parent=root)
    create_cylinder("Build_Cap", 0.24, 0.14, (0.0, 0.0, 1.54), mats["brass"], col, vertices=16, parent=root)
    create_box("Build_SumpPan", (2.15, 2.05, 0.26), (0.0, 0.0, -1.18), mats["amber"], col, bevel=0.03, parent=root)
    for idx in range(6):
        ang = (math.pi / 3.0) * idx
        rx = math.cos(ang) * 1.24
        ry = math.sin(ang) * 1.24
        create_box(f"Build_Rib_{idx}", (0.14, 0.14, 1.85), (rx, ry, 0.0), mats["aluminum"], col, bevel=0.015, parent=root)
    for idx, px in enumerate((-0.48, 0.0, 0.48)):
        create_cylinder(f"Build_FreezePlug_{idx}", 0.13, 0.16, (px, -1.24, 0.12), mats["brass"], col, vertices=16, parent=root, rotation=(math.radians(90), 0.0, 0.0))
    create_copper_manifold(
        "Build_CopperRail",
        [(-0.85, -1.3, 0.65), (0.85, -1.3, 0.65), (0.85, -1.3, -0.45), (-0.85, -1.3, -0.45)],
        0.048, mats["copper"], mats["brass"], col, parent=root,
    )
    create_cylinder("Build_Pulley", 0.36, 0.22, (0.0, -1.32, -0.62), mats["iron"], col, vertices=20, parent=root, rotation=(math.radians(90), 0.0, 0.0))

    core_ring = create_ring("Build_Core_Ring", 1.56, 0.055, (0.0, 0.0, 0.35), mats["amber"], col, segments=24, parent=root)
    create_ring("Build_Lower_Ring", 1.56, 0.04, (0.0, 0.0, -0.55), mats["ice"], col, segments=24, parent=root)

    artifact_pod = create_box("Build_Artifact_Pod", (0.56, 0.56, 0.56), (0.0, -1.1, -0.35), mats["emerald"], col, bevel=0.04, parent=root)
    create_box("Artifact_Strap", (0.6, 0.6, 0.1), (0.0, 0.0, 0.0), mats["brass"], col, bevel=0.01, parent=artifact_pod)
    artifact_pod.scale = (0.001, 0.001, 0.001)

    create_signboard("Build_Server_Label", "BUILD SERVER", 2.25, (0.0, -1.25, 2.02), mats["white"], mats["label_ink"], mats["amber"], col, parent=root, text_size=0.25)
    return {"build_root": root, "build_ring": core_ring, "artifact_pod": artifact_pod}


def build_application_server(mats: Dict[str, bpy.types.Material], col: bpy.types.Collection) -> Dict[str, bpy.types.Object]:
    """Build Application_Server as an architectural runtime hall with awning, windows, and copper exhaust."""
    root = create_box("Application_Server", (2.3, 1.7, 2.65), (6.8, -5.0, 1.48), mats["plaster"], col, bevel=0.05)
    create_box("AppServer_Base", (2.5, 1.9, 0.26), (0.0, 0.0, -1.22), mats["brick"], col, bevel=0.03, parent=root)
    create_cylinder("AppServer_Roof", 1.85, 0.78, (0.0, 0.0, 1.68), mats["roof"], col, vertices=4, parent=root, rotation=(0.0, 0.0, math.radians(45)), radius2=1.2)
    create_box("AppServer_Screen", (1.5, 0.07, 1.05), (0.0, -0.86, 0.25), mats["screen_prod"], col, bevel=0.015, parent=root)
    create_awning("AppServer_Awning", 2.05, 0.55, (0.0, -1.02, -0.35), mats["emerald"], mats["white"], col, parent=root, stripes=5)
    create_copper_manifold("App_Pipe", [(1.18, -0.3, 0.8), (1.35, -0.3, 0.8), (1.35, -0.3, -0.8)], 0.05, mats["copper"], mats["brass"], col, parent=root)
    create_cylinder("App_ExhaustFan", 0.34, 0.2, (-1.18, 0.0, 0.35), mats["aluminum"], col, vertices=18, parent=root, rotation=(0.0, math.radians(90), 0.0))

    prod_ring = create_ring("AppServer_Status_Ring", 1.55, 0.045, (0.0, 0.0, 0.0), mats["emerald"], col, segments=28, parent=root)
    create_signboard("Application_Server_Label", "APP SERVER", 2.15, (0.0, -0.85, 2.22), mats["white"], mats["label_ink"], mats["emerald"], col, parent=root, text_size=0.25)
    return {"app_root": root, "prod_ring": prod_ring}


def build_dependencies_and_payload(
    mats: Dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    app_server: bpy.types.Object,
) -> Dict[str, bpy.types.Object]:
    """Build detailed Trusted_Dependency crate, Compromised_Dependency hazard crate, and Malicious_Payload."""
    trusted = create_cylinder("Trusted_Dependency", 0.42, 0.62, (-2.2, 4.4, 1.2), mats["ice"], col, vertices=6, bevel=0.03)
    create_ring("Trusted_Halo", 0.56, 0.028, (0.0, 0.0, 0.0), mats["emerald"], col, segments=18, parent=trusted)
    create_cylinder("Trusted_Seal", 0.2, 0.66, (0.0, 0.0, 0.0), mats["white"], col, vertices=12, parent=trusted)
    create_text_mesh("Trusted_Dependency_Label", "pkg@1.4.2", 0.24, (0.0, -0.45, 0.62), mats["label_ink"], col, parent=trusted)

    compromised = create_cylinder("Compromised_Dependency", 0.44, 0.66, (2.4, 5.4, 1.2), mats["orange"], col, vertices=6, bevel=0.02)
    create_ring("Compromised_Warning_Ring", 0.6, 0.032, (0.0, 0.0, 0.0), mats["crimson"], col, segments=18, parent=compromised)
    create_cylinder("Compromised_Band", 0.47, 0.14, (0.0, 0.0, 0.0), mats["iron"], col, vertices=6, parent=compromised)
    create_text_mesh("Compromised_Dependency_Label", "pkg@1.4.3*", 0.24, (0.0, -0.45, 0.62), mats["label_ink"], col, parent=compromised)

    payload = create_box("Malicious_Payload", (0.48, 0.48, 0.48), (2.4, 5.4, 2.3), mats["crimson"], col, bevel=0.04, rotation=(0.4, 0.4, 0.0))
    create_ring("Malicious_Payload_Wave", 0.78, 0.04, (0.0, 0.0, 0.0), mats["crimson"], col, segments=24, parent=payload)
    create_sphere("Malicious_Payload_Core", 0.2, (0.0, 0.0, 0.0), mats["amber"], col, parent=payload)
    create_text_mesh("Malicious_Payload_Label", "EXFIL PAYLOAD", 0.26, (0.0, -0.5, 0.72), mats["label_ink"], col, parent=payload)
    payload.scale = (0.001, 0.001, 0.001)

    app_alert = create_cylinder("Runtime_Breach_Beacon", 0.34, 0.85, (0.0, 0.0, 2.65), mats["crimson"], col, vertices=6, parent=app_server)
    create_text_mesh("Runtime_Breach_Text", "COMPROMISED", 0.28, (0.0, -0.45, 0.75), mats["label_ink"], col, parent=app_alert)
    app_alert.scale = (0.001, 0.001, 0.001)

    return {
        "trusted": trusted,
        "compromised": compromised,
        "payload": payload,
        "app_alert": app_alert,
    }


def setup_lighting_and_camera(col: bpy.types.Collection) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("OWASP_SupplyChain_World")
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
    cam_data.lens = 32.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    link_to_collection(cam_obj, col)
    cam_obj.location = (0.0, -19.0, 11.8)
    cam_obj.rotation_euler = (Vector((0.0, 0.2, 1.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 980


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
    rec.key(actors["trusted"], f, location=(-2.2, 4.4, 1.2), scale=one)
    rec.key(actors["compromised"], f, location=(2.4, 5.4, 1.2), scale=tiny)
    rec.key(actors["payload"], f, location=(2.4, 5.4, 2.3), scale=tiny, rotation=(0.4, 0.4, 0.0))
    rec.key(actors["commit_ring"], f, scale=(0.7, 0.7, 0.7), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["registry_alert"], f, scale=tiny)
    rec.key(actors["scanner_ring"], f, scale=tiny, rotation=(0.0, math.radians(90), 0.0))
    rec.key(actors["sbom_holo"], f, scale=tiny)
    rec.key(actors["reject_barrier"], f, scale=tiny)
    rec.key(actors["build_ring"], f, scale=one, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["artifact_pod"], f, location=(0.0, -1.1, -0.35), scale=tiny)
    rec.key(actors["prod_ring"], f, scale=one, rotation=(0.0, 0.0, 0.0))
    rec.key(actors["app_alert"], f, scale=tiny, rotation=(0.0, 0.0, 0.0))


def animate_normal_dependency_installation(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Normal_Dependency_Installation", 1, 180)
    reset_baseline(rec, actors, 0)

    rec.key(actors["commit_ring"], 12, scale=(0.7, 0.7, 0.7))
    rec.key(actors["commit_ring"], 32, scale=(1.2, 1.2, 1.2), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["commit_ring"], 48, scale=(0.75, 0.75, 0.75))

    t = actors["trusted"]
    rec.key(t, 28, location=(-2.2, 4.4, 1.2), scale=(1.0, 1.0, 1.0))
    rec.key(t, 64, location=(-3.6, -0.6, 1.05))
    rec.key(t, 92, location=(0.0, -0.6, 1.05))
    rec.key(t, 122, location=(4.2, -0.6, 1.05))

    rec.key(actors["build_ring"], 115, scale=(1.0, 1.0, 1.0), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["build_ring"], 142, scale=(1.22, 1.22, 1.22), rotation=(0.0, 0.0, math.tau))
    rec.key(actors["artifact_pod"], 135, location=(0.0, -1.1, -0.35), scale=(1.0, 1.0, 1.0))
    rec.key(actors["artifact_pod"], 172, location=(1.4, -4.4, 0.0), scale=(1.05, 1.05, 1.05))
    rec.key(actors["prod_ring"], 162, scale=(1.0, 1.0, 1.0))
    rec.key(actors["prod_ring"], 179, scale=(1.18, 1.18, 1.18), rotation=(0.0, 0.0, math.pi))
    rec.finalize()


def animate_package_compromise(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Package_Compromise", 201, 380)
    reset_baseline(rec, actors, 0)

    rec.key(actors["compromised"], 12, location=(3.6, 6.2, 2.2), scale=(0.001, 0.001, 0.001))
    rec.key(actors["compromised"], 45, location=(2.4, 5.4, 1.4), scale=(1.05, 1.05, 1.05))

    rec.key(actors["payload"], 40, location=(2.4, 5.4, 2.6), scale=(0.001, 0.001, 0.001))
    rec.key(actors["payload"], 72, location=(2.4, 5.4, 2.3), scale=(1.15, 1.15, 1.15), rotation=(0.6, 0.6, math.pi))
    rec.key(actors["payload"], 108, location=(2.4, 5.4, 1.25), scale=(0.35, 0.35, 0.35), rotation=(0.6, 0.6, math.tau))
    rec.key(actors["compromised"], 115, location=(2.4, 5.4, 1.4))
    rec.key(actors["compromised"], 158, location=(-0.8, 4.4, 1.2), scale=(1.08, 1.08, 1.08))

    rec.key(actors["registry_alert"], 130, scale=(0.001, 0.001, 0.001))
    rec.key(actors["registry_alert"], 158, scale=(1.2, 1.2, 1.2))
    rec.key(actors["registry_alert"], 179, scale=(1.05, 1.05, 1.05))
    rec.finalize()


def animate_malicious_dependency_installation(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Malicious_Dependency_Installation", 401, 580)
    reset_baseline(rec, actors, 0)
    rec.key(actors["trusted"], 0, scale=(0.55, 0.55, 0.55), location=(-2.5, 5.4, 1.2))
    rec.key(actors["compromised"], 0, location=(-0.8, 4.4, 1.2), scale=(1.05, 1.05, 1.05))

    c = actors["compromised"]
    rec.key(c, 28, location=(-0.8, 4.4, 1.2))
    rec.key(c, 68, location=(-2.2, -0.6, 1.08))
    rec.key(c, 108, location=(0.2, -0.6, 1.08))
    rec.key(c, 148, location=(4.2, -0.6, 1.08))

    rec.key(actors["build_ring"], 136, scale=(1.0, 1.0, 1.0), rotation=(0.0, 0.0, 0.0))
    rec.key(actors["build_ring"], 178, scale=(1.25, 1.25, 1.25), rotation=(0.3, -0.2, math.tau))
    rec.finalize()


def animate_malicious_code_execution(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Malicious_Code_Execution", 601, 780)
    reset_baseline(rec, actors, 0)
    rec.key(actors["compromised"], 0, location=(4.2, -0.6, 1.08), scale=(0.8, 0.8, 0.8))

    rec.key(actors["artifact_pod"], 0, location=(0.0, -1.1, -0.35), scale=(1.0, 1.0, 1.0))
    rec.key(actors["artifact_pod"], 48, location=(1.4, -4.4, 0.0), scale=(1.1, 1.1, 1.1))

    rec.key(actors["payload"], 48, location=(6.8, -5.0, 1.6), scale=(0.001, 0.001, 0.001))
    rec.key(actors["payload"], 86, location=(6.8, -5.0, 3.6), scale=(1.25, 1.25, 1.25), rotation=(0.4, 0.4, math.pi))
    rec.key(actors["payload"], 135, location=(8.5, -7.2, 4.2), scale=(1.1, 1.1, 1.1), rotation=(0.4, 0.4, math.tau))
    rec.key(actors["payload"], 178, location=(6.8, -5.0, 3.8), scale=(1.2, 1.2, 1.2), rotation=(0.4, 0.4, math.pi * 3))

    rec.key(actors["app_alert"], 75, scale=(0.001, 0.001, 0.001))
    rec.key(actors["app_alert"], 110, scale=(1.25, 1.25, 1.25), rotation=(0.0, 0.0, math.pi))
    rec.key(actors["app_alert"], 179, scale=(1.1, 1.1, 1.1), rotation=(0.0, 0.0, math.tau))
    rec.finalize()


def animate_supply_chain_defense(actors: Dict[str, bpy.types.Object]) -> None:
    rec = ClipRecorder("Supply_Chain_Defense", 801, 980)
    reset_baseline(rec, actors, 0)

    rec.key(actors["scanner_ring"], 0, scale=(0.001, 0.001, 0.001))
    rec.key(actors["scanner_ring"], 28, scale=(1.15, 1.15, 1.15), rotation=(math.pi, math.radians(90), 0.0))
    rec.key(actors["sbom_holo"], 10, scale=(0.001, 0.001, 0.001))
    rec.key(actors["sbom_holo"], 36, scale=(1.0, 1.0, 1.0))

    c = actors["compromised"]
    rec.key(c, 15, location=(-0.8, 4.4, 1.2), scale=(1.05, 1.05, 1.05))
    rec.key(c, 55, location=(-2.0, -0.6, 1.08))
    rec.key(c, 78, location=(-0.9, -0.6, 1.08))

    rec.key(actors["reject_barrier"], 68, scale=(0.001, 0.001, 0.001))
    rec.key(actors["reject_barrier"], 84, scale=(1.12, 1.12, 1.12))
    rec.key(actors["reject_barrier"], 114, scale=(0.001, 0.001, 0.001))

    rec.key(c, 112, location=(-2.5, 3.8, 2.2), scale=(0.55, 0.55, 0.55))
    rec.key(c, 130, location=(2.4, 5.4, 1.2), scale=(0.001, 0.001, 0.001))

    t = actors["trusted"]
    rec.key(t, 95, location=(-2.2, 4.4, 1.2), scale=(1.0, 1.0, 1.0))
    rec.key(t, 128, location=(-0.2, -0.6, 1.08))
    rec.key(t, 158, location=(4.2, -0.6, 1.08))
    rec.key(actors["artifact_pod"], 156, location=(0.0, -1.1, -0.35), scale=(1.0, 1.0, 1.0))
    rec.key(actors["artifact_pod"], 179, location=(1.4, -4.4, 0.0), scale=(1.05, 1.05, 1.05))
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
    col_env = get_or_create_collection("01_Stage")
    col_dev = get_or_create_collection("02_Dev_And_Source")
    col_reg = get_or_create_collection("03_Registry_And_Packages")
    col_pipe = get_or_create_collection("04_CICD_And_Security")
    col_prod = get_or_create_collection("05_Build_And_Runtime")
    col_studio = get_or_create_collection("06_Camera_And_World")

    mats = build_materials()
    build_environment(mats, col_env)

    build_developer_workstation(mats, col_dev)
    repo_parts = build_source_repository(mats, col_dev)
    reg_parts = build_package_registry(mats, col_reg)
    build_cicd_pipeline(mats, col_pipe)
    sec_parts = build_security_verification(mats, col_pipe)
    build_parts = build_build_server(mats, col_prod)
    app_parts = build_application_server(mats, col_prod)
    pkg_parts = build_dependencies_and_payload(mats, col_reg, app_parts["app_root"])

    setup_lighting_and_camera(col_studio)

    actors = {
        **repo_parts,
        **reg_parts,
        **sec_parts,
        **build_parts,
        **app_parts,
        **pkg_parts,
    }

    animate_normal_dependency_installation(actors)
    animate_package_compromise(actors)
    animate_malicious_dependency_installation(actors)
    animate_malicious_code_execution(actors)
    animate_supply_chain_defense(actors)
    add_timeline_markers()
    bpy.context.scene.frame_set(1)

    root = get_project_root()
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    blend_path = root / "blender" / "projects" / "software_supply_chain.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OWASP-3D] Saved Supply Chain project: {blend_path}")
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
        print(f"[OWASP-3D] Exported Supply Chain GLB: {out_path}")
