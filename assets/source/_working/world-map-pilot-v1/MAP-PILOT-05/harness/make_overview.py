#!/usr/bin/env python3
"""Build labeled contact-sheet overviews for MAP-PILOT-05 candidates.

Verdict bands are AI first-pass triage only, not human review approval.
Green = partial / keep direction; yellow = reconsider as another asset type;
red = reject.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
VAL = ROOT / "validation"
VAL.mkdir(parents=True, exist_ok=True)

FONT = "C:/Windows/Fonts/msyh.ttc"
font_tile = ImageFont.truetype(FONT, 18)
font_title = ImageFont.truetype(FONT, 26)
font_note = ImageFont.truetype(FONT, 15)

TILE = 400
BAND = 78
COLS = 4
PAD = 16
COLORS = {
    "keep": (76, 175, 80),
    "reconsider": (255, 193, 7),
    "reject": (220, 70, 70),
}

# (file, seed, verdict, short note)
R1 = [
    ("nature-tree-a-20261241-1024.png", "20261241", "reject", "树干根系外露，冠内透白孔"),
    ("nature-tree-a-20261242-1024.png", "20261242", "reject", "正面 3/4 英雄树视角"),
    ("nature-rock-a-20261243-1024.png", "20261243", "reject", "满屏散石，非石堆"),
    ("nature-rock-a-20261244-1024.png", "20261244", "reject", "石墙铺装纹理"),
    ("field-wheat-a-20261245-1024.png", "20261245", "reconsider", "垄行可参考；中部杂物"),
    ("field-wheat-a-20261246-1024.png", "20261246", "reject", "双垄向交汇，木板质感"),
    ("field-green-a-20261247-1024.png", "20261247", "reject", "田块网格航拍场景"),
    ("field-green-a-20261248-1024.png", "20261248", "reject", "路网网格+暗角边框"),
]

R2 = [
    ("nature-tree-a-r2-20261251-1024.png", "20261251", "reject", "枝干外露，残留伪文字面板"),
    ("nature-tree-a-r2-20261252-1024.png", "20261252", "reject", "退化为多树森林+网格"),
    ("nature-rock-a-r2-20261253-1024.png", "20261253", "reconsider", "可另作岩石地表变体"),
    ("nature-rock-a-r2-20261254-1024.png", "20261254", "reconsider", "可另作岩石地表变体"),
    ("field-wheat-a-r2-20261255-1024.png", "20261255", "keep", "唯一部分成立：垄行/表面"),
    ("field-wheat-a-r2-20261256-1024.png", "20261256", "reconsider", "垄行成立，质感偏秸秆"),
    ("field-green-a-r2-20261257-1024.png", "20261257", "reject", "苗床网格+浅色路网"),
    ("field-green-a-r2-20261258-1024.png", "20261258", "reject", "迷宫式路网网格"),
]

R3 = [
    ("field-wheat-a-r3-20261261-1024.png", "20261261", "reject", "垄行丢失，碎木/土黄斑驳"),
    ("field-wheat-a-r3-20261262-1024.png", "20261262", "reject", "碎秆过密，无垄行节奏"),
    ("field-wheat-a-r3-20261263-1024.png", "20261263", "reject", "斜向细秆，单调棕调"),
    ("field-wheat-a-r3-20261264-1024.png", "20261264", "reject", "干麦叶密集，无垄行"),
    ("nature-rock-ground-a-r3-20261265-1024.png", "20261265", "reconsider", "干裂旱地，非碎石堆"),
    ("nature-rock-ground-a-r3-20261266-1024.png", "20261266", "reconsider", "干裂泥板，非碎石堆"),
    ("field-green-a-r3-20261267-1024.png", "20261267", "keep", "网格压住；斑驳噪声/接缝明显"),
    ("field-green-a-r3-20261268-1024.png", "20261268", "reject", "方块田格+路网"),
]


def build(rows, title, out_name):
    rows_n = (len(rows) + COLS - 1) // COLS
    width = COLS * (TILE + PAD) + PAD
    height = 70 + rows_n * (TILE + BAND + PAD) + PAD
    sheet = Image.new("RGB", (width, height), (32, 32, 32))
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 18), title, font=font_title, fill=(235, 235, 235))

    for i, (fname, seed, verdict, note) in enumerate(rows):
        r, c = divmod(i, COLS)
        x = PAD + c * (TILE + PAD)
        y = 70 + r * (TILE + BAND + PAD)
        img_path = OUT / fname
        if img_path.exists():
            img = Image.open(img_path).convert("RGB").resize((TILE, TILE))
        else:
            img = Image.new("RGB", (TILE, TILE), (70, 70, 70))
        sheet.paste(img, (x, y))
        band = COLORS[verdict]
        d.rectangle([x, y, x + TILE, y + TILE], outline=band, width=6)
        d.rectangle([x, y + TILE, x + TILE, y + TILE + BAND], fill=(48, 48, 48))
        label = {"keep": "部分成立 / 保留方向", "reconsider": "另议方向", "reject": "REJECT"}[verdict]
        d.text((x + 10, y + TILE + 8), f"{seed}  {label}", font=font_tile, fill=band)
        d.text((x + 10, y + TILE + 42), note, font=font_note, fill=(210, 210, 210))

    sheet.save(VAL / out_name)
    print(f"wrote {out_name}  {sheet.size}")


R4 = [
    ("field-wheat-a-r4-20261271-1024.png", "20261271", "reject", "密穗旋流近景，无垄行节奏"),
    ("field-wheat-a-r4-20261272-1024.png", "20261272", "reject", "麦穗丢失，单调赭色噪点"),
    ("field-wheat-a-r4-20261273-1024.png", "20261273", "reject", "干秆杂乱，无作物身份"),
    ("field-wheat-a-r4-20261274-1024.png", "20261274", "reconsider", "麦穗密铺竖列，穗形可读但高度重复"),
    ("nature-rock-ground-a-r4-20261275-1024.png", "20261275", "reconsider", "干裂石板马赛克，地表变体"),
    ("nature-rock-ground-a-r4-20261276-1024.png", "20261276", "reconsider", "干裂石板，同上方向"),
    ("field-green-a-r4-20261277-1024.png", "20261277", "reject", "退回方格村落/战棋地图"),
    ("field-green-a-r4-20261278-1024.png", "20261278", "reject", "方格堡寨地图+水塘林木"),
]


build(R1, "MAP-PILOT-05 R1 候选总览（AI 初筛，非真人审核）", "candidates-overview-r1.png")
build(R2, "MAP-PILOT-05 R2 候选总览（AI 初筛，非真人审核）", "candidates-overview-r2.png")
build(R3, "MAP-PILOT-05 R3 候选总览（AI 初筛，非真人审核）", "candidates-overview-r3.png")
build(R4, "MAP-PILOT-05 R4 候选总览（SDXL Base + P1 LoRA，AI 初筛，非真人审核）", "candidates-overview-r4.png")
