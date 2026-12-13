#!/usr/bin/env bash
# 12. 데코레이터: 예외 처리, 실행 로그, 시간 측정 (공통 요구사항 1)
source "$(dirname "$0")/lib.sh"
start_log 12_decorator "12. 데코레이터 (예외 처리 / 실행 로그 / 시간 측정)"
use_data .demo/12
section "데코레이터 3개 정의"
run "grep -n '^def ' budget_app/decorators.py"
section "실제 적용: 명령 함수 위에 @log_call, @timed / 전체 실행에 @handle_errors"
run "grep -n -B2 '^def run' budget_app/cli/commands/list_cmd.py"
run "grep -n -B1 '^def run' budget_app/cli/main.py"
run "grep -rc '@log_call' budget_app/cli/commands | grep -v ':0'"
section "@log_call: 실행할 때마다 app.log에 한 줄 (시각, 명령, 종료 코드, 걸린 시간)"
run "$APP import --from samples/import.csv"
run "$APP list --limit 2"
try "$APP delete --id TX-000999"
run "cut -f2- .demo/12/app.log"
section "@timed: BUDGET_TIMING=1이면 걸린 시간 표시"
run "BUDGET_TIMING=1 $APP summary --month 2024-01 --top 1"
section "@handle_errors: 예외 → [오류] + [힌트] + 종료 코드 (스택트레이스 없음)"
try "$APP summary --month 2024-13"
section "데코레이터를 벗긴 원래 함수 (__wrapped__)"
run "python3 -c \"
from budget_app.cli.commands import list_cmd
f = list_cmd.run
print('바깥:', f.__name__, '/ 한 겹 안:', f.__wrapped__.__name__, '/ 두 겹 안:', f.__wrapped__.__wrapped__.__qualname__)
\""
check "app.log에 3줄 (import, list, delete)" "[ \$(wc -l < .demo/12/app.log) -ge 3 ]"
check "실패한 delete는 종료 코드 4로 기록" "grep -P '\\tdelete\\t4\\t' .demo/12/app.log"
check "BUDGET_TIMING=1 → [시간] 출력" "BUDGET_TIMING=1 $APP list 2>&1 | grep -q '\\[시간\\] list_cmd.run'"
check "모든 명령 파일에 데코레이터 적용 (11개)" "[ \$(grep -rl '@log_call' budget_app/cli/commands | wc -l) -eq 11 ]"
finish
