# Render video penuh 300 frame (10 detik, 30fps) untuk scene Piston.
# Dipakai GitHub Actions (workflow "Render Video 10s").
# Catatan: 16 sample, 1 frame 1080x1920 ~2 menit di GitHub runner;
# 300 frame ~10 jam, MELEBIHI batas 360 menit job GitHub Actions.
# Sebelum video penuh: turunkan resolusi, kurangi frame, atau pecah render.
import os
import bpy

D = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(D, "frames")
os.makedirs(FR, exist_ok=True)

# Buka scene yang sudah dibangun (Cycles CPU). Tanpa ini Blender memakai
# scene default (EEVEE) yang gagal di GitHub tanpa GPU.
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "scene.blend"))

S = bpy.context.scene
S.frame_start = 1
S.frame_end = 300
S.render.filepath = os.path.join(FR, "frame_")
bpy.ops.render.render(animation=True)
print("Semua 300 frame selesai dirender.")
