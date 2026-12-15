import numpy as np, os, sys, json
from PIL import Image, ImageFilter

WS = r"C:\Users\leo\AppData\Local\Doubao\User Data\Profile 2\.doubao\agent_mode\workspace\.sessions\38460390366542082\agents\m_0cwrthlsH80"
TEX = r"D:\kudi-godot\doubao-harness\tex"

def lum(a): return 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]

master_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WS, "db_master_graded.png")
sigma = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
gain = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
tag = sys.argv[4] if len(sys.argv) > 4 else "r2"

m = np.asarray(Image.open(master_path).convert("RGB")).astype(np.float32)
print(f"src {os.path.basename(master_path)} mean={lum(m).mean():.1f} sd={lum(m).std():.2f}")

low = np.asarray(Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))).astype(np.float32)
d = m + gain * (m - low)
d += 118.0 - lum(d).mean()
d = np.clip(d, 0, 255)
print(f"bandpass sigma={sigma} gain={gain} mean={lum(d).mean():.1f} sd={lum(d).std():.2f}")

Image.fromarray(d.astype(np.uint8)).save(os.path.join(TEX, f"{tag}-detail-2048.png"))
Image.fromarray(d.astype(np.uint8)).crop((300, 300, 1324, 1324)).save(os.path.join(TEX, f"{tag}-detail-crop.png"))

# 底图：按通道均值放大低频振幅，再整体对齐 118
if True:
    b = np.asarray(Image.open(os.path.join(WS, "db_base_4096x2304.png")).convert("RGB")).astype(np.float32)
    cm = b.mean(axis=(0, 1))
    amp = 1.55
    b2 = 118.0 + (b - cm) * amp
    b2 += 118.0 - lum(b2).mean()
    b2 = np.clip(b2, 0, 255)
    print(f"base mean={lum(b2).mean():.1f} sd={lum(b2).std():.2f}")
    Image.fromarray(b2.astype(np.uint8)).save(os.path.join(TEX, f"{tag}-base-4096x2304.png"))
