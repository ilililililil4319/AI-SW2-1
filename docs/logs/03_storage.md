# 03. 저장 정책 (JSONL 파일 3개 + 처음 실행)

- 실행 시각: 2026-12-23 13:59:39 KST
- 실행 스크립트: `scripts/03_storage.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/03` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)


## 처음 실행: 저장 파일이 없을 때

```text
$ ls .demo/03 2>&1 || true
ls: cannot access '.demo/03': No such file or directory
(종료 코드 0)
```

```text
$ python3 -m budget_app category list
[안내] 저장 파일을 새로 만들었습니다: .demo/03/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
- food
- transport
- rent
- salary
- etc
(종료 코드 0)
```

```text
$ ls -l .demo/03 | awk '{print $1, $5, $NF}'
total  8
-rw-r--r-- 42 app.log
-rw-r--r-- 0 budgets.jsonl
-rw------- 86 categories.jsonl
-rw-r--r-- 0 transactions.jsonl
(종료 코드 0)
```

```text
$ cat .demo/03/categories.jsonl
{"name":"food"}
{"name":"transport"}
{"name":"rent"}
{"name":"salary"}
{"name":"etc"}
(종료 코드 0)
```


## 두 번째 실행: 안내 문구가 다시 나오지 않음

```text
$ python3 -m budget_app category list
- food
- transport
- rent
- salary
- etc
(종료 코드 0)
```


## --data-dir 옵션으로 저장 폴더 바꾸기

```text
$ python3 -m budget_app --data-dir .demo/03-other category list
[안내] 저장 파일을 새로 만들었습니다: .demo/03-other/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
- food
- transport
- rent
- salary
- etc
(종료 코드 0)
```

```text
$ python3 -m budget_app list --data-dir .demo/03-other
거래가 없습니다. add 명령으로 추가해 보세요: python -m budget_app add
(종료 코드 0)
```

```text
$ ls .demo/03-other
app.log
budgets.jsonl
categories.jsonl
transactions.jsonl
(종료 코드 0)
```


## 저장 형식: 한 줄 = JSON 하나 (JSONL)

```text
$ printf '2024-01-15\nexpense\nfood\n15000\n점심\nmeal\n' | python3 -m budget_app add
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리(food, transport, rent, salary, etc): food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000001
(종료 코드 0)
```

```text
$ cat .demo/03/transactions.jsonl
{"id":"TX-000001","type":"expense","date":"2024-01-15","amount":15000,"category":"food","memo":"점심","tags":["meal"]}
(종료 코드 0)
```

```text
$ python3 -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500,000원
(종료 코드 0)
```

```text
$ cat .demo/03/budgets.jsonl
{"month":"2024-01","amount":500000}
(종료 코드 0)
```

- ✅ 파일 3개 생성 (transactions, categories, budgets)
- ✅ 기본 카테고리 5개 자동 생성 (안 A)
- ✅ 두 번째 실행에는 안내 없음
- ✅ --data-dir 폴더에도 파일 3개
- ✅ 모든 줄이 JSON으로 읽힘

## 확인 결과

확인 5개 중 5개 통과
