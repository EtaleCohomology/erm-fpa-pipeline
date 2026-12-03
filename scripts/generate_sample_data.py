"""サンプルデータを生成する。

記事に掲載した ROIC・SAROIC・期待損失を再現する値になるよう、
投下資本と経済資本を逆算したうえで、月次の揺らぎを加えている。
乱数の種を固定しているので、何度実行しても同じデータが得られる。
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# Excel は BOM のない UTF-8 を Shift_JIS と誤認して文字化けさせるため、
# BOM 付き（utf-8-sig）で書き出す。pandas の read_csv は BOM を自動で除く。
CSV_ENCODING = "utf-8-sig"

SEED = 20260512
TAX_RATE = 0.3062
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

# 記事に掲載した数値（2023年4月の月次 P/L、年間の期待損失、ROIC、SAROIC）
SEGMENTS: dict[str, dict[str, float]] = {
    "industrial_robots": dict(
        rev=4_521_000,
        cogs=3_120_000,
        sga=720_000,
        op=681_000,
        el=248_000,
        roic=0.161,
        saroic=0.142,
        growth=0.004,
        vol=0.035,
    ),
    "semiconductor_eq": dict(
        rev=3_872_000,
        cogs=2_650_000,
        sga=612_000,
        op=610_000,
        el=412_000,
        roic=0.138,
        saroic=0.087,
        growth=0.009,
        vol=0.085,
    ),
    "medical_precision": dict(
        rev=2_103_000,
        cogs=1_350_000,
        sga=380_000,
        op=373_000,
        el=89_000,
        roic=0.123,
        saroic=0.115,
        growth=0.005,
        vol=0.022,
    ),
    "automotive_parts": dict(
        rev=1_805_000,
        cogs=1_240_000,
        sga=320_000,
        op=245_000,
        el=156_000,
        roic=0.095,
        saroic=0.061,
        growth=0.001,
        vol=0.050,
    ),
}

RISK_CATEGORIES: dict[str, list[tuple[str, float, float, float]]] = {
    "industrial_robots": [
        ("supply_chain", 0.025, 0.45, 12_000_000),
        ("cyber", 0.015, 0.60, 6_000_000),
        ("quality_recall", 0.008, 0.50, 5_000_000),
    ],
    "semiconductor_eq": [
        ("geopolitical_us_china", 0.060, 0.55, 8_000_000),
        ("export_control", 0.035, 0.65, 5_500_000),
        ("cyber", 0.020, 0.60, 4_000_000),
        ("supply_chain", 0.018, 0.40, 3_000_000),
    ],
    "medical_precision": [
        ("regulatory_pmda", 0.010, 0.35, 8_000_000),
        ("product_liability", 0.004, 0.55, 5_000_000),
        ("cyber", 0.006, 0.50, 3_000_000),
    ],
    "automotive_parts": [
        ("demand_shock", 0.040, 0.40, 9_000_000),
        ("supply_chain", 0.030, 0.35, 6_000_000),
        ("quality_recall", 0.012, 0.50, 4_000_000),
    ],
}

# risk_timeline.csv 用。リスク認識から財務反映までの日数。
# 記事の第7章に掲載した統計（件数30、平均87.4、標準偏差12.3、
# 最小62、第1四分位78、中央値89、第3四分位95、最大115）と一致する。
REFLECTION_LAG_DAYS = [
    62,
    65,
    71,
    73,
    73,
    73,
    77,
    77,
    81,
    82,
    83,
    86,
    87,
    88,
    88,
    90,
    90,
    90,
    91,
    93,
    93,
    95,
    95,
    97,
    100,
    101,
    101,
    101,
    103,
    115,
]

TIMELINE_ALLOCATION = (
    ["semiconductor_eq"] * 10
    + ["automotive_parts"] * 8
    + ["industrial_robots"] * 7
    + ["medical_precision"] * 5
)

DETECTION_SOURCES = [
    "ERM定例会議",
    "外部脅威インテリジェンス",
    "内部監査",
    "SOARアラート",
    "現場からの報告",
    "規制当局の公表",
]

REFLECTION_CHANNELS = [
    "月次経営会議",
    "四半期予算レビュー",
    "臨時リスク委員会",
    "年度予算策定",
]

REGULATORY_EVENTS = [
    (
        "2023-06-23",
        "US",
        "export_control",
        "半導体製造装置の対中輸出規制の追加品目を公表",
        "semiconductor_eq",
        "high",
    ),
    (
        "2023-08-01",
        "CN",
        "AFSL",
        "反外国制裁法にもとづく対抗措置リストを更新",
        "semiconductor_eq",
        "medium",
    ),
    (
        "2023-10-17",
        "US",
        "export_control",
        "先端半導体の規制範囲を拡大",
        "semiconductor_eq",
        "high",
    ),
    (
        "2024-01-15",
        "US",
        "UFLPA",
        "強制労働防止法の対象事業体リストを拡大",
        "automotive_parts",
        "medium",
    ),
    (
        "2024-04-09",
        "CN",
        "DSL",
        "データセキュリティ法の越境移転ガイドラインを施行",
        "industrial_robots",
        "medium",
    ),
    (
        "2024-09-05",
        "JP",
        "FEFTA",
        "外為法にもとづく輸出管理品目を追加",
        "semiconductor_eq",
        "medium",
    ),
    (
        "2025-02-20",
        "EU",
        "MDR",
        "医療機器規則の移行期限を再延長",
        "medical_precision",
        "low",
    ),
    (
        "2025-07-11",
        "US",
        "export_control",
        "製造装置の保守・部品供給も規制対象に",
        "semiconductor_eq",
        "high",
    ),
    (
        "2026-01-30",
        "CN",
        "AFSL",
        "対抗措置の適用範囲を拡大",
        "semiconductor_eq",
        "high",
    ),
]


def derive_capital() -> dict[str, dict[str, float]]:
    """記事の ROIC と SAROIC から、投下資本と経済資本を逆算する。

    ROIC   = NOPAT / 投下資本
    SAROIC = (NOPAT - EL) / (投下資本 + 経済資本)
    """
    out: dict[str, dict[str, float]] = {}
    for name, s in SEGMENTS.items():
        nopat = s["op"] * 12 * (1 - TAX_RATE)
        ic = nopat / s["roic"]
        ec = (nopat - s["el"]) / s["saroic"] - ic
        if ec < 0:
            raise ValueError(f"{name}: 経済資本が負になりました")
        out[name] = {"nopat": nopat, "ic": ic, "ec": ec}
    return out


def build_risk_timeline(rng: np.random.Generator) -> pd.DataFrame:
    """リスク認識日と財務反映日の対応表を作る。

    日数は REFLECTION_LAG_DAYS をそのまま使うので、
    記事に掲載した統計と必ず一致する。
    """
    start = pd.Timestamp("2024-04-01")
    end = pd.Timestamp("2026-03-31")
    offsets = np.sort(
        rng.choice((end - start).days, len(REFLECTION_LAG_DAYS), replace=False)
    )

    lags = np.array(REFLECTION_LAG_DAYS)
    rng.shuffle(lags)

    rows = []
    for i, (offset, lag, segment) in enumerate(
        zip(offsets, lags, TIMELINE_ALLOCATION, strict=True), start=1
    ):
        recognized = start + pd.Timedelta(days=int(offset))
        rows.append(
            {
                "risk_id": f"R{i:03d}",
                "segment": segment,
                "risk_category": rng.choice(RISK_CATEGORIES[segment])[0],
                "recognize_date": recognized.date(),
                "reflect_date": (recognized + pd.Timedelta(days=int(lag))).date(),
                "detection_source": rng.choice(DETECTION_SOURCES),
                "reflected_in": rng.choice(REFLECTION_CHANNELS),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    rng = np.random.default_rng(SEED)
    DATA_DIR.mkdir(exist_ok=True)
    months = pd.date_range("2023-04-01", periods=36, freq="MS")

    rows = []
    for name, s in SEGMENTS.items():
        for i, m in enumerate(months):
            factor = (1 + s["growth"]) ** i * (1 + rng.normal(0, s["vol"]))
            rev = s["rev"] * factor
            cogs = rev * (s["cogs"] / s["rev"]) * (1 + rng.normal(0, 0.008))
            sga = rev * (s["sga"] / s["rev"]) * (1 + rng.normal(0, 0.010))
            rows.append(
                {
                    "month": m.date(),
                    "segment": name,
                    "revenue": round(rev),
                    "cogs": round(cogs),
                    "sga": round(sga),
                    "op_profit": round(rev - cogs - sga),
                }
            )
    pl = pd.DataFrame(rows)
    for name, s in SEGMENTS.items():
        mask = (pl["month"] == months[0].date()) & (pl["segment"] == name)
        pl.loc[mask, "revenue"] = s["rev"]
        pl.loc[mask, "cogs"] = s["cogs"]
        pl.loc[mask, "sga"] = s["sga"]
        pl.loc[mask, "op_profit"] = s["op"]
    pl.to_csv(DATA_DIR / "segments_pl.csv", index=False, encoding=CSV_ENCODING)

    rows = []
    for name, cats in RISK_CATEGORIES.items():
        total = sum(p * lgd * e for _, p, lgd, e in cats)
        scale = SEGMENTS[name]["el"] / total
        for cat, p, lgd, e in cats:
            rows.append(
                {
                    "segment": name,
                    "risk_category": cat,
                    "PD": round(p, 4),
                    "LGD": round(lgd, 3),
                    "EAD": round(e * scale),
                    "confidence_level": 0.95,
                }
            )
    pd.DataFrame(rows).to_csv(
        DATA_DIR / "risk_register.csv", index=False, encoding=CSV_ENCODING
    )

    capital = derive_capital()
    pd.DataFrame(
        [
            {
                "segment": k,
                "invested_capital": round(v["ic"]),
                "economic_capital": round(v["ec"]),
                "nopat_annual": round(v["nopat"]),
                "wacc": 0.070,
            }
            for k, v in capital.items()
        ]
    ).to_csv(DATA_DIR / "capital_allocation.csv", index=False, encoding=CSV_ENCODING)

    fx = pd.DataFrame({"month": [m.date() for m in months]})
    for col, base, vol in [
        ("USD_JPY", 148, 0.018),
        ("EUR_JPY", 160, 0.016),
        ("CNY_JPY", 20.4, 0.014),
    ]:
        walk = np.cumsum(rng.normal(0, vol, len(months)))
        fx[col] = (base * np.exp(walk - walk[0])).round(2)
    fx.to_csv(DATA_DIR / "fx_rates.csv", index=False, encoding=CSV_ENCODING)

    build_risk_timeline(rng).to_csv(
        DATA_DIR / "risk_timeline.csv", index=False, encoding=CSV_ENCODING
    )

    pd.DataFrame(
        REGULATORY_EVENTS,
        columns=[
            "date",
            "jurisdiction",
            "regulation",
            "description",
            "affected_segment",
            "severity",
        ],
    ).to_csv(DATA_DIR / "regulatory_events.csv", index=False, encoding=CSV_ENCODING)

    print(f"{DATA_DIR} に6つの CSV を生成しました")


if __name__ == "__main__":
    main()
