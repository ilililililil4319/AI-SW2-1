# 05. list (최신순, --limit, 스트리밍)

- 실행 시각: 2026-12-23 13:59:41 KST
- 실행 스크립트: `scripts/05_list.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/05` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/05/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 최신순 3건

```text
$ python3 -m budget_app list --limit 3
ID        | 날짜       | 타입    | 카테고리  |    금액 | 메모          | 태그
----------+------------+---------+-----------+---------+---------------+-------
TX-000012 | 2024-02-20 | expense | transport |  20,000 | 교통카드 충전 |
TX-000011 | 2024-02-14 | expense | etc       |  30,000 | 선물          |
TX-000010 | 2024-02-05 | expense | rent      | 150,000 | 월세          | 고정비
(3건 표시, 최신순, 최대 3건)
(종료 코드 0)
```


## 기본값 (10건)

```text
$ python3 -m budget_app list
ID        | 날짜       | 타입    | 카테고리  |      금액 | 메모          | 태그
----------+------------+---------+-----------+-----------+---------------+----------
TX-000012 | 2024-02-20 | expense | transport |    20,000 | 교통카드 충전 |
TX-000011 | 2024-02-14 | expense | etc       |    30,000 | 선물          |
TX-000010 | 2024-02-05 | expense | rent      |   150,000 | 월세          | 고정비
TX-000009 | 2024-02-05 | income  | salary    | 3,000,000 | 2월 월급      |
TX-000008 | 2024-02-03 | expense | food      |    11,000 | 점심          | meal
TX-000007 | 2024-01-27 | expense | food      |     9,000 | 카페          | coffee
TX-000006 | 2024-01-20 | expense | etc       |    15,000 | 책 구입       | 책,공부
TX-000005 | 2024-01-12 | expense | food      |    18,000 | 팀 점심       | meal,회식
TX-000004 | 2024-01-08 | expense | food      |    12,000 | 김밥과 라면   | meal
TX-000003 | 2024-01-05 | expense | rent      |   150,000 | 월세          | 고정비
(10건 표시, 최신순, 최대 10건)
(종료 코드 0)
```


## 전부 (--limit 0)

```text
$ python3 -m budget_app list --limit 0
ID        | 날짜       | 타입    | 카테고리  |      금액 | 메모          | 태그
----------+------------+---------+-----------+-----------+---------------+----------
TX-000012 | 2024-02-20 | expense | transport |    20,000 | 교통카드 충전 |
TX-000011 | 2024-02-14 | expense | etc       |    30,000 | 선물          |
TX-000010 | 2024-02-05 | expense | rent      |   150,000 | 월세          | 고정비
TX-000009 | 2024-02-05 | income  | salary    | 3,000,000 | 2월 월급      |
TX-000008 | 2024-02-03 | expense | food      |    11,000 | 점심          | meal
TX-000007 | 2024-01-27 | expense | food      |     9,000 | 카페          | coffee
TX-000006 | 2024-01-20 | expense | etc       |    15,000 | 책 구입       | 책,공부
TX-000005 | 2024-01-12 | expense | food      |    18,000 | 팀 점심       | meal,회식
TX-000004 | 2024-01-08 | expense | food      |    12,000 | 김밥과 라면   | meal
TX-000003 | 2024-01-05 | expense | rent      |   150,000 | 월세          | 고정비
TX-000002 | 2024-01-05 | income  | salary    | 3,000,000 | 1월 월급      |
TX-000001 | 2024-01-02 | expense | transport |    20,000 | 교통카드 충전 |
(12건 표시, 최신순)
(종료 코드 0)
```


## 스트리밍: 파일을 한 줄씩 읽는 제너레이터

```text
$ grep -n -A3 'def stream' budget_app/storage/transactions.py
29:    def stream(self) -> Iterator[Transaction]:
30-        """파일의 거래를 한 건씩 내보낸다. 검증에 실패한 줄은 경고 후 건너뛴다."""
31-        for line_no, record in jsonl.iter_numbered(self.path):
32-            try:
(종료 코드 0)
```

```text
$ grep -n -B1 -A3 'def latest' budget_app/storage/transactions.py
41-
42:    def latest(self, limit: int, predicate: Predicate | None = None) -> list[Transaction]:
43-        """최신순 limit건. 메모리에는 limit건만 남는다. limit <= 0 이면 전부."""
44-        source = self.filtered(predicate)
45-        if limit <= 0:
(종료 코드 0)
```

```text
$ python3 -c "
import inspect
from budget_app.storage import TransactionRepository
from budget_app.storage import jsonl
print('iter_numbered 제너레이터 함수?', inspect.isgeneratorfunction(jsonl.iter_numbered))
print('stream 제너레이터 함수?', inspect.isgeneratorfunction(TransactionRepository.stream))
repo = TransactionRepository(__import__('pathlib').Path('.demo/05/transactions.jsonl'))
g = repo.stream()
print('stream() 결과:', type(g).__name__)
print('첫 번째 next():', next(g).id, '/ 두 번째 next():', next(g).id)
"
iter_numbered 제너레이터 함수? True
stream 제너레이터 함수? True
stream() 결과: generator
첫 번째 next(): TX-000001 / 두 번째 next(): TX-000002
(종료 코드 0)
```

- ✅ 최신이 맨 위 (2024-02-20)
- ✅ --limit 3 → 3건
- ✅ 기본 10건
- ✅ stream은 제너레이터
- ✅ 최신 N건은 heapq.nlargest (N건만 기억)

## 확인 결과

확인 5개 중 5개 통과
