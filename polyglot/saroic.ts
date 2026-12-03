// 簡略式 SAROIC = (NOPAT - EL) / 投下資本。言語の比較のため、分母の経済資本を省いている。
// 正式な定義は (NOPAT - EL) / (投下資本 + 経済資本)。src/erm_fpa/metrics.py を参照。

export function calculateSaroic(
  nopat: number,
  expectedLoss: number,
  investedCapital: number,
): number {
  return (nopat - expectedLoss) / investedCapital;
}

// React コンポーネントでの使用例
const saroic = calculateSaroic(100e8, 5e8, 1000e8);  // 0.095
