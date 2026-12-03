"""エタール精密機械工業のセグメント別 ERM × FP&A 統合ダッシュボード。

起動:streamlit run dashboards/etale_seimitsu_kikai_dashboard.py
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from erm_fpa.metrics import calculate_var_es
from erm_fpa.pipeline import build_saroic_table, load_data
from erm_fpa.scenarios import build_rdc_table

st.set_page_config(page_title="ERM × FP&A 統合ダッシュボード", layout="wide")
st.title("エタール精密機械工業 セグメント別 ERM × FP&A 統合評価")
st.caption("架空のサンプル企業のデータです。")

with st.sidebar:
    st.header("条件")
    wacc = st.slider("WACC", 0.03, 0.12, 0.07, 0.005, format="%.3f")
    n_scenarios = st.select_slider(
        "RDC のシナリオ数", options=[1_000, 5_000, 10_000, 50_000], value=10_000
    )
    confidence = st.select_slider(
        "VaR・ES の信頼水準", options=[0.90, 0.95, 0.99], value=0.95
    )
    rdc_target = st.slider("RDC の目標値", 0.3, 0.9, 0.7, 0.05)


@st.cache_data
def results(n: int) -> pd.DataFrame:
    data = load_data()
    return (
        build_saroic_table(data)
        .merge(data["capital"], on="segment")
        .merge(build_rdc_table(data, n_scenarios=n)[["segment", "RDC"]], on="segment")
    )


df = results(n_scenarios).copy()
df["creates_value"] = df["SAROIC"] > wacc

fig = px.scatter(
    df,
    x="SAROIC",
    y="RDC",
    size="invested_capital",
    color="segment",
    hover_data=["ROIC", "nopat_annual", "economic_capital"],
    title="SAROIC × RDC(円の大きさは投下資本)",
)
fig.add_hline(y=rdc_target, line_dash="dash", annotation_text=f"RDC 目標({rdc_target})")
fig.add_vline(x=wacc, line_dash="dash", annotation_text=f"WACC({wacc:.1%})")
st.plotly_chart(fig, width="stretch")
st.caption("グラフ右上のカメラのボタンで、PNG として保存できます。")

st.subheader("セグメント別の詳細")
view = df[["segment", "ROIC", "SAROIC", "risk_drag", "RDC", "creates_value"]]
st.dataframe(view, width="stretch", hide_index=True)

st.subheader(f"リスク別の VaR・ES(信頼水準 {confidence:.0%})")
risk = load_data()["risk"]
rows = []
for r in risk.itertuples(index=False):
    var, es = calculate_var_es(r.PD, r.LGD, r.EAD, confidence=confidence, seed=0)
    rows.append(
        {
            "segment": r.segment,
            "risk": r.risk_category,
            "EL": r.PD * r.LGD * r.EAD,
            "VaR": var,
            "ES": es,
        }
    )
risk_view = pd.DataFrame(rows).round(0)
st.dataframe(risk_view, width="stretch", hide_index=True)
st.caption(
    "1件ずつのリスクは「起きる/起きない」の2通りのため、"
    "PD が(1 − 信頼水準)未満なら VaR は0になります。"
)

st.download_button(
    "セグメント別の詳細を CSV で保存",
    view.to_csv(index=False).encode("utf-8-sig"),
    file_name="segment_summary.csv",
    mime="text/csv",
)
st.download_button(
    "リスク別の VaR・ES を CSV で保存",
    risk_view.to_csv(index=False).encode("utf-8-sig"),
    file_name="risk_var_es.csv",
    mime="text/csv",
)
