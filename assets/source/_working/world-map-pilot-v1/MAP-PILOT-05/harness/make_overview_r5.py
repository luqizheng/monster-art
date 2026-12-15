#!/usr/bin/env python3
"""R5 LoRA-strength isolation contact sheet (AI first-pass, not human approval).

Rows = terrain; columns = condition: bare Base, P1 LoRA 0.6, R4 P1 LoRA 0.8.
Same seed per row. Purpose: show whether LoRA strength drives the R4 failures.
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
font_col = ImageFont.truetype(FONT, 20)

TILE = 380
BAND = 64
COLS = 3
PAD = 16

# row label, base file, lora06 file, r4 lora0.8 file, note
ROWS = [
    ("麦田 wheat",
     "field-wheat-a-r5-base-20261271-1024.png",
     "field-wheat-a-r5-lora06-20261271-1024.png",
     "field-wheat-a-r4-20261271-1024.png",
     "三条件均为密穗近景旋流，无垄行节奏"),
    ("裸岩 rock",
     "nature-rock-ground-a-r5-base-20261275-1024.png",
     "nature-rock-ground-a-r5-lora06-20261275-1024.png",
     "nature-rock-ground-a-r4-20261275-1024.png",
     "三条件均为干裂石板裂纹马赛克"),
    ("青绿 green",
     "field-green-a-r5-base-20261277-1024.png",
     "field-green-a-r5-lora06-20261277-1024.png",
     "field-green-a-r4-20261277-1024.png",
     "三条件均退回方格战棋/村落地块"),
]
COLS_LABEL = ["裸 Base（无 LoRA）", "P1 LoRA 0.6", "R4 P1 LoRA 0.8"]

width = COLS * (TILE + PAD) + PAD
height = 90 + len(ROWS) * (TILE + BAND + PAD) + PAD
sheet = Image.new("RGB", (width, height), (32, 32, 32))
d = ImageDraw.Draw(sheet)
d.text((PAD, 18), "MAP-PILOT-05 R5 LoRA 权重对照（同 seed，AI 初筛，非真人审核）", font=font_title, fill=(235, 235, 235))

for c, label in enumerate(COLS_LABEL):
    x = PAD + c * (TILE + PAD)
    d.text((x, 58), label, font=font_col, fill=(180, 220, 255))

for r, (row_label, f_base, f_06, f_08, note) in enumerate(ROWS):
    files = [f_base, f_06, f_08]
    y = 90 + r * (TILE + BAND + PAD)
    d.text((PAD, y + TILE // 2 - 10), row_label, font=font_tile, fill=(235, 235, 235))
    for c, fname in enumerate(files):
        x = PAD + c * (TILE + PAD)
        img_path = OUT / fname
        if img_path.exists():
            img = Image.open(img_path).convert("RGB").resize((TILE, TILE))
        else:
            img = Image.new("RGB", (TILE, TILE), (70, 70, 70))
        sheet.paste(img, (x, y))
        d.rectangle([x, y, x + TILE, y + TILE], outline=(120, 120, 120), width=3)
    d.rectangle([PAD, y + TILE, width - PAD, y + TILE + BAND], fill=(48, 48, 48))
    d.text((PAD + 10, y + TILE + 12), note, font=font_note, fill=(210, 210, 210))

sheet.save(VAL / "candidates-overview-r5.png")
print(f"wrote candidates-overview-r5.png  {sheet.size}")
