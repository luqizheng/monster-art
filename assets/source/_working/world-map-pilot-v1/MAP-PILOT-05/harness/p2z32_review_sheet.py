# p2z32: archive shots, build compare/zoom sheets and metrics for the village-scale probe.
from pathlib import Path
from PIL import Image, ImageDraw
import json, shutil, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
P2Z32 = HERE / "godot-harness-p2z32-village-scale"
SHOTS = P2Z32 / "shots"
OUT = P5 / "validation" / "buildings-p2z32-village-scale"
OUT.mkdir(parents=True, exist_ok=True)

FILES = {
    "naive": "p2z32-naive-afternoon.png",
    "wateroff": "p2z32-unified-afternoon-wateroff.png",
    "unified": "p2z32-unified-afternoon.png",
    "evening": "p2z32-unified-evening.png",
}

def load(name):
    return Image.open(SHOTS / FILES[name]).convert("RGB")

def main():
    imgs = {k: load(k) for k in FILES}
    for k, fn in FILES.items():
        shutil.copy2(SHOTS / fn, OUT / fn)
    # backdrop + mask copies for evidence
    shutil.copy2(P2Z32 / "textures" / "backdrop_village_1024x576.png", OUT / "p2z32-backdrop-village-1024x576.png")
    shutil.copy2(P2Z32 / "textures" / "water_mask_1024x576.png", OUT / "p2z32-water-mask-1024x576.png")

    # 2x2 compare sheet
    W, H = 512, 288
    sheet = Image.new("RGB", (W * 2 + 6, H * 2 + 6), (24, 24, 24))
    order = [("naive", "A naive (p2z30 per-layer blend_mul)"), ("unified", "B unified (soft cap + water cut)"),
             ("wateroff", "C unified, water cut OFF"), ("evening", "D unified, evening az14 elev44")]
    dr = ImageDraw.Draw(sheet)
    for i, (k, label) in enumerate(order):
        x = (i % 2) * (W + 6)
        y = (i // 2) * (H + 6)
        sheet.paste(imgs[k].resize((W, H), Image.LANCZOS), (x, y))
        dr.rectangle((x + 4, y + 4, x + 320, y + 20), fill=(0, 0, 0))
        dr.text((x + 8, y + 7), label, fill=(255, 255, 255))
    sheet.save(OUT / "p2z32-compare.png")

    # zoom details: village ring, pond bank, river bank; rows naive / unified / evening; 3x crop scale
    crops = [
        ("village ring 2x", (330, 250, 590, 420)),
        ("pond bank tree 2x", (500, 440, 740, 560)),
        ("river bank tree 2x", (790, 180, 960, 320)),
    ]
    zoom_w = 512
    rows = ["naive", "unified", "evening"]
    panels = []
    for title, box in crops:
        cw, ch = box[2] - box[0], box[3] - box[1]
        target_h = int(round(ch * (zoom_w / cw)))
        col = []
        for rk in rows:
            c = imgs[rk].crop(box).resize((zoom_w, target_h), Image.LANCZOS)
            col.append(c)
        panels.append((title, col, target_h))
    total_h = max(p[2] * len(rows) + 22 for p in panels) + 4
    zsheet = Image.new("RGB", (zoom_w * len(panels) + 8 * (len(panels) - 1), total_h), (24, 24, 24))
    dz = ImageDraw.Draw(zsheet)
    for ci, (title, col, th) in enumerate(panels):
        x = ci * (zoom_w + 8)
        y = 0
        dz.text((x + 4, y + 4), title, fill=(255, 240, 160))
        y += 20
        for ri, rk in enumerate(rows):
            zsheet.paste(col[ri], (x, y))
            dz.rectangle((x + 4, y + 4, x + 84, y + 18), fill=(0, 0, 0))
            dz.text((x + 7, y + 6), rk, fill=(255, 255, 255))
            y += th
        # separator line after each panel row group
    zsheet.save(OUT / "p2z32-zoom-details.png")

    # metrics
    wm = Image.open(P2Z32 / "textures" / "water_mask_1024x576.png").convert("L")
    wpx = wm.load()
    def pix(im):
        return im.load()
    p_naive, p_wf, p_un, p_ev = pix(imgs["naive"]), pix(imgs["wateroff"]), pix(imgs["unified"]), pix(imgs["evening"])
    w, h = imgs["unified"].size
    water_cut_pixels = 0
    water_cut_maxdiff = 0
    water_cut_sum = 0
    for y in range(h):
        for x in range(w):
            if wpx[x, y] > 60:
                a = p_wf[x, y]; b = p_un[x, y]
                d = (abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])) / 3.0
                if d > 1.0:
                    water_cut_pixels += 1
                    water_cut_sum += d
                    if d > water_cut_maxdiff:
                        water_cut_maxdiff = d
    # naive vs unified over full frame
    diff_px = 0
    diff_max = 0
    diff_sum = 0
    dark_naive = 0
    dark_unified = 0
    for y in range(h):
        for x in range(w):
            a = p_naive[x, y]; b = p_un[x, y]
            d = (abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])) / 3.0
            if d > 1.0:
                diff_px += 1
                diff_sum += d
                if d > diff_max: diff_max = d
            la = 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]
            lb = 0.2126 * b[0] + 0.7152 * b[1] + 0.0722 * b[2]
            if la < 75: dark_naive += 1
            if lb < 75: dark_unified += 1
    metrics = {
        "schema": "p2z32-village-scale-metrics-v1",
        "status": "CANDIDATE / synthetic test backdrop, not an art asset",
        "view": [w, h],
        "houses": 10,
        "house_scale_k": 0.03022,
        "sprites": 12,
        "water_cut": {
            "mask_pixels_gt60": sum(1 for v in wm.get_flattened_data() if v > 60),
            "changed_pixels": water_cut_pixels,
            "max_mean_channel_diff": round(water_cut_maxdiff, 2),
            "mean_diff_on_changed": round(water_cut_sum / max(1, water_cut_pixels), 2),
        },
        "naive_vs_unified_afternoon": {
            "changed_pixels": diff_px,
            "max_mean_channel_diff": round(diff_max, 2),
            "mean_diff_on_changed": round(diff_sum / max(1, diff_px), 2),
            "dark_pixels_luma_lt_75_naive": dark_naive,
            "dark_pixels_luma_lt_75_unified": dark_unified,
        },
    }
    (OUT / "p2z32-metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()