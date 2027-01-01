# AI-SW2-1 · Haha의 용돈 기입장

### 나만의 용돈 기입장 프로그램 만들기

> CLI = Command Line Interface, "글자로 명령하는 화면". 마우스 대신 터미널에 `python3 -m budget_app list`처럼 명령을 쳐서 쓰는 프로그램이에요.
>
> JSONL = JSON Lines, "한 줄에 JSON 하나". 거래 1건이 파일의 한 줄이라, 맨 끝에 덧붙이기 쉽고 한 줄씩 읽을 수 있어요.

Python 표준 라이브러리만으로 만든 콘솔 가계부입니다. 수입·지출을 추가하고, 최신순으로 보고, 조건으로 찾고, 월별 요약과 예산 초과 경고를 보여 주며, CSV로 주고받습니다. 데이터는 JSONL 파일 3개(거래, 카테고리, 예산)에 영구 저장합니다.

- 📦 GitHub 저장소: https://github.com/ilililililil4319/AI-SW2-1
- 📄 미션: 코디세이 AI/SW 기초 · Python과 Git 심화 "나만의 용돈 기입장 프로그램 만들기"
- 🤖 실행 로그: [docs/logs/](docs/logs/)
- 📸 스크린샷: [docs/screenshots/](docs/screenshots/)
- 🛠 환경 세팅: [docs/SETUP.md](docs/SETUP.md)

<a href="docs/screenshots/summary.png"><img src="docs/screenshots/summary.png" alt="summary 실행 화면: 예산 사용률 112%, 초과 경고, 지출 TOP 3" width="720"></a>

## 목차

> 처음 읽는 분께: 각 장 맨 앞의 💡 상자만 먼저 읽어도 전체 흐름을 알 수 있어요. 영어 낱말 뒤 [ ] 안은 읽는 법이에요. 예) JSONL[제이슨 엘], argparse[아그파스]

1. [프로젝트 소개](#1-프로젝트-소개)
2. [핵심 질문](#2-핵심-질문)
3. [프로젝트 개요 및 산출물 구성](#3-프로젝트-개요-및-산출물-구성)
4. [폴더 구조 (파일 구조)](#4-폴더-구조-파일-구조)
5. [용어 설명 (초보자를 위한 참고)](#5-용어-설명-초보자를-위한-참고)
6. [기술 스택 및 실행 환경](#6-기술-스택-및-실행-환경)
7. [사용 자료·이미지 및 출처](#7-사용-자료이미지-및-출처)
8. [검증 방법 및 핵심 개념 요약](#8-검증-방법-및-핵심-개념-요약)
9. [전체 작업 순서 (STEP)](#9-전체-작업-순서-step)
10. [작업 흐름도](#10-작업-흐름도)
11. [구조도](#11-구조도)
12. [핵심 실습 결과](#12-핵심-실습-결과)
13. [보너스 과제](#13-보너스-과제)
14. [로컬 실행 방법](#14-로컬-실행-방법)
15. [환경 변수 및 설정](#15-환경-변수-및-설정)
16. [실습 중 발생한 오류와 해결](#16-실습-중-발생한-오류와-해결)
17. [AI(Claude) 사용 로그 요약](#17-aiclaude-사용-로그-요약)
18. [기능요구사항 대비 결과](#18-기능요구사항-대비-결과)
19. [결론 및 한계점](#19-결론-및-한계점)
20. [보안 유의사항](#20-보안-유의사항)
21. [출처 및 라이선스 유의사항](#21-출처-및-라이선스-유의사항)
22. [기타](#22-기타)

---

## 1. 프로젝트 소개

> 💡 쉽게 말하면: 공책에 쓰던 용돈 기입장을 컴퓨터 안에 만든 프로그램이에요. 버튼 대신 글자 명령을 쳐요.
>
> 예) `python3 -m budget_app add`[파이썬쓰리 대시 엠 버짓 앱 애드] → 기록 추가, `list`[리스트] → 목록 보기, `summary`[서머리] → 한 달 요약
>
> 목표는 기능을 많이 만드는 것보다, 기록이 망가지지 않고(안전), 많아져도 느려지지 않고(가벼움), 고치기 쉽게(정리) 만드는 것이에요.

미션 목표: 기능이 많은 프로그램이 아니라, 예외 상황에서도 데이터가 안전한 "작은 서비스"를 만든다. 파일 저장, 제너레이터 스트리밍, 데코레이터, 타입 힌트, 모듈 분리로 유지보수할 수 있는 구조를 갖춘다.

| 구분 | 내용 |
| --- | --- |
| 핵심 도구 | Python 3.10 이상, 표준 라이브러리만<br>(argparse, json, csv, dataclasses,<br>heapq, tempfile, zipfile) |
| 저장 | JSONL 파일 3개 + 반복 규칙 1개<br>(기본 폴더 `./data`) |
| 핵심 가치 | 저장 도중 멈춰도 원래 파일은 그대로<br>(임시 파일 → 원자적 교체),<br>10만 건도 한 줄씩 읽어 메모리 182 KB |

#### 기능 목록

| 명령 | 하는 일 |
| --- | --- |
| `add` | 대화형으로 거래 추가, 틀린 칸만 다시 묻기 |
| `list --limit N` | 최신순 N건 (기본 10) |
| `search` | 기간, 카테고리, 타입, 메모 키워드, 태그 |
| `summary --month` | 총수입, 총지출, 잔액, 지출 TOP N,<br>예산 사용률과 초과 경고 |
| `budget set / list` | 월 예산 저장, 월별 사용률 |
| `category add / list / remove` | 사용 중이면 삭제를 막거나<br>`--replace`로 옮긴 뒤 삭제 |
| `update --id` | 옵션 방식, 바꿀 항목만 |
| `delete --id` | 없는 id는 "없는 데이터" (종료 코드 4) |
| `import / export` | CSV 가져오기, 내보내기 |
| `backup`, `recurring` | 보너스: 백업·복구, 반복 내역 |

## 2. 핵심 질문

> 💡 쉽게 말하면: "이 프로그램을 정말 이해했나?"를 확인하는 질문과 내 답이에요. 답은 결론 → 이유 → 증거(로그 링크) 순서예요.
>
> 예) Q3 yield[일드] = 수도꼭지. 물탱크(파일 전체)를 통째로 들지 않고, 필요할 때 한 컵(한 줄)씩 받아요.

### 2-1. 스스로 질문하고 설명하기

미션 3장이 "스스로 설명할 수 있어야 한다"고 한 질문 5개예요. 질문마다 한 줄 답 → 쉽게 풀기 → 예시 → 코드와 증거 순서로 적었어요. 영어 뒤 [ ] 안은 읽는 법이에요.

#### Q1. 기록을 파일에 어떻게 저장하고, 추가·수정·삭제·검색은 어떻게 하나요?
(미션 원문: 파일(JSONL)에 영구 저장하고 CRUD, 검색, 요약, 입출력을 어떻게 구현했나?)

- 한 줄 답: 기록 1건을 파일의 한 줄에 적어요. 이런 파일을 JSONL[제이슨 엘]이라고 해요.
- 쉽게 풀기
  - 추가: 일기장 맨 아래에 한 줄을 더 쓰듯, 파일 끝에 한 줄을 덧붙여요.
  - 수정·삭제: 새 공책을 펴서 처음부터 옮겨 적고(고칠 줄은 고쳐서, 지울 줄은 빼고), 다 적으면 헌 공책과 한 번에 바꿔치기해요.
  - 검색·요약·내보내기: 파일을 위에서부터 한 줄씩 읽으며 조건에 맞는 것만 골라요.
  - 파일은 성격에 따라 3개로 나눴어요: 거래, 카테고리, 예산.
- 예) 점심 15,000원 → `{"date":"2024-01-15","type":"expense","amount":15000,"category":"food"}` 한 줄
- 코드와 증거: 바꿔치기는 `os.replace`[오에스 닷 리플레이스], 한 줄씩 읽기는 `repo.stream()`[레포 닷 스트림] · [03_storage.md](docs/logs/03_storage.md), [06_update_delete.md](docs/logs/06_update_delete.md)

#### Q2. 코드를 왜 4층으로 나눴고, 층마다 무슨 일을 하나요?
(미션 원문: 모델 / 저장소 / 서비스 / CLI 계층은 각각 무엇을 책임지나?)

- 한 줄 답: 층마다 한 가지 일만 맡겨서, 한 곳을 고쳐도 다른 곳이 흔들리지 않게 했어요.
- 쉽게 풀기 (4층 건물)

| 층 | 맡은 일 |
| --- | --- |
| 4층 CLI[씨엘아이] `cli/` | 접수 창구: 명령을 알아듣고, 화면에 보여 주기 |
| 3층 서비스 `services/` | 규칙 담당: 등록된 카테고리인가?<br>예산을 몇 % 썼나? |
| 2층 저장소 `storage/` | 창고지기: 파일에 넣고 꺼내기만 |
| 1층 모델 `models/` | 양식지: 기록 1건의 모양과 검사 규칙 |

- 예) 저장 방식을 CSV[씨에스브이]나 데이터베이스로 바꾸고 싶으면 2층(`storage/`)만 고치면 돼요. 위층은 아래층에 일을 시키지만, 아래층은 위층을 몰라요.
- 증거: 아래층이 위층을 부르는 코드가 0개 · [14_modules.md](docs/logs/14_modules.md)

#### Q3. yield[일드]는 무엇이고, 왜 썼나요?
(미션 원문: yield 제너레이터로 스트리밍 처리하는 이유와 동작은?)

- 한 줄 답: 파일을 통째로 읽지 않고, 필요할 때 한 줄씩 꺼내 쓰려고요.
- 쉽게 풀기
  - `return`[리턴]은 도시락을 다 싸서 한 번에 건네는 것, `yield`[일드]는 회전초밥처럼 한 접시씩 내보내고 다음 주문을 기다리는 것이에요.
  - 그래서 기록이 아무리 많아도, 컴퓨터 기억 장치(메모리)에는 지금 읽는 한 줄만 있어요. 이런 함수를 제너레이터라고 불러요.
  - 최신 10건은 심사위원처럼 "지금까지 가장 최근 10건"만 기억하며 골라요. 이 일을 `heapq.nlargest`[힙큐 닷 엔라지스트]가 해요.
- 예) 10만 건을 한꺼번에 읽으면 메모리 약 48 MB, 한 줄씩 읽으면 약 182 KB예요. 약 265배 차이예요.
- 코드와 증거: `storage/transactions.py`의 `stream`[스트림], `latest`[레이티스트] · [19-2](#19-2-대량-데이터-성능-분석-1000--10000--100000건), [16_scale.md](docs/logs/16_scale.md)

#### Q4. 데코레이터는 무엇이고, 어디에 썼나요?
(미션 원문: 데코레이터로 공통 관심사를 어떻게 분리했나?)

- 한 줄 답: 모든 명령에 똑같이 필요한 일 3가지를 한 곳에 만들어, 명령마다 "포장지"처럼 씌웠어요.
- 쉽게 풀기
  - 선물(명령 함수)은 그대로 두고, 겉에 포장지만 씌워서 기능을 더해요. 함수 위에 `@이름` 한 줄이면 끝나요.
  - 같은 코드를 명령 11개에 11번 쓰지 않아도 돼요.

| 포장지 (읽는 법) | 하는 일 |
| --- | --- |
| `@handle_errors`<br>[앳 핸들 에러스] | 오류가 나면 "[오류] 원인 / [힌트] 해결"과<br>종료 코드로 바꿔 주기 |
| `@log_call`<br>[앳 로그 콜] | 명령을 실행할 때마다 `app.log`에<br>명령, 종료 코드, 걸린 시간 적기 |
| `@timed`<br>[앳 타임드] | 걸린 시간 재기<br>(`BUDGET_TIMING=1`이면 화면에 표시) |

- 예) 없는 기록을 지우면 → `app.log`에 `delete 4 0.3ms`(명령, 종료 코드 4, 걸린 시간)가 한 줄 남아요.
- 코드와 증거: `decorators.py`, 명령 파일 맨 위 두 줄 · [12_decorator.md](docs/logs/12_decorator.md)

#### Q5. 타입 힌트는 무엇이고, 무엇이 좋은가요?
(미션 원문: 타입 힌트로 입출력 계약을 명확히 하면 무엇이 좋은가? (코드 예))

- 한 줄 답: 함수가 무엇을 받고 무엇을 돌려주는지 겉에 적어 둔 약속이에요. 택배 상자의 송장과 같아요.
- 쉽게 풀기
  - 함수 안을 다 읽지 않아도, 첫 줄만 보면 무엇을 넣고 무엇이 나오는지 알 수 있어요.
  - 타입 검사기 mypy[마이파이]가 약속과 다르게 쓴 곳을, 프로그램을 실행하기 전에 찾아 줘요.
- 예) 아래 첫 줄만 봐도 "숫자(`limit`[리밋])와 조건을 주면, 거래 목록(`list[Transaction]`)을 돌려준다"는 걸 알아요.

```python
def latest(self, limit: int, predicate: Predicate | None = None) -> list[Transaction]:
```

- 실제로 찾아 준 실수: 메서드 이름을 `list`로 지었더니, 같은 클래스 안의 `list[str]` 타입이 내 메서드를 가리키는 문제를 mypy가 실행 전에 알려 줬어요 ([16-2](#16-2-타입-검사에서-list-is-not-valid-as-a-type)).

### 2-2. 동료평가 시 참고사항

평가하시는 분들이 기능보다 "이 과제를 왜 하는가"를 자주 물어요. 2-1과 같이 한 줄 답 → 쉽게 풀기 → 예시 → 증거 순서로 적었어요. 영어 뒤 [ ] 안은 읽는 법이에요.

#### Q6. 이 과제는 왜 냈을까요? (과제의 목적)

- 한 줄 답: "돌아가기만 하는 코드"에서 "믿고 오래 쓸 수 있는 코드"로 한 단계 올라가라고 낸 과제 같아요.
- 쉽게 풀기
  - 믿고 쓰려면 세 가지가 필요해요. 기록이 망가지지 않기(안전), 기록이 많아져도 느려지지 않기(가벼움), 나중에 고치기 쉽기(정리).
  - 앞 과제 E1-2 퀴즈 게임은 `state.json`[스테이트 닷 제이슨] 파일 하나를 통째로 읽고 썼어요. 기록이 조금일 때는 괜찮지만, 실제 기록(거래, 주문, 로그)은 계속 쌓이고 저장하는 도중에 컴퓨터가 꺼질 수도 있어요.
  - 그래서 이번에는 한 줄씩 읽기(제너레이터), 새 공책에 옮겨 적고 바꿔치기(원자적 저장), 공통 일은 포장지로(데코레이터), 함수 약속 적기(타입 힌트)를 배우게 한 것 같아요.
- 예) 고치는 도중에 일부러 오류를 내도 원래 파일은 그대로였어요.
- 증거: 중간 오류 테스트 [15_bonus.md](docs/logs/15_bonus.md), 10만 건 메모리 182 KB [16_scale.md](docs/logs/16_scale.md), 4층 구조 [4장](#4-폴더-구조-파일-구조)

#### Q7. 앞으로 내 일(창업, 업무자동화)에 어떻게 쓸 건가요? (활용 방안)

- 한 줄 답: 엑셀로 손으로 하던 정리를 명령 몇 줄로 자동화하고, 창업하면 첫 매출·지출 장부로 바로 쓸 거예요.
- 쉽게 풀기: 이번에 배운 것마다 쓸 곳이 있어요.

| 이번에 배운 것 | 내 일에서 쓰는 곳 (예) |
| --- | --- |
| import[임포트]: CSV 가져오기,<br>잘못된 줄은 이유와 함께 건너뛰기 | 카드사·은행에서 받은 거래 내역을<br>검사하면서 한 번에 정리 |
| summary[서머리]: 한 달 요약<br>+ 예산 경고 | 가게 월세, 구독료 같은 고정비 관리,<br>예산 80%가 되면 미리 알림 |
| recurring[리커링]: 매달 반복 기록 | 월세, 급여처럼 매달 같은 기록을<br>손으로 치지 않기 |
| decorator[데코레이터]: 포장지 | 자동화 프로그램마다 같은 기록·오류<br>처리를 `@` 한 줄로 붙이기 |
| backup[백업]과 원자적 저장 | 장부, 고객 목록이 깨지지 않게,<br>실수하면 되돌리기 |

- 예) 카드 내역을 15장의 칸 순서(date, type, category, amount, memo, tags)로 맞춘 `카드내역.csv`가 있으면, `python3 -m budget_app import --from 카드내역.csv` → `summary --month 2026-12` 두 줄로 한 달 카드 지출이 카테고리별로 정리돼요.
- 증거: 예시 CSV 12건을 가져와 요약까지 [11_import_export.md](docs/logs/11_import_export.md), 반복 기록을 3월·4월에 자동 생성 [15_bonus.md](docs/logs/15_bonus.md)

#### Q8. 왜 JSONL[제이슨 엘]과 argparse[아그파스]를 골랐나요? (평가자가 자주 묻는 질문)

- 한 줄 답: JSONL은 한 줄씩 읽고 맨 끝에 덧붙이기 쉬워서, argparse는 파이썬에 원래 들어 있고 사용 설명서(`--help`)를 자동으로 만들어 줘서 골랐어요.
- 쉽게 풀기
  - JSONL = "한 줄에 JSON[제이슨] 하나". 하루 한 줄 일기장처럼, 새 기록은 맨 아래에 한 줄만 더 쓰면 돼요.
  - CSV[씨에스브이]를 안 고른 이유: 쉼표로 칸을 나누는데, 메모에 쉼표가 들어가면 칸이 헷갈려요. 태그를 여러 개(`meal`, `회식`) 담기도 어려워요. 그래서 CSV는 엑셀과 주고받을 때(import, export)만 썼어요.
  - JSON 파일 하나를 안 고른 이유: 파일 전체가 괄호 하나(`[ … ]`)로 묶여 있어서, 한 건만 바꿔도 파일 전체를 읽고 다시 써야 해요.
  - argparse = argument parser[아규먼트 파서]의 줄임말, "명령 알아듣는 도우미". 설치할 필요가 없고, 명령을 잘못 치면 무엇이 틀렸는지 알려 줘요.
- 예) `python3 -m budget_app list --help` → 사용법이 한국어로 나와요. `list --limit abc`처럼 틀리게 치면 "[오류] 명령 형식이 올바르지 않습니다"와 종료 코드 2.
- 증거: 고른 것과 안 고른 것 비교 [19-1](#19-1-설계-결정과-다른-선택지), 명령 17개 모두 `--help` 확인 [01_run_help.md](docs/logs/01_run_help.md)

#### Q9. 다음에 더 한다면 무엇을 하고 싶나요?

- 한 줄 답: 기록이 아주 많아지면 SQLite[에스큐엘라이트]로 바꾸고, 은행 CSV를 골라 가져오는 기능과 월별 그래프를 붙이고 싶어요.
- 쉽게 풀기
  - 지금은 무엇을 찾든 파일을 처음부터 끝까지 한 번 훑어요. 10만 건이면 약 0.8초예요. 기록이 10배 늘면 시간도 10배예요.
  - SQLite는 파이썬에 들어 있는 작은 데이터베이스예요. 도서관 색인 카드처럼, 전체를 훑지 않고 원하는 기록으로 바로 찾아가요.
  - 창고지기 층(`storage/`)만 바꾸면 되도록 나눠 두었기 때문에, 나머지 층은 그대로 둘 수 있어요.
  - 같은 파일을 두 번 가져오면 지금은 두 번 들어가요. 똑같은 기록은 건너뛰는 기능도 넣고 싶어요.
- 예) 월별 그래프: `summary`[서머리] 결과를 막대 모양(`████ 67%`)으로 터미널에 그리기
- 증거: 한계와 대처 표 [19-2](#19-2-대량-데이터-성능-분석-1000--10000--100000건), 요구가 바뀌면 고칠 곳 [19-4](#19-4-요구가-바뀌면-고칠-곳)

## 3. 프로젝트 개요 및 산출물 구성

> 💡 쉽게 말하면: 미션이 "이걸 만들어라"고 한 것이 저장소의 어디에 있는지 알려 주는 보물 지도예요.

| 최종 결과물 (미션 2장) | 저장소 위치 |
| --- | --- |
| 1~9. 명령 10가지<br>(add ~ import/export) | [budget_app/cli/commands/](budget_app/cli/commands/)<br>(명령 하나 = 파일 하나) |
| 규칙과 계산 | [budget_app/services/](budget_app/services/) |
| 10. 파일 3개 영구 저장 | [budget_app/storage/](budget_app/storage/),<br>`data/*.jsonl` |
| 데이터 모델, 검증 | [budget_app/models/](budget_app/models/) |
| 데코레이터 | [budget_app/decorators.py](budget_app/decorators.py) |
| 10. README (실행 방법, 저장<br>파일, 명령 예시, CSV 스키마) | 이 문서 14장, 15장 |
| 예시 CSV | [samples/](samples/) |
| 증거 (테스트, 스크립트, 로그) | [tests/](tests/), [scripts/](scripts/),<br>[docs/logs/](docs/logs/) |

## 4. 폴더 구조 (파일 구조)

> 💡 쉽게 말하면: 코드를 4층 건물처럼 나눴어요. 4층 cli[씨엘아이] = 접수 창구(입력·화면), 3층 services[서비스] = 규칙 담당, 2층 storage[스토리지] = 창고지기(파일), 1층 models[모델즈] = 양식지(데이터 모양).
>
> 예) 저장 방식을 CSV[씨에스브이]로 바꾸고 싶으면 2층(storage)만 고치면 돼요. 위층은 아래층에 일을 시키지만, 아래층은 위층을 몰라요.

```text
AI-SW2-1/
├── README.md
├── budget_app/                 # 프로그램 (python3 -m budget_app)
│   ├── __main__.py             # 시작점: cli.main.main() 호출
│   ├── app.py                  # 저장소와 서비스를 한 번에 만들어 묶음
│   ├── config.py               # 저장 폴더와 파일 이름 (--data-dir)
│   ├── decorators.py           # @handle_errors, @log_call, @timed
│   ├── cli/                    # ① CLI 계층: 입력과 출력
│   │   ├── main.py             #   argparse, 한국어 오류, 종료 코드
│   │   ├── prompts.py          #   대화형 입력 (틀리면 다시 묻기)
│   │   ├── formatter.py        #   표 정렬, 요약 문구
│   │   └── commands/           #   명령 하나 = 파일 하나 (11개)
│   ├── services/               # ② 서비스 계층: 규칙과 계산
│   │   ├── ledger.py           #   추가, 목록, 검색, 수정, 삭제
│   │   ├── report.py           #   월별 요약, 예산
│   │   ├── category.py         #   카테고리 (사용 중 삭제 처리)
│   │   ├── csv_io.py           #   import / export
│   │   ├── backup.py           #   백업, 복구 (보너스)
│   │   └── recurring.py        #   반복 내역 (보너스)
│   ├── storage/                # ③ 저장소 계층: 파일 읽기/쓰기
│   │   ├── jsonl.py            #   한 줄씩 읽기(yield), 덧붙이기, 원자적 교체
│   │   ├── transactions.py     #   거래 (스트리밍, 최신 N건)
│   │   ├── categories.py       #   카테고리 (기본 5개 자동 생성)
│   │   ├── budgets.py          #   예산
│   │   └── recurring.py        #   반복 규칙
│   └── models/                 # ④ 모델 계층: 데이터 모양과 검증
│       ├── transaction.py      #   Transaction 등 dataclass 5개
│       ├── validators.py       #   날짜, 금액, 타입, 카테고리 검사
│       └── errors.py           #   오류 종류와 종료 코드
├── samples/                    # import 예시 CSV (정상, 잘못된 줄 섞임)
├── tests/                      # unittest 32개
├── scripts/                    # 00~17 실습 스크립트, run_all.sh, bench_scale.py
├── docs/
│   ├── SETUP.md                # 환경 세팅
│   ├── logs/                   # 스크립트 출력 (자동)
│   └── screenshots/            # 직접 실행 화면
└── data/                       # 실제 저장 파일 (Git 제외)
```

## 5. 용어 설명 (초보자를 위한 참고)

> 💡 쉽게 말하면: 처음 보는 낱말 사전이에요. 왼쪽에 낱말과 [읽는 법], 오른쪽에 뜻이 있어요. 명령 속 빨간 V는 "여기서 한 칸 띄어요" 표시예요.

이 과제에서 처음 나온 용어·명령만 모았습니다. 터미널, Git, Python 기초(클래스, 예외, JSON)는 앞 과제 README에 있습니다.
([E1-1](https://github.com/ilililililil4319/E1-1) · [E1-2](https://github.com/ilililililil4319/E1-2) · [E1-3](https://github.com/ilililililil4319/E1-3) · [AI-SW1-1](https://github.com/ilililililil4319/AI-SW1-1) · [AI-SW1-2](https://github.com/ilililililil4319/AI-SW1-2))

보는 법: `[ ]` 안은 읽는 법, 붉은 $`\color{red}{\vee}`$ = 띄어쓰기 한 칸, 예) `python3 -m budget_app` → `python3` $`\color{red}{\vee}`$ `-m` $`\color{red}{\vee}`$ `budget_app`

### 5-1. Python 문법

| 용어<br>[읽는 법] | 뜻 |
| --- | --- |
| `@dataclass`<br>`[데이터클래스]` | 필드만 적으면 `__init__`, 비교, 출력을<br>자동으로 만들어 주는 클래스 표시 |
| `field(default_factory=list)`<br>`[필드 디폴트 팩토리]` | 기본값이 리스트일 때. 객체마다<br>새 빈 리스트를 만든다 |
| `slots=True`<br>`[슬롯츠 트루]` | 정해진 필드만 쓰게 해서<br>메모리를 아끼는 dataclass 옵션 |
| `yield`<br>`[일드]` | 값을 하나 내보내고 그 자리에서 멈춤.<br>다음 요청이 오면 이어서 실행 |
| `제너레이터`<br>`[제너레이터]` | `yield`가 있는 함수가 돌려주는 것.<br>값을 하나씩 꺼내 쓴다 (`next()`, `for`) |
| `next(g)`<br>`[넥스트]` | 제너레이터에서 값 하나 꺼내기 |
| `데코레이터`<br>`[데코레이터]` | 함수를 받아 앞뒤에 일을 덧붙인<br>새 함수를 돌려주는 함수 |
| `@log_call("add")`<br>`[앳 로그 콜]` | 함수 위에 붙여 데코레이터를 적용.<br>`run = log_call("add")(run)`과 같다 |
| `functools.wraps`<br>`[펑크툴즈 랩스]` | 감싼 함수도 원래 이름·설명을<br>유지하게 함 (`__wrapped__`로 원본) |
| `타입` $`\color{red}{\vee}`$ `힌트`<br>`[타입 힌트]` | `def f(x: int) -> str`. 무엇을 받고<br>무엇을 돌려주는지 적은 약속 |
| `str` $`\color{red}{\vee}`$ `\|` $`\color{red}{\vee}`$ `None`<br>`[스트 오어 논]` | 문자열 또는 없음 (Python 3.10부터) |
| `Literal["income",` $`\color{red}{\vee}`$<br>`"expense"]`<br>`[리터럴]` | 이 두 값만 허용한다는 타입 |
| `Callable[[int],` $`\color{red}{\vee}`$ `str]`<br>`[콜러블]` | int를 받아 str을 돌려주는 함수 타입 |
| `Iterator[Transaction]`<br>`[이터레이터]` | Transaction을 하나씩 꺼내 주는 것<br>(제너레이터의 타입) |
| `ParamSpec`<br>`[파람 스펙]` | 데코레이터가 원래 함수의 인자 모양을<br>그대로 유지한다고 알리는 타입 |
| `IntEnum`<br>`[인트 이넘]` | 이름 붙은 숫자 묶음<br>(`ExitCode.NOT_FOUND` = 4) |
| `raise` $`\color{red}{\vee}`$ `...` $`\color{red}{\vee}`$ `from` $`\color{red}{\vee}`$ `None`<br>`[레이즈 프롬 논]` | 원래 예외 기록을 숨기고 새 예외만<br>(사용자에게 깔끔한 메시지) |
| `nonlocal`<br>`[논로컬]` | 안쪽 함수에서 바깥 함수의 변수를 바꿈 |

### 5-2. 파일과 데이터

| 용어<br>[읽는 법] | 뜻 |
| --- | --- |
| `JSONL`<br>`[제이슨 엘]` | 한 줄에 JSON 하나. 덧붙이기,<br>한 줄씩 읽기가 쉽다 |
| `CSV`<br>`[씨에스브이]` | 쉼표로 나눈 표. 엑셀로 열린다.<br>칸에 쉼표가 있으면 `"…"`로 감싼다 |
| `UTF-8`<br>`[유티에프 팔]` | 한글을 포함한 글자 저장 방식 |
| `BOM`<br>`[봄]` | 엑셀이 CSV 맨 앞에 붙이는 표시.<br>`utf-8-sig`로 읽으면 지워진다 |
| `append`<br>`[어펜드]` | 파일 맨 끝에 덧붙이기 (`open(…, "a")`) |
| `원자적` $`\color{red}{\vee}`$ `교체`<br>`[원자적 교체]` | 다 되거나 아예 안 되거나. 임시 파일에<br>다 쓴 뒤 한 번에 이름 바꾸기 |
| `os.replace(임시,` $`\color{red}{\vee}`$ `원래)`<br>`[오에스 리플레이스]` | 같은 폴더 안에서 파일 바꾸기.<br>중간 상태가 없다 |
| `tempfile.mkstemp`<br>`[템프파일 엠케이에스템프]` | 겹치지 않는 이름의 임시 파일 만들기 |
| `os.fsync`<br>`[오에스 에프싱크]` | 쓴 내용을 디스크에 확실히 기록 |
| `heapq.nlargest(N,` $`\color{red}{\vee}`$ `…)`<br>`[힙큐 엔라지스트]` | 큰 것 N개만 기억하며 고르기 |
| `zipfile`<br>`[집파일]` | zip 압축 파일 만들기, 풀기 (백업) |
| `stdin` / `stdout` / `stderr`<br>`[스탠다드 인, 아웃, 에러]` | 입력, 정상 출력, 오류 출력 통로 |
| `종료` $`\color{red}{\vee}`$ `코드`<br>`[종료 코드]` | 프로그램이 끝날 때 남기는 숫자.<br>0 = 성공, 그 밖 = 실패 |

### 5-3. 이번 과제에서 새로 쓴 명령

| 명령<br>[읽는 법] | 뜻 |
| --- | --- |
| `python3` $`\color{red}{\vee}`$ `-m` $`\color{red}{\vee}`$ `budget_app` $`\color{red}{\vee}`$<br>`--help`<br>`[파이썬쓰리 대시 엠 버짓 앱 대시대시 헬프]` | 패키지를 프로그램으로 실행<br>(`__main__.py`부터), 사용법 보기 |
| `python3` $`\color{red}{\vee}`$ `-m` $`\color{red}{\vee}`$ `budget_app` $`\color{red}{\vee}`$<br>`list` $`\color{red}{\vee}`$ `--limit` $`\color{red}{\vee}`$ `3`<br>`[파이썬쓰리 대시 엠 버짓 앱 리스트 대시대시 리밋 삼]` | 최신 3건 |
| `python3` $`\color{red}{\vee}`$ `-m` $`\color{red}{\vee}`$ `budget_app` $`\color{red}{\vee}`$<br>`--data-dir` $`\color{red}{\vee}`$ `.demo/x` $`\color{red}{\vee}`$ `list`<br>`[파이썬쓰리 대시 엠 버짓 앱 대시대시 데이터 디어 닷 데모 슬래시 엑스 리스트]` | 다른 저장 폴더 쓰기 |
| `BUDGET_TIMING=1` $`\color{red}{\vee}`$ `python3` $`\color{red}{\vee}`$<br>`-m` $`\color{red}{\vee}`$ `budget_app` $`\color{red}{\vee}`$ `list`<br>`[버짓 타이밍 이퀄 일 파이썬쓰리 대시 엠 버짓 앱 리스트]` | 그 명령에만 환경 변수를 주고 실행<br>(걸린 시간 표시) |
| `printf` $`\color{red}{\vee}`$<br>`'2024-01-15\nexpense\n'` $`\color{red}{\vee}`$<br>`\|` $`\color{red}{\vee}`$ `python3` $`\color{red}{\vee}`$ `-m` $`\color{red}{\vee}`$ `budget_app` $`\color{red}{\vee}`$<br>`add`<br>`[프린트에프 따옴표 … 따옴표]`<br>`[파이프 파이썬쓰리 대시 엠 버짓 앱 애드]` | 키보드 대신 글자를 넣기.<br>`\n` = 엔터 |
| `echo` $`\color{red}{\vee}`$ `$?`<br>`[에코 달러 물음표]` | 바로 앞 명령의 종료 코드 보기 |
| `python3` $`\color{red}{\vee}`$ `-m` $`\color{red}{\vee}`$ `unittest` $`\color{red}{\vee}`$<br>`discover` $`\color{red}{\vee}`$ `-s` $`\color{red}{\vee}`$ `tests` $`\color{red}{\vee}`$ `-t` $`\color{red}{\vee}`$ `.`<br>`[파이썬쓰리 대시 엠 유닛테스트 디스커버 대시 에스 테스츠 대시 티 닷]` | tests 폴더의 테스트 전부 실행 |
| `cut` $`\color{red}{\vee}`$ `-f2-` $`\color{red}{\vee}`$ `app.log`<br>`[컷 대시 에프 이 대시 앱 닷 로그]` | 탭으로 나눈 칸 중 2번째부터 보기 |
| `wc` $`\color{red}{\vee}`$ `-l` $`\color{red}{\vee}`$ `<` $`\color{red}{\vee}`$ `파일`<br>`[더블유씨 대시 엘 꺾쇠 파일]` | 파일 줄 수 (= 거래 수) |
| `time` $`\color{red}{\vee}`$ `명령`<br>`[타임 명령]` | 명령이 걸린 시간 재기 |
| `timeout` $`\color{red}{\vee}`$ `3` $`\color{red}{\vee}`$ `명령`<br>`[타임아웃 삼 명령]` | 3초가 넘으면 멈추기<br>(성능 검사) |
| `bash` $`\color{red}{\vee}`$ `scripts/run_all.sh` $`\color{red}{\vee}`$<br>`07`<br>`[배시 스크립츠 슬래시 런 올 닷 에스에이치 영칠]` | 07번 스크립트부터<br>이어서 실행 |

### 5-4. 헷갈리기 쉬운 명령·개념

| 비교 | 차이 |
| --- | --- |
| `return`<br>`yield` | 한 번에 다 돌려주고 끝<br>하나 내보내고 멈춤, 다음에 이어서 |
| `list(stream())`<br>`heapq.nlargest(10,` $`\color{red}{\vee}`$<br>`stream())` | 전부 메모리에 (10만 건 48 MB)<br>10건만 기억 (182 KB) |
| `JSON`<br>`JSONL` | 파일 전체가 하나 (`[…]`), 통째로 읽기<br>한 줄 = 하나, 한 줄씩 읽기 |
| `open(f,` $`\color{red}{\vee}`$ `"a")`<br>`open(f,` $`\color{red}{\vee}`$ `"w")` | 끝에 덧붙이기 (add, import)<br>처음부터 새로 쓰기 (내용 사라짐) |
| `os.rename`<br>`os.replace` | 대상이 있으면 Windows에서 실패<br>대상이 있어도 덮어씀 (어디서나) |
| `stdout`<br>`stderr` | 결과 (`>`로 파일에 저장됨)<br>[오류], [경고] (`2>`로 따로) |
| `python`<br>`python3` | Windows, 미션 예시<br>WSL Ubuntu (이 README의 명령) |
| `@timed` 위에 `@log_call`<br>(쌓는 순서) | 아래 것이 먼저 감싼다:<br>`log_call(timed(run))` |
| `dict`<br>`@dataclass` | 키 이름 오타를 실행해야 앎<br>필드가 정해져 있고 타입 힌트로 검사 |
| 종료 코드 `1`<br>`2`<br>`4` | 입력값이 틀림 (날짜, 금액)<br>명령 형식이 틀림 (옵션 이름, 빠진 값)<br>찾는 데이터가 없음 (id) |
| `--from` (search, export)<br>`--from` (import) | 시작 날짜<br>가져올 CSV 파일 (미션이 정한 이름) |

## 6. 기술 스택 및 실행 환경

> 💡 쉽게 말하면: 어떤 컴퓨터와 프로그램으로 만들고 실행했는지 적은 곳이에요. 따로 설치할 라이브러리는 하나도 없어요.
>
> 예) 윈도우 안의 Ubuntu[우분투] 26.04, Python[파이썬] 3.14.4, Git[깃] 2.53.0

| 도구 | 버전 (노트북 실행 결과, [00_env.md](docs/logs/00_env.md)) |
| --- | --- |
| 운영체제 | Windows + WSL2 Ubuntu 26.04.1 LTS |
| Python | 3.14.4 (미션: 3.10 이상,<br>3.13에서도 확인) |
| Git | 2.53.0 |
| 외부 라이브러리 | 없음 (`requirements.txt` 없음, pip 설치 없음) |
| 편집기 | VS Code (WSL 연결) |

쓰는 표준 라이브러리: `argparse`, `json`, `csv`, `dataclasses`, `typing`, `enum`, `heapq`, `collections`, `tempfile`, `os`, `zipfile`, `calendar`, `datetime`, `unicodedata`, `functools`, `time`, `unittest`.

## 7. 사용 자료·이미지 및 출처

> 💡 쉽게 말하면: 예시 거래는 제가 직접 만든 가짜 기록이에요. 대량 데이터(10만 건)는 프로그램이 같은 규칙(시드 42)으로 만들어서, 몇 번을 돌려도 똑같이 나와요.

| 자료 | 쓰임 | 비고 |
| --- | --- | --- |
| `samples/import.csv` | 예시 거래 12건<br>(2024년 1~2월) | 직접 만든 예시.<br>미션 결과 예시의 금액 규모 |
| `samples/import_bad.csv` | 잘못된 줄 5개 섞인 CSV | import 오류 처리 확인 |
| 대량 데이터 | 1천·1만·10만 건 | `bench_scale.py`가 시드 42로<br>만듦 (다시 돌려도 같음) |
| 이미지 | 없음 | 콘솔 프로그램 |

## 8. 검증 방법 및 핵심 개념 요약

> 💡 쉽게 말하면: "된다"고 말로만 하지 않고, 실행한 기록으로 보여 주는 방법이에요. 요구사항 하나마다 스크립트 하나가 명령과 결과를 기록 파일에 자동으로 남겨요.
>
> 예) `bash scripts/run_all.sh`[배시 스크립츠 런 올] 한 줄 → 기록 파일 18개, 확인 95개 모두 ✅

#### 검증 원칙

1. 요구사항 하나 = 스크립트 하나(`scripts/NN_*.sh`). 명령, 출력, 종료 코드가 `docs/logs/NN_*.md`에 자동 기록된다.
2. 스크립트마다 따로 저장 폴더(`.demo/NN`)를 비우고 시작해서, 몇 번을 돌려도 같은 결과가 나온다. 내 `data/`는 건드리지 않는다.
3. 대화형 입력은 `printf '…' |`로 넣고, 프로그램이 입력값을 화면에 다시 써서 로그에서도 무엇을 쳤는지 보인다.
4. 일부러 오류를 내는 실습(`try`)은 0이 아닌 종료 코드여야 통과한다.
5. 단위 테스트 32개(`python3 -m unittest`)가 검증 함수, 원자적 저장, CLI 전체 흐름을 확인한다.

| 핵심 질문 | 확인 결과 | 증거 |
| --- | --- | --- |
| Q1 파일 저장, CRUD | 파일 3개 자동 생성, 수정·삭제 후<br>임시 파일 남지 않음 | [03](docs/logs/03_storage.md), [06](docs/logs/06_update_delete.md) |
| Q2 계층 책임 | models, storage → cli, services<br>import 0개 | [14](docs/logs/14_modules.md) |
| Q3 제너레이터 | `stream()`은 제너레이터 함수,<br>10만 건 메모리 182 KB | [05](docs/logs/05_list.md), [16](docs/logs/16_scale.md) |
| Q4 데코레이터 | 11개 명령 파일 모두 적용,<br>app.log에 종료 코드 기록 | [12](docs/logs/12_decorator.md) |
| Q5 타입 힌트 | 모든 함수에 반환 타입,<br>`mypy --strict` 문제 0개 (클라우드) | [14](docs/logs/14_modules.md) |

## 9. 전체 작업 순서 (STEP)

> 💡 쉽게 말하면: 집을 지을 때 기초부터 올리듯, 아래층(모델 → 저장소)부터 만들고 명령을 하나씩 얹었어요. 기능 묶음마다 branch[브랜치](작업용 가지)를 따로 만들어 작업한 뒤 main[메인]에 합쳤어요.

| STEP | 작업 | 증빙 |
| --- | --- | --- |
| 1 | 모델(dataclass), 입력 검증 | `Feat: 데이터 모델…`<br>[02_model.md](docs/logs/02_model.md) |
| 2 | JSONL 저장소: 스트리밍, 원자적 교체 | [03_storage.md](docs/logs/03_storage.md) |
| 3 | 데코레이터 3개 | [12_decorator.md](docs/logs/12_decorator.md) |
| 4 | CLI 뼈대, add, list | [04_add.md](docs/logs/04_add.md),<br>[05_list.md](docs/logs/05_list.md) |
| 5 | 브랜치 `feature/crud-search`:<br>update, delete, search | [06](docs/logs/06_update_delete.md), [07](docs/logs/07_search.md) |
| 6 | 브랜치 `feature/report`:<br>summary, budget, category | [08](docs/logs/08_summary.md), [09](docs/logs/09_budget.md),<br>[10](docs/logs/10_category.md) |
| 7 | 브랜치 `feature/csv`: import, export | [11_import_export.md](docs/logs/11_import_export.md) |
| 8 | 브랜치 `feature/bonus`: 백업, 반복 내역 | [15_bonus.md](docs/logs/15_bonus.md) |
| 9 | 테스트, 실습 스크립트, 성능 측정 | [14](docs/logs/14_modules.md), [16](docs/logs/16_scale.md) |
| 10 | 내 PC 실행, 캡처, README | [00_env.md](docs/logs/00_env.md),<br>[17_git.md](docs/logs/17_git.md) |

## 10. 작업 흐름도

> 💡 쉽게 말하면: 9장의 작업 순서를 그림 세 줄로 그린 것이에요. ① 아래층 만들기 → ② 명령 추가 → ③ 보너스와 검증.

```mermaid
%%{init: {'flowchart': {'htmlLabels': false, 'padding': 24}}}%%
flowchart TB
    subgraph R1["① 아래 계층부터 (main)"]
        direction LR
        A["모델<br/>입력 검증"] --> B["JSONL 저장소<br/>스트리밍"] --> C["데코레이터<br/>CLI add, list"]
    end
    subgraph R2["② 명령 추가 (feature 브랜치 3개)"]
        direction LR
        D["수정, 삭제<br/>검색"] --> E["요약, 예산<br/>카테고리"] --> F["CSV 가져오기<br/>내보내기"]
    end
    subgraph R3["③ 보너스와 검증 (feature/bonus, main)"]
        direction LR
        G["백업 복구<br/>반복 내역"] --> H["테스트 32개<br/>스크립트 18개"] --> I["성능 측정<br/>README"]
    end
    R1 --> R2 --> R3
```

## 11. 구조도

> 💡 쉽게 말하면: 명령 하나가 프로그램 안에서 어떤 길로 지나가는지 그린 지도예요. 터미널 → 문지기(오류 처리) → 명령 → 규칙 → 창고 → 파일 순서로 내려가요.
>
> 예) `summary`[서머리]는 파일을 한 줄씩 읽어 이번 달 것만 골라 합계를 더한 뒤 화면에 보여 줘요.

계층 (위 → 아래로만 부른다). 명령 함수는 `AppContext` 하나만 받아서 필요한 서비스를 꺼내 쓴다.

```mermaid
%%{init: {'flowchart': {'htmlLabels': false, 'padding': 24}}}%%
flowchart TB
    U["터미널<br/>명령, 입력"] --> M["cli/main.py<br/>argparse"]
    M --> H["@handle_errors<br/>오류, 종료 코드"]
    H --> C["cli/commands<br/>@log_call @timed"]
    C --> S["services<br/>규칙과 계산"]
    S --> ST["storage<br/>파일 읽기 쓰기"]
    ST --> F["data 폴더<br/>JSONL 3개"]
    MD["models<br/>dataclass, 검증"] -.-> S
    MD -.-> ST
```

`summary --month 2024-01` 한 번의 흐름 (거래는 한 건씩 흘러가고, 합계만 남는다).

```mermaid
%%{init: {'flowchart': {'htmlLabels': false, 'padding': 24}}}%%
flowchart TB
    subgraph G1["① 읽기: 한 줄씩 (yield)"]
        direction LR
        F1["transactions<br/>.jsonl"] -->|"한 줄"| J["iter_numbered<br/>json.loads"] -->|"dict"| T["Transaction<br/>from_dict 검증"] -->|"이번 달만"| P["filtered<br/>조건 함수"]
    end
    subgraph G2["② 계산과 출력"]
        direction LR
        A["합계 더하기<br/>Counter"] --> B["TOP N 정렬<br/>예산 사용률"] --> O["formatter<br/>요약 문구"] --> SC["화면"]
    end
    G1 --> G2
```

#### 설계 노트

| 결정 | 이유 |
| --- | --- |
| 명령 하나 = 파일 하나<br>(`cli/commands/`) | 명령을 추가해도 다른 파일은 그대로,<br>`commands/__init__.py`에 한 줄만 |
| 검증 함수는 `validators.py`<br>한 곳에 | add, update, import가<br>같은 규칙을 쓴다 |
| 파일에서 읽을 때도 검증<br>(`from_dict`) | 손으로 고친 파일, 깨진 줄이<br>프로그램 안으로 들어오지 않게 |
| 수정·삭제는 임시 파일 →<br>`os.replace` | 쓰는 도중 멈춰도 원래 파일이 그대로 |
| 오류는 `AppError`<br>(원인, 힌트, 종료 코드)<br>하나로 | `@handle_errors`가 한 곳에서<br>같은 모양으로 출력 |
| 한글 폭을 2칸으로 계산 | `len()`으로 맞추면 한글이 있는 줄이 밀림 |

## 12. 핵심 실습 결과

> 💡 쉽게 말하면: 미션의 요구사항마다 "실제로 해 보니 이렇게 나왔다"를 보여 주는 장이에요. 🤖는 스크립트가 자동으로 실행한 기록, 📸는 제가 키보드로 직접 실행한 화면이에요.
>
> 예) 날짜에 2024-13-40(13월 40일)을 넣으면 → "[오류] 날짜 형식이 올바르지 않습니다" + 힌트 → 날짜 칸만 다시 물어요 (12-4).

이 장의 결과는 두 가지 방식으로 남겼습니다.

| 표시 | 무엇인가 | 숫자가 다를 수 있는 이유 |
| --- | --- | --- |
| 🤖 자동 실행<br>로그 | 스크립트가 `.demo/NN`에서<br>실행한 명령과 출력<br>(`docs/logs/`) | 예시 CSV(2024년)로<br>매번 새로 시작한다.<br>시간은 매번 조금 다르다 |
| 📸 직접 실행<br>화면 | 내가 터미널에서<br>키보드로 직접 입력 | 내 `data/`의<br>실제 기록이 보인다 |

### 12-1. 실행 방법과 --help (요구사항 1)

🤖 [01_run_help.md](docs/logs/01_run_help.md) — 명령 17개(하위 명령 포함) 모두 `--help` 종료 코드 0, 옵션은 `--limit`, `--month`처럼 리눅스 표준 `--` 형식.

```text
$ python3 -m budget_app list --help
사용법: python -m budget_app list [-h] [--data-dir DIR] [--limit LIMIT]

최신 거래부터 보여 줍니다. 날짜가 같으면 나중에 추가한 거래가 위입니다.
```

### 12-2. 데이터 모델과 입력 검증 (요구사항 2)

🤖 [02_model.md](docs/logs/02_model.md) — `Transaction`은 dataclass(필드 7개), 클래스는 모두 24개(dataclass 8개, 저장소 4개, 서비스 6개, 오류 5개, 명령 해석 1개).

```text
parse_date('2024-13-40') -> [오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
parse_amount('-5') -> [오류] 금액은 0보다 커야 합니다.
parse_type('spend') -> [오류] 허용되지 않은 타입입니다: spend
```

### 12-3. 저장 정책: 파일 3개, 처음 실행 (요구사항 3)

🤖 [03_storage.md](docs/logs/03_storage.md) — 파일이 없으면 만들고 안내, 카테고리가 비면 기본 5개 자동 생성(안 A), `--data-dir`로 폴더 변경.

```text
$ python3 -m budget_app category list
[안내] 저장 파일을 새로 만들었습니다: .demo/03/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, salary, etc
```

### 12-4. add: 대화형 추가 (요구사항 4)

🤖 [04_add.md](docs/logs/04_add.md) — 틀린 칸은 원인과 힌트를 보여 주고 그 칸만 다시 묻는다. 입력이 중간에 끝나면 저장하지 않는다(종료 코드 1).

```text
날짜(YYYY-MM-DD): 2024-13-40
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15 (2024-13-40는 없는 날짜입니다. 월은 01~12, 일은 그 달의 말일까지)
날짜(YYYY-MM-DD): 2024-01-16
…
카테고리(food, transport, rent, salary, etc): foood
[오류] 등록되지 않은 카테고리입니다: foood
[힌트] 등록된 카테고리: food, transport, rent, salary, etc / 새로 만들려면: python -m budget_app category add
…
[저장 완료] id=TX-000003
```

📸 직접 실행 (노트북, 내 `data/`): 날짜를 일부러 틀린 뒤 다시 입력

<img src="docs/screenshots/add.png" alt="add 대화형 입력: 날짜 오류 후 재입력, 저장 완료" width="720">

### 12-5. list: 최신순, 스트리밍 (요구사항 5)

🤖 [05_list.md](docs/logs/05_list.md) — 기본 10건, `--limit 0`이면 전부. `stream()`은 제너레이터 함수이고 `next()`로 한 건씩 꺼내진다.

```text
$ python3 -m budget_app list --limit 3
ID        | 날짜       | 타입    | 카테고리  |    금액 | 메모          | 태그
----------+------------+---------+-----------+---------+---------------+-------
TX-000012 | 2024-02-20 | expense | transport |  20,000 | 교통카드 충전 |
TX-000011 | 2024-02-14 | expense | etc       |  30,000 | 선물          |
TX-000010 | 2024-02-05 | expense | rent      | 150,000 | 월세          | 고정비
(3건 표시, 최신순, 최대 3건)
```

📸 직접 실행 (노트북, 내 `data/`): 오늘 넣은 거래 2건이 맨 위, 한글 메모가 있어도 세로줄이 맞음

<img src="docs/screenshots/list.png" alt="list --limit 5 실행 화면" width="720">

### 12-6. update / delete (요구사항 6)

🤖 [06_update_delete.md](docs/logs/06_update_delete.md) — update는 옵션 방식(안 A)으로 고정. 없는 id는 "없는 데이터" + 종료 코드 4, 파일은 그대로.

```text
$ python3 -m budget_app update --id TX-000004 --amount 13000 --memo 김밥
[수정 완료] id=TX-000004 (바뀐 항목: amount, memo)
  전: TX-000004 | 2024-01-08 | expense | food | 12,000 | 김밥과 라면 #meal
  후: TX-000004 | 2024-01-08 | expense | food | 13,000 | 김밥 #meal
$ python3 -m budget_app delete --id TX-000001   (두 번째)
[오류] 없는 데이터입니다: id=TX-000001
[힌트] list 또는 search 명령으로 id를 확인하세요.
```

### 12-7. search (요구사항 7)

🤖 [07_search.md](docs/logs/07_search.md) — 조건은 모두 AND, 결과는 최신순, 시작일이 종료일보다 늦으면 오류.

```text
$ python3 -m budget_app search --type income -q 월급
TX-000009 | 2024-02-05 | income | salary | 3,000,000 | 2월 월급 |
TX-000002 | 2024-01-05 | income | salary | 3,000,000 | 1월 월급 |
(2건 찾음, 최신순)
```

### 12-8. summary (요구사항 8)

🤖 [08_summary.md](docs/logs/08_summary.md) — 총수입·총지출·잔액·TOP N, 금액이 같으면 이름순(실행할 때마다 같은 순서), 거래가 없는 달은 "데이터 없음".

```text
$ python3 -m budget_app summary --month 2024-07
[2024-07 요약] 데이터 없음 (이 달의 거래가 0건입니다)
```

### 12-9. budget (요구사항 9)

🤖 [09_budget.md](docs/logs/09_budget.md) — 사용률 80% 이상이면 [주의], 100% 초과면 [경고]. 같은 달을 다시 정하면 덮어쓴다.

```text
$ python3 -m budget_app budget list
월      |      예산 |      지출 | 사용률 | 상태
--------+-----------+-----------+--------+-----
2024-01 | 200,000원 | 224,000원 | 112.0% | 초과
2024-02 | 220,000원 | 211,000원 |  95.9% | 주의
```

📸 직접 실행: 맨 위 대표 사진 ([summary.png](docs/screenshots/summary.png), 예산 200,000원 설정 후 summary)

### 12-10. category (요구사항 10)

🤖 [10_category.md](docs/logs/10_category.md) — 쓰는 거래가 있으면 삭제를 막고, `--replace`를 주면 거래를 옮긴 뒤 삭제.

```text
$ python3 -m budget_app category remove --name food
[오류] 'food' 카테고리를 쓰는 거래가 5건 있어 삭제할 수 없습니다.
[힌트] 다른 카테고리로 옮기며 삭제하려면: category remove --name food --replace etc
$ python3 -m budget_app category remove --name etc --replace cafe
[삭제 완료] category=etc (거래 2건을 cafe(으)로 옮김)
```

### 12-11. import / export (요구사항 11)

🤖 [11_import_export.md](docs/logs/11_import_export.md) — 잘못된 줄은 줄 번호와 이유를 보여 주고 건너뜀. 내보낸 파일을 새 폴더에 다시 가져와도 요약이 같다(왕복 확인).

```text
$ python3 -m budget_app import --from samples/import_bad.csv
[완료] imported=2, skipped=5
  새 id: TX-000013 ~ TX-000014
  - 3번째 줄 건너뜀: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
  - 4번째 줄 건너뜀: 허용되지 않은 타입입니다: spend
  - 5번째 줄 건너뜀: 등록되지 않은 카테고리 'pet'
  - 6번째 줄 건너뜀: 금액은 0보다 커야 합니다.
  - 7번째 줄 건너뜀: 금액은 숫자로 입력해야 합니다: abc
$ python3 -m budget_app export --out .demo/export-2024-01.csv --month 2024-01
[완료] .demo/export-2024-01.csv (7 records)
```

### 12-12. 데코레이터 (공통 요구사항 1)

🤖 [12_decorator.md](docs/logs/12_decorator.md)

```python
@log_call("list", log_path)   # 2) 바깥: app.log에 명령, 종료 코드, 시간
@timed                        # 1) 안쪽: 걸린 시간 측정
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    txs = ctx.ledger.latest(args.limit)   # 이 명령이 하는 일만
```

```text
$ cut -f2- .demo/12/app.log
import	0	0.9ms
list	0	0.6ms
delete	4	0.3ms
```

### 12-13. 예외 처리와 종료 코드 (공통 요구사항 2)

🤖 [13_errors.md](docs/logs/13_errors.md) — 어떤 오류에도 Traceback(스택트레이스)이 없다. 손상된 줄은 [경고] 후 건너뛰고 나머지는 계속 읽는다.

| 종료 코드 | 언제 | 예 |
| --- | --- | --- |
| 0 | 정상 | `list` |
| 1 | 입력값 오류 | `summary --month 2024-13` |
| 2 | 명령 형식 오류 | `list --limit abc`, `frob` |
| 3 | 파일 오류 | `--data-dir`에 파일 이름 |
| 4 | 없는 데이터 | `delete --id TX-000123` |
| 5 | 예상 못 한 오류 | (버그, `BUDGET_DEBUG=1`로 자세히) |
| 130 | Ctrl + C | 입력 중 중단 |

### 12-14. 모듈화와 타입 힌트 (공통 요구사항 3)

🤖 [14_modules.md](docs/logs/14_modules.md) — 파이썬 파일 39개(4계층), 모든 함수에 반환 타입, 단위 테스트 32개 통과.

```text
ReportService.monthly {'month': <class 'str'>, 'top': <class 'int'>, 'return': <class 'budget_app.models.transaction.MonthlySummary'>}
```

## 13. 보너스 과제

> 💡 쉽게 말하면: 필수는 아니지만 더 한 것 4가지예요. backup[백업] = 사진 찍어 두기처럼 지금 상태 저장, recurring[리커링] = 월세처럼 매달 같은 기록 자동 만들기, 표 정렬 = 한글이 있어도 세로줄 맞추기, 원자성 = 저장이 중간에 망가지지 않게.

🤖 [15_bonus.md](docs/logs/15_bonus.md)

| 과제 | 수행 내용 | 확인 결과 |
| --- | --- | --- |
| ✅ 1. 백업 | `backup create`: 저장 파일 4개를<br>`backup-YYYYMMDD-HHMMSS.zip`으로,<br>`backup restore`: 복구 전 자동 안전 백업 | 삭제한 TX-000001이<br>복구 후 다시 보임 |
| ✅ 2. 반복 내역 | `recurring add/list/remove/apply`,<br>31일 규칙은 짧은 달에 말일로 | 같은 달 두 번 적용해도<br>1건, 4월은 04-30 |
| ✅ 3. 표 정렬 | `formatter.py`: 한글 2칸 계산<br>(`unicodedata`), 긴 칸은 `…` | 모든 줄의 `\|` 위치가 같음 |
| ✅ 4. 저장 원자성 | 임시 파일(`mkstemp`) → `fsync` →<br>`os.replace`, 실패하면 임시 파일 삭제 | 중간 오류 테스트에서<br>원래 파일 그대로 |

## 14. 로컬 실행 방법

> 💡 쉽게 말하면: 다른 사람이 제 프로그램을 자기 컴퓨터에서 직접 돌려 보는 방법이에요. 요리책 레시피처럼 위에서부터 그대로 따라 치면 돼요.
>
> 예) 먼저 `wsl`[더블유에스엘]로 Ubuntu에 들어간 뒤, 저장소 폴더에서 `python3 -m budget_app --help`[대시대시 헬프]

처음 한 번은 [docs/SETUP.md](docs/SETUP.md)를 따라 합니다. 설치할 라이브러리는 없습니다.

```bash
cd ~/codyssey
git clone git@github.com:ilililililil4319/AI-SW2-1.git
cd AI-SW2-1
python3 -m budget_app --help
```

#### 주요 명령 예시

```bash
python3 -m budget_app add                                   # 대화형 추가
python3 -m budget_app list --limit 5
python3 -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food
python3 -m budget_app search -q 점심 --tag meal --type expense
python3 -m budget_app summary --month 2024-01 --top 3
python3 -m budget_app budget set --month 2024-01 --amount 500000
python3 -m budget_app budget list
python3 -m budget_app category add --name cafe              # --name 없으면 대화형
python3 -m budget_app category remove --name etc --replace food
python3 -m budget_app update --id TX-000004 --amount 13000 --memo 김밥
python3 -m budget_app delete --id TX-000004
python3 -m budget_app import --from samples/import.csv
python3 -m budget_app export --out jan.csv --month 2024-01
python3 -m budget_app backup create
python3 -m budget_app recurring apply --month 2024-03
```

Windows PowerShell에서 Python을 직접 쓰면 `python3` 대신 `python`(미션 예시와 같음).

실습 스크립트 (증거 로그 만들기):

```bash
bash scripts/run_all.sh      # 00~17 → "완료!"
bash scripts/run_all.sh 07   # 07번부터 이어서
python3 -m unittest discover -s tests -t . -v
```

개인 PC 의존성 주의: Python 3.10 이상, WSL은 `~/codyssey`(Ubuntu 폴더)에 clone, 표 정렬은 한글을 2칸으로 그리는 터미널(VS Code 터미널)에서 맞게 보인다.

## 15. 환경 변수 및 설정

> 💡 쉽게 말하면: 기록이 어디에, 어떤 모양으로 저장되는지와, CSV[씨에스브이] 파일의 칸 순서를 정한 곳이에요.
>
> 예) 기록 1건 = 한 줄: `{"date":"2024-01-15","amount":15000,"category":"food"}` 처럼 이름표(date[데이트], amount[어마운트])를 붙여 적어요.

#### 저장 파일 위치와 형식

기본 폴더 `./data/` (실행한 위치 기준). 우선순위: `--data-dir` 옵션 > 환경 변수 `BUDGET_DATA_DIR` > `./data`

| 파일 | 형식 (한 줄 예) |
| --- | --- |
| `transactions.jsonl`<br>(필수) | `{"id":"TX-000001","type":"expense",`<br>`"date":"2024-01-15","amount":15000,`<br>`"category":"food","memo":"점심","tags":["meal"]}` |
| `categories.jsonl`<br>(필수) | `{"name":"food"}` |
| `budgets.jsonl`<br>(필수) | `{"month":"2024-01","amount":500000}` |
| `recurring.jsonl`<br>(보너스) | `{"id":"RC-001","day":25,"type":"income",…,`<br>`"applied":["2024-03"]}` |
| `app.log` | 실행 기록 (탭 구분): 시각, 명령,<br>종료 코드, 걸린 시간 |
| `backups/` | `backup-20261213-193554.zip` |

#### 거래 필드 규칙

| 필드 | 규칙 |
| --- | --- |
| `id` | `TX-` + 6자리 번호, 자동. 지운 번호 중<br>가장 큰 번호 다음부터 (중간 번호는 재사용 안 함) |
| `type` | `income` 또는 `expense` (대소문자 무시) |
| `date` | `YYYY-MM-DD`, 달력에 있는 날짜만 |
| `amount` | 양의 정수 (쉼표, "원" 허용: `15,000원`) |
| `category` | 등록된 카테고리만 (한글, 영문, 숫자,<br>`_`, `-` 1~20자, 영문은 소문자로) |
| `memo`, `tags` | 선택. 메모 100자, 태그는 쉼표 구분<br>(중복·빈칸 제거) |

#### import / export CSV 스키마 (고정)

UTF-8, 헤더 포함, 줄 끝 LF. 엑셀에서 저장한 BOM 붙은 UTF-8도 가져올 수 있다.

| column | required | 설명 |
| --- | --- | --- |
| `date` | Y | YYYY-MM-DD |
| `type` | Y | income / expense |
| `category` | Y | 등록된 카테고리 |
| `amount` | Y | 양수 정수 |
| `memo` | N | 문자열 |
| `tags` | N | 쉼표(,) 구분 문자열<br>(칸 안에 쉼표가 있으니 `"meal,회식"`) |

```text
date,type,category,amount,memo,tags
2024-01-12,expense,food,18000,팀 점심,"meal,회식"
```

#### 환경 변수, 기본값

| 이름 | 값 / 뜻 |
| --- | --- |
| `BUDGET_DATA_DIR` | 저장 폴더 (스크립트는 `.demo/NN`) |
| `BUDGET_TIMING=1` | 명령마다 걸린 시간을 stderr에 |
| `BUDGET_DEBUG=1` | 예상 못 한 오류의 자세한 내용 |
| `list --limit` 기본 | 10 (`0` = 전부) |
| `search --limit` 기본 | 20 |
| `summary --top` 기본 | 3 |
| 예산 주의 기준 | 80% (`services/report.py` `WARN_RATE`) |
| 기본 카테고리 | food, transport, rent, salary, etc |

## 16. 실습 중 발생한 오류와 해결

> 💡 쉽게 말하면: 제가 실제로 겪은 실수 6가지를 탐정처럼 푼 기록이에요. 문제 → 원인 가설(범인 추측) → 확인(증거 찾기) → 해결 순서예요.
>
> 예) 10만 건에서 1.7초 걸림 → 줄마다 하는 날짜 검사가 무겁다고 추측 → 확인해 보니 맞음 → 가벼운 방법으로 바꿔 약 2배 빨라짐 (16-5).

### 16-1. 내보낸 CSV의 헤더 검사가 실패 (줄 끝 `\r\n`)

| 단계 | 내용 |
| --- | --- |
| 문제 | `11_import_export.sh`의 "export 헤더 고정" 확인만 ❌.<br>`cat`으로 보면 헤더가 정확히 맞았다 |
| 원인 가설 | 눈에 안 보이는 글자가 줄 끝에 붙었다 |
| 확인 | `csv.writer`의 기본 줄 끝이 `\r\n`(Windows 방식).<br>`grep -x`(줄 전체 일치)는 `\r`까지 비교한다 |
| 해결 | `csv.writer(fp, lineterminator="\n")`로 리눅스 방식.<br>가져오기는 둘 다 읽히므로 그대로 ✅ |

### 16-2. 타입 검사에서 "list is not valid as a type"

| 단계 | 내용 |
| --- | --- |
| 문제 | `mypy --strict`가 `categories.py`에서<br>`Function "CategoryStore.list" is not valid as a type` ❌ |
| 원인 가설 | 클래스 안에 `def list(self)`를 만들어서,<br>같은 클래스의 `-> list[str]`이 내 메서드를 가리킨다 |
| 확인 | 같은 오류가 `list` 메서드가 있는 클래스 3개에서만 |
| 해결 | 이름을 `names()`, `entries()`, `rules()`,<br>`with_counts()`로 바꿈 → 문제 0개 ✅<br>(타입 힌트가 실행 전에 찾아 준 실수) |

### 16-3. 손상된 줄 경고의 줄 번호가 실제와 다름

| 단계 | 내용 |
| --- | --- |
| 문제 | 16번째 줄이 깨졌는데 경고는 "15번째 거래" ❌ |
| 원인 가설 | 줄 번호를 "읽은 거래 수"로 셌다 |
| 확인 | 앞에 JSON이 아닌 줄이 하나 있으면 1씩 밀림 |
| 해결 | `iter_numbered()`가 (파일 줄 번호, dict)를 함께<br>내보내게 바꿈 → 경고가 파일 줄 번호와 일치 ✅ |

### 16-4. 요약의 TOP 금액 칸이 한 칸씩 어긋남

| 단계 | 내용 |
| --- | --- |
| 문제 | `150,000원`과 `39,000원`의 끝이 안 맞았다 ❌ |
| 원인 가설 | 폭을 `len()`으로 셌다 |
| 확인 | "원"은 한글이라 터미널에서 2칸인데 `len()`은 1 |
| 해결 | 금액 칸도 `display_width()`(한글 2칸)로 계산 ✅ |

### 16-5. 10만 건에서 모든 명령이 약 1.7초

| 단계 | 내용 |
| --- | --- |
| 문제 | 첫 측정: 10만 건 list 1,748 ms, summary 1,215 ms |
| 원인 가설 | 한 줄마다 하는 검증이 무겁다 |
| 확인 | 날짜 검사의 `datetime.strptime`이 줄마다 실행 |
| 해결 | 정규식으로 모양을 보고, 날짜는 숫자로 바꿔<br>`calendar.monthrange`로 말일만 확인<br>→ 779 ms, 742 ms (약 2배 빨라짐) ✅ |

### 16-6. 권한 오류 실습이 실패하지 않음

| 단계 | 내용 |
| --- | --- |
| 문제 | `chmod 444`로 읽기 전용을 만들었는데<br>`budget set`이 성공 ❌ (클라우드) |
| 원인 가설 | root 사용자는 권한을 무시하고 쓴다 |
| 확인 | `id -un` → root |
| 해결 | 사용자와 상관없이 재현되는 파일 오류로 바꿈:<br>`--data-dir`에 폴더 대신 파일 이름 →<br>"파일을 만들 수 없습니다" + 종료 코드 3 ✅ |

## 17. AI(Claude) 사용 로그 요약

> 💡 쉽게 말하면: 인공지능 Claude[클로드]를 어디에 썼는지 솔직하게 적은 곳이에요. 코드 초안은 Claude, 선택(저장 방식 등)과 실행·기록·사진은 제가 했어요.

| 사용 작업 | 이유 | 검증 방법 |
| --- | --- | --- |
| 코드 초안 (계층 4개,<br>명령 11개, 데코레이터) | 구조를 빨리 잡고<br>주석으로 공부하려고 | 단위 테스트 32개,<br>코드를 열어 내 말로 설명 |
| 실습 스크립트 18개,<br>성능 측정 | 요구사항마다<br>증거를 자동으로 | 내 PC에서<br>실행한 로그만 제출 |
| README, 학습 자료 | 기록 형식 통일 | 로그의 실제 숫자로 채움 |
| 오류 원인 분석 (16장) | 원인 가설 세우기 | `grep -x`, mypy,<br>측정 숫자로 직접 확인 |

- 저장 형식(JSONL), update 방식(옵션), 빈 카테고리 처리(기본 자동 생성), 보너스 범위(4개 모두)는 미션의 선택지 중에서 골랐다.
- 코드 초안은 Claude가 썼다. 커밋은 내 이름으로 Claude가 올렸고, 실행 로그와 캡처는 내가 직접 했다.

## 18. 기능요구사항 대비 결과

> 💡 쉽게 말하면: 숙제 검사표예요. 미션의 요구사항마다 "어디에 만들었고, 어떤 기록으로 확인했는지"를 한 줄씩 적고 ✅ 표시했어요.

자체 체크리스트입니다. 시연 끝에 이 표를 같이 봅니다.

| 요구사항 | 구현 위치 | 결과 |
| --- | --- | --- |
| 1. `python -m budget_app`<br>`<command>` | `__main__.py`, `cli/main.py` | ✅ [01](docs/logs/01_run_help.md) |
| 1. 모든 명령 `--help` | argparse (17개 확인) | ✅ [01](docs/logs/01_run_help.md) |
| 1. add는 대화형,<br>나머지는 옵션 | `prompts.py`, 각 명령 파일 | ✅ [04](docs/logs/04_add.md) |
| 2. 필드 7개, dataclass | `models/transaction.py` | ✅ [02](docs/logs/02_model.md) |
| 2. 클래스 2개 이상 | 24개 | ✅ [02](docs/logs/02_model.md) |
| 2. 입력 검증 (날짜, 금액,<br>type, category) | `validators.py`,<br>재입력 `ask()` | ✅ [04](docs/logs/04_add.md) |
| 3. JSONL, 파일 3개,<br>`./data`, `--data-dir` | `config.py`, `storage/` | ✅ [03](docs/logs/03_storage.md) |
| 3. 처음 실행 안내,<br>빈 카테고리 (안 A) | `app.py init_storage` | ✅ [03](docs/logs/03_storage.md) |
| 4. add: 등록된 카테고리,<br>id 출력 | `commands/add.py` | ✅ [04](docs/logs/04_add.md) |
| 5. list 최신순, `--limit`,<br>제너레이터 | `repo.latest()` | ✅ [05](docs/logs/05_list.md) |
| 6. delete, update(안 A),<br>없는 id, 원자적 교체 | `update.py`, `delete.py`,<br>`rewrite_atomic` | ✅ [06](docs/logs/06_update_delete.md) |
| 7. search 조건 5종,<br>최신순, 스트리밍 | `search.py`, `SearchFilter` | ✅ [07](docs/logs/07_search.md) |
| 8. summary 수입, 지출, 잔액,<br>TOP N, 데이터 없음 | `services/report.py` | ✅ [08](docs/logs/08_summary.md) |
| 9. budget set, 사용률,<br>초과 경고, 영구 저장 | `budget.py`, `formatter.py` | ✅ [09](docs/logs/09_budget.md) |
| 10. category add/list/remove,<br>사용 중 처리 | `services/category.py` | ✅ [10](docs/logs/10_category.md) |
| 11. import/export,<br>기간 조건 필수, 스키마 | `services/csv_io.py` | ✅ [11](docs/logs/11_import_export.md) |
| 공통 1. 데코레이터 | `decorators.py` (3개) | ✅ [12](docs/logs/12_decorator.md) |
| 공통 2. 원인 + 힌트,<br>종료 코드 0 / 0 아님 | `@handle_errors` | ✅ [13](docs/logs/13_errors.md) |
| 공통 3. 모듈 3개 이상 | 39개, 4계층 | ✅ [14](docs/logs/14_modules.md) |
| 제약: 표준 라이브러리만 | import 검사 | ✅ [00](docs/logs/00_env.md) |
| README: 실행, 저장 파일,<br>명령 예시, CSV 스키마 | 14장, 15장 | ✅ |

## 19. 결론 및 한계점

> 💡 쉽게 말하면: 잘된 점, 다른 방법 대신 이걸 고른 이유, 그리고 아직 부족한 점(한계)과 고칠 방법을 정리한 장이에요.
>
> 예) 10만 건을 한꺼번에 읽으면 약 48 MB[메가바이트], 한 줄씩 읽으면 약 182 KB[킬로바이트]. 기록이 10배 늘면 시간도 약 10배라서, 더 커지면 월별 파일이나 SQLite[에스큐엘라이트]로 바꿔요.

결론: 계층을 나누고 모든 읽기를 제너레이터 하나(`stream()`)로 모으니, list·search·summary·export가 같은 길을 지나가고 10만 건에서도 메모리가 182 KB로 거의 늘지 않았다. 수정·삭제를 "임시 파일 → 원자적 교체"로 바꾼 뒤에는 쓰는 도중 오류가 나도 원래 파일이 그대로라는 것을 테스트로 확인했다. 데코레이터 덕분에 명령 함수에는 그 명령이 하는 일만 남았다.

### 19-1. 설계 결정과 다른 선택지

| 결정 | 다른 선택지와 안 고른 이유 |
| --- | --- |
| JSONL | CSV: 태그 목록, 쉼표 든 메모를 담기 번거로움<br>(CSV는 주고받기용으로만) |
| update 옵션 방식 (안 A) | 대화형(안 B): 한 줄로 끝나고,<br>스크립트로 자동 확인하기 쉬움 |
| 빈 카테고리면 기본 5개<br>자동 생성 (안 A) | add를 막기(안 B): 처음 쓰는 사람이<br>바로 기록할 수 있게 |
| argparse | sys.argv 직접 해석: `--help`, 형식 오류를<br>다 만들어야 함. click: 외부 라이브러리 |
| 최신 N건은 `heapq.nlargest` | 전부 읽어 정렬: 10만 건이면 48 MB |
| 수정·삭제 = 전체 재작성<br>(임시 파일) | 파일 안 그 줄만 고치기: 길이가 달라지면<br>뒤가 깨짐. 중간에 멈추면 위험 |
| id = 가장 큰 번호 + 1 | uuid: 화면에서 읽고 치기 어려움 |
| 종료 코드를 오류 종류별로 | 실패는 모두 1: 스크립트가 "없는 데이터"와<br>"입력 오류"를 구분 못 함 |
| import는 검사를 모두<br>통과한 줄만 한 번에 저장 | 한 줄씩 저장: 중간에 멈추면<br>반만 들어감 |

### 19-2. 대량 데이터 성능 분석 (1,000 / 10,000 / 100,000건)

같은 시드(42)로 만든 가짜 거래로 노트북(WSL2, Python 3.14.4)에서 실제 측정했습니다. 🤖 [16_scale.md](docs/logs/16_scale.md)

| 건수 | list 최신 10건 | summary | update<br>(전체 재작성) |
| --- | --- | --- | --- |
| 1,000 | 8.4 ms | 7.9 ms | 30.8 ms |
| 10,000 | 81.7 ms | 74.6 ms | 220.4 ms |
| 100,000 | 804.0 ms | 755.2 ms | 2,184.0 ms |

| 건수 | 제너레이터 +<br>최신 10건 | 전부 리스트로<br>읽기 |
| --- | --- | --- |
| 1,000 | 173 KB | 627 KB |
| 10,000 | 182 KB | 4,964 KB |
| 100,000 | 182 KB | 48,288 KB |

#### 분석

- 시간: 건수가 10배면 시간도 약 10배(선형). 모든 조회가 파일을 처음부터 끝까지 한 번 훑기 때문이다. 시간의 대부분은 줄마다 하는 JSON 해석과 검증이다.
- 메모리: 제너레이터는 1만 → 10만 건에서 182 KB 그대로. 전부 읽기는 건수에 비례해 48 MB까지 늘었다(약 265배 차이).
- update는 파일 전체를 다시 쓰므로 조회의 약 3배. 10만 건에서도 2초 남짓이라 개인 가계부(1년 1~2천 건)에는 충분하다.

#### 한계와 대처

| 한계 | 대처 |
| --- | --- |
| 조회마다 파일 전체를 훑음<br>(10만 건 약 0.8초) | 월별 파일로 나누기<br>(`transactions-2024-01.jsonl`) |
| 수정·삭제가 전체 재작성 | 삭제 표시만 하고 가끔 정리,<br>또는 SQLite(표준 라이브러리 `sqlite3`) |
| 다음 id를 구할 때도 전체를 훑음 | 마지막 번호를 메타 파일에 저장 |
| 두 사람이 동시에 쓰면<br>한쪽 변경이 사라질 수 있음 | 파일 잠금(`fcntl.flock`) 또는 DB |

### 19-3. 그 밖의 동작 기준 (지난 평가 보완 포인트)

> 💡 쉽게 말하면: "이럴 땐 어떻게 되나요?" 하고 자주 묻는 상황과 답이에요.

| 질문 | 답 (쉽게) |
| --- | --- |
| 언제 저장하나요? | 명령이 성공하는 순간 바로 파일에 저장해요.<br>add[애드]는 마지막 칸까지 다 입력한 뒤 한 번 |
| 입력하다가 Ctrl + C[컨트롤 씨]를<br>누르면요? | 저장하지 않고 멈춰요. "[중단]" 문구 +<br>종료 코드 130 |
| 저장하는 도중에 강제로<br>꺼지면요? (SIGKILL[시그킬]) | 수정·삭제: 새 공책에 옮겨 적던 중이라<br>원래 파일은 그대로예요 (임시 파일만 남음).<br>add: 맨 끝 한 줄만 깨질 수 있고, 그 줄은<br>다음 실행 때 [경고]를 보여 주고 건너뛰어요 |
| 파일이 깨지면요? | `backup list`[백업 리스트]로 백업을 보고<br>`backup restore --name 이름`으로 되돌려요<br>(되돌리기 전 상태도 자동으로 백업) |
| 백업 파일을 손으로 풀려면요? | 압축 풀기: `unzip`[언집]<br>`data/backups/backup-….zip -d data/` |
| 권한 오류가 나면요? | "[오류] … 파일을 쓸 수 없습니다" +<br>힌트 `ls -l data`[엘에스 대시 엘 데이터] +<br>종료 코드 3 |

### 19-4. 요구가 바뀌면 고칠 곳

| 바뀌는 요구 | 고칠 파일 |
| --- | --- |
| 저장 형식을 CSV / SQLite로 | `storage/` (서비스, CLI는 그대로) |
| 거래에 "결제 수단" 필드 추가 | `models/transaction.py`, `validators.py`,<br>`commands/add.py`, `csv_io.py` 열 |
| 예산 주의 기준 80% → 90% | `services/report.py` `WARN_RATE` |
| 새 명령 추가 (예: stats) | `cli/commands/stats.py` 만들고<br>`commands/__init__.py`에 한 줄 |
| 오류 문구, 종료 코드 | `models/errors.py`, `decorators.py` |
| 표 모양 | `cli/formatter.py` |

파일별 책임 예시: `TransactionRepository`는 파일에서 거래를 꺼내고 넣기만 하고 "카테고리가 등록됐는지"는 모른다 / `LedgerService`는 규칙만 판단하고 화면을 모른다 / `commands/summary.py`는 서비스를 부르고 출력만 한다.

### 19-5. 이 과제가 실제 분야와 이어지는 곳

| 이번에 만든 것 | 실무에서 부르는 이름 |
| --- | --- |
| 계층 4개 (cli, services,<br>storage, models) | 레이어드 아키텍처, Repository 패턴 |
| `rewrite_atomic` (임시 파일<br>→ `os.replace`) | DB 트랜잭션의 원자성 (ACID의 A) |
| 제너레이터 스트리밍 | 대용량 로그 처리, ETL 파이프라인 |
| `@log_call`, `@timed` | 로깅·모니터링 미들웨어, APM |
| import 검증 후 일괄 저장 | 데이터 정제(cleansing), 배치 처리 |
| 반복 내역 `applied` 목록 | 멱등성(두 번 실행해도 결과가 같음) |

### 19-6. 앞 과제(E1-2 퀴즈 게임)와 비교

| 하는 일 | E1-2 | AI-SW2-1 |
| --- | --- | --- |
| 저장 | `state.json` 하나를<br>통째로 읽고 쓰기 | JSONL 3개, 덧붙이기 +<br>원자적 교체 |
| 읽기 | 전부 메모리에 | 제너레이터로 한 줄씩 |
| 오류 처리 | 함수마다 try/except | `@handle_errors` 한 곳 |
| 메뉴 | 숫자 메뉴 (대화형만) | argparse 명령 + 옵션,<br>add만 대화형 |
| 구조 | `app/` 5개 파일 | 4계층 39개 파일 |

한계: 한 사람이 한 PC에서 쓰는 것을 전제로 했다(동시 쓰기 잠금 없음). 통화는 원 하나, 금액은 정수만.

## 20. 보안 유의사항

> 💡 쉽게 말하면: 제 진짜 용돈 기록(`data/`)은 GitHub[깃허브]에 올리지 않았고, 기록 파일 속 컴퓨터 이름 같은 개인 정보는 자동으로 가렸어요.

- 실제 가계부 데이터(`data/`)는 `.gitignore`로 저장소에 올리지 않는다. 저장소의 거래는 모두 예시(`samples/`)다.
- 로그 마스킹: `scripts/lib.sh`가 홈 경로, `사용자@컴퓨터`, 컴퓨터 이름, IP 주소를 가린다.
- 입력값은 저장 전에 모두 검증하고, 파일에서 읽을 때도 다시 검증한다(손으로 고친 파일 대비).
- 백업 복구는 백업 안의 파일 이름이 저장 파일 4개 중 하나일 때만 푼다(`../` 같은 경로로 다른 곳에 쓰는 것 방지).
- 스택트레이스를 숨겨 내부 경로가 화면에 드러나지 않는다. 자세한 내용은 `BUDGET_DEBUG=1`일 때만.
- 키, 비밀번호 같은 비밀 값은 이 프로그램에 없다.

## 21. 출처 및 라이선스 유의사항

> 💡 쉽게 말하면: 참고한 자료가 어디서 왔는지 적은 곳이에요. 책의 참고 문헌과 같아요.

| 자료 | 출처 |
| --- | --- |
| Python 표준 라이브러리 | docs.python.org/ko/3/library (PSF 라이선스) |
| JSON Lines 형식 | jsonlines.org |
| 예시 데이터 | 직접 만든 가상 거래 (`samples/`) |
| 미션 문서 | 코디세이 AI/SW 기초 미션 |

## 22. 기타

> 💡 쉽게 말하면: commit[커밋] = 작업을 한 번 저장하는 것. 한 번 저장할 때 한 가지 목적만 담고, 메시지 앞에 머리말을 붙였어요.
>
> 예) `Feat:`[피트] 기능 추가, `Fix:`[픽스] 고침, `Docs:`[독스] 문서. 기록만 봐도 무슨 작업인지 알 수 있어요.

### 22-1. 커밋 규칙 (메시지와 커밋 단위)

| 규칙 | 내용 |
| --- | --- |
| 한 커밋 = 한 목적 | 기능 하나 (예: search만) |
| 동작하는 상태로만 | 모든 커밋에서 `--help`, `list`,<br>단위 테스트 통과를 확인<br>(부르는 파일이 그 커밋에 있는지) |
| 크기 기준 | 파일 1~5개, 200줄 안팎<br>(첫 모델, 테스트, 스크립트는 예외) |
| 브랜치 | 기능 묶음마다 `feature/이름` → `main`에<br>`--no-ff` 병합 (그래프에 흔적) |

| 접두어 | 언제 | 실제 예 |
| --- | --- | --- |
| `Init` | 시작 | `Init: 저장소 시작 (.gitignore, VS Code 설정)` |
| `Feat` | 기능 추가 | `Feat: search (기간, 카테고리, 타입,`<br>`키워드, 태그)` |
| `Test` | 검사 코드 | `Test: CLI 기능 테스트와 표 정렬 테스트` |
| `Chore` | 스크립트, 설정 | `Chore: 실습 스크립트 공통 함수와 00~09` |
| `Docs` | 문서, 로그 | `Docs: 실행 로그 추가` |
| `Fix` | 고침 | `Fix: 출력이 없는 명령은 로그에`<br>`빈 줄을 남기지 않기` |
| `Merge` | 브랜치 병합 | `Merge: feature/report` |

브랜치 그래프: 🤖 [17_git.md](docs/logs/17_git.md)

### 22-2. 참고 링크

- 환경 세팅: [docs/SETUP.md](docs/SETUP.md)
- 앞 과제: [E1-1](https://github.com/ilililililil4319/E1-1), [E1-2](https://github.com/ilililililil4319/E1-2), [E1-3](https://github.com/ilililililil4319/E1-3), [AI-SW1-1](https://github.com/ilililililil4319/AI-SW1-1), [AI-SW1-2](https://github.com/ilililililil4319/AI-SW1-2)
- Python 공식 문서 (한국어): https://docs.python.org/ko/3/
- argparse 자습서: https://docs.python.org/ko/3/howto/argparse.html
- dataclasses: https://docs.python.org/ko/3/library/dataclasses.html
- os.replace: https://docs.python.org/ko/3/library/os.html#os.replace
