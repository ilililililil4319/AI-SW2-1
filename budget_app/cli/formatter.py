"""화면 출력 모양 (보너스 3: 외부 라이브러리 없이 표 정렬).

한글은 터미널에서 2칸, 영문·숫자는 1칸을 차지한다.
len()으로 맞추면 한글이 있는 줄이 밀리므로 unicodedata로 "보이는 폭"을 센다.
"""

from __future__ import annotations

import unicodedata
from typing import Literal, Sequence

from ..models.transaction import MonthlySummary, Transaction

Align = Literal["left", "right"]


def display_width(text: str) -> int:
    """터미널에서 보이는 폭: 한글·한자 등 넓은 글자는 2칸."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def fit(text: str, width: int) -> str:
    """폭보다 길면 잘라서 '…'를 붙인다."""
    if display_width(text) <= width:
        return text
    out, used = "", 0
    for ch in text:
        w = display_width(ch)
        if used + w > width - 1:
            break
        out, used = out + ch, used + w
    return out + "…"


def pad(text: str, width: int, align: Align = "left") -> str:
    gap = max(width - display_width(text), 0)
    return text + " " * gap if align == "left" else " " * gap + text


def table(headers: Sequence[str], rows: Sequence[Sequence[str]], aligns: Sequence[Align],
          max_widths: Sequence[int] | None = None) -> str:
    """열 폭을 내용에 맞춰 계산한 표 문자열."""
    if max_widths:
        rows = [[fit(cell, m) for cell, m in zip(row, max_widths)] for row in rows]
    widths = [display_width(h) for h in headers]
    for row in rows:
        widths = [max(w, display_width(cell)) for w, cell in zip(widths, row)]

    def line(cells: Sequence[str]) -> str:
        return " | ".join(pad(c, w, a) for c, w, a in zip(cells, widths, aligns)).rstrip()

    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([line(headers), sep, *(line(r) for r in rows)])


def won(amount: int) -> str:
    return f"{amount:,}원"


def tx_table(txs: Sequence[Transaction]) -> str:
    headers = ["ID", "날짜", "타입", "카테고리", "금액", "메모", "태그"]
    rows = [[t.id, t.date, t.type, t.category, f"{t.amount:,}", t.memo, ",".join(t.tags)] for t in txs]
    return table(headers, rows, ["left", "left", "left", "left", "right", "left", "left"],
                 max_widths=[10, 10, 7, 12, 15, 20, 20])


def tx_line(t: Transaction) -> str:
    """한 줄 요약 (수정 전/후 비교 등)."""
    tags = f" #{' #'.join(t.tags)}" if t.tags else ""
    return f"{t.id} | {t.date} | {t.type} | {t.category} | {t.amount:,} | {t.memo}{tags}"


def summary_text(s: MonthlySummary, warn_rate: float) -> str:
    lines = [f"[{s.month} 요약] 거래 {s.count}건"]
    lines += [f"총 수입: {won(s.income)}", f"총 지출: {won(s.expense)}", f"잔액: {won(s.balance)}"]
    usage = s.usage
    if s.budget and usage is not None:
        lines.append(f"예산: {won(s.budget)} (사용률 {usage:.1f}%)")
        if usage > 100:
            lines.append(f"[경고] 예산을 {won(s.expense - s.budget)} 초과했습니다!")
        elif usage >= warn_rate:
            lines.append(f"[주의] 예산의 {usage:.1f}%를 썼습니다. 남은 예산 {won(s.budget - s.expense)}")
    else:
        lines.append("예산: 설정 안 됨 (budget set --month YYYY-MM --amount 금액)")
    lines.append("")
    if s.top:
        lines.append(f"지출 TOP {len(s.top)}")
        name_w = max(display_width(n) for n, _ in s.top)
        amt_w = max(display_width(won(a)) for _, a in s.top)
        for i, (name, amount) in enumerate(s.top, start=1):
            share = amount / s.expense * 100 if s.expense else 0
            lines.append(f"{i}) {pad(name, name_w)}  {pad(won(amount), amt_w, 'right')}  ({share:.1f}%)")
    else:
        lines.append("지출 TOP: 지출 데이터 없음")
    return "\n".join(lines)
