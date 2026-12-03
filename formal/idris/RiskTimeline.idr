-- 「リスク認識日 ≤ 財務反映日」を型レベルで保証する依存型
module RiskTimeline

import Data.Nat

||| リスク認識から財務反映までのタイムライン
||| 依存型により「認識日 ≤ 反映日」をコンパイル時に強制
data RiskTimeline : (recognizeDay : Nat) -> (reflectDay : Nat) -> Type where
  MkRiskTimeline :
    (recognize : Nat) ->
    (reflect : Nat) ->
    {auto prf : LTE recognize reflect} ->  -- ★認識日 ≤ 反映日の証明
    RiskTimeline recognize reflect

||| 90日以内に反映されたタイムラインだけが構築可能な型
data WithinNinety : RiskTimeline r f -> Type where
  MkWithinNinety :
    {timeline : RiskTimeline r f} ->
    {auto prfDelay : LTE (f `minus` r) 90} ->  -- ★差分 ≤ 90 の証明
    WithinNinety timeline

||| 例:Day 5 に認識、Day 90 に反映 → 構築可能(85日 ≤ 90日)
exampleValid : WithinNinety (MkRiskTimeline 5 90)
exampleValid = MkWithinNinety

||| 例:Day 5 に認識、Day 100 に反映 → コンパイルエラー!(95日 > 90日)
-- exampleInvalid : WithinNinety (MkRiskTimeline 5 100)
-- exampleInvalid = MkWithinNinety  -- これは型エラーになる
