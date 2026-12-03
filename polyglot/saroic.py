# 簡略式 SAROIC = (NOPAT - EL) / 投下資本。
# 言語の比較のため、分母の経済資本を省いている。
# 正式な定義は (NOPAT - EL) / (投下資本 + 経済資本)。src/erm_fpa/metrics.py を参照。


def calculate_saroic(
    nopat: float, expected_loss: float, invested_capital: float
) -> float:
    """SAROIC を計算する(簡略式)"""
    return (nopat - expected_loss) / invested_capital


# 使用例
saroic = calculate_saroic(100e8, 5e8, 1000e8)  # 0.095
