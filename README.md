# erm-fpa-pipeline

ERM（全社的リスク管理）と FP&A（財務計画分析）を結ぶ統合指標の計算と、その可視化。

Qiita の連載記事で用いたコードと、記事の数値を再現するサンプルデータを収めています。

## 連載記事

| 回 | 表題 |
|---|---|
| 第1回 | [「90日遅れる経営」を、React × Claude Code + MCPで作り直す ── ERM × FP&A統合パイプライン](https://qiita.com/etale_cohomology/items/0c1941695c9cd7283248) |
| 第2回 | [Palantir のオントロジーに学ぶ、リスクと財務の統合（ERM × FP&A）](https://qiita.com/etale_cohomology/items/4a26355bf0d17daac7f1) |
| 第3回 | [ERM と FP&A の基幹業務システムを、独自の Python 実装でつなぐ]（https://qiita.com/etale_cohomology/items/d37a502de34814c4a467） |

## 動かし方

Python 3.12 以降が必要です。

```bash
git clone https://github.com/EtaleCohomology/erm-fpa-pipeline.git
cd erm-fpa-pipeline
pip install -e ".[dev,api,notebook]"
```

`dev` はテストとリント、`api` はバックエンド(FastAPI)、`notebook` は Jupyter Lab のための追加パッケージです。

セグメントごとの SAROIC を計算します。

```bash
python scripts/run_analysis.py
```

出力は次のとおりです。

```
          segment  ROIC SAROIC risk_drag WACC  creates_value
industrial_robots 16.1%  14.2%      1.9% 7.0%           True
 semiconductor_eq 13.8%   8.7%      5.1% 7.0%           True
medical_precision 12.3%  11.5%      0.8% 7.0%           True
 automotive_parts  9.5%   6.1%      3.4% 7.0%          False
```

記事に掲載した数値と一致します。

## 本連載で提案する3つの指標

| 指標 | 定義 | 何を測るか |
|---|---|---|
| **SAROIC** | (NOPAT − EL) / (投下資本 + 経済資本) | リスクを織り込んだセグメント別の収益性 |
| **ERMI** | 1 / 平均反映日数 | リスク認識から財務反映までの速さ |
| **RDC** | 1 − NPV の標準偏差 / \|NPV の平均\| | 経営判断の頑健性 |

いずれも本連載で提案する指標です。既存の RAROC・RAROR から発想を継承しています。

## サンプルデータ

架空企業「エタール精密機械工業株式会社」のデータです。実在の企業とは関係ありません。

| ファイル | 内容 |
|---|---|
| `data/segments_pl.csv` | 4セグメント × 36ヶ月の P/L |
| `data/risk_register.csv` | リスクカテゴリ別の PD・LGD・EAD |
| `data/capital_allocation.csv` | セグメント別の投下資本・経済資本・WACC |
| `data/fx_rates.csv` | USD/JPY、EUR/JPY、CNY/JPY の月次推移 |
| `data/risk_timeline.csv` | 30件のリスクについて、認識日と財務反映日の対応表 |
| `data/regulatory_events.csv` | 米中欧日の規制イベント年表 |
| `data/scenario_params.csv` | RDC のシナリオを作るためのセグメント別パラメータ |

数値はすべて架空ですが、**記事に掲載した ROIC・SAROIC・期待損失・反映日数の統計を再現するように作ってあります。**

CSV は BOM 付きの UTF-8（`utf-8-sig`）で保存しています。Excel でそのまま開いても、日本語が文字化けしません。pandas の `read_csv` は BOM を自動で取り除くので、読み込み側で指定する必要はありません。

データを作り直すには、次を実行します。

```bash
python scripts/generate_sample_data.py
```

乱数の種を固定しているので、何度実行しても同じデータが得られます。

## テスト

```bash
pytest
```

記事に掲載した数値が再現されることを、テストで確かめています。

```python
# tests/test_pipeline.py ── ROIC と SAROIC
EXPECTED = {
    "industrial_robots": (0.161, 0.142),
    "semiconductor_eq":  (0.138, 0.087),
    "medical_precision": (0.123, 0.115),
    "automotive_parts":  (0.095, 0.061),
}

# tests/test_timeline.py ── リスク認識から財務反映までの日数
EXPECTED_STATS = {
    "count": 30, "mean": 87.4, "std": 12.3, "min": 62.0,
    "25%": 78.0, "50%": 89.0, "75%": 95.0, "max": 115.0,
}
```

## RDC の計算

```bash
python -c "from erm_fpa.scenarios import build_rdc_table; print(build_rdc_table())"
```

セグメントごとに5年分のキャッシュフローを1万通り作り、NPV のばらつきから RDC を計算します。シナリオは、需要の水準のぶれ、年ごとのぶれ、リスク事象(起きた年から後のキャッシュフローを減らす)の三つを重ねて作ります。乱数の種を固定しているので、結果は記事の値(0.78、0.42、0.85、0.55)と一致します。

## Notebook

```bash
jupyter lab notebooks/
```

| ファイル | 内容 |
|---|---|
| `01_basic_pipeline.ipynb` | FP&A × ERM パイプラインの全体像 |
| `02_var_es_calculation.ipynb` | VaR・ES の計算ステップ |
| `03_saroic_analysis.ipynb` | SAROIC のセグメント別分析 |
| `04_rdc_monte_carlo.ipynb` | RDC の Monte Carlo 実装 |
| `05_dashboard_design.ipynb` | ダッシュボード設計の試作 |

## Streamlit のダッシュボード

```bash
streamlit run dashboards/etale_seimitsu_kikai_dashboard.py
```

左のサイドバーで WACC、シナリオ数、VaR・ES の信頼水準、RDC の目標値を変えられます。表は CSV で、グラフは PNG で保存できます。

## リアルタイムのダッシュボード(FastAPI + React 19)

バックエンドを起動します。

```bash
cd backend
uvicorn main:app --port 8000
```

別のターミナルで、フロントエンドを起動します。Node.js 20 以降が必要です。

```bash
cd frontend
npm install
npm run dev
```

ブラウザで表示されたアドレスを開き、次のようにリスクイベントを送ると、画面の SAROIC・ERMI・RDC が更新されます。バックエンドが返す SAROIC・ERMI・RDC は、画面の動きを見るためのデモ用の固定値です。

```bash
curl -X POST http://localhost:8000/api/risk-event -H "Content-Type: application/json" -d '{"event_id":"E1","event_type":"regulatory","severity":0.8,"affected_segments":["semiconductor_eq"],"estimated_pd":0.45,"estimated_lgd":0.5,"estimated_ead":1000000000,"detected_at":"2026-12-01T09:00:00"}'
```

## 稟議書のテンプレート

`templates/proposal_template.md` に、投資前後の SAROIC・RDC を比べる稟議書のテンプレートがあります。

## ベンチマーク

```bash
python benchmarks/full_pipeline_benchmark.py
```

CSV の読み込みから SAROIC の計算までの所要時間を測ります。

## 構成

```
src/erm_fpa/      指標の計算、データモデル、パイプライン
tests/            記事の数値を再現するテスト
scripts/          実行スクリプト
notebooks/        Jupyter Notebook
dashboards/       Streamlit のダッシュボード
templates/        稟議書のテンプレート
benchmarks/       所要時間の測定
data/             サンプルデータ
formal/idris/     依存型による保証（Idris）
formal/coq/       定理証明（Coq）
polyglot/         同じ SAROIC を8言語で書いたもの
backend/          FastAPI の WebSocket サーバー
frontend/         React 19 のダッシュボード
sql/              Postgres への問い合わせ
```

## 形式手法について

`formal/coq/` の2つの証明は、Coq 8.18 の `coqc` で検証が通ることを確認しています。

`formal/idris/` のコードは、**記事で示した考え方を表すものであり、処理系での検証は行っていません。**

Idris と Coq の処理系を入れて確かめる場合は、それぞれの公式サイトをご参照ください。

## 多言語版

`polyglot/` には、同じ SAROIC の計算を8つの言語で書いたものを収めています。

言語の比較を簡単にするため、ここでは分母から経済資本を省いた簡略式 (NOPAT − EL) / 投下資本 を使っています。正式な定義は (NOPAT − EL) / (投下資本 + 経済資本) で、`src/erm_fpa/metrics.py` に実装しています。

| 言語 | ファイル |
|---|---|
| Python | `saroic.py` |
| Haskell | `Saroic.hs` |
| Julia | `saroic.jl` |
| Rust | `saroic.rs` |
| C++ | `saroic.cpp` |
| TypeScript | `saroic.ts` |
| Idris | `../formal/idris/Saroic.idr` |
| Coq | `../formal/coq/SaroicWacc.v` |

## ライセンス

MIT License
