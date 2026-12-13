"""README 표 안에서 한글 단어가 글자 단위로 끊기는 곳을 찾는다.

python3 tools/check_tables.py README.md 1012 830 700
- markdown → HTML (GitHub 표 스타일 흉내: width max-content, max-width 100%)
- 폭마다 표 칸의 단어를 하나씩 재서, 한 단어가 두 줄에 걸치면 보고
- 수식 띄어쓰기 표시($`\\color{red}{\\vee}`$)는 ∨ 한 글자로 바꿔서 잰다
"""
import re
import sys

import markdown
from playwright.sync_api import sync_playwright

CSS = """
body { margin: 0; font-family: -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,"Noto Sans CJK KR",sans-serif;
       font-size: 16px; line-height: 1.5; }
.markdown-body { box-sizing: border-box; padding: 0; }
table { border-spacing: 0; border-collapse: collapse; display: block; width: max-content; max-width: 100%; overflow: auto; }
td, th { padding: 6px 13px; border: 1px solid #d1d9e0; }
code { font-family: ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
       font-size: 85%; padding: .2em .4em; white-space: break-spaces; }
"""

JS = r"""
() => {
  const bad = [];
  document.querySelectorAll('table').forEach((t, ti) => {
    if (t.scrollWidth > t.clientWidth + 1) bad.push(`표${ti + 1}: 가로 스크롤 (${t.scrollWidth} > ${t.clientWidth})`);
    t.querySelectorAll('td, th').forEach(cell => {
      const walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        const text = node.textContent;
        const re = /\S+/g; let m;
        while ((m = re.exec(text))) {
          if (m[0].length < 2) continue;
          const r = document.createRange();
          r.setStart(node, m.index); r.setEnd(node, m.index + m[0].length);
          const tops = new Set([...r.getClientRects()].map(x => Math.round(x.top)));
          if (tops.size > 1) bad.push(`표${ti + 1} "${m[0]}" | 행: ${cell.parentElement.textContent.trim().slice(0, 40)}`);
        }
      }
    });
  });
  return bad;
}
"""


def main(path: str, widths: list[int]) -> int:
    text = open(path, encoding="utf-8").read()
    text = text.replace("$`\\color{red}{\\vee}`$", "∨")
    text = re.sub(r"```mermaid.*?```", "", text, flags=re.S)
    html = markdown.markdown(text, extensions=["tables", "fenced_code"])
    total = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w in widths:
            page = browser.new_page(viewport={"width": w, "height": 800})
            page.set_content(f"<style>{CSS}</style><article class='markdown-body'>{html}</article>")
            bad = page.evaluate(JS)
            print(f"[{w}px] 끊김 {len(bad)}개")
            for b in bad:
                print("   ", b)
            total += len(bad)
            page.close()
        browser.close()
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], [int(x) for x in sys.argv[2:]] or [1012, 830, 700]))
