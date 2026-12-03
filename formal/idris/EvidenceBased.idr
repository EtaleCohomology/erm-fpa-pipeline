-- 本記事の哲学を Idris の依存型で表現する
module BusinessDecisionPhilosophy

import Data.So

||| データの妥当性を表現する型
data DataIsValid : (data : DataSet) -> Type where
  ValidatedData :
    {data : DataSet} ->
    {auto prfFreshness : So (data.lastUpdate < currentTime + 86400)} ->  -- ★1日以内に更新
    {auto prfCompleteness : So (data.coveragePercent > 0.95)} ->  -- ★95%以上カバー
    {auto prfAccuracy : So (data.errorRate < 0.001)} ->  -- ★誤差率0.1%未満
    DataIsValid data

||| 経営判断の2つの型 ── データ駆動か、勘か
data BusinessDecision : Type where
  ||| データに基づく経営判断:データ妥当性の証明と、リスク考慮後リターン、信頼区間が必要
  EvidenceBased :
    (data : DataSet) ->
    (validation : DataIsValid data) ->
    (riskAdjustedReturn : SAROIC) ->
    (decisionConfidence : RDC) ->
    {auto prfSAROIC : So (riskAdjustedReturn > 0.07)} ->  -- ★WACC 7% を超える
    {auto prfRDC : So (decisionConfidence > 0.5)} ->  -- ★信頼性50%以上
    BusinessDecision

  ||| 勘に基づく経営判断(本記事が乗り越えるべき対象)
  IntuitionBased :
    (gutFeeling : Manager) ->
    (rationalization : String) ->
    BusinessDecision

||| 本記事の主張:EvidenceBased を構築可能にすることが、データサイエンティストの使命
||| 構築可能な経営判断 ⇔ データ駆動経営の実現
exampleEvidenceBased : BusinessDecision
exampleEvidenceBased = EvidenceBased
  semiconductorEqData
  (ValidatedData {prfFreshness = ?p1, prfCompleteness = ?p2, prfAccuracy = ?p3})
  0.085  -- SAROIC = 8.5%
  0.72   -- RDC = 0.72

||| 本記事の課題:多くの日本企業の経営判断は IntuitionBased
||| データサイエンティスト・BI エンジニアの仕事は、これを EvidenceBased に
||| 移し替える Python パイプライン(`erm-fpa-pipeline`)を構築すること
