#!/usr/bin/env bash
# 00. 실행 환경 기록
source "$(dirname "$0")/lib.sh"
start_log 00_env "00. 실행 환경"
section "운영체제와 파이썬"
run "uname -srm"
run "grep PRETTY_NAME /etc/os-release"
run "python3 --version"
run "git --version"
check "Python 3.10 이상" "python3 -c 'import sys; assert sys.version_info >= (3, 10)'"
section "외부 라이브러리 없이 실행되는지"
note "requirements.txt가 없고, budget_app은 표준 라이브러리만 import 한다."
run "ls"
run "grep -rhoE '^(from|import) [a-zA-Z_]+' budget_app | awk '{print \$2}' | sort -u"
check "표준 라이브러리 모듈만 사용" "python3 - <<'PY'
import re, sys, pathlib
mods = set()
for p in pathlib.Path('budget_app').rglob('*.py'):
    for m in re.findall(r'^(?:from|import) ([a-zA-Z_]+)', p.read_text(encoding='utf-8'), re.M):
        mods.add(m)
mods -= {'budget_app'}
bad = [m for m in mods if m not in sys.stdlib_module_names and m != '__future__']
assert not bad, bad
PY"
check "requirements.txt 없음" "test ! -e requirements.txt"
finish
