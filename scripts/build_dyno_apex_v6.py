import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_v6'
os.makedirs(OUT_DIR, exist_ok=True)


# ============================================================================
# EXACT CLIMBING SHOE LAST (BLUNT BOULDER TOE + SCULPTED ARCH + ASYMMETRY)
# t in [0, 1] from heel (-1.14) to toe (+1.14)
# theta in [-pi, pi]: 0 = top center, +pi/2 = outer(-Y), ±pi = sole bottom, -pi/2 = inner(+Y)
# ============================================================================
def shoe_last_point(t: float, theta: float) -> Vector:
    x = -1.14 + 2.28 * t

    # Climbing shoe asymmetry (big toe side +Y curves subtly inward)
    center_y = 0.048 * math.sin(math.pi * (t ** 1.3)) + 0.038 * (t ** 2.8)

    # Width profile: fuller athletic forefoot + blunt rounded climbing toe (NOT pointy!)
    if t < 0.10:
        w = 0.275 * math.sqrt(max(0.002, t / 0.10))
    elif t < 0.42:
        u = (t - 0.10) / 0.32
        w = 0.275 + 0.035 * math.sin(u * math.pi * 0.5)
    elif t < 0.84:
        u = (t - 0.42) / 0.42
        w = 0.31 + 0.105 * math.sin(u * math.pi)
    else:
        u = (t - 0.84) / 0.16
        # Blunt rounded boulder toe (power 2.2 instead of 1.5!)
        w = 0.31 * math.sqrt(max(0.002, 1.0 - (u ** 2.25)))

    # Sole bottom Z profile: real aggressive boulder downturn
    z_bot = (
        -0.315
        + 0.115 * math.exp(-((t - 0.38) / 0.16) ** 2)
        - 0.045 * math.exp(-((t - 0.78) / 0.17) ** 2)
        + 0.14 * (max(0.0, 0.09 - t) / 0.09) ** 1.8
        + 0.09 * (max(0.0, t - 0.92) / 0.08) ** 2.0
    )

    # Top profile Z: fuller boulder toe box, sleek instep peak at t=0.48, ankle dip at t=0.20, heel cup at t=0.05
    z_top = (
        0.33 * math.exp(-((t - 0.05) / 0.13) ** 2)
        + 0.11 * math.exp(-((t - 0.22) / 0.14) ** 2)
        + 0.46 * math.exp(-((t - 0.48) / 0.22) ** 2)
        + 0.14 * math.exp(-((t - 0.79) / 0.19) ** 2)
        - 0.12 * (t ** 3.2)
    )
    if t < 0.04:
        z_top = z_bot + (z_top - z_bot) * math.sqrt(max(0.03, t / 0.04))
    if t > 0.93:
        z_top = z_bot + (z_top - z_bot) * math.sqrt(max(0.03, (1.0 - t) / 0.07))

    cz = 0.5 * (z_top + z_bot)
    rz = max(0.018, 0.5 * (z_top - z_bot))

    ct = math.cos(theta)
    st = math.sin(theta)

    if ct < 0:
        # Flat climbing sole + crisp lower edge
        z_norm = -((-ct) ** 0.58)
        y_norm = math.copysign(abs(st) ** 0.80, st)
    else:
        taper = 0.76 + 0.24 * (1.0 - ct)
        z_norm = ct ** 0.88
        y_norm = st * taper

    asym_w = w * (1.06 if y_norm < 0 else 0.96)
    y = center_y - y_norm * asym_w  # +theta -> outer (-Y), -theta -> inner (+Y)
    z = cz + z_norm * rz
    return Vector((x, y, z))


def shoe_last_normal(t: float, theta: float) -> Vector:
    eps = 0.004
    p0 = shoe_last_point(max(0.002, min(0.998, t)), theta)
    pt = shoe_last_point(max(0.002, min(0.998, t + eps)), theta)
    pa = shoe_last_point(max(0.002, min(0.998, t)), theta + eps)
    n = (pt - p0).cross(pa - p0)
    if n.length < 1e-6:
        return Vector((0, 0, 1))
    n.normalize()
    # Ensure outward normal
    center = Vector((p0.x, 0.0, -0.05))
    if n.dot(p0 - center) < 0:
        n = -n
    return n


def collar_rim_theta(t: float) -> float:
    """Smooth continuous theta boundary for the ankle opening (t in [0.06, 0.48]). Returns 0 outside opening."""
    if t <= 0.06 or t >= 0.48:
        return 0.0
    u = (t - 0.06) / (0.48 - 0.06)  # 0 at Achilles, 1 at tongue base
    # Smooth arch opening: widest around u=0.45 (theta ~ 0.92 rad), smoothly closing to 0 at both ends!
    return 0.92 * (math.sin(u * math.pi) ** 0.72)


def rand_top_theta(t: float) -> float:
    """Smooth continuous theta height of the matte-black rubber rand (0 = top center, pi = bottom sole)."""
    # Smaller theta = HIGHER up the shoe wall!
    # At toe (t > 0.78): wraps all the way up to top (theta -> 0.0)
    # Midfoot arch stabilizer wave around t = 0.40: rises up (theta ~ 1.48)
    # Forefoot side around t = 0.64: dips lower to show grey microsuede (theta ~ 1.92)
    # Heel wrap (t < 0.16): rises up to wrap calcaneus (theta ~ 1.15)
    base = 1.95
    arch_wave = -0.44 * math.exp(-((t - 0.39) / 0.11) ** 2)
    heel_wrap = -0.82 * math.exp(-((t - 0.03) / 0.13) ** 2)
    toe_wrap = -1.95 * (max(0.0, (t - 0.68) / 0.24) ** 1.45)
    return max(0.0, min(2.35, base + arch_wave + heel_wrap + toe_wrap))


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


# ============================================================================
# 1. PARAMETRIC SMOOTH UPPER SHELL (ZERO JAGGED COLLAR EDGE!)
# ============================================================================
def build_upper_shell(mat_suede, mat_lining):
    bm = bmesh.new()
    nt = 80
    nv = 44  # sweeps from +rim_theta around the bottom (pi) to +2*pi - rim_theta!

    grid = []
    for i in range(nt + 1):
        t = 0.008 + 0.984 * (i / nt)
        th_start = collar_rim_theta(t)
        th_end = 2.0 * math.pi - th_start
        row = []
        for j in range(nv + 1):
            # When closed (th_start == 0), wrap seamlessly
            u = j / nv
            theta = th_start + (th_end - th_start) * u
            p = shoe_last_point(t, theta)
            row.append(bm.verts.new(p))
        grid.append(row)

    for i in range(nt):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    # Close heel & toe caps cleanly
    heel_v = bm.verts.new(shoe_last_point(0.0, math.pi * 0.5))
    toe_v = bm.verts.new(shoe_last_point(1.0, math.pi * 0.5))
    for j in range(nv):
        bm.faces.new((heel_v, grid[0][j + 1], grid[0][j]))
        bm.faces.new((toe_v, grid[-1][j], grid[-1][j + 1]))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Upper_Microsuede', bm, mat_suede)
    obj.data.materials.append(mat_lining)

    sol = obj.modifiers.new('WallThickness', 'SOLIDIFY')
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
# 2. RAZOR-SHARP PARAMETRIC RUBBER RAND + OUTSOLE + TOE CAP (ZERO SCALLOPS!)
# ============================================================================
def build_smooth_rubber_rand(mat_rubber):
    bm = bmesh.new()
    nt = 96
    nv = 32  # sweeps continuously from outer rand_top_theta(t) -> bottom sole (pi) -> inner (2pi - rand_top_theta(t))!

    grid = []
    for i in range(nt + 1):
        t = 0.005 + 0.990 * (i / nt)
        th_top = rand_top_theta(t)
        th_end = 2.0 * math.pi - th_top
        row = []
        for j in range(nv + 1):
            u = j / nv
            theta = th_top + (th_end - th_top) * u
            p = shoe_last_point(t, theta)
            n = shoe_last_normal(t, theta)
            # Slight molded thickness + raised stabilizer ridges on forefoot toe-hook!
            off = 0.006
            # 3 crisp molded toe-hook grip ribs on top of toe cap (t in [0.76, 0.90], top area)!
            if 0.75 < t < 0.91 and (theta < 0.65 or theta > 2.0 * math.pi - 0.65):
                rib = math.sin((t - 0.75) * 95.0)
                if rib > 0.35:
                    off += 0.005 * (rib - 0.35)
            row.append(bm.verts.new(p + n * off))
        grid.append(row)

    for i in range(nt):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    # Close toe & heel rubber ends
    heel_v = bm.verts.new(shoe_last_point(0.0, math.pi) + Vector((-0.008, 0, 0)))
    toe_v = bm.verts.new(shoe_last_point(1.0, math.pi * 0.5) + Vector((0.008, 0, 0)))
    for j in range(nv):
        bm.faces.new((heel_v, grid[0][j + 1], grid[0][j]))
        bm.faces.new((toe_v, grid[-1][j], grid[-1][j + 1]))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Rubber_Rand_Sole', bm, mat_rubber)

    sol = obj.modifiers.new('RubberThick', 'SOLIDIFY')
    sol.thickness = 0.018
    sol.offset = 1.0
    sol.use_rim = True

    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


# ============================================================================
# 3. CRISP DIAGONAL HEEL TENSION SLING (EXACT SCARPA/APEX-1.JPG BI-TENSION!)
# ============================================================================
def build_heel_tension_sling(mat_rubber):
    """Builds the iconic sculpted matte-black diagonal rubber sling wrapping from arch up to rear heel collar!"""
    bm = bmesh.new()
    nu = 36  # along sling from outer arch -> over rear Achilles -> inner arch
    nv = 8   # width of sling band

    grid = []
    for i in range(nu + 1):
        s = i / nu  # 0 = outer arch, 0.5 = rear heel top, 1.0 = inner arch
        # Symmetrical U-sling wrapping behind the heel!
        dist_from_rear = abs(s - 0.5) * 2.0  # 0 at rear heel, 1 at arch ends
        t_c = 0.05 + 0.36 * (dist_from_rear ** 1.05)
        side_sign = 1.0 if s < 0.5 else -1.0  # +1 = outer (-Y), -1 = inner (+Y)
        # Theta rises from arch bottom (2.05) up to Achilles collar (0.65)
        th_c = side_sign * (0.55 + 1.55 * (dist_from_rear ** 0.92))
        if abs(s - 0.5) < 0.05:
            th_c = (0.5 - s) * 11.0  # smooth wrap across rear center

        row = []
        for j in range(nv + 1):
            w_u = -0.5 + (j / nv)
            t_p = max(0.015, min(0.95, t_c + w_u * 0.095))
            th_p = th_c + side_sign * w_u * 0.14
            p = shoe_last_point(t_p, th_p)
            n = shoe_last_normal(t_p, th_p)
            row.append(bm.verts.new(p + n * 0.014))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Heel_Tension_Sling', bm, mat_rubber)

    sol = obj.modifiers.new('SlingThick', 'SOLIDIFY')
    sol.thickness = 0.016
    sol.offset = 1.0
    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


# ============================================================================
# 4. BREATHABLE DARK MESH TONGUE (SLIGHTLY RECESSED IN V-OPENING)
# ============================================================================
def build_tongue_mesh(mat_mesh):
    bm = bmesh.new()
    nu, nv = 26, 16
    grid = []
    for i in range(nu + 1):
        t = 0.42 + 0.34 * (i / nu)
        # V-taper narrows toward the toes (exact match to apex-1.jpg!)
        half_ang = 0.44 * (1.0 - 0.62 * (i / nu))
        row = []
        for j in range(nv + 1):
            ang = -half_ang + 2.0 * half_ang * (j / nv)
            p = shoe_last_point(t, ang)
            n = shoe_last_normal(t, ang)
            # Soft ribbed padding ridge
            lift = 0.008 + 0.007 * math.sin(math.pi * (j / nv))
            row.append(bm.verts.new(p + n * lift))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Tongue_Mesh', bm, mat_mesh)
    sol = obj.modifiers.new('Thick', 'SOLIDIFY')
    sol.thickness = 0.014
    sol.offset = 0.5
    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


# ============================================================================
# 5. PRECISION VELCRO STRAP + SLEEK AMBER ACCENT + TIP + FUZZY BASE PAD
# ============================================================================
def build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad):
    objs = []

    def strap_pt(s: float, w_off: float, lift: float) -> Vector:
        # Sweeps from medial (-1.22 rad, t=0.58) over instep (0, t=0.52) down-back to outer (+1.38 rad, t=0.38)!
        # Matches exact diagonal sweep of apex-1.jpg & apex-2.jpg!
        theta = -1.20 + 2.58 * s
        t_c = 0.56 - 0.19 * s
        p = shoe_last_point(t_c + w_off, theta)
        n = shoe_last_normal(t_c + w_off, theta)
        return p + n * lift

    # A. Main Woven Black Velcro Strap
    bm = bmesh.new()
    nu, nv = 36, 12
    grid = []
    for i in range(nu + 1):
        s = i / nu
        # Slight sleek taper at outer tip
        half_w = 0.068 * (1.0 - 0.14 * max(0.0, (s - 0.78) / 0.22))
        row = []
        for j in range(nv + 1):
            w_off = -half_w + 2.0 * half_w * (j / nv)
            row.append(bm.verts.new(strap_pt(s, w_off, 0.020)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    strap = create_mesh_obj('DYNO_Velcro_Strap', bm, mat_velcro)
    sol = strap.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.020; sol.offset = 1.0
    sub = strap.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    objs.append(strap)

    # B. Sleek Narrow Amber Racing Stripe along strap (exact proportion of apex-1.jpg!)
    bm_st = bmesh.new()
    grid_st = []
    for i in range(28 + 1):
        s = 0.20 + 0.68 * (i / 28)
        row = []
        for j in range(5):
            w_off = -0.011 + 0.022 * (j / 4)
            row.append(bm_st.verts.new(strap_pt(s, w_off, 0.040)))
        grid_st.append(row)
    for i in range(28):
        for j in range(4):
            bm_st.faces.new((grid_st[i][j], grid_st[i + 1][j], grid_st[i + 1][j + 1], grid_st[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_st, faces=bm_st.faces)
    stripe = create_mesh_obj('DYNO_Strap_Amber_Stripe', bm_st, mat_amber)
    sol_s = stripe.modifiers.new('Thick', 'SOLIDIFY'); sol_s.thickness = 0.005; sol_s.offset = 1.0
    sub_s = stripe.modifiers.new('SubD', 'SUBSURF'); sub_s.levels = 2; sub_s.render_levels = 2
    objs.append(stripe)

    # C. Sleek Molded Amber Rubber Pull-Tip at the very outer edge of the strap (NOT oversized!)
    bm_tip = bmesh.new()
    grid_tip = []
    for i in range(10 + 1):
        s = 0.90 + 0.12 * (i / 10)
        row = []
        for j in range(7):
            w_off = -0.056 + 0.088 * (j / 6)  # sits cleanly on lower-outer corner like apex-1.jpg!
            row.append(bm_tip.verts.new(strap_pt(s, w_off, 0.022)))
        grid_tip.append(row)
    for i in range(10):
        for j in range(6):
            bm_tip.faces.new((grid_tip[i][j], grid_tip[i + 1][j], grid_tip[i + 1][j + 1], grid_tip[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_tip, faces=bm_tip.faces)
    tip = create_mesh_obj('DYNO_Strap_Amber_Tip', bm_tip, mat_amber)
    sol_t = tip.modifiers.new('Thick', 'SOLIDIFY'); sol_t.thickness = 0.022; sol_t.offset = 1.0
    sub_t = tip.modifiers.new('SubD', 'SUBSURF'); sub_t.levels = 2; sub_t.render_levels = 2
    objs.append(tip)

    # D. Fuzzy Matte-Black Velcro Base Pad underneath outer strap end
    bm_pad = bmesh.new()
    grid_pad = []
    for i in range(16 + 1):
        s = 0.72 + 0.42 * (i / 16)
        row = []
        for j in range(7):
            w_off = -0.075 + 0.150 * (j / 6)
            row.append(bm_pad.verts.new(strap_pt(min(1.12, s), w_off, 0.005)))
        grid_pad.append(row)
    for i in range(16):
        for j in range(6):
            bm_pad.faces.new((grid_pad[i][j], grid_pad[i + 1][j], grid_pad[i + 1][j + 1], grid_pad[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_pad, faces=bm_pad.faces)
    pad = create_mesh_obj('DYNO_Velcro_Loop_Pad', bm_pad, mat_velcro_pad)
    sol_p = pad.modifiers.new('Thick', 'SOLIDIFY'); sol_p.thickness = 0.010; sol_p.offset = 1.0
    sub_p = pad.modifiers.new('SubD', 'SUBSURF'); sub_p.levels = 1; sub_p.render_levels = 1
    objs.append(pad)

    return objs


# ============================================================================
# 6. HOLLOW WOVEN PULL-TAB LOOPS + SMOOTH ANKLE COLLAR PIPING + AMBER STITCHING
# ============================================================================
def build_pull_tab_loop(name, base_pos: Vector, loop_dir: Vector, width_vec: Vector, height: float, mat_black, mat_amber):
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
        spread = math.cos(ang) * (height * 0.28) * (0.4 + 0.6 * math.sin(ang))
        center = base_pos + up * h + fwd * spread
        row = []
        for j in range(n_w + 1):
            v = -0.5 + (j / n_w)
            row.append(bm.verts.new(center + wdir * (v * 0.082)))
        grid.append(row)

    for i in range(n_arc):
        for j in range(n_w):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            f.material_index = 1 if (2 <= j <= 3) else 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj(name, bm, mat_black)
    obj.data.materials.append(mat_amber)
    sol = obj.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.010; sol.offset = 0.0
    sub = obj.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return obj


def build_collar_piping_and_stitching(mat_binding, mat_amber):
    """Traces the EXACT parametric collar_rim_theta(t) curve so piping sits 100% flush with zero gaps!"""
    pts = []
    n_side = 28
    # Outer side: heel (t=0.06) -> instep (t=0.48)
    for i in range(n_side):
        t = 0.06 + (0.48 - 0.06) * (i / n_side)
        th = collar_rim_theta(t)
        pts.append(shoe_last_point(t, th))
    # Inner side: instep (t=0.48) -> heel (t=0.06)
    for i in range(n_side):
        t = 0.48 - (0.48 - 0.06) * (i / n_side)
        th = 2.0 * math.pi - collar_rim_theta(t)
        pts.append(shoe_last_point(t, th))

    curve_data = bpy.data.curves.new('CollarPiping', type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.016
    curve_data.bevel_resolution = 5
    sp = curve_data.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for idx, p in enumerate(pts):
        sp.points[idx].co = (p.x, p.y, p.z, 1.0)
    sp.use_cyclic_u = True

    obj = bpy.data.objects.new('DYNO_Collar_Piping', curve_data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat_binding)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    obj.select_set(False)

    # Add signature Golden-Amber Collar Zigzag / Dashed Stitching right below the piping!
    bm_st = bmesh.new()
    for idx, p in enumerate(pts):
        if idx % 2 == 0:
            p_next = pts[(idx + 1) % len(pts)]
            p_mid = (p + p_next) * 0.5
            # Push slightly outward & down onto the microsuede collar border
            out_dir = Vector((0.0, p_mid.y, 0.0))
            if out_dir.length > 0.01:
                out_dir.normalize()
            s_pos = p_mid + out_dir * 0.013 + Vector((0, 0, -0.018))
            bmesh.ops.create_icosphere(bm_st, subdivisions=1, radius=0.0055, matrix=Matrix.Translation(s_pos))
    st_obj = create_mesh_obj('DYNO_Collar_Amber_Stitching', bm_st, mat_amber)
    return obj, st_obj


# ============================================================================
# 7. STUDIO-CALIBRATED PBR MATERIALS (DEEP MATTE RUBBER + VELVET MICROSUEDE)
# ============================================================================
def make_suede_mat():
    """Cool-grey velvety microsuede (#7C818A) with dual-frequency nap + subtle geometric amber panel stitching!"""
    mat = bpy.data.materials.new('DYNO_Microsuede_Grey')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    X, Y, Z = sep.outputs['X'], sep.outputs['Y'], sep.outputs['Z']

    # Dual-frequency suede nap
    n_hi = nt.nodes.new('ShaderNodeTexNoise')
    n_hi.inputs['Scale'].default_value = 540.0
    n_hi.inputs['Detail'].default_value = 12.0
    n_hi.inputs['Roughness'].default_value = 0.78
    nt.links.new(tc.outputs['Object'], n_hi.inputs['Vector'])

    n_lo = nt.nodes.new('ShaderNodeTexNoise')
    n_lo.inputs['Scale'].default_value = 28.0
    n_lo.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], n_lo.inputs['Vector'])

    # Rich medium-cool grey microsuede (matching apex-1.jpg — NOT chalky white!)
    m_col = nt.nodes.new('ShaderNodeMix'); m_col.data_type = 'RGBA'
    m_col.inputs['A'].default_value = (0.145, 0.155, 0.172, 1.0)
    m_col.inputs['B'].default_value = (0.245, 0.258, 0.282, 1.0)
    nt.links.new(n_hi.outputs['Fac'], m_col.inputs['Factor'])

    # Subtle geometric amber double-stitching across the side vamp (like apex-1.jpg!)
    # Diagonal line: z - 0.38*x = -0.11 for x in [0.02, 0.56]
    mul_x = nt.nodes.new('ShaderNodeMath'); mul_x.operation = 'MULTIPLY'; mul_x.inputs[1].default_value = 0.38
    nt.links.new(X, mul_x.inputs[0])
    sub_l = nt.nodes.new('ShaderNodeMath'); sub_l.operation = 'SUBTRACT'
    nt.links.new(Z, sub_l.inputs[0]); nt.links.new(mul_x.outputs['Value'], sub_l.inputs[1])
    off_l = nt.nodes.new('ShaderNodeMath'); off_l.operation = 'ADD'; off_l.inputs[1].default_value = 0.11
    nt.links.new(sub_l.outputs['Value'], off_l.inputs[0])
    ab_l = nt.nodes.new('ShaderNodeMath'); ab_l.operation = 'ABSOLUTE'
    nt.links.new(off_l.outputs['Value'], ab_l.inputs[0])
    lt_l = nt.nodes.new('ShaderNodeMath'); lt_l.operation = 'LESS_THAN'; lt_l.inputs[1].default_value = 0.0055
    nt.links.new(ab_l.outputs['Value'], lt_l.inputs[0])

    # X bounds for stitch [0.02, 0.55]
    gt_x = nt.nodes.new('ShaderNodeMath'); gt_x.operation = 'GREATER_THAN'; gt_x.inputs[1].default_value = 0.02
    nt.links.new(X, gt_x.inputs[0])
    lt_x = nt.nodes.new('ShaderNodeMath'); lt_x.operation = 'LESS_THAN'; lt_x.inputs[1].default_value = 0.55
    nt.links.new(X, lt_x.inputs[0])
    in_x = nt.nodes.new('ShaderNodeMath'); in_x.operation = 'MULTIPLY'
    nt.links.new(gt_x.outputs['Value'], in_x.inputs[0]); nt.links.new(lt_x.outputs['Value'], in_x.inputs[1])

    # Dashed stitch wave
    w_dash = nt.nodes.new('ShaderNodeTexWave'); w_dash.wave_type = 'BANDS'; w_dash.bands_direction = 'X'
    w_dash.inputs['Scale'].default_value = 46.0
    nt.links.new(tc.outputs['Object'], w_dash.inputs['Vector'])
    gt_d = nt.nodes.new('ShaderNodeMath'); gt_d.operation = 'GREATER_THAN'; gt_d.inputs[1].default_value = 0.45
    nt.links.new(w_dash.outputs['Fac'], gt_d.inputs[0])

    st_m1 = nt.nodes.new('ShaderNodeMath'); st_m1.operation = 'MULTIPLY'
    nt.links.new(lt_l.outputs['Value'], st_m1.inputs[0]); nt.links.new(in_x.outputs['Value'], st_m1.inputs[1])
    st_m = nt.nodes.new('ShaderNodeMath'); st_m.operation = 'MULTIPLY'
    nt.links.new(st_m1.outputs['Value'], st_m.inputs[0]); nt.links.new(gt_d.outputs['Value'], st_m.inputs[1])

    m_fin = nt.nodes.new('ShaderNodeMix'); m_fin.data_type = 'RGBA'
    m_fin.inputs['B'].default_value = (0.95, 0.54, 0.07, 1.0)
    nt.links.new(st_m.outputs['Value'], m_fin.inputs['Factor'])
    nt.links.new(m_col.outputs['Result'], m_fin.inputs['A'])

    nt.links.new(m_fin.outputs['Result'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.90
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = 0.65

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.34
    bump.inputs['Distance'].default_value = 0.0025
    nt.links.new(n_hi.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def make_simple_pbr(name, col, roughness=0.68, sheen=0.0, coat=0.0, bump_scale=320.0, bump_strength=0.18, wave=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*col, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = 0.02
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = sheen
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat

    tc = nt.nodes.new('ShaderNodeTexCoord')
    if wave:
        tex = nt.nodes.new('ShaderNodeTexWave')
        tex.wave_type = 'BANDS'; tex.bands_direction = 'DIAGONAL'
        tex.inputs['Scale'].default_value = bump_scale
    else:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 10.0
    nt.links.new(tc.outputs['Object'], tex.inputs['Vector'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = 0.0022
    nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mat_suede = make_suede_mat()
    # DEEP velvety matte vulcanized rubber (zero glossy plastic look!)
    mat_rubber = make_simple_pbr('DYNO_Rubber_Black', (0.011, 0.012, 0.014), roughness=0.68, coat=0.0, bump_scale=380.0, bump_strength=0.18)
    mat_mesh = make_simple_pbr('DYNO_Mesh_Dark', (0.022, 0.024, 0.029), roughness=0.84, sheen=0.25, bump_scale=160.0, bump_strength=0.34, wave=True)
    mat_velcro = make_simple_pbr('DYNO_Velcro_Black', (0.014, 0.015, 0.018), roughness=0.78, sheen=0.18, bump_scale=135.0, bump_strength=0.30, wave=True)
    mat_velcro_pad = make_simple_pbr('DYNO_Velcro_Pad', (0.009, 0.010, 0.012), roughness=0.96, sheen=0.12, bump_scale=560.0, bump_strength=0.38)
    mat_amber = make_simple_pbr('DYNO_Amber_Accent', (0.97, 0.54, 0.06), roughness=0.36, coat=0.12, bump_scale=220.0, bump_strength=0.06)
    mat_lining = make_simple_pbr('DYNO_Inner_Lining', (0.032, 0.035, 0.040), roughness=0.92, sheen=0.30, bump_scale=320.0, bump_strength=0.16)

    # Assemble every crisp physical part!
    upper = build_upper_shell(mat_suede, mat_lining)
    rand = build_smooth_rubber_rand(mat_rubber)
    sling = build_heel_tension_sling(mat_rubber)
    tongue = build_tongue_mesh(mat_mesh)
    strap_parts = build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad)
    collar, stitch = build_collar_piping_and_stitching(mat_velcro, mat_amber)

    # Dual sleek hollow heel pull-tabs + front tongue pull-tab!
    build_pull_tab_loop('DYNO_PullTab_Heel_Outer', Vector((-0.98, -0.09, 0.25)), Vector((-0.34, -0.16, 0.93)), Vector((0.22, 0.96, 0.0)), 0.25, mat_velcro, mat_amber)
    build_pull_tab_loop('DYNO_PullTab_Heel_Inner', Vector((-0.95, 0.13, 0.25)), Vector((-0.14, 0.16, 0.97)), Vector((-0.22, 0.96, 0.0)), 0.24, mat_velcro, mat_amber)
    build_pull_tab_loop('DYNO_PullTab_Tongue', Vector((-0.02, 0.02, 0.41)), Vector((-0.35, 0.0, 0.94)), Vector((0.0, 1.0, 0.0)), 0.15, mat_velcro, mat_amber)

    # Studio preview renders!
    scene = bpy.context.scene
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

    cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 62
    cam = bpy.data.objects.new('Cam', cam_d)
    scene.collection.objects.link(cam); scene.camera = cam

    for name, loc in [
        ('v6_side_outer', (0.05, -4.1, 0.25)),
        ('v6_front_3q', (3.0, -2.8, 0.95)),
        ('v6_rear_3q', (-2.9, -2.7, 0.95)),
        ('v6_sole_oblique', (2.6, -2.6, -1.35)),
    ]:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.02)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 6 STUDIO RENDERS COMPLETE!")


if __name__ == '__main__':
    main()
