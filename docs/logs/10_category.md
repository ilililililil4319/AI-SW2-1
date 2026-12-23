# 10. category (add / list / remove)

- 실행 시각: 2026-12-23 13:59:47 KST
- 실행 스크립트: `scripts/10_category.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/10` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/10/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 목록 (사용 건수 포함)

```text
$ python3 -m budget_app category list
- food (4건 사용 중)
- transport (2건 사용 중)
- rent (2건 사용 중)
- salary (2건 사용 중)
- etc (2건 사용 중)
(종료 코드 0)
```


## 추가: 대화형, 옵션

```text
$ printf 'cafe\n' | python3 -m budget_app category add
카테고리명: cafe
[저장 완료] category=cafe
(종료 코드 0)
```

```text
$ python3 -m budget_app category add --name 식비
[저장 완료] category=식비
(종료 코드 0)
```

```text
$ python3 -m budget_app category add --name food
[오류] 이미 있는 카테고리입니다: food
[힌트] category list로 목록을 확인하세요.
(종료 코드 1)
```

```text
$ python3 -m budget_app category add --name '음식 비'
[오류] 카테고리 이름이 올바르지 않습니다: 음식 비
[힌트] 한글, 영문, 숫자, _, - 만 1~20자로 입력하세요. 예: food, 식비
(종료 코드 1)
```


## 삭제: 안 쓰는 카테고리

```text
$ python3 -m budget_app category remove --name 식비
[삭제 완료] category=식비
(종료 코드 0)
```


## 삭제: 쓰는 거래가 있으면 막음

```text
$ python3 -m budget_app category remove --name food
[오류] 'food' 카테고리를 쓰는 거래가 4건 있어 삭제할 수 없습니다.
[힌트] 다른 카테고리로 옮기며 삭제하려면: category remove --name food --replace etc
(종료 코드 1)
```


## 삭제: 대체 카테고리로 옮기며 삭제 (--replace)

```text
$ python3 -m budget_app category remove --name etc --replace cafe
[삭제 완료] category=etc (거래 2건을 cafe(으)로 옮김)
(종료 코드 0)
```

```text
$ python3 -m budget_app search --category cafe
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모    | 태그
----------+------------+---------+----------+--------+---------+--------
TX-000011 | 2024-02-14 | expense | cafe     | 30,000 | 선물    |
TX-000006 | 2024-01-20 | expense | cafe     | 15,000 | 책 구입 | 책,공부
(2건 찾음, 최신순)
(종료 코드 0)
```

```text
$ python3 -m budget_app category list
- food (4건 사용 중)
- transport (2건 사용 중)
- rent (2건 사용 중)
- salary (2건 사용 중)
- cafe (2건 사용 중)
(종료 코드 0)
```


## 등록 안 된 카테고리로 거래 추가 → 다시 묻기

```text
$ printf '2024-03-01\nexpense\netc\ncafe\n4500\n커피\n\n' | python3 -m budget_app add
날짜(YYYY-MM-DD): 2024-03-01
타입(income/expense): expense
카테고리(food, transport, rent, salary, cafe): [오류] 등록되지 않은 카테고리입니다: etc
[힌트] 등록된 카테고리: food, transport, rent, salary, cafe / 새로 만들려면: python -m budget_app category add
etc
카테고리(food, transport, rent, salary, cafe): cafe
금액(양수): 4500
메모(선택): 커피
태그(쉼표로 구분, 없으면 엔터): 
[저장 완료] id=TX-000013
(종료 코드 0)
```

- ✅ 사용 중 카테고리 삭제 막힘 (종료 코드 1)
- ✅ etc 거래 2건이 cafe로 이동
- ✅ etc는 목록에서 사라짐
- ✅ 중복 추가 막힘

## 확인 결과

확인 4개 중 4개 통과
