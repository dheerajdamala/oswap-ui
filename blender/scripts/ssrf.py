"""
OWASP 3D Explorer — Lesson 13: Server-Side Request Forgery (SSRF)
Procedural Rich-Color Blender Diorama & Multi-Clip NLA Generator (Blender 4.x / 5.3+).

Canonical Objects (9):
  - External_User
  - SSRF_Attacker
  - Web_Webhook_Server
  - Fetch_Worker_Engine
  - Egress_Firewall_Gate
  - Cloud_Metadata_Service
  - Internal_Admin_Vault
  - URL_Fetch_Payload
  - IAM_Secret_Leak

Clips:
  1. Normal_External_Fetch (1..180)
  2. SSRF_Metadata_Pivot (201..380)
  3. Internal_Secret_Extraction (401..580)
  4. Allowlist_Egress_Block_Fix (601..780)
  5. Verified_SSRF_Blocked (801..980)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import bmesh
import bpy
from mathutils import Vector

try:
    from bpy_extras import anim_utils
except ImportError:
    anim_utils = None

FPS = 24
CLIP_DEFINITIONS: List[Tuple[str, int, int, str]] = [
    ("Normal_External_Fetch", 1, 180, "External User submits https://example.com/logo.png cleanly"),
    ("SSRF_Metadata_Pivot", 201, 380, "SSRF Attacker supplies http://169.254.169.254 targeting internal metadata"),
    ("Internal_Secret_Extraction", 401, 580, "Server Fetch Worker pulls IAM tokens from Cloud Metadata back to Attacker"),
    ("Allowlist_Egress_Block_Fix", 601, 780, "Egress Firewall Gate enables private-IP/IMDSv2 blocking"),
    ("Verified_SSRF_Blocked", 801, 980, "Private metadata SSRF URL bounces off Egress Firewall Gate (403 SSRF Denied)"),
]
TIMELINE_MARKERS = [(1, "01_Valid_URL"), (201, "02_Private_IP_Target"), (401, "03_IAM_Tokens_Leaked"), (601, "04_Egress_Allowlist_On"), (801, "05_169_254_Blocked")]
PALETTE = {
    "sky_bg": (0.74, 0.84, 0.98, 1.0), "stone": (0.26, 0.29, 0.35, 1.0), "paving": (0.62, 0.54, 0.44, 1.0), "curb": (0.44, 0.41, 0.37, 1.0),
    "plaster": (0.80, 0.69, 0.50, 1.0), "brick": (0.52, 0.14, 0.08, 1.0), "roof": (0.05, 0.08, 0.16, 1.0), "alum": (0.52, 0.56, 0.62, 1.0),
    "iron": (0.04, 0.05, 0.07, 1.0), "copper": (0.72, 0.22, 0.06, 1.0), "brass": (0.76, 0.48, 0.08, 1.0), "wood": (0.26, 0.12, 0.05, 1.0),
    "fol": (0.05, 0.34, 0.10, 1.0), "skin": (0.76, 0.45, 0.30, 1.0), "sky": (0.04, 0.32, 0.78, 1.0), "royal": (0.02, 0.13, 0.56, 1.0),
    "emerald": (0.02, 0.42, 0.16, 1.0), "yellow": (0.88, 0.48, 0.02, 1.0), "orange": (0.86, 0.20, 0.02, 1.0), "coral": (0.76, 0.06, 0.08, 1.0),
    "purple": (0.22, 0.09, 0.58, 1.0), "white": (0.86, 0.84, 0.78, 1.0), "glass": (0.18, 0.62, 0.85, 1.0), "ink": (0.02, 0.03, 0.06, 1.0),
}


def clear():
    bpy.context.scene.timeline_markers.clear()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for db in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for i in list(db):
            if i.users == 0:
                db.remove(i)


def get_col(n):
    c = bpy.data.collections.get(n)
    if c is None:
        c = bpy.data.collections.new(n)
        bpy.context.scene.collection.children.link(c)
    return c


def link(o, c):
    for ex in list(o.users_collection):
        ex.objects.unlink(o)
    c.objects.link(o)


def pbr(n, bc, met=0.0, r=0.45, ec=None, es=0.0, a=1.0, tr=0.0):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    if getattr(m, "node_tree", None) is None and hasattr(m, "use_nodes"):
        m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF") or m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value, bs.inputs["Metallic"].default_value, bs.inputs["Roughness"].default_value = bc, met, r
    if "Alpha" in bs.inputs:
        bs.inputs["Alpha"].default_value = a
    if "Transmission Weight" in bs.inputs and tr > 0:
        bs.inputs["Transmission Weight"].default_value = tr
    if "Emission Color" in bs.inputs and ec:
        bs.inputs["Emission Color"].default_value = ec
    if "Emission Strength" in bs.inputs:
        bs.inputs["Emission Strength"].default_value = es
    return m


def mats():
    return {k: pbr(f"SSRF_{k}", PALETTE[k], met=(0.82 if k in ("alum", "copper", "brass") else 0.65 if k == "iron" else 0.0), r=(0.25 if k in ("alum", "copper", "brass") else 0.08 if k == "glass" else 0.65 if k in ("stone", "paving", "curb", "plaster", "brick") else 0.35), ec=(PALETTE[k] if k in ("emerald", "coral") else None), es=(0.14 if k in ("emerald", "coral") else 0.0), a=(0.42 if k == "glass" else 1.0), tr=(0.62 if k == "glass" else 0.0)) for k in PALETTE}


def box(n, sz, loc, m, c, bev=0.025, p=None, rot=(0, 0, 0)):
    me, bm = bpy.data.meshes.new(n + "_M"), bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); link(o, c); o.location, o.rotation_euler = loc, rot; o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def cyl(n, r, d, loc, m, c, v=24, p=None, rot=(0, 0, 0), bev=0.015, r2=None):
    me, bm = bpy.data.meshes.new(n + "_M"), bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=v, radius1=r, radius2=(r if r2 is None else r2), depth=d)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); link(o, c); o.location, o.rotation_euler = loc, rot; o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def sphere(n, r, loc, m, c, p=None, sc=(1, 1, 1)):
    me, bm = bpy.data.meshes.new(n + "_M"), bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=r)
    bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); link(o, c); o.location = loc; o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def ring(n, maj, mr, loc, m, c, seg=28, p=None):
    me, bm = bpy.data.meshes.new(n + "_M"), bmesh.new()
    rv = [[bm.verts.new((math.cos(math.tau * i / seg) * (maj + math.cos(math.tau * j / 10) * mr), math.sin(math.tau * i / seg) * (maj + math.cos(math.tau * j / 10) * mr), math.sin(math.tau * j / 10) * mr)) for j in range(10)] for i in range(seg)]
    for i in range(seg):
        for j in range(10):
            bm.faces.new((rv[i][j], rv[(i + 1) % seg][j], rv[(i + 1) % seg][(j + 1) % 10], rv[i][(j + 1) % 10]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); link(o, c); o.location = loc; o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def txt(n, t, sz, loc, m, c, p=None, rot=(math.radians(90), 0, 0)):
    cv = bpy.data.curves.new(n + "_C", "FONT")
    cv.body, cv.align_x, cv.align_y, cv.size, cv.extrude = t, "CENTER", "CENTER", sz, 0.02
    to = bpy.data.objects.new(n + "_T", cv); c.objects.link(to); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(to.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    bpy.data.objects.remove(to, do_unlink=True); bpy.data.curves.remove(cv)
    o = bpy.data.objects.new(n, me); link(o, c); o.location, o.rotation_euler = loc, rot; o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def sign(n, t, w, loc, ms, fm, c, p=None, ts=0.22):
    fr = box(n + "_F", (w + 0.14, 0.12, 0.52), loc, fm, c, bev=0.02, p=p)
    box(n + "_P", (w, 0.14, 0.4), (0, -0.01, 0), ms["white"], c, bev=0.01, p=fr)
    txt(n + "_Tx", t, ts, (0, -0.09, 0), ms["ink"], c, p=fr)


def pipe(n, s, e, r, m, c):
    v1, v2 = Vector(s), Vector(e); d = v2 - v1; mid = (v1 + v2) * 0.5
    return cyl(n, r, d.length, (mid.x, mid.y, mid.z), m, c, v=14, rot=tuple(d.normalized().to_track_quat("Z", "Y").to_euler()), bev=0.0)


def build_scene_objects(ms, cols):
    cyl("Stage_T", 12.6, 0.9, (0, 0, -0.45), ms["stone"], cols["stage"], v=64, bev=0.06, r2=12.2)
    cyl("Stage_P", 11.9, 0.14, (0, 0, 0.03), ms["paving"], cols["stage"], v=64, bev=0.02)
    ring("Stage_R", 11.95, 0.14, (0, 0, 0.08), ms["curb"], cols["stage"], seg=64)
    for nm, p1, p2, m in [("C1", (-4.8, -5.2, 0.11), (0, -0.4, 0.11), ms["sky"]), ("C2", (4.8, -5.2, 0.11), (0, -0.4, 0.11), ms["orange"]), ("C3", (0, 0.5, 0.11), (-2.5, 5.2, 0.11), ms["purple"]), ("C4", (0, 0.5, 0.11), (3.5, 5.2, 0.11), ms["emerald"])]:
        pipe(nm, p1, p2, 0.06, m, cols["stage"])

    u = box("External_User", (2.6, 1.7, 0.16), (-4.8, -5.8, 0.2), ms["curb"], cols["actors"])
    box("U_W", (2.3, 0.5, 2.1), (0, -0.5, 1.1), ms["plaster"], cols["actors"], p=u)
    sign("U_S", "CLIENT USER", 2.0, (0, -0.25, 2.65), ms, ms["sky"], cols["actors"], p=u)

    atk = box("SSRF_Attacker", (2.6, 1.7, 0.16), (4.8, -5.8, 0.2), ms["curb"], cols["actors"])
    box("A_W", (2.3, 0.5, 2.1), (0, -0.5, 1.1), ms["brick"], cols["actors"], p=atk)
    sign("A_S", "SSRF ATTACKER", 2.1, (0, -0.25, 2.65), ms, ms["orange"], cols["actors"], p=atk)

    srv = box("Web_Webhook_Server", (2.5, 1.7, 2.4), (0, -0.2, 1.38), ms["plaster"], cols["core"])
    box("Srv_B", (2.7, 1.9, 0.24), (0, 0, -1.1), ms["brick"], cols["core"], p=srv)
    sign("Srv_S", "WEBHOOK API", 2.2, (0, -0.88, 1.95), ms, ms["royal"], cols["core"], p=srv)

    fw = box("Fetch_Worker_Engine", (2.0, 1.5, 2.2), (3.8, 0.2, 1.28), ms["alum"], cols["core"])
    box("FW_C", (2.1, 1.6, 0.26), (0, 0, 1.15), ms["iron"], cols["core"], p=fw)
    fw_ring = ring("FW_Spin", 1.3, 0.045, (0, 0, 0.2), ms["brass"], cols["core"], p=fw)
    sign("FW_S", "URL FETCHER", 2.1, (0, -0.78, 1.85), ms, ms["yellow"], cols["core"], p=fw)

    egress = box("Egress_Firewall_Gate", (3.8, 0.22, 1.95), (0.0, 2.8, 1.15), ms["emerald"], cols["core"])
    txt("Eg_Txt", "DENY 169.254/10.*", 0.26, (0, -0.15, 0), ms["white"], cols["core"], p=egress)
    egress.scale = (0.001, 0.001, 0.001)

    meta = cyl("Cloud_Metadata_Service", 1.45, 2.4, (-3.2, 5.6, 1.38), ms["coral"], cols["priv"], v=12)
    sign("Meta_S", "169.254.169.254", 2.4, (0, -1.5, 1.92), ms, ms["coral"], cols["priv"], p=meta)

    adm = cyl("Internal_Admin_Vault", 1.45, 2.4, (3.2, 5.6, 1.38), ms["alum"], cols["priv"], v=16)
    sphere("Adm_D", 1.42, (0, 0, 1.2), ms["roof"], cols["priv"], p=adm, sc=(1, 1, 0.45))
    sign("Adm_S", "INTERNAL ADMIN", 2.3, (0, -1.5, 1.92), ms, ms["purple"], cols["priv"], p=adm)

    url_p = box("URL_Fetch_Payload", (0.68, 0.56, 0.48), (-4.8, -4.6, 1.2), ms["sky"], cols["tok"])
    leak = cyl("IAM_Secret_Leak", 0.36, 0.56, (-3.2, 5.6, 1.3), ms["coral"], cols["tok"], v=8)
    leak.scale = (0.001, 0.001, 0.001)
    return {"fw_ring": fw_ring, "egress": egress, "url_p": url_p, "leak": leak}


class Rec:
    def __init__(self, n, s, e):
        self.n, self.s, self.e, self.acts = n, s, e, {}

    def key(self, obj, off, loc=None, rot=None, scale=None):
        ad = obj.animation_data or obj.animation_data_create()
        if obj not in self.acts:
            a = bpy.data.actions.new(f"{obj.name}__{self.n}")
            ad.action = a
            if hasattr(a, "slots"):
                ad.action_slot = a.slots.new(id_type="OBJECT", name=obj.name)
            self.acts[obj] = a
        else:
            ad.action = self.acts[obj]
            if hasattr(ad.action, "slots") and ad.action.slots:
                ad.action_slot = ad.action.slots[0]
        f = self.s + off
        if loc is not None:
            obj.location = loc; obj.keyframe_insert("location", frame=f)
        if rot is not None:
            obj.rotation_euler = rot; obj.keyframe_insert("rotation_euler", frame=f)
        if scale is not None:
            obj.scale = scale; obj.keyframe_insert("scale", frame=f)

    def done(self):
        for o, a in self.acts.items():
            ad = o.animation_data
            tr = ad.nla_tracks.new(); tr.name = self.n
            st = tr.strips.new(self.n, self.s, a)
            st.action_frame_start, st.action_frame_end, st.extrapolation = self.s, self.e, "NOTHING"
            ad.action = None


def base(r, a):
    r.key(a["fw_ring"], 0, rot=(0, 0, 0), scale=(1, 1, 1))
    r.key(a["egress"], 0, scale=(0.001, 0.001, 0.001))
    r.key(a["url_p"], 0, (-4.8, -4.6, 1.2), scale=(1, 1, 1))
    r.key(a["leak"], 0, (-3.2, 5.6, 1.3), scale=(0.001, 0.001, 0.001))


def animate_all(a):
    r1 = Rec("Normal_External_Fetch", 1, 180)
    base(r1, a)
    r1.key(a["url_p"], 45, (0, -0.2, 1.25)); r1.key(a["url_p"], 110, (3.2, 0.2, 1.25))
    r1.key(a["fw_ring"], 95, rot=(0, 0, math.tau)); r1.key(a["url_p"], 170, (-4.8, -4.6, 1.2))
    r1.done()

    r2 = Rec("SSRF_Metadata_Pivot", 201, 380)
    base(r2, a)
    r2.key(a["url_p"], 0, (4.8, -4.6, 1.2)); r2.key(a["url_p"], 55, (0, -0.2, 1.25))
    r2.key(a["url_p"], 115, (3.2, 0.2, 1.25)); r2.key(a["url_p"], 175, (-3.2, 4.5, 1.25))
    r2.done()

    r3 = Rec("Internal_Secret_Extraction", 401, 580)
    base(r3, a)
    r3.key(a["url_p"], 0, (-3.2, 4.5, 1.25))
    r3.key(a["leak"], 15, (-3.2, 4.5, 1.35), scale=(1.15, 1.15, 1.15))
    r3.key(a["leak"], 90, (0, 0, 1.4)); r3.key(a["leak"], 170, (4.8, -4.6, 1.35))
    r3.done()

    r4 = Rec("Allowlist_Egress_Block_Fix", 601, 780)
    base(r4, a); r4.key(a["egress"], 20, scale=(0.001, 0.001, 0.001)); r4.key(a["egress"], 115, scale=(1.05, 1.05, 1.05)); r4.done()

    r5 = Rec("Verified_SSRF_Blocked", 801, 980)
    base(r5, a)
    r5.key(a["egress"], 0, scale=(1.05, 1.05, 1.05))
    r5.key(a["url_p"], 0, (4.8, -4.6, 1.2)); r5.key(a["url_p"], 75, (0, 2.0, 1.25)); r5.key(a["url_p"], 145, (4.8, -4.6, 1.2), scale=(0.6, 0.6, 0.6))
    r5.done()


def build_scene():
    clear()
    cols = {k: get_col(n) for k, n in [("stage", "01_Stage"), ("actors", "02_Actors"), ("core", "03_Core"), ("priv", "04_Internal"), ("tok", "05_Tokens"), ("st", "06_Studio")]}
    acts = build_scene_objects(mats(), cols)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("SSRF_W"); sc.world = w
    if getattr(w, "node_tree", None) is None and hasattr(w, "use_nodes"):
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = PALETTE["sky_bg"]
    s = bpy.data.lights.new("Sun", "SUN"); s.energy = 2.6
    so = bpy.data.objects.new("Sun", s); link(so, cols["st"]); so.rotation_euler = (math.radians(46), math.radians(18), math.radians(28))
    cd = bpy.data.cameras.new("Main_Camera"); cd.lens = 32
    co = bpy.data.objects.new("Main_Camera", cd); link(co, cols["st"]); co.location = (0, -18.8, 11.6)
    co.rotation_euler = (Vector((0, 0.2, 1)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera, sc.render.engine, sc.render.fps, sc.frame_start, sc.frame_end = co, "BLENDER_EEVEE", FPS, 1, 980
    animate_all(acts)
    for f, l in TIMELINE_MARKERS:
        sc.timeline_markers.new(name=l, frame=f)
    sc.frame_set(1)
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    bp = Path(r"d:\animation\owasp-3d-explorer\blender\projects\ssrf.blend")
    bp.parent.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(bp))


if __name__ == "__main__":
    build_scene()
    if "--" in sys.argv and "--export-glb" in sys.argv[sys.argv.index("--") + 1 :]:
        ex = sys.argv[sys.argv.index("--") + 1 :]
        out = Path(ex[ex.index("--export-glb") + 1]).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_merge_animation="NLA_TRACK", export_anim_slide_to_zero=True, export_materials="EXPORT", export_cameras=True, export_apply=True, export_draco_mesh_compression_enable=False, export_draco_mesh_compression_level=6)
