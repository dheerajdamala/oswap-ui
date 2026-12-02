"""
OWASP 3D Explorer — Lesson 20: Race Conditions & TOCTOU
Canonical Objects (9): Normal_Buyer, Concurrent_Attacker, Checkout_Race_API,
Balance_Check_Gate, Vault_Debit_Engine, Mutex_Tx_Lock, Coupon_Balance_Drawer,
Race_Thread_A, Race_Thread_B
Clips: Single_Valid_Redeem, Concurrent_Double_Spend, Balance_Overdraw_Impact,
Atomic_Row_Lock_Fix, Verified_Mutex_Serialization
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
        m = bpy.data.materials.new(f"TOC_{k}"); m.use_nodes = True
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
    st, ac, cr, tk, cam = get_col("01_Stage"), get_col("02_Actors"), get_col("03_TOCTOU"), get_col("04_Tokens"), get_col("05_Studio")
    ms = mats()
    cyl("Stage_T", 12.6, 0.9, (0, 0, -0.45), ms["stone"], st, v=64, r2=12.2)
    cyl("Stage_P", 11.9, 0.14, (0, 0, 0.03), ms["paving"], st, v=64)

    buy = box("Normal_Buyer", (2.6, 1.7, 0.16), (-4.8, -5.8, 0.2), ms["curb"], ac)
    box("Buy_W", (2.3, 0.55, 2.1), (0, -0.5, 1.1), ms["plaster"], ac, p=buy)
    box("Buy_Trim", (2.5, 0.72, 0.16), (0, -0.5, 2.2), ms["sky"], ac, p=buy)
    sign("Buy_S", "SINGLE REDEEM", 2.1, (0, -0.25, 2.7), ms, ms["sky"], ac, p=buy)

    att = box("Concurrent_Attacker", (2.6, 1.7, 0.16), (4.8, -5.8, 0.2), ms["curb"], ac)
    box("Att_W", (2.3, 0.55, 2.1), (0, -0.5, 1.1), ms["brick"], ac, p=att)
    box("Att_Trim", (2.5, 0.72, 0.16), (0, -0.5, 2.2), ms["orange"], ac, p=att)
    sign("Att_S", "PARALLEL x10", 2.1, (0, -0.25, 2.7), ms, ms["orange"], ac, p=att)

    api = box("Checkout_Race_API", (2.6, 1.6, 2.3), (0, -1.0, 1.33), ms["plaster"], cr)
    sign("Api_S", "POST /redeem", 2.1, (0, -0.84, 1.9), ms, ms["royal"], cr, p=api)

    chk = box("Balance_Check_Gate", (2.3, 1.4, 2.1), (-2.2, 2.3, 1.25), ms["yellow"], cr)
    sign("Chk_S", "TIME OF CHECK", 2.1, (0, -0.74, 1.85), ms, ms["yellow"], cr, p=chk)

    deb = box("Vault_Debit_Engine", (2.3, 1.4, 2.1), (2.2, 2.3, 1.25), ms["orange"], cr)
    sign("Deb_S", "TIME OF USE", 2.0, (0, -0.74, 1.85), ms, ms["coral"], cr, p=deb)

    mtx = box("Mutex_Tx_Lock", (3.6, 0.2, 2.0), (0, 0.7, 1.2), ms["emerald"], cr)
    mtx.scale = (0.001, 0.001, 0.001)

    drw = cyl("Coupon_Balance_Drawer", 1.55, 2.5, (0, 6.0, 1.45), ms["alum"], cr, v=24)
    cyl("Drw_Band", 1.66, 0.25, (0, 0, 0.85), ms["yellow"], cr, v=24, p=drw)
    sign("Drw_S", "$100 BALANCE", 2.2, (0, -1.6, 2.0), ms, ms["purple"], cr, p=drw)

    ta = box("Race_Thread_A", (0.64, 0.54, 0.46), (-4.8, -4.5, 1.2), ms["sky"], tk)
    tb = box("Race_Thread_B", (0.64, 0.54, 0.46), (5.2, -4.5, 1.2), ms["coral"], tk)
    tb.scale = (0.001, 0.001, 0.001)

    for cname, s, e, fn in [
        ("Single_Valid_Redeem", 1, 180, lambda r: (r.key(ta, 45, (0, -1.0, 1.25)), r.key(ta, 100, (-2.2, 2.2, 1.3)), r.key(ta, 145, (2.2, 2.2, 1.3)), r.key(ta, 175, (0, 5.2, 1.35)))),
        ("Concurrent_Double_Spend", 201, 380, lambda r: (r.key(ta, 0, (4.3, -4.5, 1.2)), r.key(tb, 0, (5.3, -4.5, 1.2), sc=(1, 1, 1)), r.key(ta, 85, (-2.5, 2.2, 1.3)), r.key(tb, 85, (-1.7, 2.2, 1.3)), r.key(ta, 165, (1.8, 2.2, 1.35)), r.key(tb, 165, (2.6, 2.2, 1.35)))),
        ("Balance_Overdraw_Impact", 401, 580, lambda r: (r.key(ta, 0, (1.8, 2.2, 1.35)), r.key(tb, 0, (2.6, 2.2, 1.35), sc=(1, 1, 1)), r.key(ta, 110, (0, 5.2, 1.35), sc=(1.2, 1.2, 1.2)), r.key(tb, 110, (0.8, 5.2, 1.35), sc=(1.2, 1.2, 1.2)), r.key(tb, 170, (4.8, -4.5, 1.35)))),
        ("Atomic_Row_Lock_Fix", 601, 780, lambda r: (r.key(mtx, 15, sc=(0.001, 0.001, 0.001)), r.key(mtx, 110, sc=(1.05, 1.05, 1.05)))),
        ("Verified_Mutex_Serialization", 801, 980, lambda r: (r.key(mtx, 0, sc=(1.05, 1.05, 1.05)), r.key(ta, 0, (4.3, -4.5, 1.2)), r.key(tb, 0, (5.3, -4.5, 1.2), sc=(1, 1, 1)), r.key(ta, 90, (0, 5.2, 1.35)), r.key(tb, 90, (0.2, 0.35, 1.25)), r.key(tb, 155, (5.3, -4.5, 1.2), sc=(0.4, 0.4, 0.4)))),
    ]:
        r = Rec(cname, s, e)
        r.key(mtx, 0, sc=(0.001, 0.001, 0.001)); r.key(ta, 0, (-4.8, -4.5, 1.2), sc=(1, 1, 1)); r.key(tb, 0, (5.2, -4.5, 1.2), sc=(0.001, 0.001, 0.001))
        fn(r); r.done()

    sc = bpy.context.scene
    w = bpy.data.worlds.new("TOC_W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = PALETTE["sky_bg"]
    su = bpy.data.lights.new("Sun", "SUN"); su.energy = 2.6; so = bpy.data.objects.new("Sun", su); link(so, cam); so.rotation_euler = (math.radians(46), math.radians(18), math.radians(28))
    cd = bpy.data.cameras.new("Main_Camera"); cd.lens = 32; co = bpy.data.objects.new("Main_Camera", cd); link(co, cam); co.location = (0, -18.8, 11.6)
    co.rotation_euler = (Vector((0, 0.2, 1)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera, sc.render.engine, sc.render.fps, sc.frame_start, sc.frame_end = co, "BLENDER_EEVEE", FPS, 1, 980
    for f, l in [(1, "01_Single_Tx"), (201, "02_Concurrent_Check"), (401, "03_Double_Debit"), (601, "04_Atomic_Lock"), (801, "05_Race_Rejected")]:
        sc.timeline_markers.new(name=l, frame=f)
    sc.frame_set(1)
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    bp = Path(r"d:\animation\owasp-3d-explorer\blender\projects\toctou.blend"); bp.parent.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(bp))


if __name__ == "__main__":
    build_scene()
    if "--" in sys.argv and "--export-glb" in sys.argv[sys.argv.index("--") + 1 :]:
        ex = sys.argv[sys.argv.index("--") + 1 :]
        out = Path(ex[ex.index("--export-glb") + 1]).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_merge_animation="NLA_TRACK", export_anim_slide_to_zero=True, export_materials="EXPORT", export_cameras=True, export_apply=True, export_draco_mesh_compression_enable=False, export_draco_mesh_compression_level=6)
