"""대량 데이터 성능 측정 (1천, 1만, 10만 건).

- 같은 시드(42)로 만든 가짜 거래를 .demo/scale/<N>/ 에 저장
- list(최신 10건), search, summary, add(next_id), update(전체 재작성)의 시간
- 메모리: 제너레이터(stream + 최신 10건) vs 전부 읽기(list로 모두 올리기)를 tracemalloc으로 비교
사용: python3 scripts/bench_scale.py [건수 ...]
"""

from __future__ import annotations

import gc
import json
import random
import shutil
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Callable, TypeVar

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from budget_app.app import build_app  # noqa: E402
from budget_app.models import SearchFilter, Transaction  # noqa: E402

T = TypeVar("T")
CATS = ["food", "transport", "rent", "salary", "etc"]


def make_file(path: Path, n: int) -> None:
    rnd = random.Random(42)
    with path.open("w", encoding="utf-8") as fp:
        for i in range(1, n + 1):
            month = rnd.randint(1, 12)
            day = rnd.randint(1, 28)
            is_income = rnd.random() < 0.1
            rec = {
                "id": f"TX-{i:06d}", "type": "income" if is_income else "expense",
                "date": f"2024-{month:02d}-{day:02d}", "amount": rnd.randint(1, 300) * 100,
                "category": "salary" if is_income else rnd.choice(CATS[:3] + ["etc"]),
                "memo": rnd.choice(["점심", "커피", "교통카드", "책", "월세", ""]),
                "tags": rnd.choice([[], ["meal"], ["회식"], ["고정"]]),
            }
            fp.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")


def timeit(fn: Callable[[], T], repeat: int = 3) -> tuple[float, T]:
    best, result = float("inf"), None
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - start)
    return best * 1000, result  # type: ignore[return-value]


def peak_kb(fn: Callable[[], object]) -> float:
    gc.collect()
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024


def main(sizes: list[int]) -> None:
    print("| 건수 | 파일 크기 | list 최신 10건 | search | summary | add | update |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    mem_rows = []
    for n in sizes:
        d = ROOT / ".demo" / "scale" / str(n)
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        ctx, _ = build_app(d)
        make_file(ctx.paths.transactions, n)
        size_kb = ctx.paths.transactions.stat().st_size / 1024
        flt = SearchFilter(date_from="2024-03-01", date_to="2024-03-31", category="food", keyword="점심")
        t_list, latest = timeit(lambda: ctx.ledger.latest(10))
        t_search, found = timeit(lambda: ctx.ledger.search(flt, 20))
        t_sum, s = timeit(lambda: ctx.report.monthly("2024-03", 3))
        t_add, _ = timeit(lambda: ctx.ledger.add(date="2024-12-31", type="expense", category="food", amount=1000), repeat=1)
        t_upd, _ = timeit(lambda: ctx.ledger.update(f"TX-{n // 2:06d}", {"amount": "4321"}), repeat=1)
        print(f"| {n:,} | {size_kb:,.0f} KB | {t_list:,.1f} ms | {t_search:,.1f} ms | {t_sum:,.1f} ms | {t_add:,.1f} ms | {t_upd:,.1f} ms |")
        assert len(latest) == 10 and latest[0].date >= latest[-1].date
        stream_kb = peak_kb(lambda: ctx.repo.latest(10))
        all_kb = peak_kb(lambda: list(ctx.repo.stream()))
        mem_rows.append((n, stream_kb, all_kb, found, s))
    print()
    print("| 건수 | 제너레이터 + 최신 10건 | 전부 리스트로 읽기 | 차이 |")
    print("| ---: | ---: | ---: | ---: |")
    for n, stream_kb, all_kb, _, _ in mem_rows:
        print(f"| {n:,} | {stream_kb:,.0f} KB | {all_kb:,.0f} KB | {all_kb / stream_kb:,.0f}배 |")
    print()
    for n, _, _, found, s in mem_rows:
        print(f"[확인] {n:,}건: search 결과 {len(found)}건, 2024-03 거래 {s.count}건, 지출 {s.expense:,}원, TOP1 {s.top[0][0]}")


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [1_000, 10_000, 100_000])
