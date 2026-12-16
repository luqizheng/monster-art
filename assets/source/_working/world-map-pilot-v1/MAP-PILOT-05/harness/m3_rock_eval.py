"""M3 裸岩素材库路线 — Poly Haven CC0 候选离线评估（色板 / 接缝连续性 / 对照图）。

输入：M3-ROCK/downloads/polyhaven-*-diff-2k.jpg
输出：M3-ROCK/validation/m3-rock-eval.json、m3-rock-candidates-sheet.png
所有统计为 AI 离线初筛，不构成真人美术/法务审核通过；CANDIDATE 不登记 assets manifest。
"""
from __future__ import annotations

import colorsys
import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
DL = ROOT / "M3-ROCK" / "downloads"
VAL = ROOT / "M3-ROCK" / "validation"
VAL.mkdir(parents=True, exist_ok=True)


def hsv_stats(arr: np.ndarray) -> dict:
    small = Image.fromarray(arr).resize((512, 512), Image.BILINEAR)
    flat = np.asarray(small).reshape(-1, 3).astype(np.float64) / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in flat])
    h, s, v = hsv[:, 0] * 360.0, hsv[:, 1], hsv[:, 2]

    def q(a):
        a = np.sort(a)
        n = len(a)
        return {"q25": round(float(a[n // 4]), 3), "med": round(float(a[n // 2]), 3),
                "mean": round(float(a.mean()), 3), "q75": round(float(a[3 * n // 4]), 3),
                "sd": round(float(st.pstdev(a)), 3)}

    return {"H": q(h), "S": q(s), "V": q(v)}


def seam_metrics(arr: np.ndarray) -> dict:
    a = arr.astype(np.float64)
    col = a.mean(axis=0)
    row = a.mean(axis=1)
    vs = np.abs(col[0] - col[-1]).mean()
    hs = np.abs(row[0] - row[-1]).mean()
    vi = np.abs(np.diff(col[24:-24], axis=0)).mean()
    hi = np.abs(np.diff(row[24:-24], axis=0)).mean()
    return {"seamLR_abs": round(float(vs), 2), "intLR": round(float(vi), 2), "seamLR_ratio": round(float(vs / vi), 3),
            "seamTB_abs": round(float(hs), 2), "intTB": round(float(hi), 2), "seamTB_ratio": round(float(hs / hi), 3)}


def luma_sd(arr: np.ndarray) -> float:
    l = (arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114) / 255.0
    return round(float(l.std()), 4)


def main() -> None:
    files = sorted(DL.glob("polyhaven-*-diff-2k.jpg"))
    rep = {}
    thumbs = []
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 18)
    for f in files:
        im = Image.open(f).convert("RGB")
        arr = np.asarray(im)
        rid = f.name.replace("polyhaven-", "").replace("-diff-2k.jpg", "")
        rep[rid] = {"file": f.name, "size": list(im.size), "bytes": f.stat().st_size,
                    "hsv": hsv_stats(arr), "seam": seam_metrics(arr), "luma_sd": luma_sd(arr)}
        thumbs.append((rid, im.resize((360, 360), Image.LANCZOS)))
    cols = 3
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 360, rows * (360 + 28)), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    for i, (rid, th) in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(th, (c * 360, r * (360 + 28) + 28))
        d.text((c * 360 + 6, r * (360 + 28) + 3), rid, fill=(255, 255, 255), font=font)
    sheet.save(VAL / "m3-rock-candidates-sheet.png")
    (VAL / "m3-rock-eval.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    for k, v in rep.items():
        print(k, "H", v["hsv"]["H"]["med"], "S", v["hsv"]["S"]["med"], "V", v["hsv"]["V"]["mean"], v["hsv"]["V"]["sd"],
              "luma_sd", v["luma_sd"], "seamLR", v["seam"]["seamLR_ratio"], "seamTB", v["seam"]["seamTB_ratio"])


if __name__ == "__main__":
    main()