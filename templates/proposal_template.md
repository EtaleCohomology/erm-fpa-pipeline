# 稟議書テンプレート(投資前後の SAROIC・RDC 比較表付き)

連載第3回の第11.9節で示したテンプレートです。〇〇と英字の記号を、自社の数値に置き換えて使ってください。

数値の出し方:

- SAROIC は `erm_fpa.metrics.calculate_saroic`(NOPAT、EL、投下資本、経済資本の4つを渡す)
- RDC は `erm_fpa.scenarios.generate_cash_flow_scenarios` でシナリオを作り、`erm_fpa.metrics.calculate_rdc` に渡す
- 「3. Monte Carlo 検証結果」は、記事の第11.7節の `simulate_saroic_improvement` で計算する

---

件名:〇〇投資のご承認のお願い(投資額 X 億円)

## 1. 投資概要

- 投資内容:〇〇(サイバー対策/AI 開発/インフラ刷新)
- 投資額:X 億円(初期投資)+ 年間 Y 億円(運用)
- 対象事業セグメント:〇〇事業

## 2. 経済合理性の根拠

| 指標 | 投資前 | 投資後 | 変化 |
|---|---|---|---|
| NOPAT | A1 | A2 | ΔA |
| EL(期待損失) | B1 | B2 | ΔB |
| 投下資本 | C1 | C2 | ΔC |
| 経済資本 | D1 | D2 | ΔD |
| **SAROIC** | E1% | E2% | **+F ポイント** |
| RDC | G1 | G2 | +H |
| WACC | 7% | 7% | ─ |

SAROIC = (NOPAT − EL) / (投下資本 + 経済資本)

## 3. Monte Carlo 検証結果(10万回試行)

- SAROIC が改善する確率:**XX.X%**
- 改善幅の95% 信頼区間:[L pt, U pt]

## 4. 投資判断

本投資は、SAROIC を E1% から E2% へと F ポイント改善する。これは投資コスト X 億円を差し引いた後の値である。WACC を上回っており、経済価値創造の観点から正当化される。
