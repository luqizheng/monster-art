"""M3 第二批地表 — 裸岩（L1 地表材质）候选准备（CANDIDATE 技术对照）。

输入：M3-ROCK/downloads/polyhaven-rock_ground_02-diff-2k.jpg
      （Poly Haven rock_ground_02 / Rob Tuytel / CC0；2048²；许可页面 AI 初筛，待真人/法务复核）
候选评估见 m3_rock_eval.py（7 个 Poly Haven CC0 候选，rock_ground_02 接缝最低 0.165/0.163）。
步骤（确定性）：
 1) 色板校正到裸岩候选区间（PROPOSED，无参考图抽样，仅初值）：H 38.0、S 0.12（降饱和到灰岩）、
    V mean 0.45 / sd 0.11（保留岩面明暗起伏）；
 2) 周期 wrap-pad Lanczos 2048→1024（每侧 128px，避免降采样在 wrap 边界失真）→
    rock-rock_ground_02-detail-1024-candidate.png，并复核接缝；
 3) 程序化低频底图 2048×1152（seed 20261219；与草/土底图同参数：3 倍频 6×4/12×7/24×14 权重 0.60/0.28/0.12；
    HSV H 38±4 / S 0.12±0.02 / V 0.45±0.10）→ rock-base-lowfreq-2048x1152-candidate.png；
 4) 离线 detail-on-base 合成预览（底图坐标 2048×1152 = 世界 4096×2304，detail 周期 1024 底图 px = 2048 世界 px）
    → m3-rock-composite-preview-2048x1152.png + m3-rock-comp-preview-1024x576.png；
 5) 统计写到 m3-rock-prep-stats.json。

全部 CANDIDATE，不登记 manifest，不构成批准。
"""
from __future__ import annotations

import colorsys
import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "M3-ROCK" / "downloads" / "polyhaven-rock_ground_02-diff-2k.jpg"
OUT = ROOT / "M3-ROCK" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 2048, 1152
SEED = 20261219
PAD = 128

H_T = 38.0
S_T = 0.12
V_MEAN_T = 0.45
V_SD_T = 0.11


def rgb_to_hsv(a: np.ndarray) -> np.ndarray:
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(axis=-1)
    mn = a.min(axis=-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-12
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & (mx == b) & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / d[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / d[bm]) + 4.0
    h = h / 6.0
    s = np.where(mx > 1e-12, d / np.maximum(mx, 1e-12), 0.0)
    return np.stack([h, s, mx], axis=-1)


def hsv_to_rgb(hsv: np.ndarray) -> np.ndarray:
    h = (hsv[..., 0] % 1.0) * 6.0
    s = np.clip(hsv[..., 1], 0.0, 1.0)
    v = np.clip(hsv[..., 2], 0.0, 1.0)
    i = np.floor(h).astype(np.int32) % 6
    f = h - np.floor(h)
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def selftest() -> None:
    rng = np.random.default_rng(1)
    pts = rng.random((200, 3))
    ref = np.array([colorsys.rgb_to_hsv(*p) for p in pts])
    mine = rgb_to_hsv(pts)
    dh = np.abs(((mine[:, 0] - ref[:, 0] + 0.5) % 1.0) - 0.5).max()
    assert dh < 1e-9 and np.abs(mine[:, 1:] - ref[:, 1:]).max() < 1e-9, "hsv roundtrip mismatch"
    assert np.abs(hsv_to_rgb(mine) - pts).max() < 1e-9, "hsv->rgb mismatch"


def smooth_noise(rng: np.random.Generator, gw: int, gh: int, w: int, h: int) -> np.ndarray:
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def q(v: np.ndarray) -> dict:
    s = np.sort(v.flatten())
    n = len(s)
    return {"med": round(float(s[n // 2]), 4), "sd": round(float(st.pstdev(v.flatten())), 4),
            "mean": round(float(v.mean()), 4)}


def seam_metrics(arr: np.ndarray) -> dict:
    a = arr.astype(np.float64)
    col = a.mean(axis=0)
    row = a.mean(axis=1)
    vs = np.abs(col[0] - col[-1]).mean()
    hs = np.abs(row[0] - row[-1]).mean()
    vi = np.abs(np.diff(col[24:-24], axis=0)).mean()
    hi = np.abs(np.diff(row[24:-24], axis=0)).mean()
    return {"seamLR_ratio": round(float(vs / vi), 4), "seamTB_ratio": round(float(hs / hi), 4),
            "seamLR_abs": round(float(vs), 3), "seamTB_abs": round(float(hs), 3)}


def luma(a: np.ndarray) -> np.ndarray:
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def main() -> None:
    selftest()
    src_img = Image.open(SRC).convert("RGB")
    arr = np.asarray(src_img).astype(np.float32) / 255.0
    hsv = rgb_to_hsv(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    before = {"H_med_deg": round(float(np.median(h) * 360), 2), "S_med": round(float(np.median(s)), 4), "V": q(v)}

    # 1) 色板校正
    h = (h + (H_T - np.median(h) * 360.0) / 360.0) % 1.0
    s = np.clip(s * (S_T / max(float(np.median(s)), 1e-6)), 0.0, 1.0)
    v_mean = float(v.mean())
    v_sd = float(st.pstdev(v.flatten()))
    v = np.clip((v - v_mean) * (V_SD_T / max(v_sd, 1e-6)) + V_MEAN_T, 0.0, 1.0)
    graded = (np.clip(hsv_to_rgb(np.stack([h, s, v], axis=-1)), 0, 1) * 255.0).round().astype(np.uint8)
    ah = rgb_to_hsv(graded.astype(np.float32) / 255.0)
    after = {"H_med_deg": round(float(np.median(ah[..., 0]) * 360), 2), "S_med": round(float(np.median(ah[..., 1])), 4), "V": q(ah[..., 2])}

    # 2) 周期 wrap-pad Lanczos 2048→1024
    padded = np.pad(graded, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap")
    big = Image.fromarray(padded).resize(((2048 + 2 * PAD) // 2, (2048 + 2 * PAD) // 2), Image.LANCZOS)
    det_arr = np.asarray(big)[PAD // 2:PAD // 2 + 1024, PAD // 2:PAD // 2 + 1024]
    seam_raw = seam_metrics(det_arr)
    # 2b) 若缝比值 > 0.5，做一次抖动 DC 斜坡（同草地 1024 v2 法，固定种子）
    ramp_info = None
    if seam_raw["seamLR_ratio"] > 0.5 or seam_raw["seamTB_ratio"] > 0.5:
        a = det_arr.astype(np.float64)
        col = a.mean(axis=0)
        dcol = col[0] - col[-1]
        a = a + np.linspace(-0.5, 0.5, a.shape[1])[None, :, None] * dcol[None, None, :]
        row = a.mean(axis=1)
        drow = row[0] - row[-1]
        a = a + np.linspace(-0.5, 0.5, a.shape[0])[:, None, None] * drow[None, None, :]
        rng_d = np.random.default_rng(20261219)
        noise = rng_d.uniform(-0.5, 0.5, a.shape)
        det_arr = np.clip((a + noise * 0.5).round(), 0, 255).astype(np.uint8)
        ramp_info = {"dcol_top_minus_bottom": [round(float(x), 3) for x in dcol],
                     "drow_left_minus_right": [round(float(x), 3) for x in drow], "dither_seed": 20261219}
    Image.fromarray(det_arr).save(OUT / "rock-rock_ground_02-detail-1024-candidate.png")
    seam_detail = seam_metrics(det_arr)
    seam_src = seam_metrics(graded)

    # 3) 程序化低频底图
    rng = np.random.default_rng(SEED)
    n = (0.60 * smooth_noise(rng, 6, 4, W, H)
         + 0.28 * smooth_noise(rng, 12, 7, W, H)
         + 0.12 * smooth_noise(rng, 24, 14, W, H))
    n -= n.mean()
    n /= n.std()
    hnoise = smooth_noise(rng, 8, 5, W, H)
    snoise = smooth_noise(rng, 8, 5, W, H)
    vv = np.clip(V_MEAN_T + 0.10 * n, 0.22, 0.66)
    ss = np.clip(S_T + 0.02 * snoise, 0.05, 0.20)
    hh = np.mod(H_T + 4.0 * hnoise, 360.0)
    hsv8 = np.zeros((H, W, 3), dtype=np.uint8)
    hsv8[..., 0] = (np.round(hh / 360.0 * 255.0).astype(np.int32) % 256).astype(np.uint8)
    hsv8[..., 1] = np.round(ss * 255.0).clip(0, 255).astype(np.uint8)
    hsv8[..., 2] = np.round(vv * 255.0).clip(0, 255).astype(np.uint8)
    base_rgb = np.asarray(Image.fromarray(hsv8, mode="HSV").convert("RGB"))
    Image.fromarray(base_rgb).save(OUT / "rock-base-lowfreq-2048x1152-candidate.png")

    # 4) 离线 detail-on-base 合成（底图坐标 2048×1152；detail 周期 1024 底图 px = 2048 世界 px）
    base_f = base_rgb.astype(np.float32)
    lb = luma(base_f) / 255.0
    mean_l = float(lb.mean())
    ys = np.arange(H) % 1024
    xs = np.arange(W) % 1024
    tiled = det_arr.astype(np.float32)[ys][:, xs]
    comp = np.clip(tiled * (lb / mean_l)[..., None], 0, 255)
    Image.fromarray(comp.round().astype(np.uint8)).save(OUT / "m3-rock-composite-preview-2048x1152.png")
    Image.fromarray(comp.round().astype(np.uint8)).resize((1024, 576), Image.LANCZOS).save(OUT / "m3-rock-composite-preview-1024x576.png")
    comp_l = luma(comp) / 255.0
    hh_w, ww_w = H // 32, W // 32
    lf = comp_l.reshape(hh_w, 32, ww_w, 32).mean(axis=(1, 3))

    g = base_rgb.astype(np.float64)
    v_base = g.max(axis=2)
    rep = {
        "inputs": {"file": "M3-ROCK/downloads/polyhaven-rock_ground_02-diff-2k.jpg",
                   "license": "CC0 (Poly Haven / Rob Tuytel; AI 页面初筛，待真人/法务复核)"},
        "grade_target": {"H_deg": H_T, "S": S_T, "V_mean": V_MEAN_T, "V_sd": V_SD_T,
                         "note": "PROPOSED 初值；无参考图裸岩抽样，待美术定版"},
        "detail_before": before,
        "detail_after": after,
        "detail_seam_source_2048": seam_src,
        "detail_seam_1024_after_wrap_pad": seam_raw,
        "detail_seam_1024_after_dc_ramp": seam_detail if ramp_info else None,
        "dc_ramp": ramp_info,
        "detail_seam_1024_wrap_pad": seam_detail,
        "base_lowfreq": {
            "seed": SEED, "size": [W, H],
            "octaves": {"6x4": 0.60, "12x7": 0.28, "24x14": 0.12},
            "target": {"H": H_T, "S": S_T, "V": V_MEAN_T, "V_sd_px": 0.10},
            "V_mean_px": round(float(v_base.mean() / 255.0), 4),
            "V_sd_px": round(float(v_base.std() / 255.0), 4),
            "RGB_mean": [round(float(g[..., i].mean()), 2) for i in range(3)],
        },
        "composite_preview": {
            "size": [W, H], "detail_period_base_px": 1024, "detail_period_world_px": 2048,
            "luma_mean": round(float(comp_l.mean()), 4), "luma_sd": round(float(comp_l.std()), 4),
            "lowfreq_luma_sd_32x18": round(float(lf.std()), 4),
            "mean_rgb": [round(float(comp[..., i].mean()), 1) for i in range(3)],
        },
        "note": "CANDIDATE 技术对照；写实扫描与手绘草的口径差异、色板数值均为 OPEN（待美术）。",
    }
    (OUT / "m3-rock-prep-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()