#!/usr/bin/env bash
# 모든 실습 스크립트를 번호 순서대로 실행한다.
#   bash scripts/run_all.sh       (처음부터)
#   bash scripts/run_all.sh 07    (07번부터 이어서)
cd "$(dirname "$0")/.." || exit 1
FROM="${1:-00}"
failed=0
for f in scripts/[0-9][0-9]_*.sh; do
  num="$(basename "$f" | cut -c1-2)"
  [ "$num" \< "$FROM" ] && continue
  if ! bash "$f"; then
    echo
    echo "[중단] $f 에서 멈췄습니다. 고친 뒤 이어서: bash scripts/run_all.sh $num"
    failed=1
    break
  fi
  echo
done
if [ $failed -eq 0 ]; then
  echo "완료! 로그는 docs/logs/ 에 있습니다."
else
  exit 1
fi
