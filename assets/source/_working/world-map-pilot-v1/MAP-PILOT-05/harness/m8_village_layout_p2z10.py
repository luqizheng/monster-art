# -*- coding: utf-8 -*-
"""p2z10 聚落沿街 footprint 布局生成器（CANDIDATE / PROPOSED）。

输入 p2z9 harness 的 road/field/water mask 与 p2z2 森林布局，在不改变 1007 个
植被/岸线节点的前提下，为 14 栋程序屋顶生成确定性的沿街位置、尺寸和朝向。

这不是模拟层聚落规划，也不是真人批准的村庄总平面；它只验证：
- 房屋不压农田、水面和高覆盖路面；
- 房屋之间保留最小山墙/檐口间距；
- 屋顶不与既有灌木/树冠明显重叠；
- 朝向跟随椭圆环路切线，而不是随机椭圆径向。

坐标：mask 为 2048x1152，1 mask px = 2 world px；地形 ColorRect 原点 (-2048,-1152)。
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = Path(r"D:\kudi-godot\map-pilot05-p2z9-m8-harness")
DEFAULT_OUT_JSON = ROOT / "M8-FOREST" / "validation" / "village-layout-p2z10.json"
DEFAULT_OUT_PNG = ROOT / "validation" / "godot" / "p2z10-m8" / "p2z10-layout-plan.png"

SEED = 20261230
CX, CY, RX, RY = -820.0, -460.0, 390.0, 170.0
MASK_SCALE = 2.0
HOUSE_COUNT = 12
P2N_HOUSE_COUNT = 14
# 角度区间为屏幕坐标椭圆参数角（y 向下）。南弧是主要村内建设带；
# 东北小弧位于河东岸/湾地另一侧的环路段，避开东南桥口与深水岸线。
ARC_PLANS = [
    {"name": "south-frontage", "start_deg": 58.0, "end_deg": 146.0, "count": 8},
    {"name": "northeast-frontage", "start_deg": 294.0, "end_deg": 334.0, "count": 4},
]


def load_mask(src: Path, name: str) -> np.ndarray:
    path = src / "textures" / f"{name}_mask.png"
    return np.asarray(Image.open(path).convert("RGBA"))[..., 0].astype(np.float32) / 255.0


def sample(mask: np.ndarray, x: float, y: float) -> float:
    mx = (x + 2048.0) / MASK_SCALE
    my = (y + 1152.0) / MASK_SCALE
    h, w = mask.shape
    if mx < 1 or my < 1 or mx >= w - 2 or my >= h - 2:
        return 0.0
    x0, y0 = int(mx), int(my)
    fx, fy = mx - x0, my - y0
    return float(
        mask[y0, x0] * (1 - fx) * (1 - fy)
        + mask[y0, x0 + 1] * fx * (1 - fy)
        + mask[y0 + 1, x0] * (1 - fx) * fy
        + mask[y0 + 1, x0 + 1] * fx * fy
    )


def frame(t: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    c, s = math.cos(t), math.sin(t)
    center = np.array([CX + RX * c, CY + RY * s], dtype=float)
    tangent = np.array([-RX * s, RY * c], dtype=float)
    tangent /= np.linalg.norm(tangent)
    outward = np.array([c / RX, s / RY], dtype=float)
    outward /= np.linalg.norm(outward)
    return center, tangent, outward


def arc_length_table(n: int = 8001):
    ts = np.linspace(0.0, math.tau, n)
    points = np.column_stack((CX + RX * np.cos(ts), CY + RY * np.sin(ts)))
    seg = np.linalg.norm(np.diff(points, axis=0), axis=1)
    lengths = np.concatenate(([0.0], np.cumsum(seg)))
    return ts, lengths


TS, ARC = arc_length_table()


def angle_at_arc_length(s: float) -> float:
    return float(np.interp(s, ARC, TS))


def arc_length_at_deg(deg: float) -> float:
    return float(np.interp(math.radians(deg), TS, ARC))


def obb_samples(center, ax, ay, hx, hy, step=3.0):
    nx = max(3, int(2 * hx / step) + 1)
    ny = max(3, int(2 * hy / step) + 1)
    xs = np.linspace(-hx, hx, nx)
    ys = np.linspace(-hy, hy, ny)
    pts = []
    for lx in xs:
        for ly in ys:
            p = center + lx * ax + ly * ay
            pts.append((float(p[0]), float(p[1])))
    return pts


def mask_stats(mask, pts):
    vals = np.array([sample(mask, x, y) for x, y in pts], dtype=float)
    return {
        "mean": round(float(vals.mean()), 4),
        "q90": round(float(np.quantile(vals, 0.90)), 4),
        "max": round(float(vals.max()), 4),
    }


def forest_radius(p: dict) -> float:
    sid = p["id"]
    scale = float(p.get("scale", 1.0))
    if "cluster" in sid:
        return 70.0 * scale
    if "bush" in sid or "reed" in sid:
        return 15.0 * scale
    if "rock" in sid:
        return 20.0 * scale
    return 32.0 * scale


def load_forest(src: Path):
    data = json.loads((src / "forest-layout.json").read_text(encoding="utf-8"))
    nodes = []
    for p in data["sprites"]:
        x, y = float(p["x"]), float(p["y"])
        if -1320 < x < -300 and -710 < y < -210:
            nodes.append({"p": np.array([x, y]), "r": forest_radius(p), "id": p["id"]})
    return nodes, len(data["sprites"])


def forest_clearance(center, ax, ay, hx, hy, forest):
    """返回 OBB 与植被圆的最小近似间距；负值表示树冠/根部进入屋顶范围。"""
    worst = 999.0
    nearest_id = None
    for node in forest:
        d = node["p"] - center
        lx = abs(float(np.dot(d, ax)))
        ly = abs(float(np.dot(d, ay)))
        dx = max(lx - hx, 0.0)
        dy = max(ly - hy, 0.0)
        rect_dist = math.hypot(dx, dy)
        # 精灵原点是根部，可见树冠向四周展开；用 0.62 半径避免把远处树冠全判为硬碰撞。
        clearance = rect_dist - node["r"] * 0.62
        if clearance < worst:
            worst = clearance
            nearest_id = node["id"]
    return round(worst, 2), nearest_id


def sat_overlap(a, b, gap=6.0):
    c1, ax1, ay1, hx1, hy1 = a
    c2, ax2, ay2, hx2, hy2 = b
    hx1 += gap / 2
    hy1 += gap / 2
    hx2 += gap / 2
    hy2 += gap / 2
    for axis in (ax1, ay1, ax2, ay2):
        r1 = hx1 * abs(float(np.dot(ax1, axis))) + hy1 * abs(float(np.dot(ay1, axis)))
        r2 = hx2 * abs(float(np.dot(ax2, axis))) + hy2 * abs(float(np.dot(ay2, axis)))
        dist = abs(float(np.dot(c2 - c1, axis)))
        if dist > r1 + r2:
            return False
    return True


def front_road_score(center, outward, depth, offset, road):
    # 从朝前檐口一路采到道路中心线；offset 是房屋中心到椭圆路中线的法向距离。
    vals = []
    start = depth / 2 + 2.0
    end = max(start + 2.0, offset + 2.0)
    for local_y in np.linspace(start, end, 8):
        p = center + outward * local_y
        vals.append(sample(road, float(p[0]), float(p[1])))
    return round(float(max(vals)), 4), round(float(np.mean(vals[-3:])), 4)


def preferred_offset(deg: float) -> float:
    # 由 mask 剖面得到的经验退距：西段/东北段道路软边更宽，房屋略向内退。
    if deg < 70:
        return 44.0
    if deg < 112:
        return 40.0
    if deg < 132:
        return 42.0
    if deg < 155:
        return 46.0
    if deg < 310:
        return 42.0
    if deg < 326:
        return 44.0
    return 48.0


def find_house(index, target_t, width, depth, road, field, water, forest, chosen, rng):
    target_deg = math.degrees(target_t) % 360
    best = None
    reject_counts: dict[str, int] = {}
    # 沿弧只做小范围修位，避免局部最优把相邻开间挤到一起；法向 32–74 避让灌木/宽路软边。
    for dt in np.linspace(-0.018, 0.018, 9):
        t = target_t + float(dt)
        ellipse, tangent, outward = frame(t)
        orient_jitter = 0.012 * math.sin(index * 1.91 + dt * 37.0)
        orient_angle = math.atan2(tangent[1], tangent[0]) + orient_jitter
        ax = np.array([math.cos(orient_angle), math.sin(orient_angle)])
        ay = np.array([-math.sin(orient_angle), math.cos(orient_angle)])
        for offset in np.arange(32.0, 74.1, 2.0):
            # 优先接近经验退距，再考虑其他代价。
            center = ellipse - outward * float(offset)
            center = center + tangent * (1.2 * math.sin(index * 2.3 + offset * 0.17))
            pts = obb_samples(center, ax, ay, width / 2, depth / 2)
            rs = mask_stats(road, pts)
            fs = mask_stats(field, pts)
            ws = mask_stats(water, pts)
            clearance, nearest = forest_clearance(center, ax, ay, width / 2, depth / 2, forest)
            road_max_front, road_outer_mean = front_road_score(center, outward, depth, offset, road)

            hard_fail = (
                rs["q90"] > 0.24
                or rs["max"] > 0.52
                or fs["q90"] > 0.18
                or fs["max"] > 0.55
                or ws["max"] > 0.14
                or clearance < 1.0
                or road_max_front < 0.50
                or road_outer_mean < 0.28
            )
            if hard_fail:
                for reason, failed in [
                    ("road", rs["q90"] > 0.24 or rs["max"] > 0.52),
                    ("field", fs["q90"] > 0.18 or fs["max"] > 0.55),
                    ("water", ws["max"] > 0.14),
                    ("forest", clearance < 1.0),
                    ("front", road_max_front < 0.50 or road_outer_mean < 0.28),
                ]:
                    if failed:
                        reject_counts[reason] = reject_counts.get(reason, 0) + 1
                continue

            # 碰撞盒包含 1 px 檐口；山墙间保留 6 px 草地/滴水缝。
            obb = (center, ax, ay, width / 2 + 1.0, depth / 2 + 1.0)
            collision = False
            for other in chosen:
                other_obb = (
                    np.array([other["x"], other["y"]]),
                    np.array([math.cos(other["rotation"]), math.sin(other["rotation"])]),
                    np.array([-math.sin(other["rotation"]), math.cos(other["rotation"])]),
                    other["width"] / 2 + 1.0,
                    other["depth"] / 2 + 1.0,
                )
                # rotation 是局部 x 轴角度；局部 y 轴为旋转 +90°。
                if sat_overlap(obb, other_obb, gap=6.0):
                    collision = True
                    break
            if collision:
                reject_counts["house_overlap"] = reject_counts.get("house_overlap", 0) + 1
                continue

            deg = math.degrees(t) % 360
            angle_penalty = abs(((deg - target_deg + 180) % 360) - 180) * 0.12
            offset_penalty = abs(offset - preferred_offset(deg)) * 0.08
            mask_penalty = fs["q90"] * 8 + ws["max"] * 5 + rs["q90"] * 2
            forest_penalty = max(0.0, 10.0 - clearance) * 0.15
            score = angle_penalty + offset_penalty + mask_penalty + forest_penalty
            candidate = {
                "index": index,
                "x": round(float(center[0]), 2),
                "y": round(float(center[1]), 2),
                "rotation": round(orient_angle, 5),
                "width": round(width, 1),
                "depth": round(depth, 1),
                "ellipse_deg": round(deg, 2),
                "normal_offset": round(float(offset), 1),
                "road": rs,
                "field": fs,
                "water": ws,
                "front_road_max": road_max_front,
                "front_road_outer_mean": road_outer_mean,
                "forest_clearance_px": clearance,
                "nearest_forest_id": nearest,
                "score": round(float(score), 3),
            }
            if best is None or score < best["score"]:
                best = candidate
    if best is None:
        print(f"[layout-debug] no house {index} near {math.degrees(target_t):.2f} deg "
              f"size={width:.1f}x{depth:.1f} rejects={reject_counts}")
    return best


def generate(src: Path):
    road = load_mask(src, "road")
    field = load_mask(src, "field")
    water = load_mask(src, "water")
    forest, forest_total = load_forest(src)
    rng = np.random.default_rng(SEED)

    target_angles = []
    for plan in ARC_PLANS:
        s0 = arc_length_at_deg(plan["start_deg"])
        s1 = arc_length_at_deg(plan["end_deg"])
        # 两端各留半个开间，避免房屋压在角度端点外的桥口/田边。
        span = s1 - s0
        for i in range(plan["count"]):
            frac = (i + 0.5) / plan["count"]
            target_angles.append((angle_at_arc_length(s0 + span * frac), plan["name"]))

    chosen = []
    failures = []
    for i, (target_t, arc_name) in enumerate(target_angles):
        # 南弧开间较小，宽度上限 40；东北小簇可略宽，但仍保持 p2n 30–44 量级。
        width = float(rng.uniform(31.0, 40.0 if arc_name == "south-frontage" else 38.0))
        depth = float(rng.uniform(27.0, 34.0))
        house = find_house(i, target_t, width, depth, road, field, water, forest, chosen, rng)
        if house is None:
            # 退一档更小进深/宽度再试；仍失败则明确报错，不生成重叠占位。
            house = find_house(i, target_t, max(28.0, width - 7), max(24.0, depth - 5),
                               road, field, water, forest, chosen, rng)
        if house is None:
            failures.append({"index": i, "arc": arc_name, "target_deg": round(math.degrees(target_t), 2)})
            continue
        roll = float(rng.random())
        house["arc"] = arc_name
        house["roof_kind"] = 0 if roll < 0.58 else (1 if roll < 0.82 else 2)
        house["color_variation"] = round(float(rng.uniform(0.94, 1.06)), 4)
        chosen.append(house)

    if failures or len(chosen) != HOUSE_COUNT:
        raise RuntimeError(f"p2z10 layout failed: chosen={len(chosen)}, failures={failures}")

    # 成对 OBB 终检（包含檐口外扩 1 px 与山墙间距 6 px）。
    for i, a in enumerate(chosen):
        ca = np.array([a["x"], a["y"]])
        axa = np.array([math.cos(a["rotation"]), math.sin(a["rotation"])])
        aya = np.array([-math.sin(a["rotation"]), math.cos(a["rotation"])])
        for b in chosen[i + 1:]:
            cb = np.array([b["x"], b["y"]])
            axb = np.array([math.cos(b["rotation"]), math.sin(b["rotation"])])
            ayb = np.array([-math.sin(b["rotation"]), math.cos(b["rotation"])])
            obb_a = (ca, axa, aya, a["width"] / 2 + 1, a["depth"] / 2 + 1)
            obb_b = (cb, axb, ayb, b["width"] / 2 + 1, b["depth"] / 2 + 1)
            if sat_overlap(obb_a, obb_b, gap=6.0):
                dist = float(np.linalg.norm(ca - cb))
                raise RuntimeError(
                    f"house overlap after generation: {a['index']} vs {b['index']} "
                    f"d={dist:.1f} a=({a['x']},{a['y']},{a['rotation']:.3f},{a['width']}x{a['depth']}) "
                    f"b=({b['x']},{b['y']},{b['rotation']:.3f},{b['width']}x{b['depth']})"
                )

    return {
        "schema": "m8-village-layout-p2z10-v1",
        "status": "CANDIDATE / PROPOSED",
        "seed": SEED,
        "house_count_change": {
            "p2n_to_p2z9_count": P2N_HOUSE_COUNT,
            "p2z10_count": HOUSE_COUNT,
            "reason": "The p2n/p2z9 random ellipse was not a buildable street-frontage plan. This minimal deterministic probe keeps all 1007 vegetation nodes and places 12 legal footprints; restoring 14 households should be done through explicit parcel subdivision and shrub relocation, not overlap or field/water intrusion.",
        },
        "coordinate_system": {
            "world_size": [4096, 2304],
            "terrain_origin": [-2048, -1152],
            "mask_size": [2048, 1152],
            "mask_px_to_world": MASK_SCALE,
        },
        "road_centerline_ellipse": {"cx": CX, "cy": CY, "rx": RX, "ry": RY},
        "placement_policy": {
            "arcs": ARC_PLANS,
            "normal_offset_world_px": [32, 74],
            "house_gap_world_px": 6.0,
            "orientation": "ellipse tangent plus deterministic sinusoidal variation within +-0.012 rad; ridge follows local x/long axis",
            "tangential_position_jitter_world_px": 1.2,
            "hard_limits": {
                "footprint_road_q90_max": 0.24,
                "footprint_field_q90_max": 0.18,
                "footprint_water_max": 0.14,
                "forest_clearance_min_world_px": 1.0,
                "front_road_max_min": 0.50,
            },
            "forest_nodes_unchanged": forest_total,
        },
        "houses": chosen,
        "open_items": [
            "This is a deterministic mask-frontage probe, not simulation-driven parcel ownership or road-centerline planning.",
            "Yards, fences, outbuildings, doors and paths are not drawn; front direction is only metadata.",
            "Existing bushes are avoided by approximate crown circles; final human art review may adjust parcel boundaries.",
            "The northeast group is separated from the south group by the bridge/wet road bend and remains PROPOSED.",
        ],
    }


def render_preview(layout: dict, src: Path, out_png: Path):
    road = load_mask(src, "road")
    field = load_mask(src, "field")
    water = load_mask(src, "water")
    x0, x1, y0, y1 = -1320, -300, -710, -210
    mx0, my0 = (x0 + 2048) / 2, (y0 + 1152) / 2
    mx1, my1 = (x1 + 2048) / 2, (y1 + 1152) / 2
    ix0, iy0, ix1, iy1 = int(mx0), int(my0), int(mx1) + 1, int(my1) + 1
    r = road[iy0:iy1, ix0:ix1]
    f = field[iy0:iy1, ix0:ix1]
    w = water[iy0:iy1, ix0:ix1]
    base = np.array([72, 112, 62], dtype=float)
    road_col = np.array([171, 136, 86], dtype=float)
    rgb = base[None, None, :] * (1 - r[..., None] * 0.82) + road_col[None, None, :] * r[..., None] * 0.82
    rgb[..., 0] = np.maximum(rgb[..., 0], f * 178)
    rgb[..., 1] = np.maximum(rgb[..., 1], f * 145)
    rgb[..., 2] = np.maximum(rgb[..., 2], w * 205)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize(
        ((ix1 - ix0) * 2 * 2, (iy1 - iy0) * 2 * 2), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(img)

    def px(x, y):
        return (((x + 2048) / 2 - ix0) * 4, ((y + 1152) / 2 - iy0) * 4)

    for t in np.linspace(0, math.tau, 721):
        x, y = CX + RX * math.cos(t), CY + RY * math.sin(t)
        sx, sy = px(x, y)
        draw.ellipse((sx - 1, sy - 1, sx + 1, sy + 1), fill=(255, 80, 80))

    colors = [(230, 120, 80), (170, 160, 145), (220, 195, 120)]
    for h in layout["houses"]:
        c = np.array([h["x"], h["y"]])
        ax = np.array([math.cos(h["rotation"]), math.sin(h["rotation"])])
        ay = np.array([-math.sin(h["rotation"]), math.cos(h["rotation"])])
        pts = []
        for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            p = c + ax * sx * h["width"] / 2 + ay * sy * h["depth"] / 2
            pts.append(px(p[0], p[1]))
        draw.polygon(pts, outline=colors[h["roof_kind"]], width=3)
        x, y = px(h["x"], h["y"])
        draw.text((x + 4, y + 3), str(h["index"]), fill=(255, 255, 255))
        fp = c + ay * (h["depth"] / 2 + 8)
        fx, fy = px(fp[0], fp[1])
        draw.line((x, y, fx, fy), fill=(255, 230, 160), width=1)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--json-out", type=Path, default=DEFAULT_OUT_JSON)
    parser.add_argument("--png-out", type=Path, default=DEFAULT_OUT_PNG)
    args = parser.parse_args()

    layout = generate(args.src)
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(layout, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    render_preview(layout, args.src, args.png_out)
    print(f"houses={len(layout['houses'])} forest_nodes={layout['placement_policy']['forest_nodes_unchanged']}")
    for h in layout["houses"]:
        print(h["index"], h["arc"], f"deg={h['ellipse_deg']}", f"off={h['normal_offset']}",
              f"xy=({h['x']},{h['y']})", f"{h['width']}x{h['depth']}",
              f"roadq={h['road']['q90']}", f"fieldq={h['field']['q90']}",
              f"watermax={h['water']['max']}", f"forest={h['forest_clearance_px']}")
    print("json", args.json_out)
    print("preview", args.png_out)


if __name__ == "__main__":
    main()
