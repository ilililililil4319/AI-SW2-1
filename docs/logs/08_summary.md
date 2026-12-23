# 08. summary (월별 요약)

- 실행 시각: 2026-12-23 13:59:44 KST
- 실행 스크립트: `scripts/08_summary.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/08` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/08/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 2024-01 요약, TOP 3

```text
$ python3 -m budget_app summary --month 2024-01 --top 3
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


## TOP 5 (지출 카테고리가 4개뿐이면 4개만)

```text
$ python3 -m budget_app summary --month 2024-01 --top 5
[2024-01 요약] 거래 7건
총 수입: 3,000,000원
총 지출: 224,000원
잔액: 2,776,000원
예산: 설정 안 됨 (budget set --month YYYY-MM --amount 금액)

지출 TOP 4
1) rent       150,000원  (67.0%)
2) food        39,000원  (17.4%)
3) transport   20,000원  (8.9%)
4) etc         15,000원  (6.7%)
(종료 코드 0)
```


## 데이터가 없는 달

```text
$ python3 -m budget_app summary --month 2024-07
[2024-07 요약] 데이터 없음 (이 달의 거래가 0건입니다)
(종료 코드 0)
```


## 잘못된 월

```text
$ python3 -m budget_app summary --month 2024-13
[오류] 존재하지 않는 월입니다: 2024-13
[힌트] 월은 01~12입니다. 예: 2024-01
(종료 코드 1)
```

```text
$ python3 -m budget_app summary
[오류] 명령 형식이 올바르지 않습니다: 꼭 필요한 옵션이 빠졌습니다: --month
[힌트] 사용법 보기: python -m budget_app summary --help
(종료 코드 2)
```

- ✅ 총 수입 3,000,000원
- ✅ 총 지출 224,000원
- ✅ 잔액 = 수입 - 지출 (2,776,000원)
- ✅ TOP 1은 rent
- ✅ 데이터 없음 문구

## 확인 결과

확인 5개 중 5개 통과
