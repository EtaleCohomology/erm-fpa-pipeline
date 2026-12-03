-- 簡略式 SAROIC = (NOPAT - EL) / 投下資本。言語の比較のため、分母の経済資本を省いている。
-- 正式な定義は (NOPAT - EL) / (投下資本 + 経済資本)。src/erm_fpa/metrics.py を参照。

calculateSaroic :: Double -> Double -> Double -> Double
calculateSaroic nopat expectedLoss investedCapital =
    (nopat - expectedLoss) / investedCapital

main :: IO ()
main = print (calculateSaroic 1.0e10 5.0e8 1.0e11)  -- 9.5e-2
