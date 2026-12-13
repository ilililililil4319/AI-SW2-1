#!/usr/bin/env bash
# 01. 실행 방법과 --help (기능 요구사항 1)
source "$(dirname "$0")/lib.sh"
start_log 01_run_help "01. 실행 방법과 --help"
use_data .demo/01
section "전체 도움말"
run "$APP --help"
section "명령마다 --help"
for c in add list search summary "budget set" "category remove" update delete export import; do
  run "$APP $c --help"
done
section "확인"
for c in add list search summary budget "budget set" "budget list" category "category add" "category list" "category remove" update delete export import backup recurring; do
  check "$c --help → 사용법 출력, 종료 코드 0" "$APP $c --help | grep -q 사용법"
done
check "옵션은 리눅스 표준 -- 형식 (--limit, --month, --from, --to)" "$APP search --help | grep -q -- '--from' && $APP list --help | grep -q -- '--limit'"
check "명령 없이 실행하면 도움말 + 0이 아닌 종료 코드" "! $APP"
check "--version" "$APP --version | grep -q 'budget_app 1.0.0'"
finish
