"""입력 검증 함수.

모든 함수는 "문자열을 받아 올바른 값으로 바꾸거나, ValidationError를 낸다".
대화형 입력(add)과 옵션 입력(update, search ...), CSV 가져오기(import)가
같은 함수를 쓰므로 규칙이 한 곳에만 있다.
"""

from __future__ import annotations

import re
from calendar import monthrange
from typing import Final

from .errors import ValidationError

TX_TYPES: Final[tuple[str, ...]] = ("income", "expense")
_DATE_RE: Final = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_MONTH_RE: Final = re.compile(r"^\d{4}-\d{2}$")
_ID_RE: Final = re.compile(r"^TX-(\d{6,})$")
_CATEGORY_RE: Final = re.compile(r"^[0-9A-Za-z가-힣_-]{1,20}$")
MAX_AMOUNT: Final = 1_000_000_000_000  # 1조 원 (오타로 0을 너무 많이 넣는 것 방지)


def parse_date(text: str) -> str:
    """'2024-01-15' → '2024-01-15'. 형식과 실제 달력 날짜를 모두 확인한다."""
    value = text.strip()
    if not _DATE_RE.match(value):
        raise ValidationError("날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).", "예: 2024-01-15")
    year, month, day = int(value[:4]), int(value[5:7]), int(value[8:])
    if not (1 <= month <= 12 and 1 <= day <= monthrange(year, month)[1]):
        raise ValidationError(
            "날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).", f"예: 2024-01-15 ({value}는 없는 날짜입니다. 월은 01~12, 일은 그 달의 말일까지)"
        )
    return value


def parse_month(text: str) -> str:
    """'2024-01' → '2024-01'."""
    value = text.strip()
    if not _MONTH_RE.match(value):
        raise ValidationError("월 형식이 올바르지 않습니다 (YYYY-MM).", "예: 2024-01")
    month = int(value[5:7])
    if not 1 <= month <= 12:
        raise ValidationError(f"존재하지 않는 월입니다: {value}", "월은 01~12입니다. 예: 2024-01")
    return value


def parse_type(text: str) -> str:
    """'Expense' → 'expense'. income 또는 expense만 허용."""
    value = text.strip().lower()
    if value not in TX_TYPES:
        raise ValidationError(f"허용되지 않은 타입입니다: {text.strip() or '(빈칸)'}", "income 또는 expense 중 하나를 입력하세요.")
    return value


def parse_amount(text: str | int) -> int:
    """'15,000' → 15000. 0보다 큰 정수만 허용."""
    raw = str(text).strip().replace(",", "").removesuffix("원")
    if not raw.lstrip("-").isdigit():
        raise ValidationError(f"금액은 숫자로 입력해야 합니다: {str(text).strip() or '(빈칸)'}", "예: 15000 (쉼표는 써도 됩니다)")
    amount = int(raw)
    if amount <= 0:
        raise ValidationError("금액은 0보다 커야 합니다.", "수입과 지출은 타입으로 구분하므로 금액은 항상 양수로 입력합니다.")
    if amount > MAX_AMOUNT:
        raise ValidationError("금액이 너무 큽니다.", "0을 너무 많이 넣지 않았는지 확인하세요.")
    return amount


def parse_tags(text: str) -> list[str]:
    """'meal, 회식 ,meal' → ['meal', '회식'] (빈칸 제거, 중복 제거, 순서 유지)."""
    tags: list[str] = []
    for part in text.split(","):
        tag = part.strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def parse_memo(text: str) -> str:
    """메모는 한 줄 문자열 (최대 100자)."""
    memo = " ".join(text.split())
    if len(memo) > 100:
        raise ValidationError("메모가 너무 깁니다 (100자 이하).", "핵심만 짧게 적어 주세요.")
    return memo


def parse_category_name(text: str) -> str:
    """카테고리 이름: 한글, 영문, 숫자, _, - 만 1~20자. 영문은 소문자로 맞춘다."""
    value = text.strip().lower()
    if not _CATEGORY_RE.match(value):
        raise ValidationError(
            f"카테고리 이름이 올바르지 않습니다: {text.strip() or '(빈칸)'}",
            "한글, 영문, 숫자, _, - 만 1~20자로 입력하세요. 예: food, 식비",
        )
    return value


def parse_tx_id(text: str) -> str:
    """'tx-000012' → 'TX-000012'."""
    value = text.strip().upper()
    if not _ID_RE.match(value):
        raise ValidationError(f"거래 id 형식이 올바르지 않습니다: {text.strip() or '(빈칸)'}", "예: TX-000012 (list 명령으로 id를 확인하세요)")
    return value


def id_number(tx_id: str) -> int:
    """'TX-000012' → 12."""
    match = _ID_RE.match(tx_id)
    return int(match.group(1)) if match else 0


def format_id(number: int) -> str:
    """12 → 'TX-000012'."""
    return f"TX-{number:06d}"
