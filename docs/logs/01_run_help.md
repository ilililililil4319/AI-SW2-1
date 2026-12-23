# 01. 실행 방법과 --help

- 실행 시각: 2026-12-23 13:59:35 KST
- 실행 스크립트: `scripts/01_run_help.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

저장 폴더: `.demo/01` (실습용, 실제 `data/`와 분리. 환경 변수 BUDGET_DATA_DIR로 지정)


## 전체 도움말

```text
$ python3 -m budget_app --help
사용법: python -m budget_app [-h] [--data-dir DIR] [--version] <명령> ...

나만의 용돈 기입장 (콘솔 가계부)

사용할 수 있는 명령:
  <명령>
    add           거래 추가 (대화형 입력)
    list          거래 목록 (최신순)
    search        거래 검색 (조건은 모두 AND)
    summary       월별 요약
    budget        월 예산 설정/조회
    category      카테고리 관리 (add/list/remove)
    update        거래 수정 (옵션 방식)
    delete        거래 삭제
    export        CSV로 내보내기
    import        CSV에서 가져오기
    backup        백업 만들기/목록/복구 (보너스)
    recurring     반복 내역 등록/목록/삭제/적용 (보너스)

옵션:
  -h, --help      이 도움말을 보여 주고 끝내기
  --data-dir DIR  저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --version       버전을 보여 주고 끝내기

예시:
  python -m budget_app add
  python -m budget_app list --limit 5
  python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food
  python -m budget_app summary --month 2024-01 --top 3
  python -m budget_app budget set --month 2024-01 --amount 500000
  python -m budget_app export --out export.csv --month 2024-01
  python -m budget_app <명령> --help   (명령별 자세한 사용법)
(종료 코드 0)
```


## 명령마다 --help

```text
$ python3 -m budget_app add --help
사용법: python -m budget_app add [-h] [--data-dir DIR]

날짜, 타입, 카테고리, 금액, 메모, 태그를 차례로 입력받아 저장합니다.

옵션:
  -h, --help      이 도움말을 보여 주고 끝내기
  --data-dir DIR  저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
(종료 코드 0)
```

```text
$ python3 -m budget_app list --help
사용법: python -m budget_app list [-h] [--data-dir DIR] [--limit LIMIT]

최신 거래부터 보여 줍니다. 날짜가 같으면 나중에 추가한 거래가 위입니다.

옵션:
  -h, --help      이 도움말을 보여 주고 끝내기
  --data-dir DIR  저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --limit LIMIT   보여 줄 건수 (기본 10, 0이면 전부)
(종료 코드 0)
```

```text
$ python3 -m budget_app search --help
사용법: python -m budget_app search [-h] [--data-dir DIR] [--from YYYY-MM-DD]
                                 [--to YYYY-MM-DD] [--category CATEGORY]
                                 [--type {income,expense}] [-q 키워드]
                                 [--tag TAG] [--limit LIMIT]

여러 조건을 함께 쓰면 모두 만족하는 거래만 보여 줍니다.

옵션:
  -h, --help            이 도움말을 보여 주고 끝내기
  --data-dir DIR        저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --from YYYY-MM-DD     시작일 (포함)
  --to YYYY-MM-DD       종료일 (포함)
  --category CATEGORY   카테고리 이름
  --type {income,expense}
                        income 또는 expense
  -q, --q 키워드           메모에 들어 있는 글자 (대소문자 무시)
  --tag TAG             태그 하나
  --limit LIMIT         최대 건수 (기본 20, 0이면 전부)
(종료 코드 0)
```

```text
$ python3 -m budget_app summary --help
사용법: python -m budget_app summary [-h] [--data-dir DIR] --month YYYY-MM
                                  [--top TOP]

예산이 있으면 사용률을 보여 주고, 80% 이상이면 주의, 100% 초과면 경고합니다.

옵션:
  -h, --help       이 도움말을 보여 주고 끝내기
  --data-dir DIR   저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --month YYYY-MM
  --top TOP        지출 카테고리 상위 N개 (기본 3)
(종료 코드 0)
```

```text
$ python3 -m budget_app budget set --help
사용법: python -m budget_app budget set [-h] [--data-dir DIR] --month YYYY-MM
                                     --amount 금액

옵션:
  -h, --help       이 도움말을 보여 주고 끝내기
  --data-dir DIR   저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --month YYYY-MM
  --amount 금액
(종료 코드 0)
```

```text
$ python3 -m budget_app category remove --help
사용법: python -m budget_app category remove [-h] [--data-dir DIR] [--name NAME]
                                          [--replace 대체카테고리]

옵션:
  -h, --help        이 도움말을 보여 주고 끝내기
  --data-dir DIR    저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --name NAME
  --replace 대체카테고리  이 카테고리를 쓰던 거래를 옮길 곳
(종료 코드 0)
```

```text
$ python3 -m budget_app update --help
사용법: python -m budget_app update [-h] [--data-dir DIR] --id ID
                                 [--date YYYY-MM-DD] [--type {income,expense}]
                                 [--category CATEGORY] [--amount 금액]
                                 [--memo MEMO] [--tags TAGS]

--id로 거래를 고르고, 바꿀 항목만 옵션으로 적습니다.

옵션:
  -h, --help            이 도움말을 보여 주고 끝내기
  --data-dir DIR        저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --id ID               수정할 거래 id (예: TX-000003)
  --date YYYY-MM-DD
  --type {income,expense}
  --category CATEGORY
  --amount 금액
  --memo MEMO           빈 문자열("")이면 메모 지움
  --tags TAGS           쉼표 구분, 빈 문자열("")이면 태그 지움
(종료 코드 0)
```

```text
$ python3 -m budget_app delete --help
사용법: python -m budget_app delete [-h] [--data-dir DIR] --id ID

되돌릴 수 없으니 중요한 데이터는 먼저 backup create를 하세요.

옵션:
  -h, --help      이 도움말을 보여 주고 끝내기
  --data-dir DIR  저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --id ID         삭제할 거래 id (예: TX-000003)
(종료 코드 0)
```

```text
$ python3 -m budget_app export --help
사용법: python -m budget_app export [-h] [--data-dir DIR] --out 파일.csv
                                 [--month YYYY-MM] [--from YYYY-MM-DD]
                                 [--to YYYY-MM-DD] [--force]

열: date,type,category,amount,memo,tags (UTF-8, 헤더 포함). 날짜 오름차순으로 씁니다.

옵션:
  -h, --help         이 도움말을 보여 주고 끝내기
  --data-dir DIR     저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --out 파일.csv
  --month YYYY-MM
  --from YYYY-MM-DD
  --to YYYY-MM-DD
  --force            같은 이름의 파일이 있으면 덮어쓰기
(종료 코드 0)
```

```text
$ python3 -m budget_app import --help
사용법: python -m budget_app import [-h] [--data-dir DIR] --from 파일.csv
                                 [--dry-run]

열: date,type,category,amount,memo,tags. 잘못된 줄은 건너뛰고 이유를 보여 줍니다.

옵션:
  -h, --help      이 도움말을 보여 주고 끝내기
  --data-dir DIR  저장 폴더 (기본 ./data, 환경 변수 BUDGET_DATA_DIR로도 지정)
  --from 파일.csv
  --dry-run       저장하지 않고 검사만
(종료 코드 0)
```


## 확인

- ✅ add --help → 사용법 출력, 종료 코드 0
- ✅ list --help → 사용법 출력, 종료 코드 0
- ✅ search --help → 사용법 출력, 종료 코드 0
- ✅ summary --help → 사용법 출력, 종료 코드 0
- ✅ budget --help → 사용법 출력, 종료 코드 0
- ✅ budget set --help → 사용법 출력, 종료 코드 0
- ✅ budget list --help → 사용법 출력, 종료 코드 0
- ✅ category --help → 사용법 출력, 종료 코드 0
- ✅ category add --help → 사용법 출력, 종료 코드 0
- ✅ category list --help → 사용법 출력, 종료 코드 0
- ✅ category remove --help → 사용법 출력, 종료 코드 0
- ✅ update --help → 사용법 출력, 종료 코드 0
- ✅ delete --help → 사용법 출력, 종료 코드 0
- ✅ export --help → 사용법 출력, 종료 코드 0
- ✅ import --help → 사용법 출력, 종료 코드 0
- ✅ backup --help → 사용법 출력, 종료 코드 0
- ✅ recurring --help → 사용법 출력, 종료 코드 0
- ✅ 옵션은 리눅스 표준 -- 형식 (--limit, --month, --from, --to)
- ✅ 명령 없이 실행하면 도움말 + 0이 아닌 종료 코드
- ✅ --version

## 확인 결과

확인 20개 중 20개 통과
