# 06. update(옵션 방식) / delete

- 실행 시각: 2026-12-23 13:59:42 KST
- 실행 스크립트: `scripts/06_update_delete.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/06` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)

```text
$ python3 -m budget_app import --from samples/import.csv
[안내] 저장 파일을 새로 만들었습니다: .demo/06/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
[완료] imported=12, skipped=0
  새 id: TX-000001 ~ TX-000012
(종료 코드 0)
```

update는 옵션 방식(안 A)으로 고정: update --id <id> [--date] [--type] [--category] [--amount] [--memo] [--tags]


## update: 바꿀 항목만

```text
$ python3 -m budget_app update --id TX-000004 --amount 13000 --memo 김밥
[수정 완료] id=TX-000004 (바뀐 항목: amount, memo)
  전: TX-000004 | 2024-01-08 | expense | food | 12,000 | 김밥과 라면 #meal
  후: TX-000004 | 2024-01-08 | expense | food | 13,000 | 김밥 #meal
(종료 코드 0)
```

```text
$ python3 -m budget_app update --id TX-000005 --tags ''
[수정 완료] id=TX-000005 (바뀐 항목: tags)
  전: TX-000005 | 2024-01-12 | expense | food | 18,000 | 팀 점심 #meal #회식
  후: TX-000005 | 2024-01-12 | expense | food | 18,000 | 팀 점심
(종료 코드 0)
```


## update 실패: 없는 id, 바꿀 항목 없음, 잘못된 값

```text
$ python3 -m budget_app update --id TX-000999 --amount 1000
[오류] 없는 데이터입니다: id=TX-000999
[힌트] list 또는 search 명령으로 id를 확인하세요.
(종료 코드 4)
```

```text
$ python3 -m budget_app update --id TX-000004
[오류] 수정할 항목이 없습니다.
[힌트] 예: update --id TX-000001 --amount 12000 (바꿀 수 있는 옵션: --date --type --category --amount --memo --tags)
(종료 코드 1)
```

```text
$ python3 -m budget_app update --id TX-000004 --date 2024-02-30
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15 (2024-02-30는 없는 날짜입니다. 월은 01~12, 일은 그 달의 말일까지)
(종료 코드 1)
```

```text
$ python3 -m budget_app update --id TX-000004 --category pet
[오류] 등록되지 않은 카테고리입니다: pet
[힌트] 등록된 카테고리: food, transport, rent, salary, etc / 새로 만들려면: python -m budget_app category add
(종료 코드 1)
```


## delete

```text
$ python3 -m budget_app delete --id TX-000001
[삭제 완료] TX-000001 | 2024-01-02 | expense | transport | 20,000 | 교통카드 충전
(종료 코드 0)
```

```text
$ python3 -m budget_app delete --id TX-000001
[오류] 없는 데이터입니다: id=TX-000001
[힌트] list 또는 search 명령으로 id를 확인하세요.
(종료 코드 4)
```


## 원자적 교체: 임시 파일에 쓴 뒤 os.replace

```text
$ grep -n 'mkstemp\|os.replace\|unlink' budget_app/storage/jsonl.py
5:- rewrite_atomic: 임시 파일에 다 쓴 뒤 os.replace로 한 번에 바꾼다 (update, delete).
110:    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
120:        os.replace(tmp, path)  # 같은 폴더 안 rename = 원자적
122:        tmp.unlink(missing_ok=True)
125:        tmp.unlink(missing_ok=True)
(종료 코드 0)
```

```text
$ ls -a .demo/06
.
..
app.log
budgets.jsonl
categories.jsonl
transactions.jsonl
(종료 코드 0)
```

- ✅ 수정 반영 (13000, 김밥)
- ✅ 태그 지우기
- ✅ 없는 id → 종료 코드 4
- ✅ 삭제 후 11건
- ✅ 임시 파일(.tmp)이 남지 않음

## 확인 결과

확인 5개 중 5개 통과
