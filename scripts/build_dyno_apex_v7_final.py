import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_v7'
os.makedirs(OUT_DIR, exist_ok=True)


# ============================================================================
# EXACT CLIMBING SHOE LAST (CLEAN QUAD-CAPPED BLUNT BOULDER TOE + ASYMMETRY)
# t in [0, 1] from heel (-1.12) to toe (+1.12)
# theta in [0, 2*pi]: 0 = top center, +pi/2 = outer(-Y), pi = sole bottom, 3pi/2 = inner(+Y)
# ============================================================================
def shoe_last_point(t: float, theta: float) -> Vector:
    x = -1.12 + 2.24 * t

    # Subtle boulder shoe asymmetry (+Y = medial big toe side)
    center_y = 0.045 * math.sin(math.pi * (t ** 1.25)) + 0.032 * (t ** 2.6)

    # Full athletic forefoot + rounded blunt boulder toe (no pointy pinch!)
    if t < 0.11:
        w = 0.285 * math.sin((t / 0.11) * math.pi * 0.5) ** 0.72
    elif t < 0.42:
        u = (t - 0.11) / 0.31
        w = 0.285 + 0.035 * math.sin(u * math.pi * 0.5)
    elif t < 0.85:
        u = (t - 0.42) / 0.43
        w = 0.32 + 0.095 * math.sin(u * math.pi)
    else:
        u = (t - 0.85) / 0.15
        w = 0.32 * math.cos(u * math.pi * 0.5) ** 0.72

    # Sole bottom Z profile (real aggressive boulder downturn + sculpted arch)
    z_bot = (
        -0.315
        + 0.115 * math.exp(-((t - 0.38) / 0.16) ** 2)
        - 0.042 * math.exp(-((t - 0.77) / 0.17) ** 2)
        + 0.13 * (max(0.0, 0.09 - t) / 0.09) ** 1.8
        + 0.08 * (max(0.0, t - 0.92) / 0.08) ** 2.0
    )

    # Top profile Z (matches apex-1.jpg silhouette!)
    z_top = (
        0.32 * math.exp(-((t - 0.06) / 0.13) ** 2)
        + 0.11 * math.exp(-((t - 0.22) / 0.14) ** 2)
        + 0.455 * math.exp(-((t - 0.47) / 0.22) ** 2)
        + 0.16 * math.exp(-((t - 0.79) / 0.20) ** 2)
        - 0.10 * (t ** 3.4)
    )
    if t < 0.05:
        z_top = z_bot + (z_top - z_bot) * math.sin((t / 0.05) * math.pi * 0.5) ** 0.65
    if t > 0.93:
        z_top = z_bot + (z_top - z_bot) * math.cos(((t - 0.93) / 0.07) * math.pi * 0.5) ** 0.65

    cz = 0.5 * (z_top + z_bot)
    rz = max(0.020, 0.5 * (z_top - z_bot))

    ct = math.cos(theta)
    st = math.sin(theta)

    if ct < 0:
        z_norm = -((-ct) ** 0.58)
        y_norm = math.copysign(abs(st) ** 0.80, st)
    else:
        taper = 0.77 + 0.23 * (1.0 - ct)
        z_norm = ct ** 0.88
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
    if t <= 0.065 or t >= 0.475:
        return 0.0
    u = (t - 0.065) / (0.475 - 0.065)
    return 0.90 * (math.sin(u * math.pi) ** 0.72)


def rand_top_theta(t: float) -> float:
    # Smooth sweeping rubber rand line matching apex-1.jpg & apex-2.jpg!
    base = 1.96
    arch_wave = -0.48 * math.exp(-((t - 0.39) / 0.115) ** 2)
    heel_wrap = -0.78 * math.exp(-((t - 0.03) / 0.13) ** 2)
    toe_wrap = -1.96 * (max(0.0, (t - 0.69) / 0.23) ** 1.48)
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
# 1. UPPER MICROSUEDE SHELL (CLEAN SMOOTH LAST + HOLLOW LINED CAVITY)
# ============================================================================
def build_upper_shell(mat_suede, mat_lining):
    bm = bmesh.new()
    nt = 76
    nv = 40
    grid = []
    for i in range(nt + 1):
        t = 0.012 + 0.976 * (i / nt)
        th_start = collar_rim_theta(t)
        th_end = 2.0 * math.pi - th_start
        row = []
        for j in range(nv + 1):
            theta = th_start + (th_end - th_start) * (j / nv)
            row.append(bm.verts.new(shoe_last_point(t, theta)))
        grid.append(row)

    for i in range(nt):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    # Smooth rounded end caps (multi-ring collapse to avoid pinch!)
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
# 2. SCULPTED MATTE-BLACK RUBBER RAND + OUTSOLE + MOLDED TOE-HOOK RIBS
# ============================================================================
def build_smooth_rubber_rand(mat_rubber):
    bm = bmesh.new()
    nt = 92
    nv = 32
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
            # 3 crisp molded toe-hook grip grooves on dorsal toe cap!
            if 0.76 < t < 0.90 and (theta < 0.62 or theta > 2.0 * math.pi - 0.62):
                rib = math.sin((t - 0.76) * 115.0)
                if rib > 0.40:
                    off += 0.0045 * (rib - 0.40)
            # Molded Vibram outsole step along the very bottom (theta near pi)
            if abs(theta - math.pi) < 0.55 and (t > 0.46 or t < 0.28):
                off += 0.008 * math.cos((abs(theta - math.pi) / 0.55) * math.pi * 0.5)
            row.append(bm.verts.new(p + n * off))
        grid.append(row)

    for i in range(nt):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    # Smooth rounded end caps without pinch (extra intermediate ring)
    heel_v = bm.verts.new(shoe_last_point(0.002, math.pi) + Vector((-0.008, 0, 0)))
    toe_v = bm.verts.new(shoe_last_point(0.998, math.pi * 0.6) + Vector((0.008, 0, 0)))
    for j in range(nv):
        bm.faces.new((heel_v, grid[0][j + 1], grid[0][j]))
        bm.faces.new((toe_v, grid[-1][j], grid[-1][j + 1]))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Rubber_Rand_Sole', bm, mat_rubber)

    sol = obj.modifiers.new('RubberThick', 'SOLIDIFY')
    sol.thickness = 0.017
    sol.offset = 1.0
    sol.use_rim = True

    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


# ============================================================================
# 3. BOLD DIAGONAL HEEL TENSION SLING (EXACT APEX-1.JPG PROPORTIONS!)
# ============================================================================
def build_heel_tension_sling(mat_rubber):
    bm = bmesh.new()
    nu = 40
    nv = 8
    grid = []
    for i in range(nu + 1):
        s = i / nu  # 0 = outer arch, 0.5 = rear heel collar, 1.0 = inner arch
        dist = abs(s - 0.5) * 2.0
        t_c = 0.055 + 0.34 * (dist ** 1.02)
        side_sign = 1.0 if s < 0.5 else -1.0
        th_c = side_sign * (0.48 + 1.58 * (dist ** 0.90))
        if abs(s - 0.5) < 0.055:
            th_c = (0.5 - s) * 8.7

        # Bold architectural band width (0.145 -> matches apex-1.jpg!)
        half_band = 0.072 * (1.0 - 0.15 * dist)
        row = []
        for j in range(nv + 1):
            w_u = -1.0 + 2.0 * (j / nv)
            t_p = max(0.015, min(0.95, t_c + w_u * half_band))
            th_p = th_c + side_sign * w_u * 0.15
            p = shoe_last_point(t_p, th_p)
            n = shoe_last_normal(t_p, th_p)
            row.append(bm.verts.new(p + n * 0.013))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Heel_Tension_Sling', bm, mat_rubber)
    sol = obj.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.016; sol.offset = 1.0
    sub = obj.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return obj


# ============================================================================
# 4. FLUSH RIBBED BREATHABLE MESH TONGUE (TAPERED SMOOTHLY INTO VAMP)
# ============================================================================
def build_tongue_mesh(mat_mesh):
    bm = bmesh.new()
    nu, nv = 28, 16
    grid = []
    for i in range(nu + 1):
        u = i / nu
        t = 0.42 + 0.32 * u
        half_ang = 0.42 * (1.0 - 0.68 * u)
        # Taper lift smoothly to 0 at front end so it sits 100% flush with microsuede!
        end_fade = math.sin(min(1.0, (1.0 - u) * 3.5) * math.pi * 0.5)
        row = []
        for j in range(nv + 1):
            v = j / nv
            ang = -half_ang + 2.0 * half_ang * v
            p = shoe_last_point(t, ang)
            n = shoe_last_normal(t, ang)
            lift = (0.003 + 0.008 * math.sin(math.pi * v)) * end_fade
            row.append(bm.verts.new(p + n * lift))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj('DYNO_Tongue_Mesh', bm, mat_mesh)
    sol = obj.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.010; sol.offset = 0.4
    sub = obj.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return obj


# ============================================================================
# 5. PRECISION VELCRO STRAP + SLEEK AMBER PINSTRIPE & COMPACT TIP (APEX-1.JPG!)
# ============================================================================
def build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad):
    objs = []

    def strap_pt(s: float, w_off: float, lift: float) -> Vector:
        theta = -1.18 + 2.54 * s
        t_c = 0.57 - 0.21 * s
        p = shoe_last_point(t_c + w_off, theta)
        n = shoe_last_normal(t_c + w_off, theta)
        return p + n * lift

    # A. Main Woven Black Velcro Strap
    bm = bmesh.new()
    nu, nv = 36, 12
    grid = []
    for i in range(nu + 1):
        s = i / nu
        half_w = 0.068 * (1.0 - 0.16 * max(0.0, (s - 0.78) / 0.22))
        row = []
        for j in range(nv + 1):
            w_off = -half_w + 2.0 * half_w * (j / nv)
            row.append(bm.verts.new(strap_pt(s, w_off, 0.019)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    strap = create_mesh_obj('DYNO_Velcro_Strap', bm, mat_velcro)
    sol = strap.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.019; sol.offset = 1.0
    sub = strap.modifiers.new('SubD', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    objs.append(strap)

    # B. Sleek Slim Amber Accent Pinstripe along strap (exact proportion of apex-1.jpg!)
    bm_st = bmesh.new()
    grid_st = []
    for i in range(28 + 1):
        s = 0.24 + 0.66 * (i / 28)
        row = []
        for j in range(5):
            w_off = -0.022 + 0.016 * (j / 4)  # sleek slim stripe on lower-center of strap!
            row.append(bm_st.verts.new(strap_pt(s, w_off, 0.038)))
        grid_st.append(row)
    for i in range(28):
        for j in range(4):
            bm_st.faces.new((grid_st[i][j], grid_st[i + 1][j], grid_st[i + 1][j + 1], grid_st[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_st, faces=bm_st.faces)
    stripe = create_mesh_obj('DYNO_Strap_Amber_Stripe', bm_st, mat_amber)
    sol_s = stripe.modifiers.new('Thick', 'SOLIDIFY'); sol_s.thickness = 0.004; sol_s.offset = 1.0
    sub_s = stripe.modifiers.new('SubD', 'SUBSURF'); sub_s.levels = 2; sub_s.render_levels = 2
    objs.append(stripe)

    # C. Compact Molded Amber Rubber Pull-Tip tucked cleanly at outer end (NOT a big square!)
    bm_tip = bmesh.new()
    grid_tip = []
    for i in range(10 + 1):
        s = 0.92 + 0.10 * (i / 10)
        row = []
        for j in range(7):
            w_off = -0.058 + 0.062 * (j / 6)
            row.append(bm_tip.verts.new(strap_pt(s, w_off, 0.017)))
        grid_tip.append(row)
    for i in range(10):
        for j in range(6):
            bm_tip.faces.new((grid_tip[i][j], grid_tip[i + 1][j], grid_tip[i + 1][j + 1], grid_tip[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_tip, faces=bm_tip.faces)
    tip = create_mesh_obj('DYNO_Strap_Amber_Tip', bm_tip, mat_amber)
    sol_t = tip.modifiers.new('Thick', 'SOLIDIFY'); sol_t.thickness = 0.018; sol_t.offset = 1.0
    sub_t = tip.modifiers.new('SubD', 'SUBSURF'); sub_t.levels = 2; sub_t.render_levels = 2
    objs.append(tip)

    # D. Fuzzy Matte-Black Velcro Base Pad underneath outer strap end
    bm_pad = bmesh.new()
    grid_pad = []
    for i in range(16 + 1):
        s = 0.72 + 0.44 * (i / 16)
        row = []
        for j in range(7):
            w_off = -0.074 + 0.148 * (j / 6)
            row.append(bm_pad.verts.new(strap_pt(min(1.14, s), w_off, 0.005)))
        grid_pad.append(row)
    for i in range(16):
        for j in range(6):
            bm_pad.faces.new((grid_pad[i][j], grid_pad[i + 1][j], grid_pad[i + 1][j + 1], grid_pad[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_pad, faces=bm_pad.faces)
    pad = create_mesh_obj('DYNO_Velcro_Loop_Pad', bm_pad, mat_velcro_pad)
    sol_p = pad.modifiers.new('Thick', 'SOLIDIFY'); sol_p.thickness = 0.009; sol_p.offset = 1.0
    sub_p = pad.modifiers.new('SubD', 'SUBSURF'); sub_p.levels = 1; sub_p.render_levels = 1
    objs.append(pad)

    return objs


# ============================================================================
# 6. HOLLOW PULL-TABS + ANKLE COLLAR PIPING + VISIBLE GOLDEN ZIGZAG STITCHING!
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
            row.append(bm.verts.new(center + wdir * (v * 0.080)))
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


def build_collar_piping_and_zigzag(mat_binding, mat_amber):
    pts = []
    n_side = 36
    for i in range(n_side):
        t = 0.065 + (0.475 - 0.065) * (i / n_side)
        pts.append((t, collar_rim_theta(t)))
    for i in range(n_side):
        t = 0.475 - (0.475 - 0.065) * (i / n_side)
        pts.append((t, 2.0 * math.pi - collar_rim_theta(t)))

    curve_data = bpy.data.curves.new('CollarPiping', type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.016
    curve_data.bevel_resolution = 5
    sp = curve_data.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for idx, (t, th) in enumerate(pts):
        p = shoe_last_point(t, th)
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

    # Real 3D Golden-Amber Zigzag Overlock Stitching hugging the collar border (iconic detail from apex-1.jpg!)
    zz_curve = bpy.data.curves.new('CollarZigZag', type='CURVE')
    zz_curve.dimensions = '3D'
    zz_curve.bevel_depth = 0.0042
    zz_curve.bevel_resolution = 3
    zsp = zz_curve.splines.new('POLY')
    z_pts = []
    for idx, (t, th) in enumerate(pts):
        # Alternate slightly up/down along theta for authentic zigzag overlock stitch!
        side = 1.0 if th < math.pi else -1.0
        zig = 0.055 if (idx % 2 == 0) else 0.115
        th_z = th + side * zig
        p = shoe_last_point(t, th_z)
        n = shoe_last_normal(t, th_z)
        z_pts.append(p + n * 0.006)
    zsp.points.add(len(z_pts) - 1)
    for idx, p in enumerate(z_pts):
        zsp.points[idx].co = (p.x, p.y, p.z, 1.0)
    zsp.use_cyclic_u = True

    zz_obj = bpy.data.objects.new('DYNO_Collar_ZigZag_Stitch', zz_curve)
    bpy.context.scene.collection.objects.link(zz_obj)
    zz_obj.data.materials.append(mat_amber)
    bpy.context.view_layer.objects.active = zz_obj
    zz_obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    zz_obj.data.polygons.foreach_set('use_smooth', [True] * len(zz_obj.data.polygons))
    zz_obj.select_set(False)
    return obj, zz_obj


# ============================================================================
# 7. STUDIO-CALIBRATED PBR MATERIALS (FOLLOWING EL4CTEO/BLENDER-SKILLS!)
# ============================================================================
def make_suede_mat():
    mat = bpy.data.materials.new('DYNO_Microsuede_Grey')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    X, Y, Z = sep.outputs['X'], sep.outputs['Y'], sep.outputs['Z']

    # Physical-scale suede micro-nap (EL4CTEO/blender-skills: avoid sub-pixel noise, use dual coherent scales!)
    n_hi = nt.nodes.new('ShaderNodeTexNoise')
    n_hi.inputs['Scale'].default_value = 210.0
    n_hi.inputs['Detail'].default_value = 8.0
    n_hi.inputs['Roughness'].default_value = 0.70
    nt.links.new(tc.outputs['Object'], n_hi.inputs['Vector'])

    n_broad = nt.nodes.new('ShaderNodeTexNoise')
    n_broad.inputs['Scale'].default_value = 16.0
    n_broad.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], n_broad.inputs['Vector'])

    # Rich medium-cool grey microsuede (calibrated so it stays rich neutral grey under RoomEnvironment IBL!)
    m_col = nt.nodes.new('ShaderNodeMix'); m_col.data_type = 'RGBA'
    m_col.inputs['A'].default_value = (0.14, 0.148, 0.165, 1.0)
    m_col.inputs['B'].default_value = (0.22, 0.232, 0.255, 1.0)
    nt.links.new(n_hi.outputs['Fac'], m_col.inputs['Factor'])

    # Two parallel geometric amber panel stitching lines on microsuede vamp (apex-1.jpg!)
    def stitch_line(z_offset, x_min, x_max):
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = 0.36
        nt.links.new(X, mx.inputs[0])
        sb = nt.nodes.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'
        nt.links.new(Z, sb.inputs[0]); nt.links.new(mx.outputs['Value'], sb.inputs[1])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = z_offset
        nt.links.new(sb.outputs['Value'], ad.inputs[0])
        ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
        nt.links.new(ad.outputs['Value'], ab.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0055
        nt.links.new(ab.outputs['Value'], lt.inputs[0])

        gx = nt.nodes.new('ShaderNodeMath'); gx.operation = 'GREATER_THAN'; gx.inputs[1].default_value = x_min
        nt.links.new(X, gx.inputs[0])
        lx = nt.nodes.new('ShaderNodeMath'); lx.operation = 'LESS_THAN'; lx.inputs[1].default_value = x_max
        nt.links.new(X, lx.inputs[0])
        ix = nt.nodes.new('ShaderNodeMath'); ix.operation = 'MULTIPLY'
        nt.links.new(gx.outputs['Value'], ix.inputs[0]); nt.links.new(lx.outputs['Value'], ix.inputs[1])

        res = nt.nodes.new('ShaderNodeMath'); res.operation = 'MULTIPLY'
        nt.links.new(lt.outputs['Value'], res.inputs[0]); nt.links.new(ix.outputs['Value'], res.inputs[1])
        return res.outputs['Value']

    st1 = stitch_line(0.115, 0.04, 0.56)
    st2 = stitch_line(-0.015, 0.08, 0.52)
    st_both = nt.nodes.new('ShaderNodeMath'); st_both.operation = 'MAXIMUM'
    nt.links.new(st1, st_both.inputs[0]); nt.links.new(st2, st_both.inputs[1])

    w_dash = nt.nodes.new('ShaderNodeTexWave'); w_dash.wave_type = 'BANDS'; w_dash.bands_direction = 'X'
    w_dash.inputs['Scale'].default_value = 42.0
    nt.links.new(tc.outputs['Object'], w_dash.inputs['Vector'])
    gt_d = nt.nodes.new('ShaderNodeMath'); gt_d.operation = 'GREATER_THAN'; gt_d.inputs[1].default_value = 0.45
    nt.links.new(w_dash.outputs['Fac'], gt_d.inputs[0])

    st_final = nt.nodes.new('ShaderNodeMath'); st_final.operation = 'MULTIPLY'
    nt.links.new(st_both.outputs['Value'], st_final.inputs[0]); nt.links.new(gt_d.outputs['Value'], st_final.inputs[1])

    m_fin = nt.nodes.new('ShaderNodeMix'); m_fin.data_type = 'RGBA'
    m_fin.inputs['B'].default_value = (0.95, 0.55, 0.08, 1.0)
    nt.links.new(st_final.outputs['Value'], m_fin.inputs['Factor'])
    nt.links.new(m_col.outputs['Result'], m_fin.inputs['A'])

    nt.links.new(m_fin.outputs['Result'], bsdf.inputs['Base Color'])

    # Separate broad roughness variation (0.86..0.94) per EL4CTEO/blender-skills
    mr_r = nt.nodes.new('ShaderNodeMapRange')
    mr_r.inputs['To Min'].default_value = 0.86
    mr_r.inputs['To Max'].default_value = 0.94
    nt.links.new(n_broad.outputs['Fac'], mr_r.inputs['Value'])
    nt.links.new(mr_r.outputs['Result'], bsdf.inputs['Roughness'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.28
    bump.inputs['Distance'].default_value = 0.0022
    nt.links.new(n_hi.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def make_pbr_part(name, col, roughness=0.68, bump_scale=220.0, bump_strength=0.18, wave=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*col, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = 0.02

    tc = nt.nodes.new('ShaderNodeTexCoord')
    if wave:
        tex = nt.nodes.new('ShaderNodeTexWave')
        tex.wave_type = 'BANDS'; tex.bands_direction = 'DIAGONAL'
        tex.inputs['Scale'].default_value = bump_scale
    else:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], tex.inputs['Vector'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = 0.002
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

    mat_suede = make_suede_mat()
    mat_rubber = make_pbr_part('DYNO_Rubber_Black', (0.011, 0.012, 0.014), roughness=0.66, bump_scale=240.0, bump_strength=0.16)
    mat_mesh = make_pbr_part('DYNO_Mesh_Dark', (0.022, 0.024, 0.029), roughness=0.84, bump_scale=120.0, bump_strength=0.30, wave=True)
    mat_velcro = make_pbr_part('DYNO_Velcro_Black', (0.014, 0.015, 0.018), roughness=0.78, bump_scale=110.0, bump_strength=0.26, wave=True)
    mat_velcro_pad = make_pbr_part('DYNO_Velcro_Pad', (0.008, 0.009, 0.011), roughness=0.96, bump_scale=320.0, bump_strength=0.32)
    mat_amber = make_pbr_part('DYNO_Amber_Accent', (0.97, 0.54, 0.06), roughness=0.36, bump_scale=180.0, bump_strength=0.05)
    mat_lining = make_pbr_part('DYNO_Inner_Lining', (0.030, 0.032, 0.038), roughness=0.92, bump_scale=220.0, bump_strength=0.14)

    parts = []
    parts.append(build_upper_shell(mat_suede, mat_lining))
    parts.append(build_smooth_rubber_rand(mat_rubber))
    parts.append(build_heel_tension_sling(mat_rubber))
    parts.append(build_tongue_mesh(mat_mesh))
    parts.extend(build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad))
    c_pipe, c_zz = build_collar_piping_and_zigzag(mat_velcro, mat_amber)
    parts.extend([c_pipe, c_zz])
    parts.append(build_pull_tab_loop('DYNO_PullTab_Heel_Outer', Vector((-0.96, -0.09, 0.24)), Vector((-0.34, -0.16, 0.93)), Vector((0.22, 0.96, 0.0)), 0.24, mat_velcro, mat_amber))
    parts.append(build_pull_tab_loop('DYNO_PullTab_Heel_Inner', Vector((-0.93, 0.13, 0.24)), Vector((-0.14, 0.16, 0.97)), Vector((-0.22, 0.96, 0.0)), 0.23, mat_velcro, mat_amber))
    parts.append(build_pull_tab_loop('DYNO_PullTab_Tongue', Vector((-0.02, 0.02, 0.40)), Vector((-0.35, 0.0, 0.94)), Vector((0.0, 1.0, 0.0)), 0.14, mat_velcro, mat_amber))

    # Apply all modifiers cleanly & join into a single high-poly studio shoe for unified 4K PBR bake!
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
    print(f"FINAL HIGH-POLY SHOE: verts={len(shoe.data.vertices)}, polys={len(shoe.data.polygons)}")

    # Clean non-overlapping Smart UV Project across all parts
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006)
    bpy.ops.object.mode_set(mode='OBJECT')

    # Cycles PBR Bake (BaseColor 4K, Roughness 2K, AO 2K, Normal 2K) following EL4CTEO/blender-skills!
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

    print("BAKING 2K NORMAL...")
    img_norm = bake_pass_to_image(shoe, 'DYNO_Normal_2K', 2048, 'NORMAL', 'Non-Color')
    img_norm.pack()

    scene.cycles.samples = 16
    print("BAKING 2K AO...")
    img_ao = bake_pass_to_image(shoe, 'DYNO_AO_2K', 2048, 'AO', 'Non-Color')
    img_ao.pack()

    # Build final glTF 2.0 material with glTF Occlusion node (ORM pattern from EL4CTEO/blender-skills!)
    final_mat = bpy.data.materials.new('DYNO_APEX_STUDIO_4K')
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
    norm_map = fnt.nodes.new('ShaderNodeNormalMap'); norm_map.inputs['Strength'].default_value = 1.0

    # Gentle physical AO crevice blend (0.28) + glTF native Occlusion socket!
    ao_mix = fnt.nodes.new('ShaderNodeMix'); ao_mix.data_type = 'RGBA'; ao_mix.blend_type = 'MULTIPLY'
    ao_mix.inputs['Factor'].default_value = 0.35
    fnt.links.new(t_col.outputs['Color'], ao_mix.inputs['A'])
    fnt.links.new(t_ao.outputs['Color'], ao_mix.inputs['B'])

    fnt.links.new(ao_mix.outputs['Result'], fbsdf.inputs['Base Color'])
    fnt.links.new(t_rough.outputs['Color'], fbsdf.inputs['Roughness'])
    fnt.links.new(t_norm.outputs['Color'], norm_map.inputs['Color'])
    fnt.links.new(norm_map.outputs['Normal'], fbsdf.inputs['Normal'])
    fbsdf.inputs['Metallic'].default_value = 0.02

    shoe.data.materials.clear()
    shoe.data.materials.append(final_mat)

    # Export Draco-compressed ultra-high-poly GLB!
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
    print(f"EXPORTED FINAL DRACO 4K GLB: {OUT_GLB} ({os.path.getsize(OUT_GLB)} bytes)")

    # Render 4 studio verification shots OF THE FINAL BAKED MATERIAL!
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
        ('v7_side_outer', (0.05, -4.1, 0.25)),
        ('v7_front_3q', (3.0, -2.8, 0.95)),
        ('v7_rear_3q', (-2.9, -2.7, 0.95)),
        ('v7_sole_oblique', (2.6, -2.6, -1.35)),
    ]:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.02)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 7 BAKE + EXPORT + STUDIO RENDERS COMPLETE!")


if __name__ == '__main__':
    main()
