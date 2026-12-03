-- 投資判断ロジックを Idris の依存型で表現
module InvestmentDecision

import Data.Nat
import Data.So

||| SAROIC は実数値(%表記)
SAROIC : Type
SAROIC = Double

||| 投資判断の必要十分条件:投資後 SAROIC が投資前を上回る
data SaroicImprovement : (before : SAROIC) -> (after : SAROIC) -> Type where
  MkImprovement :
    (before : SAROIC) ->
    (after : SAROIC) ->
    {auto prf : So (after > before)} ->  -- ★型レベルで改善を保証
    SaroicImprovement before after

||| 投資判断の結果型
data InvestmentDecision : Type where
  ||| 承認:SAROIC 改善が証明された場合のみ構築可能
  Approve :
    {before : SAROIC} ->
    {after : SAROIC} ->
    (improvement : SaroicImprovement before after) ->
    (investmentCost : Double) ->
    {auto prfCost : So (investmentCost > 0.0)} ->
    InvestmentDecision

  ||| 却下:理由を明示する必要がある
  Reject :
    (reason : String) ->
    InvestmentDecision

||| 例:SAROIC が 5.2% → 6.1% に改善する投資 5億円 → 承認可能
exampleApprove : InvestmentDecision
exampleApprove = Approve (MkImprovement 5.2 6.1) 5_000_000_000.0

||| 例:SAROIC が 5.2% → 5.1% に劣化する投資 → コンパイルエラー!
||| Approve コンストラクタが呼べない
-- exampleReject : InvestmentDecision
-- exampleReject = Approve (MkImprovement 5.2 5.1) 5_000_000_000.0
--                                         ^^^^^^^ 型エラー
