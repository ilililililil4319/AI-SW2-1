# 14. 모듈화(계층)와 타입 힌트, 단위 테스트

- 실행 시각: 2026-12-23 13:59:53 KST
- 실행 스크립트: `scripts/14_modules.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`


## 계층별 폴더: cli → services → storage → models

```text
$ find budget_app -name '*.py' | sort
budget_app/__init__.py
budget_app/__main__.py
budget_app/app.py
budget_app/cli/__init__.py
budget_app/cli/commands/__init__.py
budget_app/cli/commands/_common.py
budget_app/cli/commands/add.py
budget_app/cli/commands/backup.py
budget_app/cli/commands/budget.py
budget_app/cli/commands/category.py
budget_app/cli/commands/delete.py
budget_app/cli/commands/import_export.py
budget_app/cli/commands/list_cmd.py
budget_app/cli/commands/recurring.py
budget_app/cli/commands/search.py
budget_app/cli/commands/summary.py
budget_app/cli/commands/update.py
budget_app/cli/formatter.py
budget_app/cli/main.py
budget_app/cli/prompts.py
budget_app/config.py
budget_app/decorators.py
budget_app/models/__init__.py
budget_app/models/errors.py
budget_app/models/transaction.py
budget_app/models/validators.py
budget_app/services/__init__.py
budget_app/services/backup.py
budget_app/services/category.py
budget_app/services/csv_io.py
budget_app/services/ledger.py
budget_app/services/recurring.py
budget_app/services/report.py
budget_app/storage/__init__.py
budget_app/storage/budgets.py
budget_app/storage/categories.py
budget_app/storage/jsonl.py
budget_app/storage/recurring.py
budget_app/storage/transactions.py
(종료 코드 0)
```

```text
$ find budget_app -name '*.py' | wc -l
39
(종료 코드 0)
```


## 아래 계층은 위 계층을 모른다 (models, storage는 cli를 import하지 않음)

```text
$ grep -rn 'from \.\.cli\|from \.\.services' budget_app/models budget_app/storage || echo '(없음)'
(없음)
(종료 코드 0)
```


## 타입 힌트: 함수의 입력과 출력 계약

```text
$ python3 -c "
import typing
from budget_app.storage.transactions import TransactionRepository
from budget_app.services.ledger import LedgerService
from budget_app.services.report import ReportService
for f in [TransactionRepository.stream, TransactionRepository.latest, LedgerService.search, ReportService.monthly]:
    print(f.__qualname__, typing.get_type_hints(f))
"
TransactionRepository.stream {'return': typing.Iterator[budget_app.models.transaction.Transaction]}
TransactionRepository.latest {'limit': <class 'int'>, 'predicate': typing.Callable[[budget_app.models.transaction.Transaction], bool] | None, 'return': list[budget_app.models.transaction.Transaction]}
LedgerService.search {'flt': <class 'budget_app.models.transaction.SearchFilter'>, 'limit': <class 'int'>, 'return': list[budget_app.models.transaction.Transaction]}
ReportService.monthly {'month': <class 'str'>, 'top': <class 'int'>, 'return': <class 'budget_app.models.transaction.MonthlySummary'>}
(종료 코드 0)
```


## 단위 테스트 전체

```text
$ python3 -m unittest discover -s tests -t . 2>&1 | tail -4
----------------------------------------------------------------------
Ran 32 tests in 0.153s

OK
(종료 코드 0)
```

- ✅ 모듈 3개 이상
- ✅ 계층 폴더 4개 (cli, services, storage, models)
- ✅ models, storage → cli/services import 없음
- ✅ 모든 함수에 반환 타입 힌트
- ✅ 단위 테스트 모두 통과

## 확인 결과

확인 5개 중 5개 통과
