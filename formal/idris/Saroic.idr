||| SAROIC を計算する。投下資本が0でないことを型レベルで保証
calculateSaroic :
  (nopat : Double) ->
  (expectedLoss : Double) ->
  (investedCapital : Double) ->
  {auto prfNonZero : So (investedCapital > 0.0)} ->
  Double
calculateSaroic nopat expectedLoss investedCapital =
  (nopat - expectedLoss) / investedCapital
