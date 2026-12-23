# 13. 예외 처리와 종료 코드

- 실행 시각: 2026-12-23 13:59:52 KST
- 실행 스크립트: `scripts/13_errors.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/13` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

종료 코드: 0 정상 / 1 입력 오류 / 2 명령 형식 오류 / 3 파일 오류 / 4 없는 데이터 / 5 예상 못 한 오류 / 130 Ctrl+C

```text
$ grep -n '= [0-9]' budget_app/models/errors.py
15:    OK = 0
16:    INPUT = 1        # 입력값이 잘못됨 (날짜, 금액, 카테고리 ...)
17:    USAGE = 2        # 명령 형식이 잘못됨 (argparse)
18:    FILE = 3         # 파일을 읽거나 쓸 수 없음
19:    NOT_FOUND = 4    # 없는 id, 없는 카테고리, 없는 백업
20:    UNEXPECTED = 5   # 예상하지 못한 오류 (버그)
21:    INTERRUPTED = 130  # Ctrl + C
(종료 코드 0)
```


## 정상 = 0

```text
$ python3 -m budget_app list
[안내] 저장 파일을 새로 만들었습니다: .demo/13/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
거래가 없습니다. add 명령으로 추가해 보세요: python -m budget_app add
(종료 코드 0)
```


## 입력 오류 = 1

```text
$ python3 -m budget_app summary --month 2024-13
[오류] 존재하지 않는 월입니다: 2024-13
[힌트] 월은 01~12입니다. 예: 2024-01
(종료 코드 1)
```


## 명령 형식 오류 = 2

```text
$ python3 -m budget_app list --limit abc
[오류] 명령 형식이 올바르지 않습니다: --limit: 0 이상의 정수여야 합니다: abc
[힌트] 사용법 보기: python -m budget_app list --help
(종료 코드 2)
```

```text
$ python3 -m budget_app frob
[오류] 명령 형식이 올바르지 않습니다: <명령>: 고를 수 없는 값 'frob' (고를 수 있는 값: add, list, search, summary, budget, category, update, delete, export, import, backup, recurring)
[힌트] 사용법 보기: python -m budget_app --help
(종료 코드 2)
```


## 파일 오류 = 3 (저장 폴더 자리에 파일이 있음)

```text
$ python3 -m budget_app --data-dir samples/import.csv list
[오류] transactions.jsonl 파일을 만들 수 없습니다 (File exists).
[힌트] 저장 폴더 경로에 같은 이름의 파일이 있습니다. --data-dir 경로를 확인하세요.
(종료 코드 3)
```


## 없는 데이터 = 4

```text
$ python3 -m budget_app delete --id TX-000123
[오류] 없는 데이터입니다: id=TX-000123
[힌트] list 또는 search 명령으로 id를 확인하세요.
(종료 코드 4)
```


## 손상된 줄이 있어도 나머지는 계속 읽기

```text
$ python3 -m budget_app import --from samples/import.csv
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```

```text
$ echo 'this is not json' >> .demo/13/transactions.jsonl
(종료 코드 0)
```

```text
$ echo '{"id":"TX-000099","type":"expense","date":"2024-02-30","amount":1,"category":"food"}' >> .demo/13/transactions.jsonl
(종료 코드 0)
```

```text
$ python3 -m budget_app list --limit 2
[경고] transactions.jsonl 13번째 줄이 JSON 형식이 아니어서 건너뜁니다.
[경고] transactions.jsonl 14번째 줄의 거래를 건너뜁니다: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
ID        | 날짜       | 타입    | 카테고리  |   금액 | 메모          | 태그
----------+------------+---------+-----------+--------+---------------+-----
TX-000012 | 2024-02-20 | expense | transport | 20,000 | 교통카드 충전 |
TX-000011 | 2024-02-14 | expense | etc       | 30,000 | 선물          |
(2건 표시, 최신순, 최대 2건)
(종료 코드 0)
```


## 예상 못 한 오류 = 5 (BUDGET_DEBUG=1이면 자세히)

```text
$ grep -n -A4 'except Exception' budget_app/decorators.py
51:        except Exception as exc:  # noqa: BLE001 - 마지막 안전망
52-            if os.environ.get("BUDGET_DEBUG") == "1":
53-                traceback.print_exc()
54-            print_error(f"예상하지 못한 문제가 생겼습니다 ({type(exc).__name__}).",
55-                        "BUDGET_DEBUG=1 을 앞에 붙여 다시 실행하면 자세한 내용이 보입니다.")
(종료 코드 0)
```

- ✅ 정상 0
- ✅ 입력 오류 1
- ✅ 형식 오류 2
- ✅ 파일 오류 3
- ✅ 없는 데이터 4
- ✅ 어떤 오류에도 Traceback 없음
- ✅ 손상된 줄 경고 후 계속 (12건 읽음)

## 확인 결과

확인 7개 중 7개 통과
