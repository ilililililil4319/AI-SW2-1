#!/usr/bin/env bash
# 15. 보너스: 백업, 반복 내역, 표 정렬, 저장 원자성
source "$(dirname "$0")/lib.sh"
start_log 15_bonus "15. 보너스 과제 4개"
use_data .demo/15
run "$APP import --from samples/import.csv"
section "보너스 1. 백업 (타임스탬프 파일) + 복구"
run "$APP backup create"
run "$APP backup list"
run "$APP delete --id TX-000001"
run "$APP backup restore --name \$(ls .demo/15/backups | head -1)"
run "$APP search --from 2024-01-02 --to 2024-01-02"
run "$APP backup list"
section "보너스 2. 반복 내역 (월급, 월세)"
run "$APP recurring add --day 25 --type income --category salary --amount 3000000 --memo 월급"
run "$APP recurring add --day 31 --type expense --category rent --amount 150000 --memo 월세 --tags 고정비"
run "$APP recurring apply --month 2024-03"
run "$APP recurring apply --month 2024-03"
run "$APP recurring apply --month 2024-04"
run "$APP recurring list"
section "보너스 3. 표 정렬 (한글 2칸 계산, 외부 라이브러리 없음)"
run "$APP list --limit 5"
run "grep -n -A3 'def display_width' budget_app/cli/formatter.py"
section "보너스 4. 저장 원자성 (임시 파일 → os.replace)"
run "python3 -m unittest tests.test_storage.RepositoryTest.test_atomic_rewrite_failure_keeps_original tests.test_storage.RepositoryTest.test_replace_uses_os_replace -v 2>&1 | tail -6"
check "백업 파일 이름에 타임스탬프" "ls .demo/15/backups | grep -qE '^backup-[0-9]{8}-[0-9]{6}'"
check "복구 전 자동 안전 백업" "ls .demo/15/backups | grep -q before-restore"
check "복구 후 TX-000001 다시 있음" "grep -q TX-000001 .demo/15/transactions.jsonl"
check "2월 말일 처리: 31일 규칙 → 2024-04-30" "grep -q '2024-04-30' .demo/15/transactions.jsonl"
check "같은 달 두 번 적용해도 한 번만 (2024-03 월급 1건)" "[ \$(grep -c '\"date\":\"2024-03-25\"' .demo/15/transactions.jsonl) -eq 1 ]"
check "표의 | 위치가 모든 줄에서 같음" "$APP list --limit 5 | python3 -c '
import sys, unicodedata
w = lambda s: sum(2 if unicodedata.east_asian_width(c) in \"WF\" else 1 for c in s)
pos = {tuple(w(l[:i]) for i, c in enumerate(l) if c == \"|\") for l in sys.stdin if \"|\" in l}
assert len(pos) == 1, pos'"
finish
