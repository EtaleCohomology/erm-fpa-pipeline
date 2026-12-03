data RiskTimeline : (recognizeDay : Nat) -> (reflectDay : Nat) -> Type where
  MkRiskTimeline :
    (recognize : Nat) ->
    (reflect : Nat) ->
    {auto prf : LTE recognize reflect} ->  -- ★認識日 ≤ 反映日
    RiskTimeline recognize reflect
