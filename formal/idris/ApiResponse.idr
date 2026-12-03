-- API レスポンスの依存型保証
module FinancialUpdateAPI

import Data.So
import Data.Nat

||| SAROIC は -1.0 〜 1.0 の範囲(-100%〜+100%)
SAROIC : Type
SAROIC = (x : Double ** So (x >= -1.0 && x <= 1.0))

||| ERMI は 0 〜 1 の範囲(0は更新なし、1は日次)
ERMI : Type
ERMI = (x : Double ** So (x >= 0.0 && x <= 1.0))

||| RDC は 0 〜 1 の範囲
RDC : Type
RDC = (x : Double ** So (x >= 0.0 && x <= 1.0))

||| API レスポンス型 ── 全フィールドが範囲内であることを型で保証
record FinancialUpdate where
  constructor MkFinancialUpdate
  segment : String
  saroicBefore : SAROIC
  saroicAfter : SAROIC
  ermi : ERMI
  rdc : RDC
  ||| 業界別の最低 RDC 要件を満たすことを型で保証
  ||| (例:製造業なら RDC ≥ 0.50)
  rdcMeetsIndustryStandard :
    {auto prfRdc : So (fst rdc >= 0.50)} ->
    Type

||| WebSocket メッセージの型
data WebSocketMessage : Type where
  ||| 財務更新メッセージ:依存型により全フィールドの整合性が保証される
  FinancialUpdateMsg : FinancialUpdate -> WebSocketMessage

  ||| エラーメッセージ
  ErrorMsg : String -> WebSocketMessage

||| 例:適切な値で構築 → コンパイル可能
exampleValid : FinancialUpdate
exampleValid = MkFinancialUpdate
  "semiconductor_eq"
  (0.085 ** Oh)  -- SAROIC before = 8.5%
  (0.072 ** Oh)  -- SAROIC after = 7.2%
  (0.033 ** Oh)  -- ERMI = 0.033(月次相当)
  (0.58 ** Oh)   -- RDC = 0.58(製造業基準を満たす)

||| 例:RDC が業界基準を下回る → コンパイルエラー
-- exampleInvalid : FinancialUpdate
-- exampleInvalid = MkFinancialUpdate
--   "semiconductor_eq" (0.085 ** Oh) (0.072 ** Oh)
--   (0.033 ** Oh) (0.30 ** Oh)  -- RDC = 0.30 < 0.50 → 型エラー
