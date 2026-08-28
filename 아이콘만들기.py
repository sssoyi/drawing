#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""홈 화면 아이콘(apple-touch-icon.png) 생성기.

휴대폰에서 '홈 화면에 추가'를 했을 때 배경화면에 놓이는 그림입니다.
이 파일이 없으면 아이폰이 페이지를 찍어서 잘라 넣어 볼품이 없습니다.

결과물: apple-touch-icon.png (512x512)  ← 지우지 마세요.

사용법:  python3 아이콘만들기.py
그림이나 색을 바꾸고 싶으면 아래 '설정' 부분만 고치면 됩니다.
"""

import os
from PIL import Image, ImageFilter, ImageDraw

# ─────────────────────────── 설정 ───────────────────────────
OUT_NAME = "apple-touch-icon.png"

SHEET = "08-고래.png"   # 도안이미지/ 안의 파일 이름. 바꾸면 아래 EYE 는 꺼야 합니다.
SIZE = 512              # 아이폰은 180px 로 줄여 쓰지만, 큰 화면 대비 512 로 만듭니다.
MARGIN = 0.035          # 네모 가장자리에서 띄우는 비율. 작을수록 그림이 꽉 찹니다.
LINE_THICK = 7          # 선 굵기. 도안 선이 얇아 그대로 두면 작은 크기에서 흐려집니다.
                        # 홀수만. 크게 할수록 두꺼워집니다 (15 은 너무 뭉툭했습니다)

# 페이지와 같은 색 (만들기.py 의 :root 와 맞춰 둘 것)
BG = "#c2624a"      # --accent, 맨 위 띠·말풍선과 같은 테라코타
FILL = "#fffdf9"    # --paper, 고래 속을 채우는 종이색
INK = "#1c1a17"     # --ink, 선 색

# 고래 눈. 선을 굵히면 원래 있던 흰 점이 메워져 버려서 다시 찍어줍니다.
# 좌표는 여백을 잘라낸 도안 위의 위치입니다. 다른 도안을 쓰면 EYE = None 으로.
EYE = {"cx": 200, "cy": 570, "pupil": 27, "dot": 10, "dot_dx": -7, "dot_dy": -8}
# ────────────────────────────────────────────────────────────

HERE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(HERE, "도안이미지")


def line_mask():
    """도안을 흑백으로 읽어 여백을 자르고, 선을 굵혀서 돌려준다."""
    im = Image.open(os.path.join(IMG_DIR, SHEET)).convert("L")
    m = im.point(lambda p: 255 if p < 170 else 0)   # 선만 남긴다
    m = m.crop(m.getbbox())                          # 사방 여백 제거
    return m.filter(ImageFilter.MaxFilter(LINE_THICK)) if LINE_THICK > 1 else m


def silhouette(line):
    """선 바깥에서 물을 부어 바깥쪽을 찾고, 그 나머지(= 그림 속 전부)를 돌려준다.
    이렇게 해야 배 밑 빗금이나 눈 안쪽으로 배경색이 새지 않는다."""
    w, h = line.size
    pad = Image.new("L", (w + 4, h + 4), 0)
    pad.paste(line, (2, 2))
    inv = pad.point(lambda p: 0 if p else 255)
    ImageDraw.floodfill(inv, (0, 0), 128)
    outside = inv.point(lambda p: 255 if p == 128 else 0)
    return outside.point(lambda p: 0 if p else 255).crop((2, 2, w + 2, h + 2))


def disc(size, cx, cy, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    return m


def main():
    line = line_mask()
    layers = [(silhouette(line), FILL), (line, INK)]
    if EYE:
        e = EYE
        layers.append((disc(line.size, e["cx"], e["cy"], e["pupil"]), INK))
        layers.append((disc(line.size, e["cx"] + e["dot_dx"], e["cy"] + e["dot_dy"],
                            e["dot"]), FILL))

    base = Image.new("RGB", (SIZE, SIZE), BG)
    mw, mh = line.size
    avail = int(SIZE * (1 - 2 * MARGIN))
    sc = min(avail / mw, avail / mh)
    tw, th = int(mw * sc), int(mh * sc)
    x, y = (SIZE - tw) // 2, (SIZE - th) // 2
    for mask, color in layers:
        base.paste(Image.new("RGB", (tw, th), color), (x, y),
                   mask.resize((tw, th), Image.LANCZOS))

    out = os.path.join(HERE, OUT_NAME)
    base.save(out)
    print("아이콘을 만들었습니다 →", OUT_NAME)


if __name__ == "__main__":
    main()
