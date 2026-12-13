#!/usr/bin/env bash
# 08. summary 월별 요약 (기능 요구사항 8)
source "$(dirname "$0")/lib.sh"
start_log 08_summary "08. summary (월별 요약)"
use_data .demo/08
run "$APP import --from samples/import.csv"
section "2024-01 요약, TOP 3"
run "$APP summary --month 2024-01 --top 3"
section "TOP 5 (지출 카테고리가 4개뿐이면 4개만)"
run "$APP summary --month 2024-01 --top 5"
section "데이터가 없는 달"
run "$APP summary --month 2024-07"
section "잘못된 월"
try "$APP summary --month 2024-13"
try "$APP summary"
check "총 수입 3,000,000원" "$APP summary --month 2024-01 | grep -q '총 수입: 3,000,000원'"
check "총 지출 224,000원" "$APP summary --month 2024-01 | grep -q '총 지출: 224,000원'"
check "잔액 = 수입 - 지출 (2,776,000원)" "$APP summary --month 2024-01 | grep -q '잔액: 2,776,000원'"
check "TOP 1은 rent" "$APP summary --month 2024-01 | grep -q '1) rent'"
check "데이터 없음 문구" "$APP summary --month 2024-07 | grep -q '데이터 없음'"
finish
