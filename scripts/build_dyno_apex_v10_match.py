import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_v10'
os.makedirs(OUT_DIR, exist_ok=True)


# ============================================================================
# EXACT APEX-1.JPG SILHOUETTE (COMPACT 2.15:1 PROPORTION, FLAT SOLE, PROUD TONGUE)
# t in [0, 1] from heel (-0.98) to toe (+0.98) -> total length = 1.96
# theta in [0, 2*pi]: 0 = top center, +pi/2 = outer(-Y), pi = sole bottom, 3pi/2 = inner(+Y)
# ============================================================================
def shoe_last_point(t: float, theta: float) -> Vector:
    x = -0.98 + 1.96 * t

    # Subtle climbing shoe asymmetry (+Y = medial big toe side)
    center_y = 0.042 * math.sin(math.pi * (t ** 1.25)) + 0.028 * (t ** 2.6)

    # Fuller, compact athletic width profile (matching apex-1.jpg & apex-2.jpg!)
    if t < 0.14:
        w = 0.295 * (math.sin((t / 0.14) * math.pi * 0.5) ** 0.68)
    elif t < 0.44:
        u = (t - 0.14) / 0.30
        w = 0.295 + 0.045 * math.sin(u * math.pi * 0.5)
    elif t < 0.84:
        u = (t - 0.44) / 0.40
        w = 0.340 + 0.095 * math.sin(u * math.pi)
    else:
        u = (t - 0.84) / 0.16
        w = 0.340 * (math.cos(u * math.pi * 0.5) ** 0.68)

    # Sole bottom Z profile: sits FLAT & GROUNDED like apex-1.jpg! (subtle arch lift only)
    z_bot = (
        -0.34
        + 0.042 * math.exp(-((t - 0.36) / 0.14) ** 2)
        - 0.015 * math.exp(-((t - 0.78) / 0.18) ** 2)
        + 0.11 * (max(0.0, 0.09 - t) / 0.09) ** 1.9
        + 0.055 * (max(0.0, t - 0.93) / 0.07) ** 2.0
    )

    # Top profile Z: compact upright heel (+0.26), ankle dip (+0.12), PROUD tall instep/tongue (+0.54 at t=0.43),
    # smooth rounded forefoot sloping gently down to a full rounded toe box (+0.04 at t=0.88)!
    z_top = (
        0.26 * math.exp(-((t - 0.07) / 0.12) ** 2)
        + 0.08 * math.exp(-((t - 0.22) / 0.12) ** 2)
        + 0.535 * math.exp(-((t - 0.44) / 0.21) ** 2)
        + 0.21 * math.exp(-((t - 0.78) / 0.21) ** 2)
        - 0.09 * (t ** 3.6)
    )
    if t < 0.055:
        z_top = z_bot + (z_top - z_bot) * (math.sin((t / 0.055) * math.pi * 0.5) ** 0.62)
    if t > 0.92:
        z_top = z_bot + (z_top - z_bot) * (math.cos(((t - 0.92) / 0.08) * math.pi * 0.5) ** 0.62)

    cz = 0.5 * (z_top + z_bot)
    rz = max(0.022, 0.5 * (z_top - z_bot))

    ct = math.cos(theta)
    st = math.sin(theta)

    if ct < 0:
        # Flat grounded climbing sole with crisp lower rubber edge
        z_norm = -((-ct) ** 0.52)
        y_norm = math.copysign(abs(st) ** 0.76, st)
    else:
        taper = 0.80 + 0.20 * (1.0 - ct)
        z_norm = ct ** 0.86
        y_norm = st * taper

    asym_w = w * (1.05 if y_norm < 0 else 0.96)
    y = center_y - y_norm * asym_w
    z = cz + z_norm * rz
    return Vector((x, y, z))


def shoe_last_normal(t: float, theta: float) -> Vector:
    eps = 0.004
    t0 = max(0.004, min(0.994, t))
    p0 = shoe_last_point(t0, theta)
    pt = shoe_last_point(min(0.998, t0 + eps), theta)
    pa = shoe_last_point(t0, theta + eps)
    n = (pt - p0).cross(pa - p0)
    if n.length < 1e-6:
        return Vector((0, 0, 1))
    n.normalize()
    if n.dot(p0 - Vector((p0.x, 0.0, -0.05))) < 0:
        n = -n
    return n


def collar_rim_theta(t: float) -> float:
    if t <= 0.07 or t >= 0.43:
        return 0.0
    u = (t - 0.07) / (0.43 - 0.07)
    return 0.96 * (math.sin(u * math.pi) ** 0.72)


def rand_top_theta(t: float) -> float:
    """EXACT apex-1.jpg sleek lower rubber rand with seamless front toe wrap."""
    base = 2.08
    arch_bridge = -0.62 * math.exp(-((t - 0.39) / 0.12) ** 2)
    heel_wrap = -0.65 * math.exp(-((t - 0.03) / 0.115) ** 2)
    toe_bumper = -2.08 * (max(0.0, (t - 0.80) / 0.17) ** 1.40)
    return max(0.0, min(2.38, base + arch_bridge + heel_wrap + toe_bumper))


def create_mesh_obj(name: str, bm: bmesh.types.BMesh, mat=None):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def make_curve_tube(name: str, pts: list, radius: float, mat, cyclic=False, bevel_res=3):
    cd = bpy.data.curves.new(name + '_Curve', type='CURVE')
    cd.dimensions = '3D'
    cd.bevel_depth = radius
    cd.bevel_resolution = bevel_res
    sp = cd.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    sp.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    obj.select_set(False)
    return obj


# ============================================================================
# 1. UPPER MICROSUEDE SHELL (EXACT STEPPED GEOMETRIC SEAM GROOVES OF APEX-1.JPG!)
# ============================================================================
def stepped_panel_curve(t: float, offset_idx: int) -> float:
    """Exact stepped geometric seams on the cool-grey forefoot microsuede in apex-1.jpg."""
    # Starts near velcro/tongue, steps cleanly down-forward, flattens, then steps down toward rand!
    base = 1.02 if offset_idx == 0 else 1.40
    step1 = 0.18 * math.tanh((t - 0.60) * 18.0)
    step2 = 0.14 * math.tanh((t - 0.72) * 18.0)
    slope = 0.42 * (t - 0.56)
    return base + step1 + step2 + slope


def build_upper_shell(mat_suede, mat_lining):
    bm = bmesh.new()
    nt = 84
    nv = 44
    grid = []
    for i in range(nt + 1):
        t = 0.012 + 0.976 * (i / nt)
        th_start = collar_rim_theta(t)
        th_end = 2.0 * math.pi - th_start
        row = []
        for j in range(nv + 1):
            theta = th_start + (th_end - th_start) * (j / nv)
            p = shoe_last_point(t, theta)
            n = shoe_last_normal(t, theta)
            if 0.48 < t < 0.84:
                th_sym = theta if theta <= math.pi else (2.0 * math.pi - theta)
                for idx in (0, 1):
                    d = abs(th_sym - stepped_panel_curve(t, idx))
                    if d < 0.042:
                        p -= n * (0.005 * (1.0 - d / 0.042))
            row.append(bm.verts.new(p))
        grid.append(row)

    for i in range(nt):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    heel_v = bm.verts.new(shoe_last_point(0.002, math.pi * 0.5))
    toe_v = bm.verts.new(shoe_last_point(0.998, math.pi * 0.5))
    for j in range(nv):
        bm.faces.new((heel_v, grid[0][j + 1], grid[0][j]))
        bm.faces.new((toe_v, grid[-1][j], grid[-1][j + 1]))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Upper_Microsuede', bm, mat_suede)
    obj.data.materials.append(mat_lining)

    sol = obj.modifiers.new('WallThick', 'SOLIDIFY')
    sol.thickness = 0.024
    sol.offset = -1.0
    sol.use_rim = True
    sol.material_offset = 1
    sol.material_offset_rim = 1

    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


# ============================================================================
# 2. SLEEK LOWER RUBBER RAND + RECESSED ARCH WINDOW + DORSAL TOE-HOOK PATCH!
# ============================================================================
def build_rubber_rand_and_toepatch(mat_rubber, mat_dark_arch):
    objs = []

    # A. Sleek Lower Rubber Rand + Outsole (leaves cool-grey microsuede visible all the way to the front bumper!)
    bm = bmesh.new()
    nt = 96
    nv = 34
    grid = []
    for i in range(nt + 1):
        t = 0.010 + 0.980 * (i / nt)
        th_top = rand_top_theta(t)
        th_end = 2.0 * math.pi - th_top
        row = []
        for j in range(nv + 1):
            theta = th_top + (th_end - th_top) * (j / nv)
            p = shoe_last_point(t, theta)
            n = shoe_last_normal(t, theta)
            off = 0.006
            # Vibram sole step along bottom
            if abs(theta - math.pi) < 0.54 and (t > 0.45 or t < 0.28):
                off += 0.008 * math.cos((abs(theta - math.pi) / 0.54) * math.pi * 0.5)
            row.append(bm.verts.new(p + n * off))
        grid.append(row)

    for i in range(nt):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    heel_v = bm.verts.new(shoe_last_point(0.002, math.pi) + Vector((-0.008, 0, 0)))
    toe_v = bm.verts.new(shoe_last_point(0.998, math.pi * 0.6) + Vector((0.008, 0, 0)))
    for j in range(nv):
        bm.faces.new((heel_v, grid[0][j + 1], grid[0][j]))
        bm.faces.new((toe_v, grid[-1][j], grid[-1][j + 1]))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rand = create_mesh_obj('DYNO_Rubber_Rand_Sole', bm, mat_rubber)
    sol = rand.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.016; sol.offset = 1.0; sol.use_rim = True
    sub = rand.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    objs.append(rand)

    # A2. RAZOR-SMOOTH PARAMETRIC RECESSED DARK-GREY ARCH WINDOW (ZERO STAIRSTEPS!)
    for side in (1.0, -1.0):
        bm_aw = bmesh.new()
        nu_a, nv_a = 18, 10
        g_aw = []
        for i in range(nu_a + 1):
            u = i / nu_a  # 0..1 across arch pocket t in [0.33, 0.52]
            t = 0.33 + 0.19 * u
            # Smooth teardrop/curved triangle height profile (tapers cleanly to 0 at both ends!)
            arch_h = math.sin(u * math.pi) ** 0.85
            th_bot = 2.34 - 0.04 * u
            th_top = th_bot - 0.34 * arch_h
            row = []
            for j in range(nv_a + 1):
                v = j / nv_a
                th_s = th_top + (th_bot - th_top) * v
                th = th_s if side > 0 else (2.0 * math.pi - th_s)
                p = shoe_last_point(t, th)
                n = shoe_last_normal(t, th)
                # Sits cleanly flush with outer rand surface
                row.append(bm_aw.verts.new(p + n * 0.0235))
            g_aw.append(row)
        for i in range(nu_a):
            for j in range(nv_a):
                bm_aw.faces.new((g_aw[i][j], g_aw[i + 1][j], g_aw[i + 1][j + 1], g_aw[i][j + 1]))
        bmesh.ops.recalc_face_normals(bm_aw, faces=bm_aw.faces)
        aw = create_mesh_obj(f'DYNO_Arch_Window_{"O" if side > 0 else "I"}', bm_aw, mat_dark_arch)
        sol_aw = aw.modifiers.new('Thick', 'SOLIDIFY'); sol_aw.thickness = 0.003; sol_aw.offset = 1.0
        sub_aw = aw.modifiers.new('SubD', 'SUBSURF'); sub_aw.levels = 2; sub_aw.render_levels = 2
        objs.append(aw)

    # B. SLEEK SEPARATE DORSAL TOE-HOOK RUBBER PATCH (SEAMLESS FRONT MERGE + 3 MOLDED GRIP RIBS!)
    bm_tp = bmesh.new()
    nu, nv = 26, 18
    g_tp = []
    for i in range(nu + 1):
        u = i / nu
        t = 0.71 + 0.28 * u
        half_ang = 0.86 * math.sin(min(1.0, (0.28 + 0.85 * u)) * math.pi * 0.5)
        row = []
        for j in range(nv + 1):
            v = j / nv
            ang = -half_ang + 2.0 * half_ang * v
            th = ang if ang >= 0 else 2.0 * math.pi + ang
            p = shoe_last_point(t, th)
            n = shoe_last_normal(t, th)
            off = 0.008
            if 0.14 < u < 0.68 and abs(ang) < half_ang * 0.78:
                g = math.sin((u - 0.14) * 32.0)
                if g < -0.35:
                    off -= 0.004 * (-0.35 - g)
            row.append(bm_tp.verts.new(p + n * off))
        g_tp.append(row)
    for i in range(nu):
        for j in range(nv):
            bm_tp.faces.new((g_tp[i][j], g_tp[i + 1][j], g_tp[i + 1][j + 1], g_tp[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_tp, faces=bm_tp.faces)
    tp = create_mesh_obj('DYNO_ToeHook_Patch', bm_tp, mat_rubber)
    sol_tp = tp.modifiers.new('Thick', 'SOLIDIFY'); sol_tp.thickness = 0.011; sol_tp.offset = 1.0
    sub_tp = tp.modifiers.new('SubD', 'SUBSURF'); sub_tp.levels = 2; sub_tp.render_levels = 2
    objs.append(tp)

    return objs


# ============================================================================
# 3. BROAD STEEP DIAGONAL HEEL TENSION BAND (55 DEG SWEEP - EXACT APEX-1.JPG!)
# ============================================================================
def build_heel_tension_sling(mat_rubber):
    bm = bmesh.new()
    nu = 44
    nv = 8
    grid = []
    for i in range(nu + 1):
        s = i / nu  # 0 = outer sole arch, 0.5 = rear heel top, 1.0 = inner sole arch
        dist = abs(s - 0.5) * 2.0
        # Sweeps steeply at ~55 deg from rear top (t=0.07) down-forward to sole (t=0.33)!
        t_c = 0.075 + 0.255 * (dist ** 1.02)
        side_sign = 1.0 if s < 0.5 else -1.0
        th_c = side_sign * (0.42 + 2.02 * (dist ** 0.94))
        if abs(s - 0.5) < 0.055:
            th_c = (0.5 - s) * 7.6

        # Broad, bold architectural tension band (~0.20 wide, matching apex-1.jpg!)
        half_band = 0.095 * (1.0 - 0.12 * dist)
        row = []
        for j in range(nv + 1):
            w_u = -1.0 + 2.0 * (j / nv)
            t_p = max(0.015, min(0.95, t_c + w_u * half_band))
            th_p = th_c + side_sign * w_u * 0.12
            p = shoe_last_point(t_p, th_p)
            n = shoe_last_normal(t_p, th_p)
            row.append(bm.verts.new(p + n * 0.015))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Heel_Tension_Sling', bm, mat_rubber)
    sol = obj.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.017; sol.offset = 1.0
    sub = obj.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return obj


# ============================================================================
# 4. PROUD RAISED DARK RIBBED MESH TONGUE + CENTER SEAM + ZIGZAG (APEX-1.JPG!)
# ============================================================================
def build_tongue_assembly(mat_mesh, mat_velcro, mat_amber):
    objs = []
    bm = bmesh.new()
    nu, nv = 34, 18
    grid = []
    for i in range(nu + 1):
        u = i / nu  # 0 = proud raised dome behind velcro (t=0.30), 1 = front rounded V-tip (t=0.73)
        t = 0.30 + 0.43 * u
        half_ang = 0.46 * (1.0 - 0.60 * (u ** 1.15))
        end_fade = math.sin(min(1.0, (1.0 - u) * 4.2) * math.pi * 0.5)
        # PROUD raised dark charcoal dome behind the velcro strap (matches apex-1.jpg silhouette!)
        dome = 0.068 * math.exp(-((u - 0.16) / 0.20) ** 2)
        row = []
        for j in range(nv + 1):
            v = j / nv
            ang = -half_ang + 2.0 * half_ang * v
            p = shoe_last_point(t, ang)
            n = shoe_last_normal(t, ang)
            rib = 0.0028 * math.sin(u * 72.0) * math.sin(math.pi * v)
            lift = (0.006 + 0.010 * math.sin(math.pi * v) + dome + rib) * end_fade
            row.append(bm.verts.new(p + n * lift))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tongue = create_mesh_obj('DYNO_Tongue_Mesh', bm, mat_mesh)
    sol = tongue.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.014; sol.offset = 0.4
    sub = tongue.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    objs.append(tongue)

    # Center vertical dark piping seam down front of tongue
    center_pts = []
    for i in range(18):
        u = 0.38 + 0.58 * (i / 17)
        t = 0.30 + 0.43 * u
        end_fade = math.sin(min(1.0, (1.0 - u) * 4.2) * math.pi * 0.5)
        p = shoe_last_point(t, 0.0)
        n = shoe_last_normal(t, 0.0)
        center_pts.append(p + n * (0.018 * end_fade))
    objs.append(make_curve_tube('DYNO_Tongue_Center_Seam', center_pts, 0.006, mat_velcro, cyclic=False))

    # Crisp Golden-Amber Zigzag Stitching curving along the PROUD raised dark tongue dome behind velcro (EXACT apex-1.jpg!)
    for side in (1.0, -1.0):
        zz_pts = []
        for i in range(20):
            u = 0.02 + 0.24 * (i / 19)
            t = 0.30 + 0.43 * u
            half_ang = 0.46 * (1.0 - 0.60 * (u ** 1.15))
            zig = 0.026 if (i % 2 == 0) else -0.026
            ang = side * (half_ang * 0.85 + zig)
            dome = 0.068 * math.exp(-((u - 0.16) / 0.20) ** 2)
            p = shoe_last_point(t, ang)
            n = shoe_last_normal(t, ang)
            zz_pts.append(p + n * (0.017 + dome))
        objs.append(make_curve_tube(f'DYNO_Tongue_ZigZag_{"Out" if side > 0 else "In"}', zz_pts, 0.0036, mat_amber, cyclic=False))

    return objs


# ============================================================================
# 5. EXACT APEX-1.JPG VELCRO STRAP + L-GRAPHIC + PERIMETER STITCH + FUZZY PAD!
# ============================================================================
def build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad):
    objs = []

    def strap_pt(s: float, w_off: float, lift: float) -> Vector:
        # Sits cleanly across middle of instep, angled ~44 deg (EXACT position in apex-1.jpg!)
        theta = -1.12 + 2.38 * s
        t_c = 0.59 - 0.26 * s
        p = shoe_last_point(t_c + w_off, theta)
        n = shoe_last_normal(t_c + w_off, theta)
        return p + n * lift

    # A. Thick, Beveled Woven Black Velcro Strap
    bm = bmesh.new()
    nu, nv = 38, 12
    grid = []
    for i in range(nu + 1):
        s = i / nu
        half_w = 0.088 * (1.0 - 0.12 * max(0.0, (s - 0.78) / 0.22))
        row = []
        for j in range(nv + 1):
            w_off = -half_w + 2.0 * half_w * (j / nv)
            row.append(bm.verts.new(strap_pt(s, w_off, 0.024)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    strap = create_mesh_obj('DYNO_Velcro_Strap', bm, mat_velcro)
    sol = strap.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.024; sol.offset = 1.0
    sub = strap.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    objs.append(strap)

    # B. ICONIC L-SHAPED GOLDEN-AMBER GRAPHIC ON STRAP (EXACT APEX-1.JPG ORIENTATION!)
    l_pts = []
    for i in range(18):
        s = 0.44 + 0.49 * (i / 17)
        l_pts.append(strap_pt(s, -0.044, 0.050))
    for j in range(7):
        w = -0.044 + 0.082 * (j / 6)
        l_pts.append(strap_pt(0.93, w, 0.050))
    objs.append(make_curve_tube('DYNO_Strap_Amber_L_Line', l_pts, 0.008, mat_amber, cyclic=False, bevel_res=4))

    # C. FINE GOLDEN-AMBER PERIMETER STITCHING AROUND STRAP EDGES!
    bm_pst = bmesh.new()
    for edge_sign in (-1.0, 1.0):
        for i in range(0, 42, 2):
            s0 = 0.16 + 0.80 * (i / 42)
            s1 = 0.16 + 0.80 * ((i + 1.0) / 42)
            half_w = 0.075 * (1.0 - 0.12 * max(0.0, (s0 - 0.78) / 0.22))
            p0 = strap_pt(s0, edge_sign * half_w, 0.049)
            p1 = strap_pt(s1, edge_sign * half_w, 0.049)
            mid = (p0 + p1) * 0.5
            seg = (p1 - p0).length
            q = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized()).to_matrix().to_4x4()
            bmesh.ops.create_cone(
                bm_pst, cap_ends=True, cap_tris=False, segments=6,
                radius1=0.0022, radius2=0.0022, depth=seg,
                matrix=Matrix.Translation(mid) @ q
            )
    objs.append(create_mesh_obj('DYNO_Strap_Perimeter_Stitch', bm_pst, mat_amber))

    # D. ROUNDED MOLDED AMBER RUBBER PULL-TAB LIP TUCKED CLEANLY UNDER STRAP TIP!
    bm_tip = bmesh.new()
    grid_tip = []
    for i in range(12 + 1):
        s = 0.86 + 0.16 * (i / 12)
        row = []
        for j in range(7):
            w_off = -0.095 + 0.092 * (j / 6)
            row.append(bm_tip.verts.new(strap_pt(s, w_off, 0.015)))
        grid_tip.append(row)
    for i in range(12):
        for j in range(6):
            bm_tip.faces.new((grid_tip[i][j], grid_tip[i + 1][j], grid_tip[i + 1][j + 1], grid_tip[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_tip, faces=bm_tip.faces)
    tip = create_mesh_obj('DYNO_Strap_Amber_Tip', bm_tip, mat_amber)
    sol_t = tip.modifiers.new('Thick', 'SOLIDIFY'); sol_t.thickness = 0.020; sol_t.offset = 1.0
    sub_t = tip.modifiers.new('SubD', 'SUBSURF'); sub_t.levels = 2; sub_t.render_levels = 2
    objs.append(tip)

    # E. BROAD COARSE FUZZY BLACK VELCRO BASE PAD (EXACT TRIANGULAR/TRAPEZOIDAL PAD IN APEX-1.JPG!)
    bm_pad = bmesh.new()
    grid_pad = []
    for i in range(18 + 1):
        u = i / 18
        s = 0.64 + 0.56 * u
        row = []
        for j in range(7):
            w_off = -0.11 + 0.22 * (j / 6)
            row.append(bm_pad.verts.new(strap_pt(min(1.18, s), w_off, 0.005)))
        grid_pad.append(row)
    for i in range(18):
        for j in range(6):
            bm_pad.faces.new((grid_pad[i][j], grid_pad[i + 1][j], grid_pad[i + 1][j + 1], grid_pad[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_pad, faces=bm_pad.faces)
    pad = create_mesh_obj('DYNO_Velcro_Loop_Pad', bm_pad, mat_velcro_pad)
    sol_p = pad.modifiers.new('Thick', 'SOLIDIFY'); sol_p.thickness = 0.013; sol_p.offset = 1.0
    sub_p = pad.modifiers.new('SubD', 'SUBSURF'); sub_p.levels = 1; sub_p.render_levels = 1
    objs.append(pad)

    return objs


# ============================================================================
# 6. DUAL HEEL PULL-TABS + COLLAR PIPING + ZIGZAG + INNER BOX-X STITCH!
# ============================================================================
def build_pull_tab_loop(name, base_pos: Vector, loop_dir: Vector, width_vec: Vector, height: float, width: float, mat_black, mat_amber):
    bm = bmesh.new()
    n_arc = 28
    n_w = 6
    grid = []
    up = loop_dir.normalized()
    wdir = width_vec.normalized()
    fwd = up.cross(wdir).normalized()

    for i in range(n_arc + 1):
        u = i / n_arc
        ang = u * math.pi
        h = math.sin(ang) * height
        spread = math.cos(ang) * (height * 0.26) * (0.4 + 0.6 * math.sin(ang))
        center = base_pos + up * h + fwd * spread
        row = []
        for j in range(n_w + 1):
            v = -0.5 + (j / n_w)
            row.append(bm.verts.new(center + wdir * (v * width)))
        grid.append(row)

    for i in range(n_arc):
        for j in range(n_w):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            f.material_index = 1 if (2 <= j <= 3) else 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj(name, bm, mat_black)
    obj.data.materials.append(mat_amber)
    sol = obj.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.011; sol.offset = 0.0
    sub = obj.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return obj


def build_collar_piping_zigzag_and_inner_box_x(mat_binding, mat_amber, mat_dark_stitch):
    pts = []
    n_side = 40
    for i in range(n_side):
        t = 0.07 + (0.43 - 0.07) * (i / n_side)
        pts.append((t, collar_rim_theta(t)))
    for i in range(n_side):
        t = 0.43 - (0.43 - 0.07) * (i / n_side)
        pts.append((t, 2.0 * math.pi - collar_rim_theta(t)))

    rim_vecs = [shoe_last_point(t, th) for (t, th) in pts]
    pipe = make_curve_tube('DYNO_Collar_Piping', rim_vecs, 0.017, mat_binding, cyclic=True, bevel_res=5)

    # Crisp 3D Golden-Amber Zigzag Overlock Stitching around the entire ankle collar!
    z_pts = []
    for idx, (t, th) in enumerate(pts):
        side = 1.0 if th < math.pi else -1.0
        zig = 0.045 if (idx % 2 == 0) else 0.115
        p = shoe_last_point(t, th + side * zig)
        n = shoe_last_normal(t, th + side * zig)
        z_pts.append(p + n * 0.0065)
    zz = make_curve_tube('DYNO_Collar_ZigZag_Stitch', z_pts, 0.0038, mat_amber, cyclic=True, bevel_res=3)

    # Inner Heel Box-X Reinforcement Stitching (visible inside collar in apex-1.jpg!)
    bx_objs = []
    for side in (1.0, -1.0):
        t0, t1 = 0.095, 0.175
        th0, th1 = (0.88, 1.32) if side > 0 else (2.0 * math.pi - 0.88, 2.0 * math.pi - 1.32)
        c00 = shoe_last_point(t0, th0) - shoe_last_normal(t0, th0) * 0.022
        c10 = shoe_last_point(t1, th0) - shoe_last_normal(t1, th0) * 0.022
        c11 = shoe_last_point(t1, th1) - shoe_last_normal(t1, th1) * 0.022
        c01 = shoe_last_point(t0, th1) - shoe_last_normal(t0, th1) * 0.022
        bx_objs.append(make_curve_tube(f'DYNO_Inner_Box_{"O" if side>0 else "I"}', [c00, c10, c11, c01], 0.0025, mat_dark_stitch, cyclic=True))
        bx_objs.append(make_curve_tube(f'DYNO_Inner_X1_{"O" if side>0 else "I"}', [c00, c11], 0.0023, mat_dark_stitch, cyclic=False))
        bx_objs.append(make_curve_tube(f'DYNO_Inner_X2_{"O" if side>0 else "I"}', [c10, c01], 0.0023, mat_dark_stitch, cyclic=False))

    return [pipe, zz] + bx_objs


# ============================================================================
# 7. FINE ITALIAN STEPPED AMBER PANEL STITCHING + DOUBLE TONGUE U-STITCH
# ============================================================================
def build_vamp_amber_stitching(mat_amber):
    bm = bmesh.new()
    for side in (1.0, -1.0):
        for idx in (0, 1):
            n_st = 52
            for k in range(0, n_st, 2):
                t0 = 0.49 + 0.34 * (k / n_st)
                t1 = 0.49 + 0.34 * ((k + 1.15) / n_st)
                th0 = stepped_panel_curve(t0, idx)
                th1 = stepped_panel_curve(t1, idx)
                if side < 0:
                    th0 = 2.0 * math.pi - th0
                    th1 = 2.0 * math.pi - th1
                p0 = shoe_last_point(t0, th0) + shoe_last_normal(t0, th0) * 0.0032
                p1 = shoe_last_point(t1, th1) + shoe_last_normal(t1, th1) * 0.0032
                mid = (p0 + p1) * 0.5
                seg = (p1 - p0).length
                q = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized()).to_matrix().to_4x4()
                bmesh.ops.create_cone(
                    bm, cap_ends=True, cap_tris=False, segments=6,
                    radius1=0.0020, radius2=0.0020, depth=seg,
                    matrix=Matrix.Translation(mid) @ q
                )

    for row_off in (0.0, 0.025):
        n_u = 28
        for k in range(0, n_u, 2):
            u0 = k / n_u
            u1 = (k + 0.95) / n_u
            ang0 = -0.45 + 0.90 * u0
            ang1 = -0.45 + 0.90 * u1
            t0 = 0.72 + row_off - 0.14 * (ang0 * ang0)
            t1 = 0.72 + row_off - 0.14 * (ang1 * ang1)
            th0 = ang0 if ang0 >= 0 else 2.0 * math.pi + ang0
            th1 = ang1 if ang1 >= 0 else 2.0 * math.pi + ang1
            p0 = shoe_last_point(t0, th0) + shoe_last_normal(t0, th0) * 0.0035
            p1 = shoe_last_point(t1, th1) + shoe_last_normal(t1, th1) * 0.0035
            mid = (p0 + p1) * 0.5
            seg = (p1 - p0).length
            q = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized()).to_matrix().to_4x4()
            bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=6,
                radius1=0.0020, radius2=0.0020, depth=seg,
                matrix=Matrix.Translation(mid) @ q
            )

    return create_mesh_obj('DYNO_Vamp_Stepped_Stitching', bm, mat_amber)


# ============================================================================
# 8. STUDIO PBR MATERIALS (VELVETY SUEDE + DEEP MATTE RUBBER + FUZZY VELCRO)
# ============================================================================
def make_pbr_part(name, col_a, col_b=None, roughness=0.68, rough_var=0.06, bump_scale=220.0, bump_strength=0.22, wave=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = 0.02

    tc = nt.nodes.new('ShaderNodeTexCoord')
    if wave:
        tex = nt.nodes.new('ShaderNodeTexWave')
        tex.wave_type = 'BANDS'; tex.bands_direction = 'DIAGONAL'
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 3.0
    else:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 10.0
        tex.inputs['Roughness'].default_value = 0.74
    nt.links.new(tc.outputs['Object'], tex.inputs['Vector'])

    n_broad = nt.nodes.new('ShaderNodeTexNoise')
    n_broad.inputs['Scale'].default_value = 18.0
    n_broad.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], n_broad.inputs['Vector'])

    if col_b is not None:
        mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'
        mc.inputs['A'].default_value = (*col_a, 1.0)
        mc.inputs['B'].default_value = (*col_b, 1.0)
        nt.links.new(tex.outputs['Fac'], mc.inputs['Factor'])
        nt.links.new(mc.outputs['Result'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (*col_a, 1.0)

    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = max(0.05, roughness - rough_var)
    mr.inputs['To Max'].default_value = min(0.99, roughness + rough_var)
    nt.links.new(n_broad.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = 0.0026
    nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def bake_pass_to_image(obj, img_name, size, bake_type, colorspace='sRGB'):
    img = bpy.data.images.new(img_name, width=size, height=size, alpha=False)
    img.colorspace_settings.name = colorspace
    temp_nodes = []
    for mat in obj.data.materials:
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        tn = nt.nodes.new('ShaderNodeTexImage')
        tn.image = img
        nt.nodes.active = tn
        temp_nodes.append((nt, tn))

    bpy.ops.object.bake(
        type=bake_type,
        pass_filter={'COLOR'} if bake_type == 'DIFFUSE' else set(),
        margin=8,
    )
    for nt, tn in temp_nodes:
        nt.nodes.remove(tn)
    return img


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mat_suede = make_pbr_part('DYNO_Microsuede_Grey', (0.14, 0.148, 0.162), (0.245, 0.256, 0.276), roughness=0.91, rough_var=0.05, bump_scale=260.0, bump_strength=0.42)
    mat_dark_arch = make_pbr_part('DYNO_Dark_Arch_Suede', (0.065, 0.070, 0.078), (0.11, 0.118, 0.128), roughness=0.90, rough_var=0.04, bump_scale=260.0, bump_strength=0.35)
    mat_rubber = make_pbr_part('DYNO_Rubber_Black', (0.008, 0.009, 0.011), (0.015, 0.016, 0.019), roughness=0.65, rough_var=0.06, bump_scale=290.0, bump_strength=0.18)
    mat_mesh = make_pbr_part('DYNO_Mesh_Dark', (0.018, 0.020, 0.024), (0.036, 0.040, 0.048), roughness=0.84, rough_var=0.04, bump_scale=135.0, bump_strength=0.38, wave=True)
    mat_velcro = make_pbr_part('DYNO_Velcro_Black', (0.011, 0.012, 0.015), (0.023, 0.025, 0.029), roughness=0.78, rough_var=0.04, bump_scale=120.0, bump_strength=0.32, wave=True)
    mat_velcro_pad = make_pbr_part('DYNO_Velcro_Pad', (0.006, 0.007, 0.008), (0.014, 0.015, 0.018), roughness=0.97, rough_var=0.02, bump_scale=400.0, bump_strength=0.52)
    mat_amber = make_pbr_part('DYNO_Amber_Accent', (0.97, 0.55, 0.06), None, roughness=0.36, rough_var=0.04, bump_scale=180.0, bump_strength=0.06)
    mat_lining = make_pbr_part('DYNO_Inner_Lining', (0.035, 0.038, 0.044), (0.052, 0.056, 0.064), roughness=0.92, rough_var=0.04, bump_scale=220.0, bump_strength=0.18)
    mat_dark_stitch = make_pbr_part('DYNO_Dark_Stitch', (0.014, 0.015, 0.018), None, roughness=0.75, rough_var=0.04, bump_scale=160.0, bump_strength=0.10)

    parts = []
    parts.append(build_upper_shell(mat_suede, mat_lining))
    parts.extend(build_rubber_rand_and_toepatch(mat_rubber, mat_dark_arch))
    parts.append(build_heel_tension_sling(mat_rubber))
    parts.extend(build_tongue_assembly(mat_mesh, mat_velcro, mat_amber))
    parts.extend(build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad))
    parts.extend(build_collar_piping_zigzag_and_inner_box_x(mat_velcro, mat_amber, mat_dark_stitch))
    parts.append(build_vamp_amber_stitching(mat_amber))

    # Dual heel pull-tabs + proud front tongue pull-tab (exact angles & proportions of apex-1.jpg!)
    parts.append(build_pull_tab_loop('DYNO_PullTab_Heel_Outer', Vector((-0.82, -0.09, 0.24)), Vector((-0.44, -0.14, 0.89)), Vector((0.20, 0.96, 0.0)), 0.29, 0.085, mat_velcro, mat_amber))
    parts.append(build_pull_tab_loop('DYNO_PullTab_Heel_Inner', Vector((-0.74, 0.13, 0.25)), Vector((-0.05, 0.12, 0.99)), Vector((-0.18, 0.97, 0.0)), 0.29, 0.105, mat_velcro, mat_amber))
    parts.append(build_pull_tab_loop('DYNO_PullTab_Tongue', Vector((-0.16, 0.02, 0.50)), Vector((-0.52, 0.0, 0.85)), Vector((0.0, 1.0, 0.0)), 0.16, 0.075, mat_velcro, mat_amber))

    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        for mod in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        o.select_set(False)

    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    shoe = bpy.context.view_layer.objects.active
    shoe.name = 'DYNO_APEX_PRO_FIT'
    shoe.data.polygons.foreach_set('use_smooth', [True] * len(shoe.data.polygons))
    print(f"V10 HIGH-POLY SHOE: verts={len(shoe.data.vertices)}, polys={len(shoe.data.polygons)}")

    # Triangulate + Smart UV Project for MikkTSpace tangents
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY', ngon_method='BEAUTY')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.005)
    bpy.ops.object.mode_set(mode='OBJECT')

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = False

    scene.cycles.samples = 4
    print("BAKING 4K BASECOLOR...")
    img_col = bake_pass_to_image(shoe, 'DYNO_BaseColor_4K', 4096, 'DIFFUSE', 'sRGB')
    img_col.pack()

    scene.cycles.samples = 1
    print("BAKING 2K ROUGHNESS...")
    img_rough = bake_pass_to_image(shoe, 'DYNO_Roughness_2K', 2048, 'ROUGHNESS', 'Non-Color')
    img_rough.pack()

    print("BAKING 4K NORMAL...")
    img_norm = bake_pass_to_image(shoe, 'DYNO_Normal_4K', 4096, 'NORMAL', 'Non-Color')
    img_norm.pack()

    scene.cycles.samples = 16
    print("BAKING 2K AO...")
    img_ao = bake_pass_to_image(shoe, 'DYNO_AO_2K', 2048, 'AO', 'Non-Color')
    img_ao.pack()

    final_mat = bpy.data.materials.new('DYNO_APEX_STUDIO_V10')
    final_mat.use_nodes = True
    fnt = final_mat.node_tree
    fnt.nodes.clear()
    fout = fnt.nodes.new('ShaderNodeOutputMaterial')
    fbsdf = fnt.nodes.new('ShaderNodeBsdfPrincipled')
    fnt.links.new(fbsdf.outputs['BSDF'], fout.inputs['Surface'])

    t_col = fnt.nodes.new('ShaderNodeTexImage'); t_col.image = img_col
    t_rough = fnt.nodes.new('ShaderNodeTexImage'); t_rough.image = img_rough
    t_norm = fnt.nodes.new('ShaderNodeTexImage'); t_norm.image = img_norm
    t_ao = fnt.nodes.new('ShaderNodeTexImage'); t_ao.image = img_ao
    norm_map = fnt.nodes.new('ShaderNodeNormalMap'); norm_map.inputs['Strength'].default_value = 1.2

    ao_mix = fnt.nodes.new('ShaderNodeMix'); ao_mix.data_type = 'RGBA'; ao_mix.blend_type = 'MULTIPLY'
    ao_mix.inputs['Factor'].default_value = 0.45
    fnt.links.new(t_col.outputs['Color'], ao_mix.inputs['A'])
    fnt.links.new(t_ao.outputs['Color'], ao_mix.inputs['B'])

    fnt.links.new(ao_mix.outputs['Result'], fbsdf.inputs['Base Color'])
    fnt.links.new(t_rough.outputs['Color'], fbsdf.inputs['Roughness'])
    fnt.links.new(t_norm.outputs['Color'], norm_map.inputs['Color'])
    fnt.links.new(norm_map.outputs['Normal'], fbsdf.inputs['Normal'])
    fbsdf.inputs['Metallic'].default_value = 0.02

    shoe.data.materials.clear()
    shoe.data.materials.append(final_mat)

    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format='GLB',
        export_image_format='WEBP',
        export_image_quality=92,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_normals=True,
        export_tangents=True,
        export_materials='EXPORT',
    )
    print(f"EXPORTED V10 DRACO 4K GLB: {OUT_GLB} ({os.path.getsize(OUT_GLB)} bytes)")

    # Render exact apex-1.jpg & apex-2.jpg studio angles!
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 750
    scene.world = bpy.data.worlds.new('StudioWorld')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.015, 0.016, 0.019, 1.0)

    def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(lo)

    add_area('Key', (1.8, -3.6, 3.0), (0, 0, 0), 260, 3.2, (1.0, 0.99, 0.97))
    add_area('Fill', (-3.0, -2.5, 1.8), (0, 0, 0), 100, 3.8, (0.86, 0.92, 1.0))
    add_area('Rim', (-1.5, 3.6, 2.6), (0, 0, 0), 220, 2.5, (1.0, 0.88, 0.62))
    add_area('TopSoft', (0.2, 0.0, 4.2), (0, 0, 0), 120, 4.2, (1.0, 1.0, 1.0))

    cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 68
    cam = bpy.data.objects.new('Cam', cam_d)
    scene.collection.objects.link(cam); scene.camera = cam

    for name, loc in [
        ('v10_apex1_angle', (-0.18, -3.7, 0.36)),
        ('v10_front_3q', (2.7, -2.5, 0.92)),
        ('v10_rear_3q', (-2.6, -2.5, 0.92)),
    ]:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.04)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 10 COMPLETE!")


if __name__ == '__main__':
    main()
