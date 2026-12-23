# 09. budget (예산 설정 + 사용률 + 초과 경고)

- 실행 시각: 2026-12-23 13:59:45 KST
- 실행 스크립트: `scripts/09_budget.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/09` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/09/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 예산 설정

```text
$ python3 -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500,000원
(종료 코드 0)
```

```text
$ python3 -m budget_app summary --month 2024-01
[2024-01 요약] 거래 7건
총 수입: 3,000,000원
총 지출: 224,000원
잔액: 2,776,000원
예산: 500,000원 (사용률 44.8%)

지출 TOP 3
1) rent       150,000원  (67.0%)
2) food        39,000원  (17.4%)
3) transport   20,000원  (8.9%)
(종료 코드 0)
```


## 예산을 줄이면 초과 경고

```text
$ python3 -m budget_app budget set --month 2024-01 --amount 200000
[저장 완료] 2024-01 예산 200,000원
(종료 코드 0)
```

```text
$ python3 -m budget_app summary --month 2024-01
[2024-01 요약] 거래 7건
총 수입: 3,000,000원
총 지출: 224,000원
잔액: 2,776,000원
예산: 200,000원 (사용률 112.0%)
[경고] 예산을 24,000원 초과했습니다!

지출 TOP 3
1) rent       150,000원  (67.0%)
2) food        39,000원  (17.4%)
3) transport   20,000원  (8.9%)
(종료 코드 0)
```


## 80% 이상이면 주의

```text
$ python3 -m budget_app budget set --month 2024-02 --amount 220000
[저장 완료] 2024-02 예산 220,000원
(종료 코드 0)
```

```text
$ python3 -m budget_app summary --month 2024-02 --top 2
[2024-02 요약] 거래 5건
총 수입: 3,000,000원
총 지출: 211,000원
잔액: 2,789,000원
예산: 220,000원 (사용률 95.9%)
[주의] 예산의 95.9%를 썼습니다. 남은 예산 9,000원

지출 TOP 2
1) rent  150,000원  (71.1%)
2) etc    30,000원  (14.2%)
(종료 코드 0)
```


## 예산 목록과 저장 파일 (영구 저장)

```text
$ python3 -m budget_app budget list
월      |      예산 |      지출 | 사용률 | 상태
--------+-----------+-----------+--------+-----
2024-01 | 200,000원 | 224,000원 | 112.0% | 초과
2024-02 | 220,000원 | 211,000원 |  95.9% | 주의
(종료 코드 0)
```

```text
$ cat .demo/09/budgets.jsonl
{"month":"2024-01","amount":200000}
{"month":"2024-02","amount":220000}
(종료 코드 0)
```


## 잘못된 예산

```text
$ python3 -m budget_app budget set --month 2024-01 --amount -100
[오류] 금액은 0보다 커야 합니다.
[힌트] 수입과 지출은 타입으로 구분하므로 금액은 항상 양수로 입력합니다.
(종료 코드 1)
```

```text
$ python3 -m budget_app budget set --month 2024-1 --amount 100
[오류] 월 형식이 올바르지 않습니다 (YYYY-MM).
[힌트] 예: 2024-01
(종료 코드 1)
```

- ✅ 초과 경고 문구
- ✅ 주의 문구 (95.9%)
- ✅ 같은 달은 덮어쓰기 (2024-01 한 줄)
- ✅ 사용률 44.8% (224,000 / 500,000)

## 확인 결과

확인 4개 중 4개 통과
