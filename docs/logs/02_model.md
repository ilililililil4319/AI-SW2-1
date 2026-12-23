# 02. 데이터 모델과 입력 검증

- 실행 시각: 2026-12-23 13:59:38 KST
- 실행 스크립트: `scripts/02_model.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`


## Transaction dataclass의 필드와 타입

```text
$ python3 -c "
from dataclasses import fields, is_dataclass
from budget_app.models import Transaction
print('dataclass:', is_dataclass(Transaction))
for f in fields(Transaction):
    print(f'  {f.name}: {f.type}')
"
dataclass: True
  id: str
  type: TxType
  date: str
  amount: int
  category: str
  memo: str
  tags: list[str]
(종료 코드 0)
```


## 사용하는 클래스 (2개 이상)

```text
$ grep -rn '^class ' budget_app | sed 's#:[0-9]*:# #' | sort
budget_app/app.py class AppContext:
budget_app/cli/main.py class KoreanParser(argparse.ArgumentParser):
budget_app/config.py class DataPaths:
budget_app/models/errors.py class AppError(Exception):
budget_app/models/errors.py class ExitCode(IntEnum):
budget_app/models/errors.py class NotFoundError(AppError):
budget_app/models/errors.py class StorageError(AppError):
budget_app/models/errors.py class ValidationError(AppError):
budget_app/models/transaction.py class Budget:
budget_app/models/transaction.py class MonthlySummary:
budget_app/models/transaction.py class RecurringRule:
budget_app/models/transaction.py class SearchFilter:
budget_app/models/transaction.py class Transaction:
budget_app/services/backup.py class BackupService:
budget_app/services/category.py class CategoryService:
budget_app/services/csv_io.py class CsvService:
budget_app/services/csv_io.py class ImportResult:
budget_app/services/ledger.py class LedgerService:
budget_app/services/recurring.py class RecurringService:
budget_app/services/report.py class ReportService:
budget_app/storage/budgets.py class BudgetStore:
budget_app/storage/categories.py class CategoryStore:
budget_app/storage/recurring.py class RecurringStore:
budget_app/storage/transactions.py class TransactionRepository:
(종료 코드 0)
```


## 입력 검증: 잘못된 값은 원인 + 힌트

```text
$ python3 -c "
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
"
parse_date('2024-13-40') -> [오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD). / [힌트] 예: 2024-01-15 (2024-13-40는 없는 날짜입니다. 월은 01~12, 일은 그 달의 말일까지)
parse_date('2023-02-29') -> [오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD). / [힌트] 예: 2024-01-15 (2023-02-29는 없는 날짜입니다. 월은 01~12, 일은 그 달의 말일까지)
parse_amount('-5') -> [오류] 금액은 0보다 커야 합니다. / [힌트] 수입과 지출은 타입으로 구분하므로 금액은 항상 양수로 입력합니다.
parse_amount('0') -> [오류] 금액은 0보다 커야 합니다. / [힌트] 수입과 지출은 타입으로 구분하므로 금액은 항상 양수로 입력합니다.
parse_amount('abc') -> [오류] 금액은 숫자로 입력해야 합니다: abc / [힌트] 예: 15000 (쉼표는 써도 됩니다)
parse_type('spend') -> [오류] 허용되지 않은 타입입니다: spend / [힌트] income 또는 expense 중 하나를 입력하세요.
parse_category_name('음식 비') -> [오류] 카테고리 이름이 올바르지 않습니다: 음식 비 / [힌트] 한글, 영문, 숫자, _, - 만 1~20자로 입력하세요. 예: food, 식비
parse_tx_id('12') -> [오류] 거래 id 형식이 올바르지 않습니다: 12 / [힌트] 예: TX-000012 (list 명령으로 id를 확인하세요)
정상: 2024-02-29 15000 expense ['meal', '회식']
(종료 코드 0)
```


## 단위 테스트 (검증 함수)

```text
$ python3 -m unittest tests.test_validators -v
test_amount (tests.test_validators.ValidatorTest.test_amount) ... ok
test_date_bad (tests.test_validators.ValidatorTest.test_date_bad) ... ok
test_date_ok (tests.test_validators.ValidatorTest.test_date_ok) ... ok
test_month_and_id (tests.test_validators.ValidatorTest.test_month_and_id) ... ok
test_tags_dedupe (tests.test_validators.ValidatorTest.test_tags_dedupe) ... ok
test_type (tests.test_validators.ValidatorTest.test_type) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.001s

OK
(종료 코드 0)
```

- ✅ Transaction은 dataclass
- ✅ 필수 필드 7개 (id, type, date, amount, category, memo, tags)
- ✅ 클래스 2개 이상

## 확인 결과

확인 3개 중 3개 통과
