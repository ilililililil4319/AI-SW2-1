#!/usr/bin/env bash
# 17. Git 기록: 기능 단위 커밋, 브랜치, 병합
source "$(dirname "$0")/lib.sh"
start_log 17_git "17. Git 기록 (커밋 단위, 브랜치 병합)"
run "git log --oneline --graph --all | head -50"
run "git branch -a"
run "git log --merges --oneline"
run "git log --format='%an <%ae>' | sort | uniq -c"
check "커밋 10개 이상" "[ \$(git rev-list --count HEAD) -ge 10 ]"
check "병합 커밋 있음" "[ \$(git log --merges --oneline | wc -l) -ge 1 ]"
check "작성자 이메일 하나" "[ \$(git log --format=%ae | sort -u | wc -l) -eq 1 ]"
finish
