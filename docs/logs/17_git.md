# 17. Git 기록 (커밋 단위, 브랜치 병합)

- 실행 시각: 2026-12-23 14:00:18 KST
- 실행 스크립트: `scripts/17_git.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`

```text
$ git log --oneline --graph --all | head -50
* d2720a3 Fix: 출력이 없는 명령은 로그에 빈 줄을 남기지 않기
* 6d41664 Docs: README 22장 (용어 설명, 흐름도, 성능 분석)
* 0f87739 Chore: 실습 스크립트 10~17, 대량 데이터 측정, 환경 세팅 안내
* bd49d5b Chore: 실습 스크립트 공통 함수와 00~09
* f08028e Test: CLI 기능 테스트와 표 정렬 테스트
*   76bce15 Merge: feature/bonus
|\  
| * 1687456 Feat: 반복 내역 (보너스 2, 같은 달 중복 생성 방지)
| * 1d3dfdd Feat: 백업과 복구 (보너스 1, 타임스탬프 zip)
|/  
*   ed84219 Merge: feature/csv
|\  
| * 79eeb46 Feat: import/export CSV (스키마 고정, 잘못된 줄 건너뛰기)
|/  
*   ee06a96 Merge: feature/report
|\  
| * 3ccb380 Feat: category 관리 (사용 중이면 막기, --replace로 옮기기)
| * d82a9a0 Feat: summary와 budget (예산 사용률, 초과 경고)
|/  
*   0348a30 Merge: feature/crud-search
|\  
| * 91209df Feat: search (기간, 카테고리, 타입, 키워드, 태그)
| * 26ac79c Feat: update(옵션 방식), delete (없는 id 처리)
|/  
* 55896a1 Feat: CLI 뼈대와 add(대화형), list(최신순)
* dfa38ae Feat: 데코레이터 3개 (예외 처리, 실행 로그, 시간 측정)
* 389a452 Feat: JSONL 저장소 (제너레이터 스트리밍, 임시 파일 원자적 교체)
* c5bb016 Feat: 데이터 모델(dataclass)과 입력 검증, 오류 종류
* ef69877 Init: 저장소 시작 (.gitignore, VS Code 설정)
(종료 코드 0)
```

```text
$ git branch -a
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature/bonus
  remotes/origin/feature/crud-search
  remotes/origin/feature/csv
  remotes/origin/feature/report
  remotes/origin/main
(종료 코드 0)
```

```text
$ git log --merges --oneline
76bce15 Merge: feature/bonus
ed84219 Merge: feature/csv
ee06a96 Merge: feature/report
0348a30 Merge: feature/crud-search
(종료 코드 0)
```

```text
$ git log --format='%an <%ae>' | sort | uniq -c
     21 ilililililil4319 <jlhk722@naver.com>
(종료 코드 0)
```

- ✅ 커밋 10개 이상
- ✅ 병합 커밋 있음
- ✅ 작성자 이메일 하나

## 확인 결과

확인 3개 중 3개 통과
