# 15. 보너스 과제 4개

- 실행 시각: 2026-12-23 13:59:54 KST
- 실행 스크립트: `scripts/15_bonus.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/15` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/15/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```


## 보너스 1. 백업 (타임스탬프 파일) + 복구

```text
$ python3 -m budget_app backup create
[백업 완료] .demo/15/backups/backup-20261223-135955.zip
(종료 코드 0)
```

```text
$ python3 -m budget_app backup list
백업 파일                  |  크기 | 파일 수
---------------------------+-------+--------
backup-20261223-135955.zip | 794 B |     3개
(종료 코드 0)
```

```text
$ python3 -m budget_app delete --id TX-000001
[삭제 완료] TX-000001 | 2024-01-02 | expense | transport | 20,000 | 교통카드 충전
(종료 코드 0)
```

```text
$ python3 -m budget_app backup restore --name $(ls .demo/15/backups | head -1)
[안전 백업] 복구 전 상태를 저장했습니다: backup-20261223-135955-before-restore.zip
[복구 완료] backup-20261223-135955.zip → transactions.jsonl, categories.jsonl, budgets.jsonl
(종료 코드 0)
```

```text
$ python3 -m budget_app search --from 2024-01-02 --to 2024-01-02
ID        | 날짜       | 타입    | 카테고리  |   금액 | 메모          | 태그
----------+------------+---------+-----------+--------+---------------+-----
TX-000001 | 2024-01-02 | expense | transport | 20,000 | 교통카드 충전 |
(1건 찾음, 최신순)
(종료 코드 0)
```

```text
$ python3 -m budget_app backup list
백업 파일                                 |  크기 | 파일 수
------------------------------------------+-------+--------
backup-20261223-135955.zip                | 794 B |     3개
backup-20261223-135955-before-restore.zip | 780 B |     3개
(종료 코드 0)
```


## 보너스 2. 반복 내역 (월급, 월세)

```text
$ python3 -m budget_app recurring add --day 25 --type income --category salary --amount 3000000 --memo 월급
[저장 완료] RC-001: 매달 25일 income salary 3,000,000원
(종료 코드 0)
```

```text
$ python3 -m budget_app recurring add --day 31 --type expense --category rent --amount 150000 --memo 월세 --tags 고정비
[저장 완료] RC-002: 매달 31일 expense rent 150,000원
(종료 코드 0)
```

```text
$ python3 -m budget_app recurring apply --month 2024-03
[완료] 2024-03: 새로 만든 거래 2건, 이미 만들어서 건너뜀 0건
  + TX-000013 | 2024-03-25 | income | salary | 3,000,000 | 월급 #recurring #RC-001
  + TX-000014 | 2024-03-31 | expense | rent | 150,000 | 월세 #고정비 #recurring #RC-002
(종료 코드 0)
```

```text
$ python3 -m budget_app recurring apply --month 2024-03
[완료] 2024-03: 새로 만든 거래 0건, 이미 만들어서 건너뜀 2건
  (건너뛴 규칙: RC-001, RC-002)
(종료 코드 0)
```

```text
$ python3 -m budget_app recurring apply --month 2024-04
[완료] 2024-04: 새로 만든 거래 2건, 이미 만들어서 건너뜀 0건
  + TX-000015 | 2024-04-25 | income | salary | 3,000,000 | 월급 #recurring #RC-001
  + TX-000016 | 2024-04-30 | expense | rent | 150,000 | 월세 #고정비 #recurring #RC-002
(종료 코드 0)
```

```text
$ python3 -m budget_app recurring list
ID     | 날짜 | 타입    | 카테고리 |      금액 | 메모 | 적용한 달
-------+------+---------+----------+-----------+------+----------------
RC-001 | 25일 | income  | salary   | 3,000,000 | 월급 | 2024-03,2024-04
RC-002 | 31일 | expense | rent     |   150,000 | 월세 | 2024-03,2024-04
(종료 코드 0)
```


## 보너스 3. 표 정렬 (한글 2칸 계산, 외부 라이브러리 없음)

```text
$ python3 -m budget_app list --limit 5
ID        | 날짜       | 타입    | 카테고리  |      금액 | 메모          | 태그
----------+------------+---------+-----------+-----------+---------------+---------------------
TX-000016 | 2024-04-30 | expense | rent      |   150,000 | 월세          | 고정비,recurring,RC…
TX-000015 | 2024-04-25 | income  | salary    | 3,000,000 | 월급          | recurring,RC-001
TX-000014 | 2024-03-31 | expense | rent      |   150,000 | 월세          | 고정비,recurring,RC…
TX-000013 | 2024-03-25 | income  | salary    | 3,000,000 | 월급          | recurring,RC-001
TX-000012 | 2024-02-20 | expense | transport |    20,000 | 교통카드 충전 |
(5건 표시, 최신순, 최대 5건)
(종료 코드 0)
```

```text
$ grep -n -A3 'def display_width' budget_app/cli/formatter.py
17:def display_width(text: str) -> int:
18-    """터미널에서 보이는 폭: 한글·한자 등 넓은 글자는 2칸."""
19-    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)
20-
(종료 코드 0)
```


## 보너스 4. 저장 원자성 (임시 파일 → os.replace)

```text
$ python3 -m unittest tests.test_storage.RepositoryTest.test_atomic_rewrite_failure_keeps_original tests.test_storage.RepositoryTest.test_replace_uses_os_replace -v 2>&1 | tail -6
test_replace_uses_os_replace (tests.test_storage.RepositoryTest.test_replace_uses_os_replace) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.003s

OK
(종료 코드 0)
```

- ✅ 백업 파일 이름에 타임스탬프
- ✅ 복구 전 자동 안전 백업
- ✅ 복구 후 TX-000001 다시 있음
- ✅ 2월 말일 처리: 31일 규칙 → 2024-04-30
- ✅ 같은 달 두 번 적용해도 한 번만 (2024-03 월급 1건)
- ✅ 표의 | 위치가 모든 줄에서 같음

## 확인 결과

확인 6개 중 6개 통과
