#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""'따라 그리는 그림 과정' 페이지 만들기.

도안 나눔 페이지(index.html)와 나란히 서는 두 번째 페이지입니다.
결과물은 guide/ 폴더 하나에 다 들어갑니다.

    guide/index.html   ← 사람들이 보는 페이지
    guide/garo/*.jpg   ← 가로형 (컴퓨터·태블릿·인쇄용)
    guide/sero/*.jpg   ← 세로형 (화면 회전 잠근 휴대폰용. 가로형을 90도 돌린 것)
    guide/thumb/*.jpg  ← 화면에 보이는 작은 그림
    guide/og.png       ← 카톡에 붙여넣었을 때 뜨는 표지

주소는  https://luckyyymommy.com/drawing/guide/  가 됩니다.

그림 넣는 법
------------
'그리기과정/' 안에 묶음별 폴더를 만들고, 그 안에 번호를 붙여 넣으면 끝입니다.

    그리기과정/동그라미/01-모아보기.jpg
    그리기과정/동그라미/02-무당벌레.jpg
    그리기과정/중장비/02-덤프트럭.jpg

파일 이름의 '01-' 은 순서, 그 뒤가 화면에 나올 제목입니다.
새 묶음을 만들었으면 아래 SECTIONS 에 한 줄만 더 적어주세요.

세로형은 따로 안 만들어도 됩니다. 가로형을 자동으로 돌려서 만듭니다.

사용법:  python3 가이드만들기.py
"""

import html
import os
import re
import shutil
import tempfile
import unicodedata

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(HERE, "그리기과정")
OUT_DIR = os.path.join(HERE, "guide")

# ── 나눔 마감일 ────────────────────────────────────────────────
# 도안 페이지와 같은 날짜를 씁니다. 그 날이 되면 이 페이지도 함께 닫힙니다.
DEADLINE = open(os.path.join(HERE, "마감일.txt"), encoding="utf-8").read().strip()

# ── 문구 ──────────────────────────────────────────────────────
TITLE_TOP = "동그라미 하나로 시작해요"     # 말풍선
TITLE_MAIN = "따라 그리는 그림 과정"       # 큰 제목
PAGE_TITLE = TITLE_MAIN + " · 럭키마미"    # 브라우저 탭 이름
PAGE_SUB = ("선 하나부터 순서대로 나눠 두었어요. "
            "아이 옆에 두고 한 칸씩 따라 그리면 됩니다.")

PAGE_URL = "https://luckyyymommy.com/drawing/guide/"
HOME_URL = "../"                            # 도안 나눔 페이지로 돌아가는 길
OG_VERSION = "1"    # 표지를 새로 만들면 이 숫자를 올리세요. 카톡이 옛 그림을 뭅니다.
OG_DESC = ("동그라미로 시작하는 그림과 중장비 그리기 과정을 무료로 나눕니다. "
           "가로형·세로형 모두 있어요.")

CREDIT = "@luckyyy.mommy"
COPYRIGHT = "ⓒ 2026 luckyyy.mommy. All rights reserved."
TERMS = ("가정에서 아이와 함께 마음껏 출력해 사용해 주세요. | "
         "무단 복제·배포·판매 등 상업적 이용은 삼가주세요.")
INSTAGRAM_URL = "https://www.instagram.com/luckyyy.mommy/"

# 묶음 폴더 이름 → (화면에 나올 제목, 그 아래 한 줄 설명)
# 여기에 없는 폴더는 폴더 이름이 그대로 제목이 됩니다.
SECTIONS = {
    "동그라미": ("동그라미로 시작하는 그림",
                 "동그라미 하나에서 시작해 귀여운 동물과 곤충을 그려요."),
    "중장비": ("중장비 그리기",
               "복잡해 보이는 중장비도 간단한 모양에서 시작하면 쉬워요."),
}
SECTION_ORDER = ["동그라미", "중장비"]   # 위에서부터 이 순서로 나옵니다

# 안내 칸 (제목, 내용)
NOTES = [
    ("가로형 버전",
     "전통적인 가로 방향으로 제작된 자료입니다. 컴퓨터나 태블릿에서 보기 편리합니다."),
    ("세로형 버전",
     "휴대폰 화면 회전을 잠금해 두신 분들을 위한 세로형 버전. "
     "핸드폰만 옆으로 돌려 편하게 보세요."),
    ("저장하는 법",
     "그림을 누르면 크게 열립니다. 휴대폰은 ‘전체 받기’를 두 번 누르면 "
     "사진첩에 한꺼번에 담겨요."),
    ("이용 안내",
     "가정에서 아이와 자유롭게 사용하시고 인쇄해서 활용하셔도 됩니다. "
     "무단 복제·배포·상업적 이용은 삼가주세요."),
]
# 네 칸 아래에 한 줄로 덧붙는 안내
NOTES_TAIL = ("또한 인쇄 시 용지 방향을 바꾸지 않고 그대로 출력하실 수 있도록 "
              "세로형 자료도 함께 준비했으니, 상황에 맞게 자유롭게 활용해주세요.")

# ── 행동 로그 (index.html 과 같은 곳에 쌓입니다) ─────────────────
TRACK_URL = "https://kkznsnhuqwqxudektqhk.supabase.co"
TRACK_KEY = "sb_publishable_A60CIRs87ALGy6ET0jMimA_6wuoxaxv"

# ── 그림 크기 ─────────────────────────────────────────────────
FULL_PX = 2200    # 받는 그림의 긴 변 (A4 가로 기준 약 190dpi — 인쇄에 넉넉)
THUMB_PX = 1000   # 화면에 보이는 그림
QUALITY = 86

# 묶음 폴더 이름 → 파일 이름에 쓸 영문 (한글 주소는 붙여넣을 때 지저분해집니다)
SLUG = {"동그라미": "circle", "중장비": "machine"}

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")

ICONS = {
    "instagram": ('<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="5"/>'
                  '<circle cx="12" cy="12" r="4.1"/>'
                  '<circle cx="17.1" cy="6.9" r="1.05" fill="currentColor" stroke="none"/>'),
    "back": '<path d="M15 5l-7 7 7 7"/>',
    # 섹션 제목 앞 픽토그램 — 펼친 책
    "book": ('<path d="M12 7.4v11.4"/>'
             '<path d="M12 7.4C10.3 6.1 8.2 5.5 5.6 5.6a.9.9 0 0 0-.9.9v9.9'
             'c0 .5.4.9.9.9 2.6-.1 4.7.5 6.4 1.8"/>'
             '<path d="M12 7.4c1.7-1.3 3.8-1.9 6.4-1.8.5 0 .9.4.9.9v9.9'
             'c0 .5-.4.9-.9.9-2.6-.1-4.7.5-6.4 1.8"/>'),
    "download": ('<path d="M12 4.6v9.6"/><path d="M8.4 10.8 12 14.4l3.6-3.6"/>'
                 '<path d="M5 15.4v2.4c0 .9.7 1.6 1.6 1.6h10.8'
                 'c.9 0 1.6-.7 1.6-1.6v-2.4"/>'),
}


def icon(name, size=22, cls="ico"):
    return ('<svg class="%s" width="%d" height="%d" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">%s</svg>'
            % (cls, size, size, ICONS[name]))


def figures(path, limit=9):
    """'모아보기' 한 장에서 그림을 하나씩 잘라낸다.

    표지(og.png)에 대표 그림 몇 개를 늘어놓으려고 씁니다.
    흰 여백이 그림과 그림 사이를 갈라놓고 있어서, 가로줄·세로줄로 두 번 나누면
    그림 하나씩 떨어집니다. 바깥 테두리 선은 먼저 잘라내야 다 붙어버리지 않습니다.
    """
    im = Image.open(path).convert("L")
    box = im.point(lambda v: 255 if v < 200 else 0).getbbox()
    if not box:
        return []
    im = im.crop(box)
    shave = max(2, int(im.width * 0.012))          # 바깥 테두리 선 걷어내기
    im = im.crop((shave, shave, im.width - shave, im.height - shave))
    px = im.point(lambda v: 1 if v < 200 else 0)
    w, h = px.size
    data = list(px.getdata())

    def bands(marks, gap):
        out, start = [], None
        for i, on in enumerate(marks + [0]):
            if on and start is None:
                start = i
            elif not on and start is not None:
                if not out or i - out[-1][1] > gap:
                    out.append([start, i])
                else:
                    out[-1][1] = i                  # 가까우면 한 덩어리로
                start = None
        return out

    rows = [sum(data[y * w:(y + 1) * w]) > 0 for y in range(h)]
    cut = []
    for y0, y1 in bands(rows, int(h * 0.03)):
        if y1 - y0 < h * 0.12:
            continue
        strip = im.crop((0, y0, w, y1))
        sd = list(strip.point(lambda v: 1 if v < 200 else 0).getdata())
        sh = y1 - y0
        cols = [sum(sd[x::w]) > 0 for x in range(w)]
        for x0, x1 in bands(cols, int(w * 0.02)):
            if x1 - x0 < w * 0.05:
                continue
            cut.append(strip.crop((x0, 0, x1, sh)))
    return cut[:limit]


def nfc(s):
    """맥 파일 이름은 한글이 풀어져 저장된다. 비교하기 전에 붙여 놓는다."""
    return unicodedata.normalize("NFC", s)


def title_of(filename):
    """'02-무당벌레.jpg' → '무당벌레'"""
    stem = nfc(os.path.splitext(filename)[0])
    return re.sub(r"^\s*\d+\s*[-_.)]\s*", "", stem).strip()


def sort_key(filename):
    m = re.match(r"\s*(\d+)", nfc(filename))
    return (int(m.group(1)) if m else 9999, nfc(filename))


def save(im, path, long_px):
    """긴 변을 맞춰 줄인 뒤 저장한다."""
    k = long_px / max(im.size)
    if k < 1:
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))),
                       Image.LANCZOS)
    im.convert("RGB").save(path, "JPEG", quality=QUALITY, optimize=True,
                           progressive=True)
    return os.path.getsize(path)


# ---------------------------------------------------------------- 그림 준비
if not os.path.isdir(SRC_DIR):
    raise SystemExit("'그리기과정' 폴더가 없어요. 폴더를 만들고 그림을 넣어주세요.")

for sub in ("garo", "sero", "thumb"):
    shutil.rmtree(os.path.join(OUT_DIR, sub), ignore_errors=True)
    os.makedirs(os.path.join(OUT_DIR, sub), exist_ok=True)

folders = [f for f in sorted(os.listdir(SRC_DIR))
           if os.path.isdir(os.path.join(SRC_DIR, f)) and not f.startswith(".")]
folders.sort(key=lambda f: (SECTION_ORDER.index(nfc(f))
                            if nfc(f) in SECTION_ORDER else 999, nfc(f)))

groups, total_bytes, count = [], 0, 0

for folder in folders:
    name = nfc(folder)
    files = sorted((f for f in os.listdir(os.path.join(SRC_DIR, folder))
                    if f.lower().endswith(IMG_EXT) and not f.startswith(".")),
                   key=sort_key)
    if not files:
        continue

    slug = SLUG.get(name) or re.sub(r"[^a-z0-9]+", "-", name.lower()) or "set"
    heading, blurb = SECTIONS.get(name, (name, ""))
    items = []

    for i, f in enumerate(files, 1):
        key = "%s-%02d" % (slug, i)
        src = os.path.join(SRC_DIR, folder, f)
        art = Image.open(src)

        paths = {
            "garo": os.path.join(OUT_DIR, "garo", key + ".jpg"),
            "sero": os.path.join(OUT_DIR, "sero", key + ".jpg"),
            "thumb": os.path.join(OUT_DIR, "thumb", key + ".jpg"),
        }
        total_bytes += save(art, paths["garo"], FULL_PX)
        # 세로형: 같은 그림을 시계 방향으로 90도 돌린다.
        # (돌린 파일을 따로 두는 대신 여기서 만들어 두면 원본이 한 벌로 끝난다)
        total_bytes += save(art.transpose(Image.ROTATE_270), paths["sero"], FULL_PX)
        save(art, paths["thumb"], THUMB_PX)

        ko = title_of(f)
        items.append({
            "key": key,
            "src": src,          # 표지 그림을 잘라 올 때 씁니다
            "title": ko,
            "dl_garo": "럭키마미 %s 그리기 (가로형).jpg" % ko,
            "dl_sero": "럭키마미 %s 그리기 (세로형).jpg" % ko,
        })
        count += 1

    groups.append({"heading": heading, "blurb": blurb, "items": items})

if not count:
    raise SystemExit("'그리기과정' 안에 그림이 없어요.")


# ---------------------------------------------------------------- 조각 만들기
def sheet_html(it):
    return """      <figure class="item" data-key="{key}" data-title="{title}">
        <button class="sheet" type="button" aria-label="{title} 크게 보기">
          <img src="thumb/{key}.jpg" alt="{title} 그리기 과정" loading="lazy" decoding="async">
        </button>
        <figcaption>
          <span class="cap-name">{title}</span>
          <span class="cap-acts">
            <a class="btn-ghost dl" href="garo/{key}.jpg" download="{dl_garo}">가로형</a>
            <a class="btn-ghost dl" href="sero/{key}.jpg" download="{dl_sero}">세로형</a>
          </span>
        </figcaption>
      </figure>""".format(
        key=it["key"], title=html.escape(it["title"]),
        dl_garo=html.escape(it["dl_garo"]), dl_sero=html.escape(it["dl_sero"]))


blocks = []
for g in groups:
    blocks.append(
        '    <div class="group">\n'
        '      <h3>%s</h3>\n'
        '      <p>%s</p>\n'
        '    </div>' % (html.escape(g["heading"]), html.escape(g["blurb"])))
    blocks.append('    <div class="grid">')
    blocks.extend(sheet_html(it) for it in g["items"])
    blocks.append('    </div>')

notes_html = "\n".join(
    '      <div class="note"><h3>%s</h3><p>%s</p></div>'
    % (html.escape(t), html.escape(b)) for t, b in NOTES)


# ---------------------------------------------------------------- HTML
TPL = r"""<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>
/* 나눔 마감일이 지나면 안내 페이지로 보냅니다. (도안 페이지와 같은 날짜)
   소희님은 주소 뒤에 ?me 를 한 번만 붙이면 이 브라우저에서는 계속 그대로 보입니다. */
(function () {
  var deadline = "__DEADLINE__";
  try {
    if (/[?&]me(=|&|$)/.test(location.search)) localStorage.setItem('lm_owner', '1');
    if (/[?&]me=off/.test(location.search)) localStorage.removeItem('lm_owner');
    if (localStorage.getItem('lm_owner') === '1') return;
  } catch (e) {}
  var today = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
  if (today >= deadline) location.replace('../마감안내.html');
})();
</script>
<title>__TITLE__</title>
<meta name="description" content="__OG_DESC__">
<link rel="canonical" href="__PAGE_URL__">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<link rel="icon" href="../apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="럭키마미 그리기">
<meta property="og:type" content="website">
<meta property="og:site_name" content="럭키마미">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="__PAGE_URL__">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__OG_DESC__">
<meta property="og:image" content="__OG_IMAGE__">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="__TITLE__">
<meta name="twitter:card" content="summary_large_image">
<style>
  :root {
    --ink:#1c1a17; --muted:#8b8478; --line:#e6e1d8;
    --paper:#fffdf9; --bg:#f6f3ee; --accent:#c2624a;
  }
  * { box-sizing:border-box; }
  body {
    margin:0; background:var(--bg); color:var(--ink);
    font-family:'Apple SD Gothic Neo','Pretendard',-apple-system,system-ui,sans-serif;
    line-height:1.6; -webkit-font-smoothing:antialiased;
  }
  .wrap { max-width:1080px; margin:0 auto; padding:0 20px 80px; }
  .topbar {
    position:fixed; top:0; left:0; right:0; height:3px;
    background:var(--accent); z-index:40;
  }

  /* 도안 나눔 페이지로 돌아가는 길. 이 페이지는 그 페이지의 곁방이라 항상 보여야 한다. */
  .back {
    display:inline-flex; align-items:center; gap:5px; margin-top:26px;
    text-decoration:none; color:var(--muted); font-size:13.5px;
    transition:color .15s;
  }
  .back:hover { color:var(--accent); }
  .back .ico { flex:none; }

  header { padding:26px 0 40px; text-align:center; }
  .page-title {
    display:flex; flex-direction:column; align-items:center; gap:19px;
    margin:0 0 14px; font-weight:700;
  }
  .page-title .eyebrow {
    position:relative; display:inline-block;
    font-size:22px; font-weight:600; color:var(--accent);
    letter-spacing:.01em; white-space:nowrap; line-height:1;
    padding:.59em .95em .41em;
    border:1.8px solid var(--accent); border-radius:1.2em;
    transform-origin:50% 100%;
    animation:bubble-bounce 3.6s ease-in-out infinite;
  }
  @keyframes bubble-bounce {
    0%, 58%, 100% { transform:translateY(0) scale(1, 1); }
    64%           { transform:translateY(0) scale(1.03, .96); }
    72%           { transform:translateY(-9px) scale(.99, 1.03); }
    80%           { transform:translateY(0) scale(1.02, .97); }
    88%           { transform:translateY(-4px) scale(1, 1.01); }
    94%           { transform:translateY(0) scale(1.01, .99); }
  }
  @media (prefers-reduced-motion: reduce) {
    .page-title .eyebrow { animation:none; }
  }
  .page-title .eyebrow::after {
    content:""; position:absolute; left:50%; bottom:-8px;
    width:13px; height:13px; background:var(--bg);
    border-right:1.8px solid var(--accent);
    border-bottom:1.8px solid var(--accent);
    border-bottom-right-radius:4px;
    transform:translateX(-50%) rotate(45deg);
  }
  .page-title .main {
    font-size:34px; letter-spacing:-.03em; line-height:1.25; word-break:keep-all;
  }
  header p {
    margin:0 auto; color:var(--muted); font-size:15px; max-width:520px;
    word-break:keep-all; overflow-wrap:break-word;
  }
  .tools { margin-top:26px; display:flex; gap:10px; justify-content:center; flex-wrap:wrap; }

  .btn {
    appearance:none; border:0; cursor:pointer; font:inherit; font-size:14px;
    padding:11px 20px; border-radius:999px; background:var(--ink); color:#fff;
    transition:opacity .15s;
  }
  .btn:hover { opacity:.85; }
  .btn[disabled] { opacity:.45; cursor:default; }
  .btn-line { background:transparent; color:var(--ink); border:1px solid var(--line); }
  .btn-ghost {
    font-size:12.5px; text-decoration:none; color:var(--muted);
    border:1px solid var(--line); border-radius:999px; padding:5px 13px;
    background:var(--paper); transition:.15s; white-space:nowrap;
  }
  .btn-ghost:hover { color:var(--ink); border-color:var(--ink); }

  /* 섹션 제목. 앞에 픽토그램을 하나 두고 글씨를 굵게 해서
     아래 줄글과 확실히 갈라 놓는다. (흐린 회색이면 본문에 묻힌다) */
  h2 {
    display:flex; align-items:center; gap:8px; flex-wrap:wrap;
    font-size:16px; font-weight:700; letter-spacing:-.02em; margin:0 0 20px;
    padding-bottom:12px; border-bottom:1px solid var(--line); color:var(--ink);
  }
  /* 앞머리를 딱 잡아 주는 동그란 표식 — 주황 원 안에 흰 픽토그램.
     원 크기는 padding 으로 만든다. 페이지 전체가 box-sizing:border-box 라
     그대로 두면 padding 이 그림을 파고들어 글자만 작아지므로 여기서만 되돌린다. */
  h2 .sec-ico {
    flex:none; box-sizing:content-box;
    width:20px; height:20px; padding:3px;
    background:var(--accent); color:#fff; border-radius:50%;
    stroke-width:1.8;              /* 흰 선은 얇으면 주황 위에서 사라져 보인다 */
  }
  section { margin-top:56px; }

  /* 안내 — 상자로 가두지 않고 얇은 선으로만 나눈다 */
  .notes { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:0; }
  .note { padding:2px 22px 0; border-left:1px solid var(--line); }
  .note:first-child { padding-left:0; border-left:0; }
  .note h3 { margin:0 0 6px; font-size:14px; font-weight:600; letter-spacing:-.01em; }
  .note p { margin:0; font-size:13.5px; color:var(--muted); word-break:keep-all; }
  .notes-tail {
    margin:20px 0 0; padding-top:16px; border-top:1px solid var(--line);
    color:var(--muted); font-size:13.5px; word-break:keep-all;
  }

  .group { margin:44px 0 20px; }
  .group:first-of-type { margin-top:0; }
  .group h3 {
    margin:0; font-size:26px; font-weight:600; letter-spacing:-.02em;
    word-break:keep-all;
  }
  .group p { margin:6px 0 0; color:var(--muted); font-size:14px; word-break:keep-all; }

  .grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:26px 22px; }
  .item { margin:0; min-width:0; }
  /* A4 가로 한 장 */
  .sheet {
    display:block; width:100%; padding:0; margin:0; cursor:zoom-in;
    aspect-ratio:1.4142/1; background:#fff; border:1px solid var(--line);
    border-radius:4px; overflow:hidden; box-shadow:0 1px 3px rgba(0,0,0,.05);
    appearance:none;
  }
  .sheet img { width:100%; height:100%; object-fit:contain; display:block; }
  figcaption {
    display:flex; align-items:center; justify-content:space-between;
    gap:10px; margin-top:11px; padding:0 2px;
  }
  .cap-name { font-size:14px; min-width:0; overflow:hidden; text-overflow:ellipsis;
              white-space:nowrap; }
  .cap-acts { display:flex; gap:6px; flex:none; }

  /* 맨 아래 — 상자 없이 선 하나로 */
  #cta { margin-top:74px; padding-top:44px; border-top:1px solid var(--line); }
  .cta-title {
    display:block;                      /* 위 h2 의 flex 를 물려받지 않게 */
    font-size:25px; font-weight:700; line-height:1.35; letter-spacing:-.03em;
    margin:0; padding:0; border:0; color:var(--ink); text-align:left;
    text-wrap:balance; word-break:keep-all;
  }
  .cta-note { margin:14px 0 26px; color:var(--muted); font-size:14px;
              word-break:keep-all; }
  .cta-btns { display:flex; gap:11px; align-items:center; flex-wrap:wrap; }
  .cta-btns .btn {
    text-decoration:none; display:inline-flex; align-items:center; gap:8px;
    background:var(--accent); color:#fff;
  }
  .cta-btns .btn.btn-line { background:transparent; color:var(--ink);
                            border:1px solid var(--line); }
  .cta-btns .ico { flex:none; }

  footer {
    margin-top:56px; padding-top:26px; border-top:1px solid var(--line);
    text-align:center; color:var(--muted);
    display:flex; flex-direction:column; gap:7px;
  }
  footer p { margin:0; word-break:keep-all; }
  footer .ig { font-size:13.5px; color:var(--ink); }
  footer .copy { font-size:12.5px; }
  footer .terms { font-size:12px; line-height:1.7; opacity:.8; }

  #toast {
    position:fixed; left:50%; bottom:28px; transform:translate(-50%,20px);
    background:var(--ink); color:#fff; font-size:13.5px; padding:11px 20px;
    border-radius:999px; opacity:0; pointer-events:none; transition:.25s; z-index:60;
  }
  #toast.on { opacity:1; transform:translate(-50%,0); }

  /* ---- 크게 보기 ---- */
  #viewer {
    position:fixed; inset:0; z-index:50; background:rgba(20,18,16,.94);
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    gap:16px; padding:64px 16px 24px;
  }
  #viewer[hidden] { display:none; }
  #viewer img {
    /* flex 칸 안에서 줄어들 수 있어야 아래 받기 버튼이 화면 밖으로 안 밀린다 */
    flex:0 1 auto; min-height:0;
    max-width:100%; max-height:100%; width:auto; object-fit:contain;
    background:#fff; border-radius:6px; display:block;
  }
  #viewer-close {
    position:absolute; top:calc(env(safe-area-inset-top, 0px) + 12px); right:14px;
    width:40px; height:40px; border:0; border-radius:50%; cursor:pointer;
    background:rgba(255,255,255,.16); color:#fff; font-size:19px; line-height:1;
    display:flex; align-items:center; justify-content:center;
  }
  #viewer-title {
    position:absolute; top:calc(env(safe-area-inset-top, 0px) + 22px); left:18px;
    color:rgba(255,255,255,.82); font-size:14px; margin:0;
  }
  .viewer-acts { display:flex; gap:9px; flex:0 0 auto; flex-wrap:wrap;
                 justify-content:center; }
  .viewer-acts a {
    text-decoration:none; font-size:13.5px; color:#fff; padding:9px 18px;
    border-radius:999px; border:1px solid rgba(255,255,255,.32);
  }
  .viewer-acts a.on { background:#fff; color:var(--ink); border-color:#fff; }

  @media (max-width:860px) {
    .wrap { padding:0 14px 60px; }
    .back { margin-top:18px; font-size:12.5px; }
    header { padding:18px 0 24px; }
    .page-title { gap:15px; margin-bottom:12px; }
    .page-title .eyebrow { font-size:15.5px; border-width:1.6px; }
    .page-title .eyebrow::after { width:11px; height:11px; bottom:-7px;
      border-right-width:1.6px; border-bottom-width:1.6px; }
    .page-title .main { font-size:24px; }
    header p { font-size:13.5px; }
    .btn { padding:10px 17px; font-size:13.5px; }
    section { margin-top:40px; }

    .notes { grid-template-columns:1fr; }
    .note { padding:14px 0 0; border-left:0; border-top:1px solid var(--line); }
    .note:first-child { padding-top:0; border-top:0; }
    .note h3 { font-size:13.5px; }
    .note p { font-size:13px; }
    .notes-tail { font-size:12.5px; margin-top:16px; padding-top:14px; }

    .group { margin:26px 0 14px; }
    .group h3 { font-size:18px; }
    .group p { font-size:12.5px; }

    /* 가로로 긴 그림이라 두 칸까지만. 세 칸이면 단계 숫자가 안 보인다. */
    .grid { grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px 10px; }
    .sheet { border-radius:3px; }
    figcaption {
      flex-direction:column; align-items:stretch; gap:6px; margin-top:8px; padding:0;
    }
    .cap-name { font-size:12px; text-align:center; }
    .cap-acts { gap:5px; }
    .cap-acts .btn-ghost { flex:1; text-align:center; font-size:11px; padding:4px 6px; }

    #cta { margin-top:48px; padding-top:32px; }
    .cta-title { font-size:20px; }
    .cta-note { font-size:13px; margin-bottom:22px; }
    .cta-btns { align-items:stretch; }
    .cta-btns .btn { width:100%; justify-content:center; }
  }
</style>

<div class="topbar"></div>

<div class="wrap">
  <a class="back" href="__HOME__" id="go-home">__BACK_ICON__도안 나눔 페이지</a>

  <header>
    <h1 class="page-title">
      <span class="eyebrow">__TITLE_TOP__</span>
      <span class="main">__TITLE_MAIN__</span>
    </h1>
    <p>__SUB__</p>
    <div class="tools">
      <button class="btn" id="dl-garo">가로형 전체 받기 (__COUNT__장)</button>
      <button class="btn btn-line" id="dl-sero">세로형 전체 받기 (__COUNT__장)</button>
    </div>
  </header>

  <section id="notes">
    <h2>__ICO_NOTE__먼저 읽어주세요</h2>
    <div class="notes">
__NOTES__
    </div>
    <p class="notes-tail">__NOTES_TAIL__</p>
  </section>

  <section id="sheets">
    <h2>__ICO_DOWN__과정 그림 내려받기</h2>
__BLOCKS__
  </section>

  <section id="cta">
    <h2 class="cta-title">도안도 함께 나누고 있어요</h2>
    <p class="cta-note">
      공룡 · 바다동물 · 중장비 · 긴급차량 · 탈것 도안과<br>
      따라 그리는 영상도 같은 자리에 두었습니다.
    </p>
    <div class="cta-btns">
      <a class="btn" href="__IG__" target="_blank" rel="noopener">__IG_ICON__<span>인스타그램 놀러가기</span></a>
      <a class="btn btn-line" href="__HOME__" id="go-home-2">도안 나눔 페이지 보러가기</a>
    </div>
  </section>

  <footer>
    <p class="ig">__CREDIT__</p>
    <p class="copy">__COPYRIGHT__</p>
    <p class="terms">__TERMS__</p>
  </footer>
</div>

<div id="viewer" hidden>
  <p id="viewer-title"></p>
  <button id="viewer-close" aria-label="닫기">✕</button>
  <img alt="">
  <div class="viewer-acts">
    <a class="on" href="#" data-kind="garo" download>가로형 받기</a>
    <a href="#" data-kind="sero" download>세로형 받기</a>
  </div>
</div>

<div id="toast"></div>

<script>
(function () {
  var toastEl = document.getElementById('toast'), timer;
  function toast(msg) {
    toastEl.textContent = msg; toastEl.classList.add('on');
    clearTimeout(timer); timer = setTimeout(function () {
      toastEl.classList.remove('on');
    }, 2400);
  }

  var phone = window.matchMedia('(max-width: 860px)');

  // ---- 한 장 받기 ----------------------------------------------------
  // 휴대폰은 링크를 눌러도 '파일' 앱으로 들어가 버린다. 기기 공유창을 띄워주면
  // '이미지 저장' 으로 사진첩에 바로 담을 수 있다.
  function saveFile(a) {
    var href = a.getAttribute('href'), name = a.getAttribute('download');
    if (!navigator.canShare) return false;
    var old = a.textContent;
    a.textContent = '준비 중…';
    fetch(href)
      .then(function (r) { return r.blob(); })
      .then(function (b) {
        var file = new File([b], name, { type: 'image/jpeg' });
        if (!navigator.canShare({ files: [file] })) throw { name: 'NoFileShare' };
        return navigator.share({ files: [file] });
      })
      .catch(function (err) {
        var n = err && err.name;
        if (n === 'AbortError') return;
        if (n === 'NoFileShare') {
          var l = document.createElement('a');
          l.href = href; l.download = name;
          document.body.appendChild(l); l.click(); l.remove();
          return;
        }
        toast('저장이 안 됐어요. 그림을 길게 눌러 저장해 주세요');
      })
      .then(function () { a.textContent = old; });
    return true;
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[download]');
    if (!a) return;
    if (!navigator.canShare) return;          // 컴퓨터는 그냥 내려받기
    if (saveFile(a)) e.preventDefault();
  });

  // ---- 크게 보기 ------------------------------------------------------
  var viewer = document.getElementById('viewer');
  var vimg = viewer.querySelector('img');
  var vtitle = document.getElementById('viewer-title');
  var vacts = viewer.querySelectorAll('.viewer-acts a');

  function openViewer(item) {
    var key = item.dataset.key, title = item.dataset.title;
    vimg.src = 'garo/' + key + '.jpg';
    vimg.alt = title + ' 그리기 과정';
    vtitle.textContent = title;
    vacts.forEach(function (a) {
      var kind = a.dataset.kind;
      a.href = kind + '/' + key + '.jpg';
      a.setAttribute('download',
        '럭키마미 ' + title + ' 그리기 (' + (kind === 'garo' ? '가로형' : '세로형') + ').jpg');
      a.classList.toggle('on', kind === 'garo');
    });
    viewer.hidden = false;
    document.body.style.overflow = 'hidden';
  }
  function closeViewer() {
    if (viewer.hidden) return;
    viewer.hidden = true;
    vimg.removeAttribute('src');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.item .sheet').forEach(function (btn) {
    btn.addEventListener('click', function () {
      openViewer(btn.closest('.item'));
    });
  });
  // 크게 보기 안에서 가로/세로를 눌러 미리 볼 수도 있게 (길게 눌러 저장하는 분들용)
  vacts.forEach(function (a) {
    a.addEventListener('pointerenter', function () {
      if (phone.matches) return;
      vimg.src = a.getAttribute('href');
      vacts.forEach(function (o) { o.classList.toggle('on', o === a); });
    });
  });
  document.getElementById('viewer-close').addEventListener('click', closeViewer);
  viewer.addEventListener('click', function (e) {
    if (e.target === viewer || e.target === vimg) closeViewer();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeViewer();
  });

  // ---- 전체 받기: 브라우저 안에서 zip(무압축)으로 묶어 한 파일로 저장 ----
  var TABLE = (function () {
    var t = [], c, k;
    for (var n = 0; n < 256; n++) {
      c = n;
      for (k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
      t[n] = c >>> 0;
    }
    return t;
  })();
  function crc32(u8) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < u8.length; i++) c = TABLE[(c ^ u8[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }
  function num(n, len) {
    var a = new Uint8Array(len);
    for (var i = 0; i < len; i++) a[i] = (n >>> (i * 8)) & 0xFF;
    return a;
  }
  function makeZip(entries) {
    var enc = new TextEncoder(), parts = [], central = [], offset = 0;
    entries.forEach(function (e) {
      var name = enc.encode(e.name), crc = crc32(e.data), size = e.data.length;
      [num(0x04034b50, 4), num(20, 2), num(0x0800, 2), num(0, 2),
       num(0, 2), num(0, 2), num(crc, 4), num(size, 4), num(size, 4),
       num(name.length, 2), num(0, 2), name].forEach(function (p) { parts.push(p); });
      parts.push(e.data);
      central.push([
        num(0x02014b50, 4), num(20, 2), num(20, 2), num(0x0800, 2), num(0, 2),
        num(0, 2), num(0, 2), num(crc, 4), num(size, 4), num(size, 4),
        num(name.length, 2), num(0, 2), num(0, 2), num(0, 2), num(0, 2),
        num(0, 4), num(offset, 4), name
      ]);
      offset += 30 + name.length + size;
    });
    var cstart = offset, csize = 0;
    central.forEach(function (rec) {
      rec.forEach(function (p) { parts.push(p); csize += p.length; });
    });
    [num(0x06054b50, 4), num(0, 2), num(0, 2),
     num(entries.length, 2), num(entries.length, 2),
     num(csize, 4), num(cstart, 4), num(0, 2)].forEach(function (p) { parts.push(p); });
    return new Blob(parts, { type: 'application/zip' });
  }

  function allOf(kind) {
    return [].map.call(document.querySelectorAll('.item'), function (item) {
      return {
        url: kind + '/' + item.dataset.key + '.jpg',
        name: '럭키마미 ' + item.dataset.title + ' 그리기 ('
              + (kind === 'garo' ? '가로형' : '세로형') + ').jpg'
      };
    });
  }

  // ---- 전체 받기 -------------------------------------------------------
  // 휴대폰: 기기 공유창을 띄워 사진첩에 통째로 담는다. zip 파일로 받으면
  //         '파일' 앱에 들어가 버려서 압축을 풀 줄 모르면 못 쓴다.
  //         (iOS 는 누른 직후에만 공유창을 허용해서, 첫 번째 탭에서 그림을
  //          다 불러오고 두 번째 탭에서 공유창을 띄운다)
  // 컴퓨터: 예전대로 zip 한 파일로 묶어서 내려받는다.
  function bulk(btn, kind, label) {
    var base = btn.textContent, busy = false, ready = null;

    function reset() {
      btn.disabled = false; btn.textContent = base; ready = null; busy = false;
    }

    function loadAll(list) {   // 하나씩 차례로. 한꺼번에 받으면 메모리가 버겁다
      var files = [];
      return list.reduce(function (chain, f, i) {
        return chain.then(function () {
          btn.textContent = '불러오는 중… (' + (i + 1) + '/' + list.length + ')';
          return fetch(f.url).then(function (r) { return r.blob(); })
            .then(function (b) {
              files.push(new File([b], f.name, { type: 'image/jpeg' }));
            });
        });
      }, Promise.resolve()).then(function () { return files; });
    }

    function zipAll(list) {
      var done = 0;
      btn.disabled = true;
      btn.textContent = '모으는 중… 0/' + list.length;
      return Promise.all(list.map(function (f) {
        return fetch(f.url).then(function (r) { return r.arrayBuffer(); })
          .then(function (buf) {
            btn.textContent = '모으는 중… ' + (++done) + '/' + list.length;
            return { name: f.name, data: new Uint8Array(buf) };
          });
      })).then(function (entries) {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(makeZip(entries));
        a.download = '럭키마미 그리기과정 (' + label + ').zip';
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
      });
    }

    btn.addEventListener('click', function () {
      var list = allOf(kind);
      if (!list.length) { toast('받을 그림이 없어요'); return; }

      if (ready) {                       // 두 번째 탭 — 바로 공유창
        navigator.share({ files: ready })
          .then(function () { toast('사진첩에 담았어요'); })
          .catch(function (err) {
            if (!err || err.name !== 'AbortError') {
              toast('저장이 안 됐어요. 한 장씩 눌러 받아주세요');
            }
          });
        return;
      }
      if (busy) return;
      busy = true;

      var onPhone = window.matchMedia('(hover: none) and (pointer: coarse)').matches;
      if (!onPhone || !navigator.canShare) {
        zipAll(list).catch(function () {
          toast('한 번에 받기가 안 됐어요. 한 장씩 눌러 받아주세요');
        }).then(reset);
        return;
      }

      btn.disabled = true;
      loadAll(list).then(function (files) {
        if (!navigator.canShare({ files: files })) {   // 파일 공유를 못 하는 기기
          return zipAll(list).then(reset);
        }
        ready = files;
        btn.disabled = false;
        btn.textContent = '사진첩에 담기 (' + files.length + '장)';
        busy = false;
        toast('준비됐어요. 한 번 더 눌러주세요');
      }).catch(function () {
        reset();
        toast('그림을 불러오지 못했어요. 한 장씩 받아주세요');
      });
    });
  }
  // 휴대폰에서는 zip 이 아니라 사진첩으로 바로 담기니, 이름도 그렇게 알려 준다
  if (window.matchMedia('(hover: none) and (pointer: coarse)').matches
      && navigator.canShare) {
    var n = document.querySelectorAll('.item').length;
    document.getElementById('dl-garo').textContent = '가로형 사진첩에 담기 (' + n + '장)';
    document.getElementById('dl-sero').textContent = '세로형 사진첩에 담기 (' + n + '장)';
  }
  bulk(document.getElementById('dl-garo'), 'garo', '가로형');
  bulk(document.getElementById('dl-sero'), 'sero', '세로형');
})();
</script>

<!-- ────────────────────────────────────────────────────────────────
     행동 로그. 도안 페이지와 같은 곳에 쌓이되, 이름 앞에 guide_ 를 붙여
     서로 섞이지 않게 합니다. 여기서 무슨 일이 나도 받기 버튼은 그대로 됩니다.
─────────────────────────────────────────────────────────────────── -->
<script>
(function () {
  var URL_ = "__TRACK_URL__", KEY = "__TRACK_KEY__";
  if (!URL_ || !KEY) return;
  try { if (localStorage.getItem('lm_owner') === '1') return; } catch (e) {}

  var API = URL_.replace(/\/+$/, '') + '/rest/v1/events';
  var sid, visit = 1;
  try {
    sid = localStorage.getItem('lm_sid');
    if (!sid) {
      sid = Math.random().toString(36).slice(2) + Date.now().toString(36);
      localStorage.setItem('lm_sid', sid);
    }
    visit = parseInt(localStorage.getItem('lm_visit') || '1', 10) || 1;
  } catch (e) {
    sid = 'no-storage-' + Math.random().toString(36).slice(2);
  }
  var device = window.matchMedia('(hover: none) and (pointer: coarse)').matches
             ? (Math.min(innerWidth, innerHeight) >= 700 ? 'tablet' : 'phone')
             : 'desktop';

  function send(row) {
    try {
      row.session = sid; row.visit = visit;
      row.device = device; row.w = innerWidth; row.h = innerHeight;
      fetch(API, {
        method: 'POST', keepalive: true,
        headers: {
          'Content-Type': 'application/json',
          'apikey': KEY, 'Authorization': 'Bearer ' + KEY,
          'Prefer': 'return=minimal'
        },
        body: JSON.stringify(row)
      }).catch(function () {});
    } catch (e) {}
  }

  function referrer() {
    try {
      var m = location.search.match(/[?&]from=([A-Za-z0-9_-]{1,20})/);
      if (m) return m[1];
    } catch (e) {}
    var r = document.referrer || '';
    if (!r) return 'direct';
    if (/luckyyymommy\.com/i.test(r)) return 'drawing';   /* 도안 페이지에서 넘어옴 */
    if (/instagram/i.test(r)) return 'instagram';
    if (/kakao|daum/i.test(r)) return 'kakao';
    if (/naver/i.test(r)) return 'naver';
    if (/google|bing/i.test(r)) return 'search';
    try { return r.split('/')[2] || 'other'; } catch (e) { return 'other'; }
  }

  send({ name: 'guide_open', ref: referrer() });

  var got = 0;
  document.addEventListener('click', function (e) {
    try {
      var t = e.target;
      if (!t || !t.closest) return;
      var a = t.closest('a[download]');
      if (a) {
        var item = t.closest('.item');
        var name = item ? item.dataset.title
                        : (document.getElementById('viewer-title') || {}).textContent;
        got++;
        send({ name: 'guide_sheet', sheet: (name || '').trim() || null });
        return;
      }
      if (t.closest('#dl-garo') || t.closest('#dl-sero')) {
        got++; send({ name: 'guide_all' }); return;
      }
      if (t.closest('a[href*="instagram.com"]')) { send({ name: 'guide_insta' }); return; }
      if (t.closest('#go-home') || t.closest('#go-home-2')) {
        send({ name: 'guide_home' }); return;
      }
    } catch (err) {}
  }, true);

  var t0 = Date.now(), deepest = 0, left = false;
  addEventListener('scroll', function () {
    try {
      var h = document.documentElement.scrollHeight - innerHeight;
      if (h > 0) deepest = Math.max(deepest, Math.round(scrollY / h * 100));
    } catch (e) {}
  }, { passive: true });
  function leave() {
    if (left) return; left = true;
    send({ name: 'guide_leave', seconds: Math.round((Date.now() - t0) / 1000),
           scroll: deepest, sheets: got });
  }
  addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'hidden') leave();
  });
  addEventListener('pagehide', leave);
})();
</script>
</html>
"""

page = (TPL
        .replace("__TITLE_TOP__", html.escape(TITLE_TOP))
        .replace("__TITLE_MAIN__", html.escape(TITLE_MAIN))
        .replace("__TITLE__", html.escape(PAGE_TITLE))
        .replace("__PAGE_URL__", html.escape(PAGE_URL))
        .replace("__DEADLINE__", DEADLINE)
        .replace("__TRACK_URL__", TRACK_URL)
        .replace("__TRACK_KEY__", TRACK_KEY)
        .replace("__OG_IMAGE__", html.escape(PAGE_URL + "og.png?v=" + OG_VERSION))
        .replace("__OG_DESC__", html.escape(OG_DESC))
        .replace("__SUB__", html.escape(PAGE_SUB))
        .replace("__COUNT__", str(count))
        .replace("__NOTES__", notes_html)
        .replace("__NOTES_TAIL__", html.escape(NOTES_TAIL))
        .replace("__BLOCKS__", "\n".join(blocks))
        .replace("__BACK_ICON__", icon("back", 15))
        .replace("__ICO_NOTE__", icon("book", 20, "sec-ico"))
        .replace("__ICO_DOWN__", icon("download", 20, "sec-ico"))
        .replace("__IG_ICON__", icon("instagram", 18))
        .replace("__IG__", html.escape(INSTAGRAM_URL))
        .replace("__HOME__", html.escape(HOME_URL))
        .replace("__CREDIT__", html.escape(CREDIT))
        .replace("__COPYRIGHT__", html.escape(COPYRIGHT))
        .replace("__TERMS__", "<br>".join(html.escape(t.strip())
                                          for t in TERMS.split("|"))))

with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)


# ---------------------------------------------------------------- 표지 그림
# 카톡에 주소를 붙여넣었을 때 뜨는 미리보기. 도안 페이지의 '표지만들기.py' 를
# 그대로 빌려 쓰되, 문구만 이 페이지 것으로 바꿔 끼웁니다.
try:
    import 표지만들기 as cover

    cover.OUT_NAME = os.path.join("guide", "og.png")
    cover.EYEBROW = TITLE_TOP
    cover.TITLE = TITLE_MAIN
    cover.TITLE_PX = 96
    cover.SUBTITLE = ""
    cover.TAGLINE = "동그라미 그림 · 중장비 · 가로형/세로형"

    # 대표 그림 줄: 묶음마다 '모아보기' 한 장에서 앞쪽 그림을 몇 개 잘라 온다.
    # (과정 그림은 한 장이 통째로 커서 그대로는 줄에 못 세운다)
    picks, tmp = [], tempfile.mkdtemp()
    for g, want in zip(groups, (3, 2)):
        src = g["items"][0]["src"]
        for fig in figures(src, want):
            name = "og-%d" % (len(picks) + 1)
            fig.save(os.path.join(tmp, name + ".png"))
            picks.append(name)
    cover.IMG_DIR = tmp
    cover.ILLUST = picks
    cover.main()
    shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("(표지 그림은 못 만들었어요: %s)" % e)


print("완성!  과정 그림 %d장 · 묶음 %d개  →  guide/index.html  (그림 %.1f MB)"
      % (count, len(groups), total_bytes / 1024 / 1024))
print("     열어보기:  open guide/index.html")
