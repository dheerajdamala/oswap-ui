"""
OWASP 3D Explorer — Lesson 12: Cross-Site Request Forgery (CSRF)
Procedural Rich-Color Blender Diorama & Multi-Clip NLA Generator (Blender 4.x / 5.3+).

Canonical Objects (9):
  - Victim_Alice_Browser
  - Evil_Promo_Site
  - Session_Cookie_Tag
  - Bank_Transfer_API
  - Transfer_Authorization_Gate
  - CSRF_Token_Guard
  - Account_Ledger_Vault
  - Forged_Form_Request
  - Authorized_Transfer_Slip

Clips:
  1. Normal_Bank_Transfer (1..180)
  2. Evil_Page_Auto_Submit (201..380)
  3. Ambient_Cookie_Transfer (401..580)
  4. CSRF_Token_And_SameSite_Fix (601..780)
  5. Verified_CSRF_Rejection (801..980)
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
    ("Normal_Bank_Transfer", 1, 180, "Alice intentionally submits transfer slip directly to Bank Transfer API"),
    ("Evil_Page_Auto_Submit", 201, 380, "Alice visits Evil Promo Site which silently auto-submits forged form"),
    ("Ambient_Cookie_Transfer", 401, 580, "Browser attaches Alice's ambient Session Cookie Tag, draining vault"),
    ("CSRF_Token_And_SameSite_Fix", 601, 780, "CSRF Token Guard + SameSite=Strict cookie barrier lock the transfer gate"),
    ("Verified_CSRF_Rejection", 801, 980, "Forged cross-site request is missing token and bounces off 403 CSRF Guard"),
]

TIMELINE_MARKERS: List[Tuple[int, str]] = [
    (1, "01_Alice_Sends_Transfer"),
    (120, "01_Vault_Updated"),
    (201, "02_Evil_Site_Loaded"),
    (310, "02_Hidden_Form_Posts"),
    (401, "03_Browser_Adds_Cookie"),
    (520, "03_Unauthorized_Transfer"),
    (601, "04_CSRF_Token_On"),
    (710, "04_SameSite_Strict_Set"),
    (801, "05_Forged_Post_Blocked"),
    (920, "05_Balance_Safe"),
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
    "foliage_lt": (0.12, 0.50, 0.15, 1.0),
    "skin_warm": (0.76, 0.45, 0.30, 1.0),
    "sky_blue": (0.04, 0.32, 0.78, 1.0),
    "royal_blue": (0.02, 0.13, 0.56, 1.0),
    "cyan": (0.02, 0.58, 0.68, 1.0),
    "emerald": (0.02, 0.42, 0.16, 1.0),
    "yellow": (0.88, 0.48, 0.02, 1.0),
    "orange": (0.86, 0.20, 0.02, 1.0),
    "coral": (0.76, 0.06, 0.08, 1.0),
    "purple": (0.22, 0.09, 0.58, 1.0),
    "white": (0.86, 0.84, 0.78, 1.0),
    "glass": (0.18, 0.62, 0.85, 1.0),
    "ink_navy": (0.02, 0.03, 0.06, 1.0),
}


def clear_scene():
    bpy.context.scene.timeline_markers.clear()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for db in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for i in list(db):
            if i.users == 0:
                db.remove(i)


def get_col(name: str):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def link(obj, col):
    for ex in list(obj.users_collection):
        ex.objects.unlink(obj)
    col.objects.link(obj)


def pbr(name: str, bc, met=0.0, rough=0.45, ec=None, es=0.0, a=1.0, tr=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name=name)
    if getattr(m, "node_tree", None) is None and hasattr(m, "use_nodes"):
        m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = bc
    bsdf.inputs["Metallic"].default_value = met
    bsdf.inputs["Roughness"].default_value = rough
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = a
    if "Transmission Weight" in bsdf.inputs and tr > 0:
        bsdf.inputs["Transmission Weight"].default_value = tr
    if "Emission Color" in bsdf.inputs and ec is not None:
        bsdf.inputs["Emission Color"].default_value = ec
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = es
    return m


def build_materials():
    return {
        "stone": pbr("CSRF_Stone", PALETTE["stone_base"], rough=0.78),
        "paving": pbr("CSRF_Paving", PALETTE["paving_warm"], rough=0.72),
        "curb": pbr("CSRF_Curb", PALETTE["curb_stone"], rough=0.65),
        "plaster": pbr("CSRF_Plaster", PALETTE["plaster_cream"], rough=0.68),
        "brick": pbr("CSRF_Brick", PALETTE["brick_warm"], rough=0.76),
        "roof": pbr("CSRF_Roof", PALETTE["roof_slate"], met=0.15, rough=0.45),
        "alum": pbr("CSRF_Alum", PALETTE["aluminum"], met=0.82, rough=0.28),
        "iron": pbr("CSRF_Iron", PALETTE["dark_iron"], met=0.65, rough=0.38),
        "copper": pbr("CSRF_Copper", PALETTE["copper"], met=0.90, rough=0.22),
        "brass": pbr("CSRF_Brass", PALETTE["brass"], met=0.88, rough=0.24),
        "wood": pbr("CSRF_Wood", PALETTE["wood_warm"], rough=0.70),
        "foliage": pbr("CSRF_Fol", PALETTE["foliage"], rough=0.75),
        "foliage_lt": pbr("CSRF_FolLt", PALETTE["foliage_lt"], rough=0.70),
        "skin": pbr("CSRF_Skin", PALETTE["skin_warm"], rough=0.52),
        "glass": pbr("CSRF_Glass", PALETTE["glass"], rough=0.08, a=0.42, tr=0.62),
        "sky": pbr("CSRF_Sky", PALETTE["sky_blue"], rough=0.32),
        "royal": pbr("CSRF_Royal", PALETTE["royal_blue"], rough=0.30),
        "cyan": pbr("CSRF_Cyan", PALETTE["cyan"], rough=0.30),
        "emerald": pbr("CSRF_Em", PALETTE["emerald"], rough=0.28, ec=PALETTE["emerald"], es=0.12),
        "yellow": pbr("CSRF_Yel", PALETTE["yellow"], rough=0.30),
        "orange": pbr("CSRF_Org", PALETTE["orange"], rough=0.30),
        "coral": pbr("CSRF_Cor", PALETTE["coral"], rough=0.26, ec=PALETTE["coral"], es=0.16),
        "purple": pbr("CSRF_Pur", PALETTE["purple"], rough=0.30),
        "white": pbr("CSRF_Wht", PALETTE["white"], rough=0.35),
        "ink": pbr("CSRF_Ink", PALETTE["ink_navy"], rough=0.35),
    }


def sphere(n, r, loc, m, c, p=None, sc=(1, 1, 1)):
    me = bpy.data.meshes.new(n + "_M")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=r)
    bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(n, me)
    link(o, c)
    o.location = loc
    o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def box(n, sz, loc, m, c, bev=0.025, p=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(n + "_M")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(n, me)
    link(o, c)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def cyl(n, r, d, loc, m, c, v=24, p=None, rot=(0, 0, 0), bev=0.015, r2=None):
    me = bpy.data.meshes.new(n + "_M")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=v, radius1=r, radius2=(r if r2 is None else r2), depth=d)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(n, me)
    link(o, c)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def ring(n, maj, mr, loc, m, c, seg=28, p=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(n + "_M")
    bm = bmesh.new()
    rv = [[bm.verts.new((math.cos(math.tau * i / seg) * (maj + math.cos(math.tau * j / 10) * mr), math.sin(math.tau * i / seg) * (maj + math.cos(math.tau * j / 10) * mr), math.sin(math.tau * j / 10) * mr)) for j in range(10)] for i in range(seg)]
    for i in range(seg):
        for j in range(10):
            bm.faces.new((rv[i][j], rv[(i + 1) % seg][j], rv[(i + 1) % seg][(j + 1) % 10], rv[i][(j + 1) % 10]))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(n, me)
    link(o, c)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def txt(n, t, sz, loc, m, c, p=None, rot=(math.radians(82), 0, 0)):
    cv = bpy.data.curves.new(name=n + "_TC", type="FONT")
    cv.body, cv.align_x, cv.align_y, cv.size, cv.extrude, cv.resolution_u = t, "CENTER", "CENTER", sz, 0.022, 3
    to = bpy.data.objects.new(n + "_Tmp", cv)
    c.objects.link(to)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(to.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    bpy.data.objects.remove(to, do_unlink=True)
    bpy.data.curves.remove(cv)
    o = bpy.data.objects.new(n, me)
    link(o, c)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def sign(n, t, w, loc, bm, tm, fm, c, p=None, ts=0.23):
    fr = box(n + "_F", (w + 0.14, 0.12, 0.54), loc, fm, c, bev=0.02, p=p)
    box(n + "_P", (w, 0.14, 0.42), (0, -0.01, 0), bm, c, bev=0.01, p=fr)
    txt(n + "_T", t, ts, (0, -0.09, 0), tm, c, p=fr, rot=(math.radians(90), 0, 0))
    return fr


def pipe(n, s, e, r, m, c, p=None):
    v1, v2 = Vector(s), Vector(e)
    d = v2 - v1
    mid = (v1 + v2) * 0.5
    return cyl(n, r, d.length, (mid.x, mid.y, mid.z), m, c, v=14, rot=tuple(d.normalized().to_track_quat("Z", "Y").to_euler()), bev=0.0, p=p)


def awning(n, w, d, loc, ma, mb, c, p=None, st=5):
    sw = w / st
    for i in range(st):
        box(f"{n}_{i}", (sw * 0.98, d, 0.08), (loc[0] - w * 0.5 + sw * (i + 0.5), loc[1], loc[2]), ma if i % 2 == 0 else mb, c, bev=0.01, p=p, rot=(math.radians(22), 0, 0))


def char(px, loc, sm, ms, c, p, atk=False):
    lx, ly, lz = loc
    cyl(f"{px}_Tor", 0.25, 0.54, (lx, ly, lz + 0.3), sm, c, v=20, p=p, bev=0.05, r2=0.21)
    cyl(f"{px}_Col", 0.22, 0.08, (lx, ly, lz + 0.56), ms["white"], c, v=20, p=p)
    sphere(f"{px}_Hd", 0.24, (lx, ly, lz + 0.85), ms["skin"], c, p=p)
    if atk:
        box(f"{px}_Vs", (0.34, 0.08, 0.08), (lx, ly + 0.22, lz + 0.88), ms["iron"], c, bev=0.015, p=p)
        sphere(f"{px}_Bn", 0.25, (lx, ly - 0.02, lz + 0.94), sm, c, p=p, sc=(1, 1, 0.72))
    else:
        sphere(f"{px}_Cp", 0.25, (lx, ly - 0.03, lz + 0.93), sm, c, p=p, sc=(1.02, 1.02, 0.78))


def build_stage(ms, c):
    cyl("Stage_Turntable", 12.6, 0.9, (0, 0, -0.45), ms["stone"], c, v=64, bev=0.06, r2=12.2)
    cyl("Stage_Plaza", 11.9, 0.14, (0, 0, 0.03), ms["paving"], c, v=64, bev=0.02)
    ring("Stage_Curb_Rim", 11.95, 0.14, (0, 0, 0.08), ms["curb"], c, seg=64)
    for i, pos in enumerate([(-9.2, -1.2, 0), (9.2, 1.2, 0)]):
        cyl(f"T_{i}_Pl", 0.72, 0.22, (pos[0], pos[1], 0.11), ms["curb"], c, v=20, r2=0.76)
        cyl(f"T_{i}_Tr", 0.16, 1.5, (pos[0], pos[1], 0.85), ms["wood"], c, v=12, r2=0.11)
        sphere(f"T_{i}_Lf", 0.8, (pos[0], pos[1], 2.05), ms["foliage"], c)
    for nm, p1, p2, mt in [("P1", (-4.8, -5.2, 0.11), (0, -0.4, 0.11), ms["sky"]), ("P2", (4.8, -5.2, 0.11), (0, -0.4, 0.11), ms["orange"]), ("P3", (0, 0.6, 0.11), (0, 5.4, 0.11), ms["emerald"])]:
        pipe(nm, p1, p2, 0.06, mt, c)


def build_scene_objects(ms, cols):
    alice = box("Victim_Alice_Browser", (2.7, 1.8, 0.16), (-4.8, -5.8, 0.2), ms["curb"], cols["actors"], bev=0.03)
    box("Alice_W", (2.4, 0.55, 2.2), (0, -0.58, 1.15), ms["plaster"], cols["actors"], p=alice)
    awning("Alice_A", 2.3, 0.72, (0, -0.05, 2.15), ms["sky"], ms["white"], cols["actors"], p=alice)
    char("Alice_CSRF", (0, -0.1, 0.52), ms["sky"], ms, cols["actors"], alice)
    sign("Alice_S", "ALICE BROWSER", 2.1, (0, -0.25, 2.75), ms["white"], ms["ink"], ms["sky"], cols["actors"], p=alice, ts=0.22)

    evil = box("Evil_Promo_Site", (2.7, 1.8, 0.16), (4.8, -5.8, 0.2), ms["curb"], cols["actors"], bev=0.03)
    box("Evil_W", (2.4, 0.55, 2.2), (0, -0.58, 1.15), ms["brick"], cols["actors"], p=evil)
    awning("Evil_A", 2.3, 0.72, (0, -0.05, 2.15), ms["orange"], ms["white"], cols["actors"], p=evil)
    char("Evil_CSRF", (0, -0.1, 0.52), ms["orange"], ms, cols["actors"], evil, atk=True)
    sign("Evil_S", "EVIL PROMO", 2.1, (0, -0.25, 2.75), ms["white"], ms["ink"], ms["orange"], cols["actors"], p=evil, ts=0.22)

    bank = box("Bank_Transfer_API", (2.6, 1.7, 2.6), (0.0, 0.0, 1.48), ms["alum"], cols["core"], bev=0.05)
    box("Bank_C", (2.7, 1.8, 0.28), (0, 0, 1.32), ms["iron"], cols["core"], p=bank)
    sign("Bank_S", "BANK TRANSFER", 2.4, (0, -0.88, 2.02), ms["white"], ms["ink"], ms["royal"], cols["core"], p=bank, ts=0.22)

    gate = box("Transfer_Authorization_Gate", (3.6, 0.6, 0.2), (0.0, 2.8, 0.14), ms["curb"], cols["core"], bev=0.03)
    box("Gate_PL", (0.4, 0.5, 2.3), (-1.55, 0, 1.25), ms["brick"], cols["core"], p=gate)
    box("Gate_PR", (0.4, 0.5, 2.3), (1.55, 0, 1.25), ms["brick"], cols["core"], p=gate)
    gate_l = box("Gate_L", (1.35, 0.14, 1.95), (-0.7, 0, 1.12), ms["glass"], cols["core"], p=gate)
    gate_r = box("Gate_R", (1.35, 0.14, 1.95), (0.7, 0, 1.12), ms["glass"], cols["core"], p=gate)
    sign("Gate_S", "AUTH GATE", 2.1, (0, -0.35, 2.8), ms["white"], ms["ink"], ms["purple"], cols["core"], p=gate, ts=0.22)

    guard = box("CSRF_Token_Guard", (3.0, 0.16, 1.8), (0.0, -0.25, 1.15), ms["emerald"], cols["core"], p=gate)
    txt("Guard_Txt", "CSRF + SAMESITE", 0.26, (0, -0.12, 0), ms["white"], cols["core"], p=guard, rot=(math.radians(90), 0, 0))
    guard.scale = (0.001, 0.001, 0.001)

    vault = cyl("Account_Ledger_Vault", 1.55, 2.5, (0.0, 6.0, 1.48), ms["alum"], cols["vault"], v=16, bev=0.04)
    sphere("Vault_D", 1.52, (0, 0, 1.25), ms["roof"], cols["vault"], p=vault, sc=(1, 1, 0.45))
    drawer = box("Vault_Balance_Drawer", (1.35, 0.56, 0.85), (0, -1.45, -0.65), ms["emerald"], cols["vault"], p=vault)
    sign("Vault_S", "BANK LEDGER", 2.3, (0, -1.62, 2.02), ms["white"], ms["ink"], ms["emerald"], cols["vault"], p=vault, ts=0.23)

    cookie = box("Session_Cookie_Tag", (0.75, 0.18, 0.45), (-3.0, -3.5, 1.3), ms["yellow"], cols["tokens"], bev=0.02)
    slip = box("Authorized_Transfer_Slip", (0.68, 0.5, 0.48), (-4.8, -4.5, 1.18), ms["sky"], cols["tokens"], bev=0.03)
    forged = box("Forged_Form_Request", (0.72, 0.54, 0.52), (4.8, -4.5, 1.22), ms["coral"], cols["tokens"], bev=0.03)
    forged.scale = (0.001, 0.001, 0.001)

    return {"gate_l": gate_l, "gate_r": gate_r, "guard": guard, "drawer": drawer, "cookie": cookie, "slip": slip, "forged": forged}


def setup_studio(col):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("OWASP_CSRF_W")
    sc.world = w
    if getattr(w, "node_tree", None) is None and hasattr(w, "use_nodes"):
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = PALETTE["sky_bg"]
    s = bpy.data.lights.new("Sun", "SUN")
    s.energy = 2.6
    so = bpy.data.objects.new("Sun", s)
    link(so, col)
    so.rotation_euler = (math.radians(46), math.radians(18), math.radians(28))
    cd = bpy.data.cameras.new("Main_Camera")
    cd.lens = 32
    co = bpy.data.objects.new("Main_Camera", cd)
    link(co, col)
    co.location = (0, -18.8, 11.6)
    co.rotation_euler = (Vector((0, 0.2, 1)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera, sc.render.engine, sc.render.fps, sc.frame_start, sc.frame_end = co, "BLENDER_EEVEE", FPS, 1, 980


class Rec:
    def __init__(self, n, s, e):
        self.n, self.s, self.e, self.acts = n, s, e, {}

    def key(self, obj, off, loc=None, scale=None):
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
            obj.location = loc
            obj.keyframe_insert("location", frame=f)
        if scale is not None:
            obj.scale = scale
            obj.keyframe_insert("scale", frame=f)

    def done(self):
        for o, a in self.acts.items():
            ad = o.animation_data
            tr = ad.nla_tracks.new()
            tr.name = self.n
            st = tr.strips.new(self.n, self.s, a)
            st.action_frame_start, st.action_frame_end, st.extrapolation = self.s, self.e, "NOTHING"
            ad.action = None


def base(r, a):
    tiny, one = (0.001, 0.001, 0.001), (1, 1, 1)
    r.key(a["gate_l"], 0, (-0.7, 0, 1.12))
    r.key(a["gate_r"], 0, (0.7, 0, 1.12))
    r.key(a["guard"], 0, scale=tiny)
    r.key(a["drawer"], 0, (0, -1.45, -0.65))
    r.key(a["cookie"], 0, (-3.0, -3.5, 1.3), one)
    r.key(a["slip"], 0, (-4.8, -4.5, 1.18), one)
    r.key(a["forged"], 0, (4.8, -4.5, 1.22), tiny)


def animate_all(a):
    r1 = Rec("Normal_Bank_Transfer", 1, 180)
    base(r1, a)
    r1.key(a["slip"], 40, (0, 0, 1.25))
    r1.key(a["gate_l"], 80, (-1.5, 0, 1.12))
    r1.key(a["gate_r"], 80, (1.5, 0, 1.12))
    r1.key(a["slip"], 145, (0, 4.9, 1.25))
    r1.done()

    r2 = Rec("Evil_Page_Auto_Submit", 201, 380)
    base(r2, a)
    r2.key(a["slip"], 0, scale=(0.001, 0.001, 0.001))
    r2.key(a["forged"], 20, (4.8, -4.5, 1.22), (1.1, 1.1, 1.1))
    r2.key(a["forged"], 145, (0, 0, 1.25))
    r2.done()

    r3 = Rec("Ambient_Cookie_Transfer", 401, 580)
    base(r3, a)
    r3.key(a["slip"], 0, scale=(0.001, 0.001, 0.001))
    r3.key(a["forged"], 0, (0, 0, 1.25), (1.1, 1.1, 1.1))
    r3.key(a["cookie"], 35, (0, 0, 1.85), (1.1, 1.1, 1.1))
    r3.key(a["gate_l"], 80, (-1.6, 0, 1.12))
    r3.key(a["gate_r"], 80, (1.6, 0, 1.12))
    r3.key(a["forged"], 145, (0, 4.9, 1.25))
    r3.key(a["drawer"], 155, (0, -2.2, -0.3))
    r3.done()

    r4 = Rec("CSRF_Token_And_SameSite_Fix", 601, 780)
    base(r4, a)
    r4.key(a["guard"], 20, scale=(0.001, 0.001, 0.001))
    r4.key(a["guard"], 115, scale=(1.05, 1.05, 1.05))
    r4.done()

    r5 = Rec("Verified_CSRF_Rejection", 801, 980)
    base(r5, a)
    r5.key(a["guard"], 0, scale=(1.05, 1.05, 1.05))
    r5.key(a["slip"], 0, scale=(0.001, 0.001, 0.001))
    r5.key(a["forged"], 0, (4.8, -4.5, 1.22), (1.05, 1.05, 1.05))
    r5.key(a["forged"], 65, (0, 1.8, 1.25))
    r5.key(a["forged"], 135, (4.8, -4.5, 1.22), (0.6, 0.6, 0.6))
    r5.done()


def build_scene():
    clear_scene()
    cols = {k: get_col(n) for k, n in [("stage", "01_Stage"), ("actors", "02_Actors"), ("core", "03_BankAPI"), ("vault", "04_Vault"), ("tokens", "05_Tokens"), ("studio", "06_Studio")]}
    ms = build_materials()
    build_stage(ms, cols["stage"])
    acts = build_scene_objects(ms, cols)
    setup_studio(cols["studio"])
    animate_all(acts)
    sc = bpy.context.scene
    sc.timeline_markers.clear()
    for f, l in TIMELINE_MARKERS:
        sc.timeline_markers.new(name=l, frame=f)
    sc.frame_set(1)
    import sys as _sys
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in _sys.path:
        _sys.path.insert(0, _sdir)
    from lively_decorator import decorate_lively_diorama
    decorate_lively_diorama()
    bp = Path(r"d:\animation\owasp-3d-explorer\blender\projects\csrf.blend")
    bp.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(bp))


if __name__ == "__main__":
    build_scene()
    if "--" in sys.argv and "--export-glb" in sys.argv[sys.argv.index("--") + 1 :]:
        ex = sys.argv[sys.argv.index("--") + 1 :]
        out = Path(ex[ex.index("--export-glb") + 1]).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_merge_animation="NLA_TRACK", export_anim_slide_to_zero=True, export_materials="EXPORT", export_cameras=True, export_apply=True, export_draco_mesh_compression_enable=False, export_draco_mesh_compression_level=6)
