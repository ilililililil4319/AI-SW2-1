# 00. 실행 환경

- 실행 시각: 2026-12-23 13:59:34 KST
- 실행 스크립트: `scripts/00_env.sh`
- 실행 위치: `~/codyssey/AI-SW2-1`


## 운영체제와 파이썬

```text
$ uname -srm
Linux x.x.x.x-microsoft-standard-WSL2 x86_64
(종료 코드 0)
```

```text
$ grep PRETTY_NAME /etc/os-release
PRETTY_NAME="Ubuntu 26.04.1 LTS"
(종료 코드 0)
```

```text
$ python3 --version
Python 3.14.4
(종료 코드 0)
```

```text
$ git --version
git version 2.53.0
(종료 코드 0)
```

- ✅ Python 3.10 이상

## 외부 라이브러리 없이 실행되는지

requirements.txt가 없고, budget_app은 표준 라이브러리만 import 한다.

```text
$ ls
README.md
budget_app
docs
samples
scripts
tests
tools
(종료 코드 0)
```

```text
$ grep -rhoE '^(from|import) [a-zA-Z_]+' budget_app | awk '{print $2}' | sort -u
__future__
argparse
calendar
collections
csv
dataclasses
datetime
enum
functools
heapq
json
os
pathlib
re
sys
tempfile
time
traceback
types
typing
unicodedata
zipfile
(종료 코드 0)
```

- ✅ 표준 라이브러리 모듈만 사용
- ✅ requirements.txt 없음

## 확인 결과

확인 3개 중 3개 통과
