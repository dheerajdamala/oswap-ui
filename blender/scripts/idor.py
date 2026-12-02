"""
OWASP 3D Explorer — Lesson 16: Insecure Direct Object Reference (IDOR)
Canonical Objects (9): User_Alice_Invoice, User_Bob_Victim, Web_Invoice_Portal,
UUID_Lookup_Engine, Ownership_ACL_Verifier, Invoice_Archive_Vault,
Invoice_1001_Alice, Invoice_1002_Bob, IDOR_Request_Badge
Clips: Normal_Invoice_Lookup, Numeric_ID_Tampering, Bob_Invoice_Leak,
Ownership_ACL_And_UUID_Fix, Verified_IDOR_Blocked
"""
from __future__ import annotations
import math, sys
from pathlib import Path
import bmesh, bpy
from mathutils import Vector

FPS = 24
PALETTE = {
    "sky_bg": (0.74, 0.84, 0.98, 1.0), "stone": (0.26, 0.29, 0.35, 1.0), "paving": (0.62, 0.54, 0.44, 1.0), "curb": (0.44, 0.41, 0.37, 1.0),
    "plaster": (0.80, 0.69, 0.50, 1.0), "brick": (0.52, 0.14, 0.08, 1.0), "roof": (0.05, 0.08, 0.16, 1.0), "alum": (0.52, 0.56, 0.62, 1.0),
    "iron": (0.04, 0.05, 0.07, 1.0), "sky": (0.04, 0.32, 0.78, 1.0), "royal": (0.02, 0.13, 0.56, 1.0), "emerald": (0.02, 0.42, 0.16, 1.0),
    "yellow": (0.88, 0.48, 0.02, 1.0), "orange": (0.86, 0.20, 0.02, 1.0), "coral": (0.76, 0.06, 0.08, 1.0),
    "purple": (0.22, 0.09, 0.58, 1.0), "white": (0.86, 0.84, 0.78, 1.0), "ink": (0.02, 0.03, 0.06, 1.0),
}


def clear():
    bpy.context.scene.timeline_markers.clear()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    for db in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for i in list(db):
            if i.users == 0: db.remove(i)


def get_col(n):
    c = bpy.data.collections.get(n)
    if not c: c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c


def link(o, c):
    for ex in list(o.users_collection): ex.objects.unlink(o)
    c.objects.link(o)


def mats():
    out = {}
    for k, bc in PALETTE.items():
        m = bpy.data.materials.new(f"IDOR_{k}"); m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = bc
        bs.inputs["Metallic"].default_value = 0.82 if k == "alum" else (0.65 if k == "iron" else 0.0)
        bs.inputs["Roughness"].default_value = 0.28 if k == "alum" else 0.45
        if k in ("emerald", "coral"):
            bs.inputs["Emission Color"].default_value = bc; bs.inputs["Emission Strength"].default_value = 0.14
        out[k] = m
    return out


def box(n, sz, loc, m, c, bev=0.025, p=None):
    me, bm = bpy.data.meshes.new(n + "_M"), bmesh.new()
    bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); link(o, c); o.location = loc; o.data.materials.append(m)
    if p: o.parent = p
    return o


def cyl(n, r, d, loc, m, c, v=24, p=None, r2=None):
    me, bm = bpy.data.meshes.new(n + "_M"), bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=v, radius1=r, radius2=(r if r2 is None else r2), depth=d)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.015, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); link(o, c); o.location = loc; o.data.materials.append(m)
    if p: o.parent = p
    return o


def sign(n, t, w, loc, ms, fm, c, p=None):
    fr = box(n + "_F", (w + 0.14, 0.12, 0.52), loc, fm, c, p=p)
    box(n + "_P", (w, 0.14, 0.4), (0, -0.01, 0), ms["white"], c, bev=0.01, p=fr)
    cv = bpy.data.curves.new(n + "_C", "FONT"); cv.body, cv.align_x, cv.align_y, cv.size, cv.extrude = t, "CENTER", "CENTER", 0.22, 0.02
    to = bpy.data.objects.new(n + "_T", cv); c.objects.link(to); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(to.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    bpy.data.objects.remove(to, do_unlink=True); bpy.data.curves.remove(cv)
    tx = bpy.data.objects.new(n + "_Tx", me); link(tx, c); tx.location = (0, -0.09, 0); tx.rotation_euler = (math.radians(90), 0, 0); tx.data.materials.append(ms["ink"]); tx.parent = fr


class Rec:
    def __init__(self, n, s, e): self.n, self.s, self.e, self.acts = n, s, e, {}
    def key(self, o, off, loc=None, sc=None):
        ad = o.animation_data or o.animation_data_create()
        if o not in self.acts:
            a = bpy.data.actions.new(f"{o.name}__{self.n}"); ad.action = a
            if hasattr(a, "slots"): ad.action_slot = a.slots.new(id_type="OBJECT", name=o.name)
            self.acts[o] = a
        else:
            ad.action = self.acts[o]
            if hasattr(ad.action, "slots") and ad.action.slots: ad.action_slot = ad.action.slots[0]
        f = self.s + off
        if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
        if sc is not None: o.scale = sc; o.keyframe_insert("scale", frame=f)
    def done(self):
        for o, a in self.acts.items():
            ad = o.animation_data; tr = ad.nla_tracks.new(); tr.name = self.n
            st = tr.strips.new(self.n, self.s, a); st.action_frame_start, st.action_frame_end, st.extrapolation = self.s, self.e, "NOTHING"; ad.action = None


def build_scene():
    clear()
    st, ac, cr, tk, cam = get_col("01_Stage"), get_col("02_Actors"), get_col("03_Portal"), get_col("04_Tokens"), get_col("05_Studio")
    ms = mats()
    cyl("Stage_T", 12.6, 0.9, (0, 0, -0.45), ms["stone"], st, v=64, r2=12.2)
    cyl("Stage_P", 11.9, 0.14, (0, 0, 0.03), ms["paving"], st, v=64)

    al = box("User_Alice_Invoice", (2.6, 1.7, 0.16), (-4.8, -5.8, 0.2), ms["curb"], ac); box("Al_W", (2.3, 0.5, 2.1), (0, -0.5, 1.1), ms["plaster"], ac, p=al); sign("Al_S", "ALICE #1001", 2.0, (0, -0.25, 2.65), ms, ms["sky"], ac, p=al)
    bo = box("User_Bob_Victim", (2.6, 1.7, 0.16), (4.8, -5.8, 0.2), ms["curb"], ac); box("Bo_W", (2.3, 0.5, 2.1), (0, -0.5, 1.1), ms["plaster"], ac, p=bo); sign("Bo_S", "BOB #1002", 2.0, (0, -0.25, 2.65), ms, ms["emerald"], ac, p=bo)

    por = box("Web_Invoice_Portal", (2.5, 1.7, 2.4), (0, -0.5, 1.38), ms["plaster"], cr); sign("Por_S", "INVOICES API", 2.2, (0, -0.88, 1.95), ms, ms["royal"], cr, p=por)
    uu = box("UUID_Lookup_Engine", (2.0, 1.5, 2.2), (-3.8, 1.6, 1.28), ms["alum"], cr); sign("Uu_S", "OBJECT LOOKUP", 2.2, (0, -0.78, 1.85), ms, ms["yellow"], cr, p=uu)
    acl = box("Ownership_ACL_Verifier", (3.2, 0.22, 1.95), (0, 2.6, 1.15), ms["purple"], cr); acl.scale = (0.001, 0.001, 0.001)
    vlt = cyl("Invoice_Archive_Vault", 1.55, 2.5, (0, 6.0, 1.48), ms["alum"], cr, v=16); sign("Vlt_S", "INVOICE VAULT", 2.3, (0, -1.62, 2.02), ms, ms["royal"], cr, p=vlt)
    inv1 = box("Invoice_1001_Alice", (0.95, 0.56, 0.85), (-2.0, -1.2, -0.65), ms["sky"], cr, p=vlt)
    inv2 = box("Invoice_1002_Bob", (0.95, 0.56, 0.85), (2.0, -1.2, -0.65), ms["emerald"], cr, p=vlt)
    req = box("IDOR_Request_Badge", (0.68, 0.54, 0.48), (-4.8, -4.5, 1.2), ms["sky"], tk)

    for cname, s, e, fn in [("Normal_Invoice_Lookup", 1, 180, lambda r: (r.key(req, 50, (0, -0.5, 1.25)), r.key(req, 120, (-2.0, 4.6, 1.25)), r.key(inv1, 130, (-2.0, -1.8, -0.25)), r.key(req, 175, (-4.8, -4.5, 1.2)))),
                            ("Numeric_ID_Tampering", 201, 380, lambda r: (r.key(req, 30, (0, -0.5, 1.25), sc=(1.2, 1.2, 1.2)), r.key(req, 145, (2.0, 3.8, 1.25)))),
                            ("Bob_Invoice_Leak", 401, 580, lambda r: (r.key(inv2, 35, (2.0, -2.1, -0.15)), r.key(req, 120, (-4.8, -4.5, 1.35)))),
                            ("Ownership_ACL_And_UUID_Fix", 601, 780, lambda r: (r.key(acl, 15, sc=(0.001, 0.001, 0.001)), r.key(acl, 110, sc=(1.05, 1.05, 1.05)))),
                            ("Verified_IDOR_Blocked", 801, 980, lambda r: (r.key(acl, 0, sc=(1.05, 1.05, 1.05)), r.key(req, 65, (0, 1.6, 1.25)), r.key(req, 140, (-4.8, -4.5, 1.2), sc=(0.6, 0.6, 0.6))))]:
        r = Rec(cname, s, e)
        r.key(acl, 0, sc=(0.001, 0.001, 0.001)); r.key(req, 0, (-4.8, -4.5, 1.2), sc=(1, 1, 1)); r.key(inv1, 0, (-2.0, -1.2, -0.65)); r.key(inv2, 0, (2.0, -1.2, -0.65))
        fn(r); r.done()

    sc = bpy.context.scene
    w = bpy.data.worlds.new("IDOR_W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = PALETTE["sky_bg"]
    su = bpy.data.lights.new("Sun", "SUN"); su.energy = 2.6; so = bpy.data.objects.new("Sun", su); link(so, cam); so.rotation_euler = (math.radians(46), math.radians(18), math.radians(28))
    cd = bpy.data.cameras.new("Main_Camera"); cd.lens = 32; co = bpy.data.objects.new("Main_Camera", cd); link(co, cam); co.location = (0, -18.8, 11.6)
    co.rotation_euler = (Vector((0, 0.2, 1)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera, sc.render.engine, sc.render.fps, sc.frame_start, sc.frame_end = co, "BLENDER_EEVEE", FPS, 1, 980
    for f, l in [(1, "01_Own_1001"), (201, "02_Tamper_1002"), (401, "03_Bob_Leaked"), (601, "04_ACL_Active"), (801, "05_403_Denied")]:
        sc.timeline_markers.new(name=l, frame=f)
    sc.frame_set(1)
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    bp = Path(r"d:\animation\owasp-3d-explorer\blender\projects\idor.blend"); bp.parent.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(bp))


if __name__ == "__main__":
    build_scene()
    if "--" in sys.argv and "--export-glb" in sys.argv[sys.argv.index("--") + 1 :]:
        ex = sys.argv[sys.argv.index("--") + 1 :]
        out = Path(ex[ex.index("--export-glb") + 1]).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_merge_animation="NLA_TRACK", export_anim_slide_to_zero=True, export_materials="EXPORT", export_cameras=True, export_apply=True, export_draco_mesh_compression_enable=False, export_draco_mesh_compression_level=6)
