"""サンプルデータで SAROIC を計算し、結果を表示する。"""

from __future__ import annotations

import pandas as pd

from erm_fpa.pipeline import build_saroic_table, load_data


def main() -> None:
    table = build_saroic_table(load_data())

    display = table.copy()
    for col in ("ROIC", "SAROIC", "risk_drag", "WACC"):
        display[col] = (display[col] * 100).round(1).astype(str) + "%"

    pd.set_option("display.width", 120)
    print("エタール精密機械工業 セグメント別 ERM × FP&A 統合評価")
    print()
    print(display.to_string(index=False))
    print()

    destroyed = table.loc[~table["creates_value"], "segment"].tolist()
    if destroyed:
        print(f"WACC を下回るセグメント: {', '.join(destroyed)}")
    else:
        print("すべてのセグメントが WACC を上回っています")


if __name__ == "__main__":
    main()
