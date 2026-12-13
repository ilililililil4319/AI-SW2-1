#!/usr/bin/env bash
# 14. 모듈화와 타입 힌트 (공통 요구사항 3 + 과제 목표)
source "$(dirname "$0")/lib.sh"
start_log 14_modules "14. 모듈화(계층)와 타입 힌트, 단위 테스트"
section "계층별 폴더: cli → services → storage → models"
run "find budget_app -name '*.py' | sort"
run "find budget_app -name '*.py' | wc -l"
section "아래 계층은 위 계층을 모른다 (models, storage는 cli를 import하지 않음)"
run "grep -rn 'from \\.\\.cli\\|from \\.\\.services' budget_app/models budget_app/storage || echo '(없음)'"
section "타입 힌트: 함수의 입력과 출력 계약"
run "python3 -c \"
import typing
from budget_app.storage.transactions import TransactionRepository
from budget_app.services.ledger import LedgerService
from budget_app.services.report import ReportService
for f in [TransactionRepository.stream, TransactionRepository.latest, LedgerService.search, ReportService.monthly]:
    print(f.__qualname__, typing.get_type_hints(f))
\""
section "단위 테스트 전체"
run "python3 -m unittest discover -s tests -t . 2>&1 | tail -4"
check "모듈 3개 이상" "[ \$(find budget_app -name '*.py' | wc -l) -ge 3 ]"
check "계층 폴더 4개 (cli, services, storage, models)" "test -d budget_app/cli && test -d budget_app/services && test -d budget_app/storage && test -d budget_app/models"
check "models, storage → cli/services import 없음" "! grep -rq 'from \\.\\.cli\\|from \\.\\.services' budget_app/models budget_app/storage"
check "모든 함수에 반환 타입 힌트" "python3 - <<'PY'
import ast, pathlib
miss = []
for p in pathlib.Path('budget_app').rglob('*.py'):
    for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.returns is None:
            miss.append(f'{p}:{n.name}')
assert not miss, miss
PY"
check "단위 테스트 모두 통과" "python3 -m unittest discover -s tests -t ."
finish
