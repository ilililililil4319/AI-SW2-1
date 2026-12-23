# 12. 데코레이터 (예외 처리 / 실행 로그 / 시간 측정)

- 실행 시각: 2026-12-23 13:59:51 KST
- 실행 스크립트: `scripts/12_decorator.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/12` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)


## 데코레이터 3개 정의

```text
$ grep -n '^def ' budget_app/decorators.py
28:def print_error(message: str, hint: str = "") -> None:
34:def handle_errors(func: Callable[P, int]) -> Callable[P, int]:
61:def timed(func: Callable[P, R]) -> Callable[P, R]:
80:def log_call(command: str, log_path: Callable[..., Path]) -> Callable[[Callable[P, int]], Callable[P, int]]:
(종료 코드 0)
```


## 실제 적용: 명령 함수 위에 @log_call, @timed / 전체 실행에 @handle_errors

```text
$ grep -n -B2 '^def run' budget_app/cli/commands/list_cmd.py
23-@log_call("list", log_path)
24-@timed
25:def run(ctx: AppContext, args: argparse.Namespace) -> int:
(종료 코드 0)
```

```text
$ grep -n -B1 '^def run' budget_app/cli/main.py
76-@handle_errors
77:def run(argv: Sequence[str] | None = None) -> int:
(종료 코드 0)
```

```text
$ grep -rc '@log_call' budget_app/cli/commands | grep -v ':0'
budget_app/cli/commands/summary.py:1
budget_app/cli/commands/import_export.py:2
budget_app/cli/commands/recurring.py:4
budget_app/cli/commands/delete.py:1
budget_app/cli/commands/backup.py:3
budget_app/cli/commands/category.py:3
budget_app/cli/commands/update.py:1
budget_app/cli/commands/budget.py:2
budget_app/cli/commands/add.py:1
budget_app/cli/commands/search.py:1
budget_app/cli/commands/list_cmd.py:1
(종료 코드 0)
```


## @log_call: 실행할 때마다 app.log에 한 줄 (시각, 명령, 종료 코드, 걸린 시간)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/12/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```

```text
$ python3 -m budget_app list --limit 2
ID        | 날짜       | 타입    | 카테고리  |   금액 | 메모          | 태그
----------+------------+---------+-----------+--------+---------------+-----
TX-000012 | 2024-02-20 | expense | transport | 20,000 | 교통카드 충전 |
TX-000011 | 2024-02-14 | expense | etc       | 30,000 | 선물          |
(2건 표시, 최신순, 최대 2건)
(종료 코드 0)
```

```text
$ python3 -m budget_app delete --id TX-000999
[오류] 없는 데이터입니다: id=TX-000999
[힌트] list 또는 search 명령으로 id를 확인하세요.
(종료 코드 4)
```

```text
$ cut -f2- .demo/12/app.log
import	0	7.0ms
list	0	0.4ms
delete	4	0.2ms
(종료 코드 0)
```


## @timed: BUDGET_TIMING=1이면 걸린 시간 표시

```text
$ BUDGET_TIMING=1 python3 -m budget_app summary --month 2024-01 --top 1
[시간] summary.run: 0.3 ms
[2024-01 요약] 거래 7건
총 수입: 3,000,000원
총 지출: 224,000원
잔액: 2,776,000원
예산: 설정 안 됨 (budget set --month YYYY-MM --amount 금액)

지출 TOP 1
1) rent  150,000원  (67.0%)
(종료 코드 0)
```


## @handle_errors: 예외 → [오류] + [힌트] + 종료 코드 (스택트레이스 없음)

```text
$ python3 -m budget_app summary --month 2024-13
[오류] 존재하지 않는 월입니다: 2024-13
[힌트] 월은 01~12입니다. 예: 2024-01
(종료 코드 1)
```


## 데코레이터를 벗긴 원래 함수 (__wrapped__)

```text
$ python3 -c "
from budget_app.cli.commands import list_cmd
f = list_cmd.run
print('바깥:', f.__name__, '/ 한 겹 안:', f.__wrapped__.__name__, '/ 두 겹 안:', f.__wrapped__.__wrapped__.__qualname__)
"
바깥: run / 한 겹 안: run / 두 겹 안: run
(종료 코드 0)
```

- ✅ app.log에 3줄 (import, list, delete)
- ✅ 실패한 delete는 종료 코드 4로 기록
- ✅ BUDGET_TIMING=1 → [시간] 출력
- ✅ 모든 명령 파일에 데코레이터 적용 (11개)

## 확인 결과

확인 4개 중 4개 통과
