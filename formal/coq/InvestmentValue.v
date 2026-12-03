(* 正式な定義 SAROIC = (NOPAT - EL) / (投下資本 + 経済資本) での証明。記事 7.11 節 *)
Require Import Reals Lra.
Open Scope R_scope.

(* SAROIC = (NOPAT - EL) / (投下資本 + 経済資本) *)
Definition calculate_saroic (nopat el ic ec : R) : R :=
  (nopat - el) / (ic + ec).

(* 投下資本と経済資本の合計が正で、NOPAT - EL が WACC × (投下資本 + 経済資本) を
   上回るなら、SAROIC は WACC を上回る *)
Theorem saroic_exceeds_wacc :
  forall nopat el ic ec wacc,
    ic + ec > 0 ->
    nopat - el > wacc * (ic + ec) ->
    calculate_saroic nopat el ic ec > wacc.
Proof.
  intros nopat el ic ec wacc Hpos H.
  unfold calculate_saroic, Rdiv.
  apply Rmult_lt_reg_r with (ic + ec); [exact Hpos |].
  rewrite Rmult_assoc, Rinv_l by (apply Rgt_not_eq; exact Hpos).
  lra.
Qed.
