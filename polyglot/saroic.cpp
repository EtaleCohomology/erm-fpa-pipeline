// 簡略式 SAROIC = (NOPAT - EL) / 投下資本。言語の比較のため、分母の経済資本を省いている。
// 正式な定義は (NOPAT - EL) / (投下資本 + 経済資本)。src/erm_fpa/metrics.py を参照。

#include <iostream>

double calculate_saroic(double nopat, double expected_loss, double invested_capital) {
    return (nopat - expected_loss) / invested_capital;
}

int main() {
    double saroic = calculate_saroic(100e8, 5e8, 1000e8);
    std::cout << "SAROIC = " << saroic << std::endl;  // 0.095
    return 0;
}
