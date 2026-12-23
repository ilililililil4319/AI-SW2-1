# 11. import / export (CSV)

- 실행 시각: 2026-12-23 13:59:49 KST
- 실행 스크립트: `scripts/11_import_export.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/11` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)


## 가져올 CSV (스키마: date,type,category,amount,memo,tags)

```text
$ cat samples/import.csv
date,type,category,amount,memo,tags
2024-01-02,expense,transport,20000,교통카드 충전,
2024-01-05,income,salary,3000000,1월 월급,
2024-01-05,expense,rent,150000,월세,고정비
2024-01-08,expense,food,12000,김밥과 라면,meal
2024-01-12,expense,food,18000,팀 점심,"meal,회식"
2024-01-20,expense,etc,15000,책 구입,"책,공부"
2024-01-27,expense,food,9000,카페,coffee
2024-02-03,expense,food,11000,점심,meal
2024-02-05,income,salary,3000000,2월 월급,
2024-02-05,expense,rent,150000,월세,고정비
2024-02-14,expense,etc,30000,선물,
2024-02-20,expense,transport,20000,교통카드 충전,
(종료 코드 0)
```


## import

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/11/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 잘못된 줄이 섞인 CSV: 올바른 줄만 가져오고 이유 표시

```text
$ cat samples/import_bad.csv
date,type,category,amount,memo,tags
2024-03-01,expense,food,8000,정상 줄,meal
2024-13-01,expense,food,8000,없는 월,
2024-03-02,spend,food,8000,잘못된 타입,
2024-03-03,expense,pet,8000,등록 안 된 카테고리,
2024-03-04,expense,food,-500,음수 금액,
2024-03-05,income,salary,abc,숫자 아님,
2024-03-06,income,salary,50000,정상 줄 2,용돈
(종료 코드 0)
```

```text
$ python3 -m budget_app import --from samples/import_bad.csv --dry-run
[검사만 함, 저장 안 함] imported=2, skipped=5
  새 id: TX-000013 ~ TX-000014
  - 3번째 줄 건너뜀: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
  - 4번째 줄 건너뜀: 허용되지 않은 타입입니다: spend
  - 5번째 줄 건너뜀: 등록되지 않은 카테고리 'pet'
  - 6번째 줄 건너뜀: 금액은 0보다 커야 합니다.
  - 7번째 줄 건너뜀: 금액은 숫자로 입력해야 합니다: abc
(종료 코드 0)
```

```text
$ python3 -m budget_app import --from samples/import_bad.csv
[완료] imported=2, skipped=5
  새 id: TX-000013 ~ TX-000014
  - 3번째 줄 건너뜀: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
  - 4번째 줄 건너뜀: 허용되지 않은 타입입니다: spend
  - 5번째 줄 건너뜀: 등록되지 않은 카테고리 'pet'
  - 6번째 줄 건너뜀: 금액은 0보다 커야 합니다.
  - 7번째 줄 건너뜀: 금액은 숫자로 입력해야 합니다: abc
(종료 코드 0)
```


## export --month

```text
$ python3 -m budget_app export --out .demo/export-2024-01.csv --month 2024-01
[완료] .demo/export-2024-01.csv (7 records)
(종료 코드 0)
```

```text
$ cat .demo/export-2024-01.csv
date,type,category,amount,memo,tags
2024-01-02,expense,transport,20000,교통카드 충전,
2024-01-05,income,salary,3000000,1월 월급,
2024-01-05,expense,rent,150000,월세,고정비
2024-01-08,expense,food,12000,김밥과 라면,meal
2024-01-12,expense,food,18000,팀 점심,"meal,회식"
2024-01-20,expense,etc,15000,책 구입,"책,공부"
2024-01-27,expense,food,9000,카페,coffee
(종료 코드 0)
```


## export --from/--to

```text
$ python3 -m budget_app export --out .demo/export-feb.csv --from 2024-02-01 --to 2024-02-29
[완료] .demo/export-feb.csv (5 records)
(종료 코드 0)
```


## export 실패: 기간 없음, 이미 있는 파일

```text
$ python3 -m budget_app export --out .demo/x.csv
[오류] 내보낼 기간 조건이 없습니다.
[힌트] --month 2024-01 또는 --from 2024-01-01 --to 2024-01-31 중 하나를 넣으세요.
(종료 코드 1)
```

```text
$ python3 -m budget_app export --out .demo/export-2024-01.csv --month 2024-01
[오류] 이미 있는 파일입니다: .demo/export-2024-01.csv
[힌트] 다른 이름을 쓰거나, 덮어쓰려면 --force를 붙이세요.
(종료 코드 1)
```

```text
$ python3 -m budget_app export --out .demo/export-2024-01.csv --month 2024-01 --force
[완료] .demo/export-2024-01.csv (7 records)
(종료 코드 0)
```


## import 실패: 없는 파일, 헤더가 틀린 파일

```text
$ python3 -m budget_app import --from samples/none.csv
[오류] 가져올 파일이 없습니다: samples/none.csv
[힌트] 경로를 확인하세요. 예: import --from samples/import.csv
(종료 코드 1)
```

```text
$ printf 'day,kind,money\n1,2,3\n' > .demo/wrong.csv && python3 -m budget_app import --from .demo/wrong.csv
[오류] CSV 헤더에 필수 열이 없습니다: date, type, category, amount
[힌트] 첫 줄은 date,type,category,amount,memo,tags 이어야 합니다.
(종료 코드 1)
```


## 왕복 확인: 내보낸 파일을 새 폴더에 가져오기

```text
$ python3 -m budget_app --data-dir .demo/11-copy import --from .demo/export-2024-01.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/11-copy/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=7, skipped=0
  새 id: TX-000001 ~ TX-000007
(종료 코드 0)
```

```text
$ python3 -m budget_app --data-dir .demo/11-copy summary --month 2024-01
[2024-01 요약] 거래 7건
총 수입: 3,000,000원
총 지출: 224,000원
잔액: 2,776,000원
예산: 설정 안 됨 (budget set --month YYYY-MM --amount 금액)

지출 TOP 3
1) rent       150,000원  (67.0%)
2) food        39,000원  (17.4%)
3) transport   20,000원  (8.9%)
(종료 코드 0)
```

- ✅ import 12건
- ✅ 잘못된 줄 5개 건너뜀, 2개만 추가 (총 14건)
- ✅ export 헤더 고정
- ✅ export 2024-01 → 7건 + 헤더
- ✅ UTF-8 (BOM 없음)
- ✅ 왕복 후 요약이 같음 (지출 224,000원)

## 확인 결과

확인 6개 중 6개 통과
