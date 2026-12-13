#!/usr/bin/env bash
# 02. 데이터 모델과 입력 검증 (기능 요구사항 2)
source "$(dirname "$0")/lib.sh"
start_log 02_model "02. 데이터 모델과 입력 검증"
section "Transaction dataclass의 필드와 타입"
run "python3 -c \"
from dataclasses import fields, is_dataclass
from budget_app.models import Transaction
print('dataclass:', is_dataclass(Transaction))
for f in fields(Transaction):
    print(f'  {f.name}: {f.type}')
\""
section "사용하는 클래스 (2개 이상)"
run "grep -rn '^class ' budget_app | sed 's#:[0-9]*:# #' | sort"
section "입력 검증: 잘못된 값은 원인 + 힌트"
run "python3 -c \"
from budget_app.models import validators as v, ValidationError
cases = [(v.parse_date, '2024-13-40'), (v.parse_date, '2023-02-29'), (v.parse_amount, '-5'),
         (v.parse_amount, '0'), (v.parse_amount, 'abc'), (v.parse_type, 'spend'),
         (v.parse_category_name, '음식 비'), (v.parse_tx_id, '12')]
for fn, raw in cases:
    try:
        fn(raw)
    except ValidationError as e:
        print(f'{fn.__name__}({raw!r}) -> [오류] {e.message} / [힌트] {e.hint}')
print('정상:', v.parse_date('2024-02-29'), v.parse_amount('15,000'), v.parse_type('Expense'), v.parse_tags('meal, 회식 ,meal'))
\""
section "단위 테스트 (검증 함수)"
run "python3 -m unittest tests.test_validators -v"
check "Transaction은 dataclass" "python3 -c 'from dataclasses import is_dataclass; from budget_app.models import Transaction; assert is_dataclass(Transaction)'"
check "필수 필드 7개 (id, type, date, amount, category, memo, tags)" "python3 -c 'from dataclasses import fields; from budget_app.models import Transaction; assert [f.name for f in fields(Transaction)] == [\"id\",\"type\",\"date\",\"amount\",\"category\",\"memo\",\"tags\"]'"
check "클래스 2개 이상" "[ \$(grep -rh '^class ' budget_app | wc -l) -ge 2 ]"
finish
