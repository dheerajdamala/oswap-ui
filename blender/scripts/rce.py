"""
OWASP 3D Explorer — Lesson 18: OS Command Injection / Remote Code Execution (RCE)
Canonical Objects (9): Admin_Ping_User, RCE_Attacker, Network_Tool_API,
Shell_Exec_Spawn, Command_Argv_Guard, OS_Command_Shell, Host_Control_Core,
Command_Input_Packet, Shell_Output_Dump
Clips: Normal_Safe_Ping, Shell_Metachar_Injection, Arbitrary_Command_Exec,
Parameterized_ExecFile_Fix, Verified_RCE_Blocked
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
        m = bpy.data.materials.new(f"RCE_{k}"); m.use_nodes = True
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
    st, ac, cr, tk, cam = get_col("01_Stage"), get_col("02_Actors"), get_col("03_RCE"), get_col("04_Tokens"), get_col("05_Studio")
    ms = mats()
    cyl("Stage_T", 12.6, 0.9, (0, 0, -0.45), ms["stone"], st, v=64, r2=12.2)
    cyl("Stage_P", 11.9, 0.14, (0, 0, 0.03), ms["paving"], st, v=64)

    adm = box("Admin_Ping_User", (2.6, 1.7, 0.16), (-4.8, -5.8, 0.2), ms["curb"], ac)
    box("Adm_W", (2.3, 0.55, 2.1), (0, -0.5, 1.1), ms["plaster"], ac, p=adm)
    box("Adm_Roof", (2.5, 0.72, 0.16), (0, -0.5, 2.2), ms["royal"], ac, p=adm)
    sign("Adm_S", "ADMIN PING", 2.0, (0, -0.25, 2.7), ms, ms["sky"], ac, p=adm)

    att = box("RCE_Attacker", (2.6, 1.7, 0.16), (4.8, -5.8, 0.2), ms["curb"], ac)
    box("Att_W", (2.3, 0.55, 2.1), (0, -0.5, 1.1), ms["brick"], ac, p=att)
    box("Att_Roof", (2.5, 0.72, 0.16), (0, -0.5, 2.2), ms["iron"], ac, p=att)
    sign("Att_S", "; cat /etc/passwd", 2.3, (0, -0.25, 2.7), ms, ms["orange"], ac, p=att)

    api = box("Network_Tool_API", (2.5, 1.7, 2.4), (0, -0.8, 1.38), ms["plaster"], cr)
    box("Api_Base", (2.7, 1.9, 0.18), (0, 0, -1.16), ms["royal"], cr, p=api)
    sign("Api_S", "PING DIAGNOSTIC", 2.2, (0, -0.88, 1.95), ms, ms["royal"], cr, p=api)

    shl = box("Shell_Exec_Spawn", (2.2, 1.6, 2.35), (0, 2.3, 1.35), ms["orange"], cr)
    box("Shl_Stripe", (2.26, 1.64, 0.24), (0, 0, -0.7), ms["yellow"], cr, p=shl)
    sign("Shl_S", "/bin/sh -c", 2.1, (0, -0.82, 1.95), ms, ms["orange"], cr, p=shl)

    guard = box("Command_Argv_Guard", (3.2, 0.18, 2.0), (0, 0.85, 1.2), ms["emerald"], cr)
    guard.scale = (0.001, 0.001, 0.001)

    os_box = box("OS_Command_Shell", (2.1, 1.5, 2.2), (4.2, 2.3, 1.3), ms["iron"], cr)
    sign("Os_S", "SUBPROCESS", 2.0, (0, -0.78, 1.85), ms, ms["coral"], cr, p=os_box)

    core = cyl("Host_Control_Core", 1.55, 2.6, (0, 6.0, 1.5), ms["alum"], cr, v=24)
    cyl("Core_Ring", 1.68, 0.22, (0, 0, 0.9), ms["coral"], cr, v=24, p=core)
    sign("Core_S", "ROOT HOST", 2.1, (0, -1.6, 2.0), ms, ms["coral"], cr, p=core)

    pkt = box("Command_Input_Packet", (0.7, 0.56, 0.48), (-4.8, -4.5, 1.2), ms["sky"], tk)
    dmp = box("Shell_Output_Dump", (0.62, 0.62, 0.52), (0, 5.2, 1.3), ms["coral"], tk)
    dmp.scale = (0.001, 0.001, 0.001)

    for cname, s, e, fn in [
        ("Normal_Safe_Ping", 1, 180, lambda r: (r.key(pkt, 45, (0, -0.8, 1.25)), r.key(pkt, 135, (0, 2.2, 1.35)), r.key(pkt, 175, (-4.8, -4.5, 1.2)))),
        ("Shell_Metachar_Injection", 201, 380, lambda r: (r.key(pkt, 0, (4.8, -4.5, 1.2)), r.key(pkt, 65, (0, -0.8, 1.3)), r.key(pkt, 130, (0, 2.2, 1.35)), r.key(pkt, 175, (4.2, 2.3, 1.35)))),
        ("Arbitrary_Command_Exec", 401, 580, lambda r: (r.key(dmp, 0, (0, 5.2, 1.3), sc=(1.1, 1.1, 1.1)), r.key(dmp, 90, (4.2, 2.3, 1.4), sc=(1.15, 1.15, 1.15)), r.key(dmp, 165, (4.8, -4.5, 1.35), sc=(1.1, 1.1, 1.1)))),
        ("Parameterized_ExecFile_Fix", 601, 780, lambda r: (r.key(guard, 15, sc=(0.001, 0.001, 0.001)), r.key(guard, 110, sc=(1.05, 1.05, 1.05)))),
        ("Verified_RCE_Blocked", 801, 980, lambda r: (r.key(guard, 0, sc=(1.05, 1.05, 1.05)), r.key(pkt, 0, (4.8, -4.5, 1.2)), r.key(pkt, 80, (0, 0.55, 1.25)), r.key(pkt, 150, (4.8, -4.5, 1.2), sc=(0.45, 0.45, 0.45)))),
    ]:
        r = Rec(cname, s, e)
        r.key(guard, 0, sc=(0.001, 0.001, 0.001)); r.key(pkt, 0, (-4.8, -4.5, 1.2), sc=(1, 1, 1)); r.key(dmp, 0, (0, 5.2, 1.3), sc=(0.001, 0.001, 0.001))
        fn(r); r.done()

    sc = bpy.context.scene
    w = bpy.data.worlds.new("RCE_W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = PALETTE["sky_bg"]
    su = bpy.data.lights.new("Sun", "SUN"); su.energy = 2.6; so = bpy.data.objects.new("Sun", su); link(so, cam); so.rotation_euler = (math.radians(46), math.radians(18), math.radians(28))
    cd = bpy.data.cameras.new("Main_Camera"); cd.lens = 32; co = bpy.data.objects.new("Main_Camera", cd); link(co, cam); co.location = (0, -18.8, 11.6)
    co.rotation_euler = (Vector((0, 0.2, 1)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera, sc.render.engine, sc.render.fps, sc.frame_start, sc.frame_end = co, "BLENDER_EEVEE", FPS, 1, 980
    for f, l in [(1, "01_Safe_Ping"), (201, "02_Metachar_Split"), (401, "03_Shell_Control"), (601, "04_ExecFile_Argv"), (801, "05_RCE_Blocked")]:
        sc.timeline_markers.new(name=l, frame=f)
    sc.frame_set(1)
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    bp = Path(r"d:\animation\owasp-3d-explorer\blender\projects\rce.blend"); bp.parent.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(bp))


if __name__ == "__main__":
    build_scene()
    if "--" in sys.argv and "--export-glb" in sys.argv[sys.argv.index("--") + 1 :]:
        ex = sys.argv[sys.argv.index("--") + 1 :]
        out = Path(ex[ex.index("--export-glb") + 1]).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_merge_animation="NLA_TRACK", export_anim_slide_to_zero=True, export_materials="EXPORT", export_cameras=True, export_apply=True, export_draco_mesh_compression_enable=False, export_draco_mesh_compression_level=6)
