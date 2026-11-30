# PISTON — cara kerja piston mesin
# Dibuat BARU dari nol. Bukan salinan scene lama.
# Gaya: industrial gelap & dramatis (bukan studio putih).
# Silinder dipotong setengah (cutaway) supaya piston terlihat jelas,
# batang penghubung tembaga sebagai aksen, cahaya hangat bengkel +
# rim biru dingin. Poros engkol berputar, piston naik-turun mengikuti
# kinematika mesin yang benar (2 putaran penuh / 10 detik).
# Preview dulu — kode GitHub dibuat SETELAH preview disetujui.
# Vertikal 1080x1920, 30fps, 300 frame, 16 sample.

import bpy
import bmesh
import math
import os

D = os.path.dirname(os.path.abspath(__file__))

# --- bersihkan ---
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
             bpy.data.lights, bpy.data.worlds):
    for b in list(coll):
        coll.remove(b)

S = bpy.context.scene
S.render.engine = 'CYCLES'
S.cycles.samples = 16
S.cycles.use_denoising = True
S.cycles.denoiser = 'OPENIMAGEDENOISE'
S.render.resolution_x = 1080
S.render.resolution_y = 1920
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'
S.frame_start = 1
S.frame_end = 300
S.render.fps = 30
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Base Contrast'
S.view_settings.exposure = 1.0

# --- angka mesin ---
ZC = 0.6    # tinggi as engkol
RK = 0.4    # radius engkol
LB = 1.2    # panjang batang

def tinggi_piston(t):
    return ZC + RK * math.cos(t) + math.sqrt(LB**2 - (RK * math.sin(t))**2)

def pin_engkol(t):
    return (-RK * math.sin(t), ZC + RK * math.cos(t))

# --- material (dibuat langsung, tanpa helper lama) ---
def bahan(nama, warna, kasar, logam=0.0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*warna, 1.0)
    b.inputs["Roughness"].default_value = kasar
    b.inputs["Metallic"].default_value = logam
    return m

alu_terang = bahan("AluTerang", (0.85, 0.86, 0.88), 0.15, 0.95)
baja_gelap = bahan("BajaGelap", (0.20, 0.20, 0.22), 0.40, 0.70)
tembaga = bahan("Tembaga", (0.72, 0.35, 0.15), 0.25, 0.90)
besi_cor = bahan("BesiCor", (0.12, 0.12, 0.13), 0.60, 0.50)
dinding_sil = bahan("DindingSilinder", (0.25, 0.28, 0.32), 0.35, 0.80)
ring_hitam = bahan("RingHitam", (0.10, 0.10, 0.11), 0.60, 0.40)
keramik = bahan("Keramik", (0.82, 0.80, 0.77), 0.30)
alas_mat = bahan("Alas", (0.10, 0.10, 0.11), 0.70, 0.30)

def kotak(nama, pos, uk, mat):
    bpy.ops.mesh.primitive_cube_add(location=pos)
    o = bpy.context.active_object
    o.name = nama
    o.scale = uk
    o.data.materials.append(mat)
    return o

def tabung(nama, pos, r, tinggi, mat, putar=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(location=pos, radius=r, depth=tinggi,
                                        rotation=putar, vertices=48)
    o = bpy.context.active_object
    o.name = nama
    o.data.materials.append(mat)
    return o

# --- alas berat + dudukan bantalan (test stand industrial) ---
kotak("AlasBerat", (0, 0, -0.10), (1.4, 0.9, 0.10), alas_mat)
kotak("DudukanKiri", (-0.62, 0, 0.30), (0.10, 0.45, 0.30), besi_cor)
kotak("DudukanKanan", (0.62, 0, 0.30), (0.10, 0.45, 0.30), besi_cor)

# --- poros engkol: empty di pusat, semua anak ikut berputar ---
bpy.ops.object.empty_add(location=(0, 0, ZC))
engkol = bpy.context.active_object
engkol.name = "Engkol"
bpy.context.view_layer.update()

def ikut(anak, induk):
    anak.parent = induk
    anak.matrix_parent_inverse = induk.matrix_world.inverted()

cakram = tabung("CakramEngkol", (0, 0, ZC), 0.55, 0.10, baja_gelap,
               putar=(0, math.radians(90), 0))
ikut(cakram, engkol)
as_poros = tabung("AsPoros", (0, 0, ZC), 0.12, 1.35, baja_gelap,
                 putar=(0, math.radians(90), 0))
ikut(as_poros, engkol)
pin = tabung("PinEngkol", (0, 0, ZC + RK), 0.08, 0.35, baja_gelap,
             putar=(0, math.radians(90), 0))
ikut(pin, engkol)
lawan = kotak("Penyeimbang", (0, 0, ZC - 0.30), (0.07, 0.22, 0.12), baja_gelap)
ikut(lawan, engkol)

# --- piston: aluminium terang + ring + pin ---
zt = tinggi_piston(0.0)
piston = tabung("Piston", (0, 0, zt), 0.35, 0.50, alu_terang)
bpy.context.view_layer.update()
for i, dz in enumerate((0.15, 0.10, 0.05)):
    rg = tabung(f"Ring{i}", (0, 0, zt + dz), 0.355, 0.02, ring_hitam)
    ikut(rg, piston)
pasak = tabung("PasakPiston", (0, 0, zt), 0.06, 0.50, baja_gelap,
               putar=(0, math.radians(90), 0))
ikut(pasak, piston)

# --- batang penghubung TEMBAGA + ujung besar/kecil ---
batang = kotak("BatangTembaga", (0, 0, (zt + ZC + RK) / 2),
               (0.09, 0.05, LB / 2), tembaga)
bpy.context.view_layer.update()
ujung_bawah = tabung("UjungBawah", (0, 0, -LB / 2), 0.11, 0.08, tembaga,
                    putar=(0, math.radians(90), 0))
ujung_bawah.location = (0, 0, -LB / 2)
ikut(ujung_bawah, batang)
ujung_atas = tabung("UjungAtas", (0, 0, LB / 2), 0.07, 0.08, tembaga,
                   putar=(0, math.radians(90), 0))
ujung_atas.location = (0, 0, LB / 2)
ikut(ujung_atas, batang)

# --- silinder CUTAWAY: hanya setengah belakang (bmesh), tebal via solidify ---
bpy.ops.mesh.primitive_cylinder_add(location=(0, 0, 1.825), radius=0.45,
                                    depth=1.65, vertices=48)
sel = bpy.context.active_object
sel.name = "SelongsongPotong"
sel.data.materials.append(dinding_sil)
bm = bmesh.new()
bm.from_mesh(sel.data)
hapus = [f for f in bm.faces if f.calc_center_median().y < 0]
bmesh.ops.delete(bm, geom=hapus, context='FACES')
bm.to_mesh(sel.data)
bm.free()
mod = sel.modifiers.new("Tebal", 'SOLIDIFY')
mod.thickness = 0.04

# --- kepala silinder + busi + tutup katup ---
kotak("KepalaSilinder", (0, 0, 2.75), (0.60, 0.60, 0.10), baja_gelap)
tabung("Busi", (0, 0, 2.94), 0.06, 0.18, keramik)
tabung("UjungBusi", (0, 0, 3.06), 0.03, 0.08, baja_gelap)
tabung("TutupKatupKiri", (-0.35, 0, 2.88), 0.09, 0.06, baja_gelap)
tabung("TutupKatupKanan", (0.35, 0, 2.88), 0.09, 0.06, baja_gelap)

# --- cahaya dramatis: hangat bengkel + rim biru ---
bpy.ops.object.light_add(type='AREA', location=(-3.5, -2.5, 3.0))
kunci = bpy.context.active_object
kunci.name = "LampuHangat"
kunci.data.energy = 1200
kunci.data.color = (1.0, 0.55, 0.20)
kunci.data.shape = 'DISK'
kunci.data.size = 3.0
kunci.rotation_euler = (math.radians(55), 0, math.radians(35))

bpy.ops.object.light_add(type='AREA', location=(3.0, 3.0, 2.5))
rim = bpy.context.active_object
rim.name = "RimBiru"
rim.data.energy = 800
rim.data.color = (0.40, 0.60, 1.0)
rim.data.shape = 'DISK'
rim.data.size = 3.0
rim.rotation_euler = (math.radians(60), 0, math.radians(140))

bpy.ops.object.light_add(type='AREA', location=(0, -4, 1.5))
isi = bpy.context.active_object
isi.name = "IsiDepan"
isi.data.energy = 100
isi.data.color = (0.85, 0.90, 1.0)
isi.data.shape = 'DISK'
isi.data.size = 3.0
isi.rotation_euler = (math.radians(70), 0, 0)

# --- dunia gelap ---
dunia = bpy.data.worlds.new("DuniaGelap")
S.world = dunia
dunia.use_nodes = True
latar = dunia.node_tree.nodes["Background"]
latar.inputs["Color"].default_value = (0.05, 0.05, 0.06, 1.0)
latar.inputs["Strength"].default_value = 0.30

# --- kamera: sudut rendah, dramatis, lensa 35mm ---
bpy.ops.object.camera_add(location=(0, -4.0, 1.8))
kam = bpy.context.active_object
kam.name = "Camera"
kam.data.lens = 35
kam.data.clip_end = 100
S.camera = kam

def arahkan(obj, target):
    import mathutils
    d = mathutils.Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def poskam(sudut, jarak, tinggi):
    a = math.radians(sudut)
    return (jarak * math.sin(a), -jarak * math.cos(a) + 0.5, tinggi)

for fr, sd, jr, tg in [(1, -10, 4.0, 1.7), (150, 0, 3.8, 1.8), (300, 10, 4.0, 1.7)]:
    S.frame_set(fr)
    kam.location = poskam(sd, jr, tg)
    arahkan(kam, (0, 0, 1.5))
    kam.keyframe_insert(data_path="location", frame=fr)
    kam.keyframe_insert(data_path="rotation_euler", frame=fr)

# --- animasi: 2 putaran penuh, keyframe tiap 5 frame ---
for fr in range(1, 301, 5):
    t = 4 * math.pi * (fr - 1) / 299.0
    S.frame_set(fr)
    engkol.rotation_euler = (t, 0, 0)
    engkol.keyframe_insert(data_path="rotation_euler", frame=fr)
    py, pz = pin_engkol(t)
    zp = tinggi_piston(t)
    piston.location = (0, 0, zp)
    piston.keyframe_insert(data_path="location", frame=fr)
    miring = math.atan2(py, zp - pz)
    batang.location = (0, py / 2, (pz + zp) / 2)
    batang.rotation_euler = (miring, 0, 0)
    batang.keyframe_insert(data_path="location", frame=fr)
    batang.keyframe_insert(data_path="rotation_euler", frame=fr)

S.frame_set(300)
engkol.rotation_euler = (4 * math.pi, 0, 0)
engkol.keyframe_insert(data_path="rotation_euler", frame=300)
piston.location = (0, 0, tinggi_piston(4 * math.pi))
piston.keyframe_insert(data_path="location", frame=300)
py, pz = pin_engkol(4 * math.pi)
zp = tinggi_piston(4 * math.pi)
batang.location = (0, py / 2, (pz + zp) / 2)
batang.rotation_euler = (math.atan2(py, zp - pz), 0, 0)
batang.keyframe_insert(data_path="location", frame=300)
batang.keyframe_insert(data_path="rotation_euler", frame=300)

S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "scene.blend"))
print("Scene Piston BARU selesai dibuat.")
