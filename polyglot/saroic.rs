// 簡略式 SAROIC = (NOPAT - EL) / 投下資本。言語の比較のため、分母の経済資本を省いている。
// 正式な定義は (NOPAT - EL) / (投下資本 + 経済資本)。src/erm_fpa/metrics.py を参照。

fn calculate_saroic(nopat: f64, expected_loss: f64, invested_capital: f64) -> f64 {
    (nopat - expected_loss) / invested_capital
}

fn main() {
    let saroic = calculate_saroic(100e8, 5e8, 1000e8);
    println!("SAROIC = {:.4}", saroic);  // 0.0950
}
