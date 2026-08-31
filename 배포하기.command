#!/bin/bash
# 더블클릭하면 페이지를 새로 만들고 인터넷에 올립니다. (1~2분 뒤 반영)
cd "$(dirname "$0")" || exit 1

echo "1) 페이지 만드는 중…"
# 그리기 과정 페이지를 먼저 만듭니다.
# (도안 페이지가 'guide/' 를 보고 '이런 자료도 있어요' 줄을 넣기 때문에 순서가 중요합니다)
python3 가이드만들기.py || { echo "그리기 과정 페이지 만들기 실패."; read -n 1 -s; exit 1; }
python3 만들기.py || { echo "실패했어요."; read -n 1 -s; exit 1; }
python3 표지만들기.py || { echo "표지 만들기 실패."; read -n 1 -s; exit 1; }
python3 아이콘만들기.py || { echo "아이콘 만들기 실패."; read -n 1 -s; exit 1; }

echo
echo "2) 올리는 중…"
# 마감일 자동 잠금이 인터넷 쪽에 커밋을 남겼을 수 있어, 먼저 그걸 받아옵니다.
# (이걸 안 하면 아래 push 가 거부되고 "인터넷 연결 확인"이라는 엉뚱한 안내가 뜹니다)
git pull -q --rebase origin main 2>/dev/null || true
git add -A
if git diff --cached --quiet; then
  echo "   바뀐 게 없어요. 그대로 둡니다."
else
  git commit -q -m "도안 업데이트 $(date '+%Y-%m-%d %H:%M')"
  git push -q origin main || { echo "   업로드 실패. 인터넷 연결을 확인해주세요."; read -n 1 -s; exit 1; }
  echo "   올렸습니다."
fi

echo
echo "완료! 1~2분 뒤 아래 주소에 반영됩니다."
echo "https://luckyyymommy.com/drawing/"
echo "https://luckyyymommy.com/drawing/guide/   (그리기 과정)"
echo
echo "이 창은 닫으셔도 됩니다."
