"""パイプライン全体の所要時間を測る。

リスクが認識されてから、SAROIC が更新されるまでの時間を測定する。
記事で述べた「90日が数秒になる」の、数秒の側の根拠となる。
"""

from __future__ import annotations

import statistics
import time
from collections.abc import Callable

from erm_fpa.pipeline import build_saroic_table, load_data


def measure(fn: Callable[[], object], n: int = 5) -> dict[str, float]:
    """n 回実行し、所要時間の統計を返す。"""
    times: list[float] = []
    for _ in range(n):
        start = time.perf_counter()
        fn()
        times.append(time.perf_counter() - start)
    return {
        "median": statistics.median(times),
        "min": min(times),
        "max": max(times),
    }


def main() -> None:
    data = load_data()

    print("測定条件: 4セグメント × 36ヶ月、5回測定の中央値")
    print()

    r = measure(lambda: load_data())
    print(f"  CSV の読み込み       {r['median'] * 1000:8.2f} ms")

    r = measure(lambda: build_saroic_table(data))
    print(f"  SAROIC の計算        {r['median'] * 1000:8.2f} ms")

    r = measure(lambda: build_saroic_table(load_data()))
    print(f"  読み込みから計算まで  {r['median'] * 1000:8.2f} ms")
    print()
    print("この時間が、記事でいう「反映までの時間」の計算部分にあたる。")
    print("実務では、ここに元データの取得と承認の時間が加わる。")


if __name__ == "__main__":
    main()
