#!/usr/bin/env bash
# 04. add: 대화형 거래 추가 (기능 요구사항 4)
source "$(dirname "$0")/lib.sh"
start_log 04_add "04. add (대화형 거래 추가)"
use_data .demo/04
note "키보드 대신 printf로 입력을 넣는다. 입력값은 프로그램이 화면에 다시 써서 로그에서도 보인다."
section "정상 입력"
run "printf '2024-01-15\nexpense\nfood\n15000\n점심\nmeal\n' | $APP add"
run "printf '2024-01-14\nincome\nsalary\n3000000\n\n\n' | $APP add"
section "틀린 값은 원인과 힌트를 보여 주고 그 칸만 다시 묻기"
run "printf '2024-13-40\n2024-01-16\nspend\nexpense\nfoood\nfood\n-5\n0\n12,000\n김밥\nmeal, 혼밥\n' | $APP add"
section "입력이 중간에 끝나면 (저장하지 않음)"
try "printf '2024-01-17\nexpense\n' | $APP add"
run "$APP list"
check "id가 TX-000001부터 차례로" "$APP list | grep -q TX-000003"
check "쉼표 금액 12,000 → 12000 저장" "grep -q '\"amount\":12000' .demo/04/transactions.jsonl"
check "태그 2개 저장" "grep -q '\"tags\":\\[\"meal\",\"혼밥\"\\]' .demo/04/transactions.jsonl"
check "입력이 끊긴 거래는 저장 안 됨 (3건)" "[ \$(wc -l < .demo/04/transactions.jsonl) -eq 3 ]"
finish
