# p2z32: synthetic 1024x576 village-scale test backdrop + aligned water mask + harness copy.
# NOT an art asset. Purpose: validate p2z31 unified sun-shadow pipeline at real 1x map scale
# (34 px hero houses, 40-70 px trees) on a village scene, not a close-up 1024 square.
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import shutil, math, json

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC_P2Z31 = HERE / "godot-harness-p2z31-sun-shadow-water-overlap"
SRC_P2Z29_TEX = HERE / "godot-harness-p2z29-hero-engine-shadow" / "textures"
DST = HERE / "godot-harness-p2z32-village-scale"
GRASS = P5 / "M1-SOURCE-LIB" / "validation" / "grass-surfacecurve-clean-seamless-1024-v2.png"

W, H = 1024, 576
SPRITES = [
    "l3-tree-broadleaf-3q-b-game-64px-warm.png",
    "l3-tree-broadleaf-3q-c-game-68px-warm.png",
    "l3-tree-conifer-3q-a-game-64px-warm.png",
    "l3-forest-cluster-3q-c-game-144px-warm.png",
    "l3-bush-3q-e-game-32px-warm.png",
    "l3-rock-scree-3q-b-game-50px.png",
    "l3-reed-bundle-a-game-30px-warm.png",
]
COPIES = [
    "main.tscn",
    "sprite_shadow_coverage.gdshader", "hero_shadow_coverage.gdshader", "shadow_composite.gdshader",
]

def hnoise(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 1442695041) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

def make_backdrop():
    if not GRASS.exists():
        raise SystemExit(f"missing grass texture: {GRASS}")
    g = Image.open(GRASS).convert("RGB")
    # soften high-frequency grass to read closer to map-scale terrain (synthetic test backdrop only)
    g = g.resize((int(g.width * 0.75), int(g.height * 0.75)), Image.LANCZOS)
    bg = Image.new("RGB", (W, H))
    for ty in range(0, H, g.height):
        for tx in range(0, W, g.width):
            bg.paste(g, (tx, ty))
    px = bg.load()

    # village ring road: annulus around C, dirt blend with soft edge
    C = (392.0, 300.0)
    RX, RY, HALF = 148.0, 52.0, 10.5
    pond_c, pond_rx, pond_ry = (628.0, 520.0), 74.0, 27.0
    river_x = lambda y: 934.0 + 20.0 * math.sin(y / 64.0)
    river_half = 44.0

    wm = Image.new("L", (W, H), 0)
    wp = wm.load()

    dirt = (176, 142, 92)
    water_deep = (62, 108, 122)
    water_shallow = (92, 140, 148)
    shore = (150, 134, 96)

    for y in range(H):
        for x in range(W):
            r, gg, b = px[x, y]
            n = hnoise(x, y, 7) - 0.5
            # --- road ring ---
            u = (x - C[0]) / RX
            v = (y - C[1]) / RY
            d = math.sqrt(u * u + v * v)
            # approximate radial distance in px using normalized gradient
            gx = u / RX
            gy = v / RY
            gl = math.sqrt(gx * gx + gy * gy) + 1e-6
            dist_px = (d - 1.0) * d / gl if d > 1e-6 else 0.0
            road = 1.0 - min(1.0, max(0.0, (abs(dist_px) - HALF + 2.5) / 5.0))
            if road > 0.004:
                k = road * (0.78 + 0.12 * n)
                # subtle two-rut variation across road width
                rut = 0.06 * math.sin(dist_px * 1.1)
                r = r * (1 - k) + (dirt[0] + rut * 60) * k
                gg = gg * (1 - k) + (dirt[1] + rut * 50) * k
                b = b * (1 - k) + (dirt[2] + rut * 30) * k
            # --- bottom pond ---
            pu = (x - pond_c[0]) / pond_rx
            pv = (y - pond_c[1]) / pond_ry
            pd = math.sqrt(pu * pu + pv * pv)
            if pd < 1.45:
                if pd < 1.0:
                    wv = 1.0 - min(1.0, (1.0 - pd) * 3.2)
                    wr = water_shallow[0] * (1 - wv) + water_deep[0] * wv
                    wg = water_shallow[1] * (1 - wv) + water_deep[1] * wv
                    wb = water_shallow[2] * (1 - wv) + water_deep[2] * wv
                    r, gg, b = wr + n * 6, wg + n * 6, wb + n * 6
                    wp[x, y] = 255
                else:
                    shore_k = max(0.0, 1.0 - (pd - 1.0) / 0.45) * 0.55
                    r = r * (1 - shore_k) + shore[0] * shore_k
                    gg = gg * (1 - shore_k) + shore[1] * shore_k
                    b = b * (1 - shore_k) + shore[2] * shore_k
            # --- right-edge river ---
            dr = abs(x - river_x(y))
            if dr < river_half + 6:
                if dr < river_half:
                    wv = 1.0 - min(1.0, dr / river_half * 0.6)
                    r = water_shallow[0] * (1 - wv) + water_deep[0] * wv + n * 6
                    gg = water_shallow[1] * (1 - wv) + water_deep[1] * wv + n * 6
                    b = water_shallow[2] * (1 - wv) + water_deep[2] * wv + n * 6
                    wp[x, y] = 255
                else:
                    shore_k = max(0.0, 1.0 - (dr - river_half) / 6.0) * 0.5
                    r = r * (1 - shore_k) + shore[0] * shore_k
                    gg = gg * (1 - shore_k) + shore[1] * shore_k
                    b = b * (1 - shore_k) + shore[2] * shore_k
            px[x, y] = (int(max(0, min(255, r))), int(max(0, min(255, gg))), int(max(0, min(255, b))))

    # soften water mask edge slightly
    wm = wm.filter(ImageFilter.GaussianBlur(1.0))
    return bg, wm

def main():
    (DST / "textures").mkdir(parents=True, exist_ok=True)
    (DST / "shots").mkdir(exist_ok=True)
    bg, wm = make_backdrop()
    bg.save(DST / "textures" / "backdrop_village_1024x576.png")
    wm.save(DST / "textures" / "water_mask_1024x576.png")
    for name in COPIES:
        shutil.copy2(SRC_P2Z31 / name, DST / name)
    for name in SPRITES:
        shutil.copy2(SRC_P2Z31 / "textures" / name, DST / "textures" / name)
    # layout description for documentation
    C = (392.0, 300.0)
    houses = []
    kinds = ["plaster-tile", "timber-thatch", "stone-shingle", "plaster-tile", "plaster-tile-wing",
             "timber-thatch", "stone-shingle", "plaster-tile", "timber-thatch", "stone-shingle"]
    N = len(kinds)
    for i, slug in enumerate(kinds):
        th = math.radians(108 + i * 360.0 / N)
        root = (C[0] + (150.0 + 10.0) * math.cos(th), C[1] + (52.0 + 4.0) * math.sin(th))
        houses.append({"i": i, "slug": slug, "root": [round(root[0], 1), round(root[1], 1)]})
    layout = {
        "schema": "p2z32-village-scale-probe-v1",
        "status": "CANDIDATE / synthetic test backdrop, not an art asset",
        "view": [W, H],
        "house_scale_k": 0.03022,
        "ring": {"center": list(C), "rx": 150.0, "ry": 52.0},
        "pond": {"center": list((628.0, 520.0)), "rx": 74.0, "ry": 27.0},
        "houses": houses,
    }
    (DST / "village-scale-layout.json").write_text(json.dumps(layout, ensure_ascii=False, indent=1), encoding="utf-8")
    print("backdrop + mask + textures ready:", DST)

if __name__ == "__main__":
    main()