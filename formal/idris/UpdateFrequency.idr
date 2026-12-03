-- 経営ダッシュボードの更新頻度を型レベルで分類・制約
module UpdateFrequency

import Data.Nat

||| 更新頻度の段階的な型(秒数で表現)
data UpdateFrequency : Type where
  RealTime  : UpdateFrequency  -- 1秒オーダー
  Daily     : UpdateFrequency  -- 86400秒
  Weekly    : UpdateFrequency  -- 604800秒
  Monthly   : UpdateFrequency  -- 約2592000秒
  Quarterly : UpdateFrequency  -- 約7776000秒
  Annual    : UpdateFrequency  -- 約31536000秒

||| 業界の分類
data Industry : Type where
  Banking       : Industry  -- 銀行
  Insurance     : Industry  -- 保険
  Manufacturing : Industry  -- 製造業
  Utility       : Industry  -- 公益事業

||| 業界ごとの最低限必要な更新頻度
||| (本記事の調査結果に基づく)
minimumRequiredFrequency : Industry -> UpdateFrequency
minimumRequiredFrequency Banking       = Daily      -- VaR は日次が標準
minimumRequiredFrequency Insurance     = Weekly     -- 保険ALM は週次〜月次
minimumRequiredFrequency Manufacturing = Monthly    -- 製造業は月次が先進
minimumRequiredFrequency Utility       = Quarterly  -- 公益事業は四半期

||| 「actualFreq が requiredFreq より細かい」関係を表現する型
data IsAtLeastAsFrequent : (actual : UpdateFrequency) ->
                           (required : UpdateFrequency) ->
                           Type where
  RealTimeIsFinest      : IsAtLeastAsFrequent RealTime r
  DailyOK               : IsAtLeastAsFrequent Daily Daily
  DailyBeatsWeekly      : IsAtLeastAsFrequent Daily Weekly
  -- ...(その他の関係も網羅的に定義)

||| ダッシュボードの更新頻度が業界要請を満たすことを型で保証
data CompliantDashboard : (industry : Industry) ->
                          (actualFreq : UpdateFrequency) ->
                          Type where
  MkCompliant :
    {industry : Industry} ->
    {actualFreq : UpdateFrequency} ->
    {auto prf : IsAtLeastAsFrequent actualFreq
                                    (minimumRequiredFrequency industry)} ->
    CompliantDashboard industry actualFreq

||| 例:銀行で日次更新ダッシュボード → コンパイルOK
exampleBank : CompliantDashboard Banking Daily
exampleBank = MkCompliant

||| 例:銀行で月次更新ダッシュボード → コンパイルエラー!
||| (Daily 要請に Monthly では足りない)
-- exampleBankBad : CompliantDashboard Banking Monthly
-- exampleBankBad = MkCompliant  -- 型エラー
