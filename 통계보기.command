#!/bin/bash
# 더블클릭하면 도안 나눔 페이지 통계를 보여줍니다.
cd "$(dirname "$0")" || exit 1
python3 통계보기.py
echo "아무 키나 누르면 창이 닫힙니다."
read -n 1 -s
