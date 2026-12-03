# 簡略式 SAROIC = (NOPAT - EL) / 投下資本。言語の比較のため、分母の経済資本を省いている。
# 正式な定義は (NOPAT - EL) / (投下資本 + 経済資本)。src/erm_fpa/metrics.py を参照。

function calculate_saroic(nopat::Float64, expected_loss::Float64, invested_capital::Float64)::Float64
    return (nopat - expected_loss) / invested_capital
end

# 使用例
saroic = calculate_saroic(100e8, 5e8, 1000e8)  # 0.095
