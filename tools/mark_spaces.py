"""README 용어 설명 표의 코드 속 띄어쓰기를 붉은 V(수식)로 바꾼다.

python3 tools/mark_spaces.py README.md "## 5. 용어 설명" "## 6. "
- 시작 제목과 끝 제목 사이의 표 줄(| 로 시작)만 바꾼다
- 첫 칸(용어/명령/비교)의 코드 조각 중 [읽는 법] 이 아닌 것만
- 코드가 길면(WRAP 글자 넘음) V 뒤에서 <br>로 줄을 나눈다 (V가 줄 끝에 남아 띄어쓰기임을 보여 줌)
- 먼저 표시를 지우고 다시 붙이므로 여러 번 돌려도 같은 결과
"""
import re
import sys

V = "$`\\color{red}{\\vee}`$"
WRAP = 24


def unmark(cell: str) -> str:
    cell = cell.replace(f"` {V}<br>`", " ")
    return cell.replace(f"` {V} `", " ")


def mark_code(code: str) -> str:
    parts = [p for p in code.split(" ") if p]
    out, length = f"`{parts[0]}`", len(parts[0])
    for p in parts[1:]:
        if length + 1 + len(p) > WRAP:
            out += f" {V}<br>`{p}`"
            length = len(p)
        else:
            out += f" {V} `{p}`"
            length += 1 + len(p)
    return out


def mark_cell(cell: str) -> str:
    cell = unmark(cell)

    def repl(m: re.Match) -> str:
        code = m.group(1)
        if code.startswith("[") or " " not in code.strip():
            return m.group(0)
        return mark_code(code)

    return re.sub(r"(?<![$])`([^`]+)`(?![$])", repl, cell)


def main(path: str, start: str, end: str) -> None:
    lines = open(path, encoding="utf-8").read().split("\n")
    inside = False
    for i, line in enumerate(lines):
        if line.startswith(start):
            inside = True
        elif inside and line.startswith(end):
            inside = False
        if inside and line.startswith("| ") and not line.startswith("| ---"):
            cells = line.split(" | ")
            cells[0] = mark_cell(cells[0])
            lines[i] = " | ".join(cells)
        if inside and line.startswith("보는 법:"):
            lines[i] = line.replace("∨", V)
    open(path, "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
