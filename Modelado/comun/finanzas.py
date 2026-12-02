"""Pieces shared by the finance buildings, in the delivery style of the artist (same textures, joinery and plants).

Materials named and coloured like the corporate tower's, so the game finds the same texture layers already baked.
Front of every building toward -Y, lot centred on the origin, ground at Z=0.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geometria import *

stonewhite = texture('18_Piedra_corporativa', (.57, .59, .57), .78, kind='facade')
bark = texture('20_Corteza', (.30, .21, .105), .95)
pot = texture('21_Maceta', (.69, .70, .65), .7)
flooring = texture('22_Pavimento', (.71, .69, .62), .75, kind='roof')
roofstone = texture('27_Cubierta_losa', (.44, .49, .51), .80, kind='roof')
clear = plain('23_Vidrio_claro', (.18, .32, .39), .14, .08)
white = plain('24_Blanco_sanitario', (.91, .93, .88), .45)
silver = plain('26_Acero_satinado', (.48, .53, .54), .28, .8)
bronze = plain('28_Bronce_oscuro', (.36, .26, .15), .37, .70)
deskmat = plain('29_Escritorio_roble', (.47, .33, .20), .67)
screen = plain('30_Monitor', (.025, .055, .075), .21, .25)
chairmat = plain('31_Tapiceria_petroleo', (.12, .22, .27), .82)
blueglass = plain('33_Vidrio_azul_corporativo', (.075, .19, .26), .21, .12)
officeglow = plain('34_Luz_calida_oficinas_corporativa', (1, .72, .42), .52, 0, .8)
navy = plain('35_Panel_azul_banco', (.045, .11, .25), .42, .15)
flagblue = plain('36_Bandera_azul', (.07, .16, .38), .85)
ticker = plain('37_Pantalla_cotizaciones', (.02, .04, .07), .25, .2)
tickerline = plain('38_Linea_cotizaciones', (.25, .62, 1.0), .4, 0, 4)
for m, a in [(clear, .30), (glass, .16), (blueglass, .63)]:
    m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = a
    m.diffuse_color = (*m.diffuse_color[:3], a)
for m, c in zip(leafm, [(.23, .39, .055), (.40, .53, .085), (.12, .29, .035)]):
    m.diffuse_color = (*c, 1); m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*c, 1)


def pane(name, axis, fixed, a, b, lo, hi, mat):
    vs = [(a, fixed, lo), (b, fixed, lo), (b, fixed, hi), (a, fixed, hi)] if axis == 'X' else [(fixed, a, lo), (fixed, b, lo), (fixed, b, hi), (fixed, a, hi)]
    reverse = (axis == 'X' and fixed > 0) or (axis == 'Y' and fixed < 0)
    return mesh(name, vs, [(3, 2, 1, 0) if reverse else (0, 1, 2, 3)], mat)


def ribbon(name, axis, fixed, a, b, lo, hi, n, mat=blueglass, transom=True):
    """A glazed band with aluminium mullions and transoms, as in the corporate tower."""
    pane(name + '_vidrio', axis, fixed, a, b, lo, hi, mat)
    sign = -1 if fixed < 0 else 1
    for j in range(n + 1):
        u = a + (b - a) * j / n
        pane(name + '_montante', axis, fixed + sign * .045, u - .03, u + .03, lo, hi, dark)
    for z in [lo, hi] + ([hi - .30] if transom else []):
        pane(name + '_travesano', axis, fixed + sign * .045, a, b, z - .025, z + .025, dark)


def interior(x0, x1, y0, y1, z, desks=2, lights=2):
    """Floor, desks with monitors and a warm ceiling light, seen through the glass."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cube('Piso_interior', (cx, cy, z + .03), (x1 - x0, y1 - y0, .05), flooring)
    for j in range(desks):
        x = x0 + (j + 1) * (x1 - x0) / (desks + 1)
        y = y0 + (y1 - y0) * .55
        cube('Escritorio', (x, y, z + .80), (1.1, .6, .06), deskmat)
        cube('Frente_escritorio', (x, y + .27, z + .45), (1.0, .04, .70), deskmat)
        cube('Monitor', (x, y + .12, z + 1.07), (.42, .05, .32), screen)
        cube('Silla', (x, y - .55, z + .45), (.42, .42, .10), chairmat)
        cube('Respaldo_silla', (x, y - .76, z + .76), (.42, .06, .55), chairmat)
    for j in range(lights):
        x = x0 + (j + 1) * (x1 - x0) / (lights + 1)
        cube('Luminaria_interior', (x, cy, z + 2.95), (1.4, .28, .035), officeglow)


def bank_logo(x, y, z, s, mat=white):
    """The classical bank front: base, three columns and a pediment, standing proud of a wall that faces -Y."""
    d = .06
    cube('Logo_banco_base', (x, y, z - .42 * s), (1.0 * s, d, .12 * s), mat)
    cube('Logo_banco_cornisa', (x, y, z + .30 * s), (.95 * s, d, .09 * s), mat)
    for u in [-.32, 0, .32]:
        cube('Logo_banco_columna', (x + u * s, y, z - .06 * s), (.13 * s, d, .60 * s), mat)
    mesh('Logo_banco_fronton', [(x - .52 * s, y - d / 2, z + .36 * s), (x + .52 * s, y - d / 2, z + .36 * s), (x, y - d / 2, z + .62 * s)], [(0, 1, 2)], mat)


def chart_logo(x, y, z, s, mat=white):
    """Rising bars with an arrow, for investment and the exchange."""
    d = .06
    for k, h in enumerate([.30, .48, .66, .84]):
        cube('Logo_barra', (x + (-.39 + k * .26) * s, y, z - .45 * s + h * s / 2), (.17 * s, d, h * s), mat)
    rod('Logo_flecha', (x - .50 * s, y - .02, z - .05 * s), (x + .34 * s, y - .02, z + .52 * s), .035 * s, mat, 6)
    mesh('Logo_punta', [(x + .22 * s, y - d, z + .55 * s), (x + .52 * s, y - d, z + .66 * s), (x + .44 * s, y - d, z + .34 * s)], [(0, 1, 2)], mat)


def tree(x, y, h=4.6, crown=1.35, leaves=180, clip=None):
    rod('Tronco', (x, y, .45), (x, y, h - .4), .10, bark, 8)
    for j in range(5):
        a = j * math.tau / 5
        rod('Rama', (x, y, h - 1.2), (x + .5 * math.cos(a), y + .5 * math.sin(a), h + .2), .028, bark, 6)
    for j in range(leaves):
        a = random.random() * math.tau; t = random.uniform(-1, 1)
        r = crown * random.random() ** (1 / 3)
        px = x + r * math.sqrt(1 - t * t) * math.cos(a); py = y + r * math.sqrt(1 - t * t) * math.sin(a); pz = h + r * t * .85
        ang = random.random() * math.tau; ux, uy = math.cos(ang), math.sin(ang)
        ln = random.uniform(.24, .36); w = random.uniform(.15, .22)
        vs = [(px - ux * ln, py - uy * ln, pz - .07), (px - uy * w, py + ux * w, pz + .08), (px + ux * ln, py + uy * ln, pz + .12), (px + uy * w, py - ux * w, pz)]
        if clip: vs = [(max(-clip, min(clip, vx)), max(-clip, min(clip, vy)), vz) for vx, vy, vz in vs]
        mesh("Hoja_arbol", vs + vs, [(0, 1, 2, 3), (7, 6, 5, 4)], leafm[j % 3])


def cypress(x, y, h=3.2):
    """A slim column of foliage, as in the template's formal entrances."""
    cyl('Ciprés_tronco', (x, y, .55), .07, .5, bark, 6)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=.48, radius2=.05, depth=h - .55, location=(x, y, .55 + (h - .55) / 2))
    o = move(bpy.context.object); o.name = 'Ciprés'; o.data.materials.append(leafm[2])
    for v in o.data.vertices:
        # Fuller in the lower third, slightly irregular outline.
        t = (v.co.z + (h - .55) / 2) / (h - .55)
        k = (1.0 + .25 * math.sin(t * math.pi * .9)) * random.uniform(.92, 1.06)
        v.co.x *= k; v.co.y *= k
    for p in o.data.polygons: p.use_smooth = True
    uv_world(o)


def planter(x, y, sx, sy, shrubs=6):
    cube('Jardinera', (x, y, .30), (sx, sy, .44), stonewhite, .018)
    cube('Tierra_jardinera', (x, y, .53), (sx - .14, sy - .14, .035), soil)
    cols = max(1, int(sx / .55)); rows = max(1, int(sy / .55))
    k = 0
    for i in range(cols):
        for j in range(rows):
            if k >= shrubs: return
            xx = x - sx / 2 + (i + .5) * sx / cols; yy = y - sy / 2 + (j + .5) * sy / rows
            bush(xx, yy, .55, .26, leafm[k % 3])
            k += 1


def bush(x, y, z, r, mat):
    """A rounded, slightly irregular shrub (a low-poly icosphere squashed and jittered)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, z + r * .75))
    o = move(bpy.context.object); o.name = 'Arbusto'; o.data.materials.append(mat)
    for v in o.data.vertices:
        v.co.z *= .78
        v.co *= random.uniform(.85, 1.12)
    uv_world(o)
    return o


def flagpole(x, y, h, logo):
    rod('Asta', (x, y, .2), (x, y, h), .045, silver, 8)
    cyl('Base_asta', (x, y, .12), .2, .24, stonewhite, 10)
    cube('Bandera', (x + .62, y, h - .62), (1.15, .03, .95), flagblue)
    logo(x + .62, y - .03, h - .62, .55)


def lamp(x, y, h=3.4):
    rod('Poste_luminaria', (x, y, .1), (x, y, h), .05, dark, 8)
    cube('Luminaria', (x, y, h + .06), (.36, .22, .12), dark)
    cube('Luz_luminaria', (x, y, h - .01), (.30, .18, .02), warm)


def punched(name, axis, fixed, a, b, z0, floors, h, bays, sill=.9, head=.55):
    """Windows on a stone wall: per floor and bay a pane of blue glass with mullions and a stone sill, just proud of the wall."""
    sign = -1 if fixed < 0 else 1
    w = (b - a) / bays
    for f in range(floors):
        lo = z0 + f * h + sill; hi = z0 + (f + 1) * h - head
        for k in range(bays):
            u0 = a + k * w + .32; u1 = a + (k + 1) * w - .32
            ribbon(name + '_ventana', axis, fixed + sign * .03, u0, u1, lo, hi, 2, blueglass, transom=False)
            loc = ((u0 + u1) / 2, fixed + sign * .09, lo - .06) if axis == 'X' else (fixed + sign * .09, (u0 + u1) / 2, lo - .06)
            dim = (u1 - u0 + .2, .2, .1) if axis == 'X' else (.2, u1 - u0 + .2, .1)
            cube(name + '_alfeizar', loc, dim, stonewhite)


def glass_floors(name, x0, x1, y0, y1, base, floors, h=3.4, desks=3, sides=(True, True, True, True)):
    """Glazed office floors with slabs, desks and lights inside, like the corporate tower's."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for i in range(floors):
        z = base + i * h
        cube(name + '_forjado', (cx, cy, z), (x1 - x0 + .12, y1 - y0 + .12, .24), stonewhite, .01)
        lo, hi = z + .14, z + h - .14
        front, back, left, right = sides
        if front: ribbon(name + '_frente', 'X', y0, x0, x1, lo, hi, max(3, int((x1 - x0) / 1.3)))
        if back: ribbon(name + '_trasera', 'X', y1, x0, x1, lo, hi, max(3, int((x1 - x0) / 1.3)))
        if left: ribbon(name + '_izquierda', 'Y', x0, y0, y1, lo, hi, max(3, int((y1 - y0) / 1.3)))
        if right: ribbon(name + '_derecha', 'Y', x1, y0, y1, lo, hi, max(3, int((y1 - y0) / 1.3)))
        interior(x0 + .2, x1 - .2, y0 + .2, y1 - .2, z + .1, desks=desks, lights=2)
    return base + floors * h


def lot(w, d, grass_strips=True):
    """Concrete lot with a kerb all round and paving; the building stands on it."""
    cube('Parcela', (0, 0, -.10), (w, d, .20), concrete, .02)
    cube('Plaza_pavimentada', (0, 0, .025), (w - .04, d - .04, .10), flooring, .012)
    for s in [-1, 1]:
        cube('Guarnicion', (0, s * (d / 2 - .2), .08), (w, .40, .18), stonewhite)
        cube('Guarnicion', (s * (w / 2 - .2), 0, .08), (.40, d - .8, .18), stonewhite)


def steps(x, y_front, width, n, rise=.16, tread=.42):
    """Stairs climbing toward +Y from y_front."""
    # Each step a single slab from its nosing back to the landing, so no faces overlap on top.
    for i in range(n):
        y0 = y_front + i * tread
        cube('Escalon', (x, y0 + tread / 2, rise * (i + .5)), (width, tread, rise), stonewhite, .008)
        if i: cube('Relleno_escalon', (x, y0 + tread / 2, rise * i / 2), (width - .02, tread - .02, rise * i), concrete)
    return rise * n


def roof_kit(x0, x1, y0, y1, z, units=2):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cube('Azotea', (cx, cy, z), (x1 - x0 + .25, y1 - y0 + .25, .25), stonewhite, .015)
    cube('Membrana', (cx, cy, z + .14), (x1 - x0 - .16, y1 - y0 - .16, .035), roofstone)
    for x in [x0, x1]: cube('Pretil', (x, cy, z + .32), (.18, y1 - y0, .55), stonewhite)
    for y in [y0, y1]: cube('Pretil', (cx, y, z + .32), (x1 - x0, .18, .55), stonewhite)
    for k in range(units):
        ux = x0 + (k + 1) * (x1 - x0) / (units + 1)
        cube('Equipo_HVAC', (ux, cy + (y1 - y0) * .15, z + .5), (1.0, .8, .62), silver, .012)
        cyl('Ventilador', (ux, cy + (y1 - y0) * .15, z + .83), .28, .05, dark, 12)


def join_group(name, objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects: obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    result = bpy.context.object; result.name = name
    scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return result


def finish(stem_name, building_name, lot_m, limit, views, building_objects):
    """Join, export FBX and GLB, count vertices and render the review views."""
    building = join_group(building_name, building_objects)
    site = join_group('Parcela_y_jardines', [o for o in asset.objects if o != building])
    bpy.ops.object.select_all(action='DESELECT')
    for ob in asset.objects: ob.select_set(True)
    stem = os.path.join(ROOT, stem_name)
    bpy.ops.export_scene.gltf(filepath=stem + '.glb', use_selection=True, export_format='GLB', export_apply=True, export_yup=True)
    bpy.ops.export_scene.fbx(filepath=stem + '.fbx', use_selection=True, object_types={'MESH'}, apply_unit_scale=True, axis_forward='-Z', axis_up='Y', use_mesh_modifiers=True, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, add_leaf_bones=False, bake_anim=False)
    with open(stem + '.glb', 'rb') as f:
        f.read(12); n, _ = struct.unpack('<II', f.read(8)); gltf = json.loads(f.read(n))
    vc = sum(gltf['accessors'][p['attributes']['POSITION']]['count'] for m in gltf['meshes'] for p in m['primitives'])
    tc = sum(gltf['accessors'][p['indices']]['count'] // 3 for m in gltf['meshes'] for p in m['primitives'])
    stats = {'exported_vertices_glb': vc, 'triangles_glb': tc, 'lot_metres': [lot_m, lot_m], 'vertex_limit': limit, 'within_limit': vc <= limit}
    with open(os.path.join(ROOT, 'estadisticas.json'), 'w') as f: json.dump(stats, f, indent=2)
    print('ASSET_STATS', stats, flush=True)

    floor = cube('Suelo_estudio', (0, 0, -.27), (2000, 2000, .12), plain('Estudio', (.29, .39, .44), .9)); move(floor, studio)
    world = bpy.data.worlds.new('Cielo'); scene.world = world; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.66, .80, 1, 1); world.node_tree.nodes['Background'].inputs[1].default_value = .48
    sun = bpy.data.lights.new('Sol', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(9); sun.color = (1, .93, .80)
    ob = bpy.data.objects.new('Sol', sun); studio.objects.link(ob); ob.rotation_euler = (math.radians(38), math.radians(-22), math.radians(-20))
    cam = bpy.data.cameras.new('Camara'); co = bpy.data.objects.new('Camara', cam); studio.objects.link(co); scene.camera = co; cam.type = 'ORTHO'; cam.clip_end = 5000
    scene.render.engine = 'CYCLES'; scene.cycles.samples = 16; scene.cycles.use_denoising = True; scene.cycles.max_bounces = 6; scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1200; scene.render.resolution_y = 1000; scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; scene.view_settings.exposure = .45
    scene.cycles.device = 'CPU'
    for im in bpy.data.images:
        if im.source == 'FILE': im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=stem + '.blend')
    for name, loc, target, scale in views:
        co.location = loc; co.rotation_euler = (Vector(target) - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.ortho_scale = scale
        scene.render.filepath = os.path.join(ROOT, 'previews', name)
        bpy.ops.render.render(write_still=True)
    print('COMPLETE', flush=True)
    assert vc <= limit, 'Vertex budget exceeded'
