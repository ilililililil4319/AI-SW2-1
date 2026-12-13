#!/usr/bin/env bash
# 16. 대량 데이터 성능 (1천, 1만, 10만 건)
source "$(dirname "$0")/lib.sh"
start_log 16_scale "16. 대량 데이터 성능 (1천 / 1만 / 10만 건)"
note "같은 시드(42)로 만든 가짜 거래. 시간은 3번 재서 가장 빠른 값(list, search, summary). 메모리는 tracemalloc 최고치."
run "python3 scripts/bench_scale.py 1000 10000 100000"
section "실제 CLI로 10만 건 다루기"
export BUDGET_DATA_DIR=.demo/scale/100000
run "time $APP list --limit 3"
run "time $APP summary --month 2024-03 --top 3"
check "10만 건 list 3초 안" "timeout 3 $APP list --limit 1"
check "10만 건 summary 3초 안" "timeout 3 $APP summary --month 2024-03"
rm -rf .demo/scale
finish
