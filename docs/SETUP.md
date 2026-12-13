# 환경 세팅 (Windows + WSL2 Ubuntu 기준)

이 프로그램은 Python 표준 라이브러리만 씁니다. `pip install`이 필요 없고, Python 3.10 이상만 있으면 됩니다.

## 1. 준비물 확인

VS Code를 `WSL: Ubuntu`로 연 뒤(왼쪽 아래 `><` → Connect to WSL), 터미널 끝이 `$`인지 확인합니다.

```bash
python3 --version
```

`Python 3.10` 이상이면 됩니다. (Ubuntu 24.04는 3.12, 26.04는 3.14)

```bash
git --version
```

## 2. 저장소 받기

```bash
cd ~/codyssey
```

```bash
git clone git@github.com:ilililililil4319/AI-SW2-1.git
```

```bash
code AI-SW2-1
```

새 창의 터미널 경로가 `~/codyssey/AI-SW2-1`인지 확인합니다. 공용 PC처럼 SSH 키가 없으면 `https://github.com/ilililililil4319/AI-SW2-1.git` 주소로 clone 합니다.

## 3. 실행해 보기

```bash
python3 -m budget_app --help
```

처음 명령을 실행하면 `data/` 폴더에 저장 파일 3개와 기본 카테고리가 만들어집니다.

```bash
python3 -m budget_app import --from samples/import.csv
```

```bash
python3 -m budget_app list --limit 5
```

## 4. 실습 스크립트 (증거 로그)

```bash
bash scripts/run_all.sh
```

마지막에 `완료!`가 나오면 `docs/logs/`에 로그 18개가 만들어집니다. 중간에 `[중단]`이 나오면 그 화면을 캡처합니다. 고친 뒤에는 그 번호부터 이어서 실행할 수 있습니다 (예: `bash scripts/run_all.sh 07`).

스크립트는 `.demo/NN/` 폴더를 따로 써서, 내가 쓰는 `data/`의 기록은 건드리지 않습니다.

## 5. 자주 만나는 문제

| 증상 | 해결 |
| --- | --- |
| `No module named budget_app` | 저장소 폴더 안에서 실행했는지 확인<br>(`pwd` → `~/codyssey/AI-SW2-1`) |
| `python3: command not found` | PowerShell(`PS C:\…`)이면 `wsl`부터.<br>Ubuntu인데 없으면<br>`sudo apt install python3` |
| `[오류] … 파일을 만들 수 없습니다` | `--data-dir` 경로에 같은 이름의<br>파일이 있는지 확인 |
| 표의 세로줄이 어긋남 | 터미널 글꼴이 한글을 2칸으로<br>그리지 않는 경우. VS Code 터미널 사용 |
| `Permission denied` (스크립트) | `bash scripts/…`처럼<br>앞에 `bash`를 붙여 실행 |
