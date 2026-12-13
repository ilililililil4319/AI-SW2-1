#!/usr/bin/env bash
# 07. search (기능 요구사항 7)
source "$(dirname "$0")/lib.sh"
start_log 07_search "07. search (기간, 카테고리, 타입, 키워드, 태그)"
use_data .demo/07
run "$APP import --from samples/import.csv"
section "기간 + 카테고리"
run "$APP search --from 2024-01-01 --to 2024-01-31 --category food"
section "타입 + 메모 키워드"
run "$APP search --type income -q 월급"
section "태그"
run "$APP search --tag meal"
section "조건 여러 개 (AND)"
run "$APP search --from 2024-02-01 --type expense --tag 고정"
section "결과 없음, 잘못된 조건"
run "$APP search -q 여행"
try "$APP search --from 2024-02-01 --to 2024-01-01"
try "$APP search --type spend"
check "기간+food → 3건" "$APP search --from 2024-01-01 --to 2024-01-31 --category food | grep -q '(3건 찾음'"
check "월급 → 2건, 최신(2월)이 위" "$APP search -q 월급 | grep '^TX-' | head -1 | grep -q 2024-02-05"
check "태그 meal → 3건" "$APP search --tag meal | grep -q '(3건 찾음'"
check "검색도 제너레이터 (repo.latest + 조건 함수)" "grep -q 'self.repo.latest(limit, flt.matches)' budget_app/services/ledger.py"
finish
