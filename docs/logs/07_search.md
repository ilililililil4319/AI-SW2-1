# 07. search (기간, 카테고리, 타입, 키워드, 태그)

- 실행 시각: 2026-12-23 13:59:43 KST
- 실행 스크립트: `scripts/07_search.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/07` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/07/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 기간 + 카테고리

```text
$ python3 -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모        | 태그
----------+------------+---------+----------+--------+-------------+----------
TX-000007 | 2024-01-27 | expense | food     |  9,000 | 카페        | coffee
TX-000005 | 2024-01-12 | expense | food     | 18,000 | 팀 점심     | meal,회식
TX-000004 | 2024-01-08 | expense | food     | 12,000 | 김밥과 라면 | meal
(3건 찾음, 최신순)
(종료 코드 0)
```


## 타입 + 메모 키워드

```text
$ python3 -m budget_app search --type income -q 월급
ID        | 날짜       | 타입   | 카테고리 |      금액 | 메모     | 태그
----------+------------+--------+----------+-----------+----------+-----
TX-000009 | 2024-02-05 | income | salary   | 3,000,000 | 2월 월급 |
TX-000002 | 2024-01-05 | income | salary   | 3,000,000 | 1월 월급 |
(2건 찾음, 최신순)
(종료 코드 0)
```


## 태그

```text
$ python3 -m budget_app search --tag meal
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모        | 태그
----------+------------+---------+----------+--------+-------------+----------
TX-000008 | 2024-02-03 | expense | food     | 11,000 | 점심        | meal
TX-000005 | 2024-01-12 | expense | food     | 18,000 | 팀 점심     | meal,회식
TX-000004 | 2024-01-08 | expense | food     | 12,000 | 김밥과 라면 | meal
(3건 찾음, 최신순)
(종료 코드 0)
```


## 조건 여러 개 (AND)

```text
$ python3 -m budget_app search --from 2024-02-01 --type expense --tag 고정
조건에 맞는 거래가 없습니다.
(종료 코드 0)
```


## 결과 없음, 잘못된 조건

```text
$ python3 -m budget_app search -q 여행
조건에 맞는 거래가 없습니다.
(종료 코드 0)
```

```text
$ python3 -m budget_app search --from 2024-02-01 --to 2024-01-01
[오류] 시작일이 종료일보다 늦습니다.
[힌트] --from 2024-01-01 --to 2024-02-01 처럼 바꿔 보세요.
(종료 코드 1)
```

```text
$ python3 -m budget_app search --type spend
[오류] 명령 형식이 올바르지 않습니다: --type: 고를 수 없는 값 'spend' (고를 수 있는 값: income, expense)
[힌트] 사용법 보기: python -m budget_app search --help
(종료 코드 2)
```

- ✅ 기간+food → 3건
- ✅ 월급 → 2건, 최신(2월)이 위
- ✅ 태그 meal → 3건
- ✅ 검색도 제너레이터 (repo.latest + 조건 함수)

## 확인 결과

확인 4개 중 4개 통과
