#!/usr/bin/env bash
# 03. 저장 정책: 파일 3개, 처음 실행, --data-dir (기능 요구사항 3)
source "$(dirname "$0")/lib.sh"
start_log 03_storage "03. 저장 정책 (JSONL 파일 3개 + 처음 실행)"
use_data .demo/03
section "처음 실행: 저장 파일이 없을 때"
run "ls .demo/03 2>&1 || true"
run "$APP category list"
run "ls -l .demo/03 | awk '{print \$1, \$5, \$NF}'"
run "cat .demo/03/categories.jsonl"
section "두 번째 실행: 안내 문구가 다시 나오지 않음"
run "$APP category list"
section "--data-dir 옵션으로 저장 폴더 바꾸기"
run "$APP --data-dir .demo/03-other category list"
run "$APP list --data-dir .demo/03-other"
run "ls .demo/03-other"
section "저장 형식: 한 줄 = JSON 하나 (JSONL)"
run "printf '2024-01-15\nexpense\nfood\n15000\n점심\nmeal\n' | $APP add"
run "cat .demo/03/transactions.jsonl"
run "$APP budget set --month 2024-01 --amount 500000"
run "cat .demo/03/budgets.jsonl"
check "파일 3개 생성 (transactions, categories, budgets)" "test -f .demo/03/transactions.jsonl && test -f .demo/03/categories.jsonl && test -f .demo/03/budgets.jsonl"
check "기본 카테고리 5개 자동 생성 (안 A)" "[ \$(wc -l < .demo/03/categories.jsonl) -eq 5 ]"
check "두 번째 실행에는 안내 없음" "! $APP category list | grep -q 안내"
check "--data-dir 폴더에도 파일 3개" "test -f .demo/03-other/budgets.jsonl"
check "모든 줄이 JSON으로 읽힘" "python3 -c 'import json,sys; [json.loads(l) for f in [\".demo/03/transactions.jsonl\",\".demo/03/budgets.jsonl\"] for l in open(f, encoding=\"utf-8\")]'"
rm -rf .demo/03-other
finish
