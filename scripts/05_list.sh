#!/usr/bin/env bash
# 05. list: 최신순, --limit, 제너레이터 스트리밍 (기능 요구사항 5)
source "$(dirname "$0")/lib.sh"
start_log 05_list "05. list (최신순, --limit, 스트리밍)"
use_data .demo/05
run "$APP import --from samples/import.csv"
section "최신순 3건"
run "$APP list --limit 3"
section "기본값 (10건)"
run "$APP list"
section "전부 (--limit 0)"
run "$APP list --limit 0"
section "스트리밍: 파일을 한 줄씩 읽는 제너레이터"
run "grep -n -A3 'def stream' budget_app/storage/transactions.py"
run "grep -n -B1 -A3 'def latest' budget_app/storage/transactions.py"
run "python3 -c \"
import inspect
from budget_app.storage import TransactionRepository
from budget_app.storage import jsonl
print('iter_numbered 제너레이터 함수?', inspect.isgeneratorfunction(jsonl.iter_numbered))
print('stream 제너레이터 함수?', inspect.isgeneratorfunction(TransactionRepository.stream))
repo = TransactionRepository(__import__('pathlib').Path('.demo/05/transactions.jsonl'))
g = repo.stream()
print('stream() 결과:', type(g).__name__)
print('첫 번째 next():', next(g).id, '/ 두 번째 next():', next(g).id)
\""
check "최신이 맨 위 (2024-02-20)" "$APP list --limit 1 | grep -q 2024-02-20"
check "--limit 3 → 3건" "$APP list --limit 3 | grep -c '^TX-' | grep -qx 3"
check "기본 10건" "$APP list | grep -c '^TX-' | grep -qx 10"
check "stream은 제너레이터" "python3 -c 'import inspect; from budget_app.storage import TransactionRepository as R; assert inspect.isgeneratorfunction(R.stream)'"
check "최신 N건은 heapq.nlargest (N건만 기억)" "grep -q 'heapq.nlargest' budget_app/storage/transactions.py"
finish
