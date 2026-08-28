#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""도안 나눔 페이지 통계 보기.

'통계보기.command' 를 더블클릭하면 이 파일이 실행됩니다.
Supabase 에 로그인할 필요 없이, 지금까지 쌓인 기록을 한글로 정리해서 보여줍니다.

열쇠는 '통계열쇠.txt' 한 줄에 들어 있습니다 (이 맥에만 있고, 깃에는 안 올라갑니다).
열쇠를 새로 발급받았다면 그 파일만 갈아끼우면 됩니다.
"""

import json
import os
import ssl
import sys
import unicodedata
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://kkznsnhuqwqxudektqhk.supabase.co"
KEY_FILE = os.path.join(HERE, "통계열쇠.txt")

W = 46   # 표 너비


def die(msg):
    print("\n  " + msg + "\n")
    sys.exit(1)


def key():
    if not os.path.exists(KEY_FILE):
        die("'통계열쇠.txt' 가 없습니다.\n"
            "  Supabase > doan > Settings > API Keys > Secret keys 의 열쇠를\n"
            "  이 폴더에 '통계열쇠.txt' 로 저장해 주세요.")
    k = open(KEY_FILE, encoding="utf-8").read().strip()
    if not k:
        die("'통계열쇠.txt' 가 비어 있습니다.")
    return k


def ask(view):
    """뷰 하나를 읽어온다."""
    req = urllib.request.Request(
        URL + "/rest/v1/" + view + "?select=*",
        headers={"apikey": K, "Authorization": "Bearer " + K},
    )
    try:
        with urllib.request.urlopen(req, timeout=20,
                                    context=ssl.create_default_context()) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            die("열쇠가 맞지 않습니다. '통계열쇠.txt' 를 다시 확인해 주세요.")
        die("불러오지 못했습니다 (%s). 잠시 뒤 다시 해보세요." % e.code)
    except Exception:
        die("인터넷에 연결되지 않았습니다.")


def wide(t):
    """터미널에서 실제로 차지하는 칸 수. 한글·한자는 두 칸을 먹는다."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in t)


def pad(t, w, right=False):
    gap = " " * max(0, w - wide(t))
    return gap + t if right else t + gap


def rule(ch="─"):
    print("  " + ch * W)


def head(title):
    print()
    print("  " + title)
    rule()


def table(rows, cols, empty="아직 기록이 없어요"):
    """cols: [(보여줄이름, 열쇠, 폭, 오른쪽정렬여부), ...]"""
    if not rows:
        print("  " + empty)
        return
    line = "  "
    for name, _, w, right in cols:
        line += pad(name, w, right) + " "
    print(line.rstrip())
    for r in rows:
        line = "  "
        for _, k, w, right in cols:
            v = r.get(k)
            v = "-" if v is None else str(v)
            line += pad(v, w, right) + " "
        print(line.rstrip())


K = key()

print()
print("  럭키마미 도안 나눔 — 지금까지")
print("  https://luckyyymommy.com/drawing/")
rule("━")

daily = ask("v_daily")
if daily:
    t_v = sum(d["방문자"] or 0 for d in daily)
    t_g = sum(d["받은사람"] or 0 for d in daily)
    pct = round(100 * t_g / t_v) if t_v else 0
    print("  전체 방문자 %d명 · 도안 받아간 사람 %d명 (%d%%)" % (t_v, t_g, pct))
else:
    print("  아직 아무도 안 왔어요")
rule("━")

head("날짜별")
table(daily, [("날짜", "날짜", 12, False), ("방문", "방문자", 6, True),
              ("받아감", "받은사람", 7, True), ("비율", "받은비율", 5, True)])

head("인기 도안 (많이 받아간 순)")
table(ask("v_sheets")[:12],
      [("도안", "sheet", 20, False), ("받은횟수", "받은횟수", 9, True),
       ("몇 명", "받은사람", 7, True)])

head("어디서 들어왔나")
table(ask("v_ref"),
      [("경로", "유입경로", 20, False), ("방문자", "방문자", 8, True)])

head("얼마나 머물다 가나")
table(ask("v_engage"),
      [("머문 시간", "머문시간", 24, False), ("사람", "사람수", 6, True),
       ("스크롤", "평균스크롤", 7, True), ("받은장수", "평균받은장수", 9, True)])

head("무슨 버튼을 눌렀나")
LABEL = {"sheet": "도안 한 장 받기", "sheet_all": "도안 전체 받기",
         "video": "영상 한 개 받기", "video_all": "영상 전체 받기",
         "share": "공유하기", "insta": "인스타 눌러봄"}
acts = ask("v_actions")
for a in acts:
    a["행동"] = LABEL.get(a["행동"], a["행동"])
table(acts, [("행동", "행동", 20, False), ("횟수", "횟수", 7, True),
             ("몇 명", "사람수", 7, True)])

print()
rule("━")
print("  ※ 소희님 본인 방문(?me 로 켜둔 브라우저)은 여기에 안 잡힙니다.")
print()
