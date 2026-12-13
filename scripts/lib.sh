#!/usr/bin/env bash
# 실습 스크립트 공통 함수
#   start_log 이름 "제목"   : docs/logs/이름.md 를 새로 만든다
#   section "제목"          : 로그에 소제목
#   note "문장"             : 로그에 설명 한 줄
#   run "명령"              : 실행 + 기록, 실패하면 [중단]
#   try "명령"              : 일부러 오류를 내는 실습 (0이 아닌 종료 코드여야 정상)
#   check "설명" "명령"      : 조용히 확인하고 ✅/❌ 한 줄
#   use_data "폴더"         : 이 스크립트만 쓰는 저장 폴더를 비우고 지정 (실제 data/와 분리)
#   finish                  : 확인 결과 합계, 실패가 있으면 종료 코드 1
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONIOENCODING=utf-8
export LANG=C.UTF-8
export TZ=Asia/Seoul
unset BUDGET_TIMING BUDGET_DEBUG
APP="python3 -m budget_app"
PASS=0
FAIL=0
LOG=""

mask() {
  # 개인정보 가리기: 홈 경로, 사용자@컴퓨터, 컴퓨터 이름, IP 주소
  local host user
  host="$(hostname 2>/dev/null || echo none)"
  user="$(id -un 2>/dev/null || echo none)"
  sed -e "s#${ROOT}#~/codyssey/AI-SW2-1#g" \
      -e "s#${HOME}#~#g" \
      -e "s#${user}@${host}#<사용자>@<컴퓨터>#g" \
      -e "s#\b${host}\b#<컴퓨터>#g" \
      -e "s#/home/${user}#/home/<사용자>#g" \
      -E -e 's#\b([0-9]{1,3}\.){3}[0-9]{1,3}\b#x.x.x.x#g'
}

start_log() {
  mkdir -p docs/logs
  LOG="docs/logs/$1.md"
  {
    echo "# $2"
    echo
    echo "- 실행 시각: $(date '+%Y-%m-%d %H:%M:%S %Z')"
    echo "- 실행 스크립트: \`scripts/$1.sh\`"
    echo "- 실행 위치: \`$(pwd | mask)\`"
    echo
  } > "$LOG"
  echo "===== $2 ====="
}

section() {
  printf '\n## %s\n\n' "$1" >> "$LOG"
  echo
  echo "--- $1 ---"
}

note() {
  printf '%s\n\n' "$1" >> "$LOG"
  echo "  ($1)"
}

use_data() {
  rm -rf "$1"
  export BUDGET_DATA_DIR="$1"
  note "저장 폴더: \`$1\` (실습용, 실제 \`data/\`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)"
}

_exec() {
  # 명령을 실행해 화면과 로그에 남기고 종료 코드를 돌려준다
  local cmd="$1" out code
  out="$(bash -c "$cmd" 2>&1)"
  code=$?
  {
    echo '```text'
    echo "\$ $cmd"
    [ -n "$out" ] && printf '%s\n' "$out"
    echo "(종료 코드 $code)"
    echo '```'
    echo
  } | mask >> "$LOG"
  echo "\$ $cmd"
  [ -n "$out" ] && printf '%s\n' "$out" | mask
  echo "(종료 코드 $code)"
  return $code
}

run() {
  _exec "$1"
  local code=$?
  if [ $code -ne 0 ] && [ $code -ne 141 ]; then
    echo "[중단] 위 명령이 실패했습니다 (종료 코드 $code). 화면을 캡처해 Claude에게 보내 주세요." | tee -a "$LOG"
    exit 1
  fi
}

try() {
  _exec "$1"
  local code=$?
  if [ $code -eq 0 ]; then
    echo "[중단] 오류가 나야 하는 실습인데 성공했습니다: $1" | tee -a "$LOG"
    exit 1
  fi
}

check() {
  local desc="$1" cmd="$2"
  if bash -c "$cmd" > /dev/null 2>&1; then
    PASS=$((PASS + 1)); echo "- ✅ $desc" >> "$LOG"; echo "  ✅ $desc"
  else
    FAIL=$((FAIL + 1)); echo "- ❌ $desc" >> "$LOG"; echo "  ❌ $desc"
  fi
}

finish() {
  local total=$((PASS + FAIL))
  printf '\n## 확인 결과\n\n확인 %d개 중 %d개 통과\n' "$total" "$PASS" >> "$LOG"
  echo
  echo "확인 ${total}개 중 ${PASS}개 통과 → $LOG"
  [ "$FAIL" -eq 0 ]
}
