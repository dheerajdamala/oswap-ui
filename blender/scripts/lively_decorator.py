"""
Shared lively plaza, glowing streetlamp, glowing window, beacon, tree, bench,
and bollard decorator for all 20 OWASP 3D Explorer Blender dioramas.

Safety guarantees:
- Never renames, reparents, or modifies canonical animated/interactive objects.
- Reuses shared bmesh data blocks across repeated instances to keep GLB sizes compact.
- Places props with 2D XY clearance checks so buildings, labels, and tokens stay unobstructed.
"""
from __future__ import annotations

import math
from typing import List, Tuple
import bmesh
import bpy
from mathutils import Vector


def _ensure_col(name: str) -> bpy.types.Collection:
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def _mat(name: str, rgba: Tuple[float, float, float, float], met=0.0, rough=0.45, ec=None, es=0.0):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = rgba
    bs.inputs["Metallic"].default_value = met
    bs.inputs["Roughness"].default_value = rough
    if ec is not None and "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = ec
    if es > 0 and "Emission Strength" in bs.inputs:
        bs.inputs["Emission Strength"].default_value = es
    return m


def _cube_mesh(name: str, sz: Tuple[float, float, float], bev=0.015) -> bpy.types.Mesh:
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return me


def _cyl_mesh(name: str, r1: float, r2: float, depth: float, segs=16) -> bpy.types.Mesh:
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return me


def _sphere_mesh(name: str, r: float, segs=14, rings=10) -> bpy.types.Mesh:
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return me


def _spawn(name: str, mesh: bpy.types.Mesh, mat: bpy.types.Material, loc, col, rot=(0.0, 0.0, 0.0)):
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def _occupied_points() -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    skip_prefixes = ("Stage_", "Plaza_", "Sun", "Main_Camera", "Sky", "Rim", "Fill")
    for obj in bpy.data.objects:
        if obj.name.startswith(skip_prefixes):
            continue
        if obj.type in ("MESH", "EMPTY"):
            wp = obj.matrix_world.translation
            pts.append((float(wp.x), float(wp.y)))
    return pts


def _is_clear(x: float, y: float, pts: List[Tuple[float, float]], min_dist: float) -> bool:
    for px, py in pts:
        if math.hypot(x - px, y - py) < min_dist:
            return False
    return True


def _floor_z() -> float:
    # Stage_Plaza / Stage_P sits around z = 0.10 top surface across all 20 scenes
    for cname in ("Stage_Plaza", "Stage_P"):
        o = bpy.data.objects.get(cname)
        if o and o.type == "MESH":
            top = max((o.matrix_world @ Vector(c)).z for c in o.bound_box)
            return float(top)
    return 0.10


def decorate_lively_diorama() -> None:
    bpy.context.view_layer.update()
    col = _ensure_col("06_LivelyProps")
    z0 = _floor_z()

    # Rich vibrant shared materials
    m_iron = _mat("Live_Iron", (0.04, 0.05, 0.07, 1.0), met=0.72, rough=0.35)
    m_brass = _mat("Live_Brass", (0.80, 0.52, 0.08, 1.0), met=0.90, rough=0.22)
    m_lamp_glow = _mat(
        "Live_LampGlowMat",
        (1.0, 0.80, 0.32, 1.0),
        rough=0.15,
        ec=(1.0, 0.72, 0.18, 1.0),
        es=4.8,
    )
    m_bollard_glow = _mat(
        "Live_BollardGlowMat",
        (0.18, 0.85, 1.0, 1.0),
        rough=0.15,
        ec=(0.12, 0.78, 1.0, 1.0),
        es=3.6,
    )
    m_beacon_coral = _mat(
        "Live_BeaconCoralMat",
        (1.0, 0.14, 0.16, 1.0),
        rough=0.15,
        ec=(1.0, 0.10, 0.14, 1.0),
        es=4.2,
    )
    m_beacon_cyan = _mat(
        "Live_BeaconCyanMat",
        (0.10, 0.85, 1.0, 1.0),
        rough=0.15,
        ec=(0.08, 0.78, 1.0, 1.0),
        es=4.2,
    )
    m_win_glow = _mat(
        "Live_WindowGlowMat",
        (1.0, 0.78, 0.34, 1.0),
        rough=0.12,
        ec=(1.0, 0.70, 0.24, 1.0),
        es=2.4,
    )
    m_wood = _mat("Live_Wood", (0.30, 0.13, 0.05, 1.0), rough=0.62)
    m_stone = _mat("Live_Curb", (0.42, 0.39, 0.35, 1.0), rough=0.68)
    m_trunk = _mat("Live_Trunk", (0.18, 0.08, 0.03, 1.0), rough=0.80)
    m_leaf_dk = _mat("Live_LeafDark", (0.04, 0.36, 0.10, 1.0), rough=0.65)
    m_leaf_lt = _mat("Live_LeafLight", (0.12, 0.54, 0.15, 1.0), rough=0.60)
    m_flower_red = _mat("Live_FlowerCoral", (0.86, 0.08, 0.12, 1.0), rough=0.45, ec=(0.86, 0.08, 0.12, 1.0), es=0.25)
    m_flower_yel = _mat("Live_FlowerYellow", (0.94, 0.56, 0.02, 1.0), rough=0.45, ec=(0.94, 0.56, 0.02, 1.0), es=0.25)
    m_awning_red = _mat("Live_AwningCoral", (0.78, 0.06, 0.08, 1.0), rough=0.45)
    m_awning_cream = _mat("Live_AwningCream", (0.90, 0.86, 0.76, 1.0), rough=0.45)
    m_stripe = _mat("Live_CrosswalkWhite", (0.90, 0.88, 0.82, 1.0), rough=0.52)

    # 1. Upgrade any existing Lamp_*_Bulb materials + add brass lantern cap & collar
    existing_lamps = [o for o in bpy.data.objects if o.name.startswith("Lamp_") and o.name.endswith("_Bulb")]
    cap_mesh = _cyl_mesh("Live_LampCap_M", 0.25, 0.06, 0.16, segs=6)
    collar_mesh = _cyl_mesh("Live_LampCollar_M", 0.17, 0.20, 0.07, segs=12)
    for idx, bulb in enumerate(existing_lamps):
        bulb.data.materials.clear()
        bulb.data.materials.append(m_lamp_glow)
        wp = bulb.matrix_world.translation
        _spawn(f"Live_LampGlowCap_{idx}", cap_mesh, m_iron, (wp.x, wp.y, wp.z + 0.19), col)
        _spawn(f"Live_LampGlowCollar_{idx}", collar_mesh, m_brass, (wp.x, wp.y, wp.z - 0.15), col)

    pts = _occupied_points()

    # 2. Add Glowing Street Lamps around perimeter promenade (ensure total >= 6 lamps)
    lamp_base_m = _cyl_mesh("Live_LampBase_M", 0.20, 0.14, 0.34, segs=12)
    lamp_pole_m = _cyl_mesh("Live_LampPole_M", 0.065, 0.048, 2.35, segs=12)
    lamp_arm_m = _cube_mesh("Live_LampArm_M", (0.34, 0.06, 0.06), bev=0.01)
    lamp_bulb_m = _sphere_mesh("Live_LampBulb_M", 0.18, segs=14, rings=10)

    lamp_slots = [
        (-8.9, -4.6),
        (8.9, -4.6),
        (-9.6, 1.2),
        (9.6, 1.2),
        (-7.4, 6.2),
        (7.4, 6.2),
        (-3.8, 9.6),
        (3.8, 9.6),
    ]
    added_lamps = 0
    target_new = max(2, 6 - len(existing_lamps))
    for lx, ly in lamp_slots:
        if added_lamps >= target_new:
            break
        if _is_clear(lx, ly, pts, 1.55):
            # Face inward toward plaza center
            ang = math.atan2(-ly, -lx)
            bx = lx + math.cos(ang) * 0.22
            by = ly + math.sin(ang) * 0.22
            _spawn(f"Live_LampBase_{added_lamps}", lamp_base_m, m_iron, (lx, ly, z0 + 0.17), col)
            _spawn(f"Live_LampPole_{added_lamps}", lamp_pole_m, m_iron, (lx, ly, z0 + 1.42), col)
            _spawn(
                f"Live_LampArm_{added_lamps}",
                lamp_arm_m,
                m_brass,
                (lx + math.cos(ang) * 0.14, ly + math.sin(ang) * 0.14, z0 + 2.58),
                col,
                rot=(0.0, 0.0, ang),
            )
            _spawn(f"Live_LampGlow_{added_lamps}", lamp_bulb_m, m_lamp_glow, (bx, by, z0 + 2.46), col)
            _spawn(f"Live_LampCap_{added_lamps}", cap_mesh, m_iron, (bx, by, z0 + 2.66), col)
            _spawn(f"Live_LampCollar_{added_lamps}", collar_mesh, m_brass, (bx, by, z0 + 2.31), col)
            pts.append((lx, ly))
            added_lamps += 1

    # 3. Add Illuminated Perimeter Bollards (LED Cyan Rings along the plaza curb)
    bol_post_m = _cyl_mesh("Live_BollardPost_M", 0.09, 0.085, 0.62, segs=12)
    bol_ring_m = _cyl_mesh("Live_BollardRing_M", 0.10, 0.10, 0.09, segs=12)
    bol_cap_m = _cyl_mesh("Live_BollardCap_M", 0.095, 0.04, 0.07, segs=12)
    for b_idx in range(10):
        theta = math.radians(24 + b_idx * 36)
        bx = 10.95 * math.cos(theta)
        by = 10.95 * math.sin(theta)
        if abs(bx) < 2.2 and by < -8.0:
            continue  # Leave center front camera entrance open
        if _is_clear(bx, by, pts, 0.95):
            _spawn(f"Live_BollardPost_{b_idx}", bol_post_m, m_iron, (bx, by, z0 + 0.31), col)
            _spawn(f"Live_BollardGlow_{b_idx}", bol_ring_m, m_bollard_glow, (bx, by, z0 + 0.52), col)
            _spawn(f"Live_BollardCap_{b_idx}", bol_cap_m, m_brass, (bx, by, z0 + 0.65), col)
            pts.append((bx, by))

    # 4. Add Leafy Street Trees in Stone Planters + Flower Beds (where < 3 trees exist)
    existing_trees = [o for o in bpy.data.objects if "Tree_" in o.name or "Foliage" in o.name]
    planter_m = _cyl_mesh("Live_Planter_M", 0.62, 0.68, 0.28, segs=16)
    trunk_m = _cyl_mesh("Live_Trunk_M", 0.14, 0.10, 1.35, segs=10)
    canopy_lg_m = _sphere_mesh("Live_CanopyLg_M", 0.72, segs=12, rings=10)
    canopy_md_m = _sphere_mesh("Live_CanopyMd_M", 0.56, segs=12, rings=10)
    tree_slots = [(-9.5, -1.8), (9.5, -1.8), (-8.8, 3.6), (8.8, 3.6)]
    if len(existing_trees) < 6:
        t_idx = 0
        for tx, ty in tree_slots:
            if t_idx >= 3:
                break
            if _is_clear(tx, ty, pts, 1.7):
                _spawn(f"Live_TreePlanter_{t_idx}", planter_m, m_stone, (tx, ty, z0 + 0.14), col)
                _spawn(f"Live_TreeTrunk_{t_idx}", trunk_m, m_trunk, (tx, ty, z0 + 0.82), col)
                _spawn(f"Live_TreeCanopy_{t_idx}_A", canopy_lg_m, m_leaf_dk, (tx, ty, z0 + 1.95), col)
                _spawn(f"Live_TreeCanopy_{t_idx}_B", canopy_md_m, m_leaf_lt, (tx - 0.42, ty + 0.24, z0 + 1.65), col)
                _spawn(f"Live_TreeCanopy_{t_idx}_C", canopy_md_m, m_leaf_dk, (tx + 0.40, ty - 0.20, z0 + 1.72), col)
                pts.append((tx, ty))
                t_idx += 1

    # 5. Add Warm Wooden Park Benches & Sidewalk Flower Planters
    bench_seat_m = _cube_mesh("Live_BenchSeat_M", (1.45, 0.48, 0.08), bev=0.015)
    bench_back_m = _cube_mesh("Live_BenchBack_M", (1.45, 0.08, 0.46), bev=0.015)
    bench_leg_m = _cube_mesh("Live_BenchLeg_M", (0.09, 0.44, 0.34), bev=0.01)
    bench_slots = [(-7.8, -1.2), (7.8, -1.2), (-6.8, 7.6), (6.8, 7.6)]
    b_added = 0
    for bx, by in bench_slots:
        if b_added >= 2:
            break
        if _is_clear(bx, by, pts, 1.45):
            rot_z = math.atan2(-by, -bx) + math.pi * 0.5
            ca, sa = math.cos(rot_z), math.sin(rot_z)
            _spawn(f"Live_BenchSeat_{b_added}", bench_seat_m, m_wood, (bx, by, z0 + 0.36), col, rot=(0.0, 0.0, rot_z))
            _spawn(
                f"Live_BenchBack_{b_added}",
                bench_back_m,
                m_wood,
                (bx + sa * 0.20, by - ca * 0.20, z0 + 0.60),
                col,
                rot=(0.0, 0.0, rot_z),
            )
            _spawn(
                f"Live_BenchLegL_{b_added}",
                bench_leg_m,
                m_iron,
                (bx - ca * 0.56, by - sa * 0.56, z0 + 0.17),
                col,
                rot=(0.0, 0.0, rot_z),
            )
            _spawn(
                f"Live_BenchLegR_{b_added}",
                bench_leg_m,
                m_iron,
                (bx + ca * 0.56, by + sa * 0.56, z0 + 0.17),
                col,
                rot=(0.0, 0.0, rot_z),
            )
            pts.append((bx, by))
            b_added += 1

    # Flower planter tubs near front plaza approach
    fbox_m = _cube_mesh("Live_FlowerBox_M", (1.1, 0.44, 0.32), bev=0.02)
    fshrub_m = _sphere_mesh("Live_FlowerBush_M", 0.20, segs=10, rings=8)
    fbloom_m = _sphere_mesh("Live_FlowerBloom_M", 0.08, segs=8, rings=6)
    for fi, (fx, fy) in enumerate([(-6.8, -7.8), (6.8, -7.8)]):
        if _is_clear(fx, fy, pts, 1.15):
            _spawn(f"Live_FlowerBox_{fi}", fbox_m, m_stone, (fx, fy, z0 + 0.16), col)
            for k, dx in enumerate((-0.32, 0.0, 0.32)):
                _spawn(f"Live_FlowerLeaf_{fi}_{k}", fshrub_m, m_leaf_lt, (fx + dx, fy, z0 + 0.36), col)
                _spawn(
                    f"Live_FlowerBloom_{fi}_{k}",
                    fbloom_m,
                    m_flower_red if (k + fi) % 2 == 0 else m_flower_yel,
                    (fx + dx, fy - 0.06, z0 + 0.52),
                    col,
                )
            pts.append((fx, fy))

    # 6. Crisp Plaza Crosswalk Stripes + Center Brass Medallion (only if clear)
    stripe_m = _cube_mesh("Live_Crosswalk_M", (0.36, 1.35, 0.025), bev=0.005)
    for sx_i, sx in enumerate((-1.4, -0.7, 0.0, 0.7, 1.4)):
        if _is_clear(sx, -3.1, pts, 0.75):
            _spawn(f"Live_Crosswalk_{sx_i}", stripe_m, m_stripe, (sx, -3.1, z0 + 0.014), col)
    if _is_clear(0.0, -3.1, pts, 0.9):
        manhole_m = _cyl_mesh("Live_Manhole_M", 0.46, 0.46, 0.03, segs=18)
        _spawn("Live_Plaza_Manhole", manhole_m, m_brass, (0.0, -2.1, z0 + 0.015), col)

    # 7. Rooftop Beacons & Cozy Glowing Windows on Static Tall Buildings
    mast_m = _cyl_mesh("Live_BeaconMast_M", 0.035, 0.025, 0.72, segs=8)
    beacon_m = _sphere_mesh("Live_BeaconBulb_M", 0.11, segs=10, rings=8)
    win_m = _cube_mesh("Live_WindowPane_M", (0.34, 0.08, 0.44), bev=0.01)
    awning_m = _cube_mesh("Live_AwningBar_M", (0.42, 0.42, 0.12), bev=0.015)

    existing_win_pts = [
        (float(o.matrix_world.translation.x), float(o.matrix_world.translation.y))
        for o in bpy.data.objects
        if any(k in o.name for k in ("Win", "Pane", "Door", "Screen", "Glass"))
    ]
    beacons_added = 0
    windows_added = 0
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
            continue
        if obj.animation_data is not None or (obj.parent is not None and obj.parent.animation_data is not None):
            continue
        if obj.name.startswith(("Stage_", "Plaza_", "Live_", "Lamp_", "Tree_", "Path_", "Token", "Packet")):
            continue
        if obj.users_collection and any("Token" in c.name for c in obj.users_collection):
            continue
        corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        min_x = min(v.x for v in corners)
        max_x = max(v.x for v in corners)
        min_y = min(v.y for v in corners)
        max_y = max(v.y for v in corners)
        min_z = min(v.z for v in corners)
        max_z = max(v.z for v in corners)
        w, d, h = max_x - min_x, max_y - min_y, max_z - min_z
        cx, cy = (min_x + max_x) * 0.5, (min_y + max_y) * 0.5

        # Add blinking rooftop beacon atop larger architectural towers
        if h >= 2.0 and w >= 1.5 and d >= 0.5 and beacons_added < 3:
            bmat = m_beacon_coral if ("Attack" in obj.name or "Att_" in obj.name or "Evil" in obj.name or "Vault" in obj.name or "Shell" in obj.name or "Core" in obj.name or beacons_added % 2 == 1) else m_beacon_cyan
            _spawn(f"Live_BeaconMast_{beacons_added}", mast_m, m_iron, (cx + w * 0.25, cy, max_z + 0.34), col)
            _spawn(f"Live_Beacon_{beacons_added}", beacon_m, bmat, (cx + w * 0.25, cy, max_z + 0.72), col)
            beacons_added += 1

        # Add warm glowing lower storefront windows + striped awning on buildings lacking front windows
        has_nearby_wins = any(math.hypot(cx - wx, min_y - wy) < 1.65 for wx, wy in existing_win_pts)
        if h >= 1.8 and w >= 1.8 and d >= 0.45 and min_z < 0.9 and not has_nearby_wins and windows_added < 8:
            wz = min_z + 0.75
            _spawn(f"Live_WindowGlow_{windows_added}_L", win_m, m_win_glow, (cx - w * 0.24, min_y - 0.03, wz), col)
            _spawn(f"Live_WindowGlow_{windows_added}_R", win_m, m_win_glow, (cx + w * 0.24, min_y - 0.03, wz), col)
            for ai, ax in enumerate((-0.44, 0.0, 0.44)):
                _spawn(
                    f"Live_Awning_{windows_added}_{ai}",
                    awning_m,
                    m_awning_red if ai % 2 == 0 else m_awning_cream,
                    (cx + ax, min_y - 0.18, wz + 0.36),
                    col,
                    rot=(math.radians(18), 0.0, 0.0),
                )
            existing_win_pts.append((cx, min_y))
            windows_added += 1
