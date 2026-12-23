# 04. add (대화형 거래 추가)

- 실행 시각: 2026-12-23 13:59:40 KST
- 실행 스크립트: `scripts/04_add.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/04` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

키보드 대신 printf로 입력을 넣는다. 입력값은 프로그램이 화면에 다시 써서 로그에서도 보인다.


## 정상 입력

```text
$ printf '2024-01-15\nexpense\nfood\n15000\n점심\nmeal\n' | python3 -m budget_app add
[안내] 저장 파일을 새로 만들었습니다: .demo/04/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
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
$ printf '2024-01-14\nincome\nsalary\n3000000\n\n\n' | python3 -m budget_app add
날짜(YYYY-MM-DD): 2024-01-14
타입(income/expense): income
카테고리(food, transport, rent, salary, etc): salary
금액(양수): 3000000
메모(선택): 
태그(쉼표로 구분, 없으면 엔터): 
[저장 완료] id=TX-000002
(종료 코드 0)
```


## 틀린 값은 원인과 힌트를 보여 주고 그 칸만 다시 묻기

```text
$ printf '2024-13-40\n2024-01-16\nspend\nexpense\nfoood\nfood\n-5\n0\n12,000\n김밥\nmeal, 혼밥\n' | python3 -m budget_app add
날짜(YYYY-MM-DD): [오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15 (2024-13-40는 없는 날짜입니다. 월은 01~12, 일은 그 달의 말일까지)
2024-13-40
날짜(YYYY-MM-DD): 2024-01-16
타입(income/expense): [오류] 허용되지 않은 타입입니다: spend
[힌트] income 또는 expense 중 하나를 입력하세요.
spend
타입(income/expense): expense
카테고리(food, transport, rent, salary, etc): [오류] 등록되지 않은 카테고리입니다: foood
[힌트] 등록된 카테고리: food, transport, rent, salary, etc / 새로 만들려면: python -m budget_app category add
foood
카테고리(food, transport, rent, salary, etc): food
금액(양수): [오류] 금액은 0보다 커야 합니다.
[힌트] 수입과 지출은 타입으로 구분하므로 금액은 항상 양수로 입력합니다.
-5
금액(양수): [오류] 금액은 0보다 커야 합니다.
[힌트] 수입과 지출은 타입으로 구분하므로 금액은 항상 양수로 입력합니다.
0
금액(양수): 12,000
메모(선택): 김밥
태그(쉼표로 구분, 없으면 엔터): meal, 혼밥
[저장 완료] id=TX-000003
(종료 코드 0)
```


## 입력이 중간에 끝나면 (저장하지 않음)

```text
$ printf '2024-01-17\nexpense\n' | python3 -m budget_app add
날짜(YYYY-MM-DD): 2024-01-17
타입(income/expense): expense
카테고리(food, transport, rent, salary, etc): [오류] 입력이 끝났습니다 (EOF).
[힌트] 값을 모두 입력했는지 확인하세요. 취소하려면 Ctrl + C
(종료 코드 1)
```

```text
$ python3 -m budget_app list
ID        | 날짜       | 타입    | 카테고리 |      금액 | 메모 | 태그
----------+------------+---------+----------+-----------+------+----------
TX-000003 | 2024-01-16 | expense | food     |    12,000 | 김밥 | meal,혼밥
TX-000001 | 2024-01-15 | expense | food     |    15,000 | 점심 | meal
TX-000002 | 2024-01-14 | income  | salary   | 3,000,000 |      |
(3건 표시, 최신순, 최대 10건)
(종료 코드 0)
```

- ✅ id가 TX-000001부터 차례로
- ✅ 쉼표 금액 12,000 → 12000 저장
- ✅ 태그 2개 저장
- ✅ 입력이 끊긴 거래는 저장 안 됨 (3건)

## 확인 결과

확인 4개 중 4개 통과
