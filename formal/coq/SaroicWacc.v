(* 簡略式 SAROIC = (NOPAT - EL) / 投下資本 での証明。記事 14.5.7.2 節 *)
Require Import Reals Lra.
Open Scope R_scope.

Definition calculate_saroic (nopat el ic : R) : R :=
  (nopat - el) / ic.

Theorem saroic_exceeds_wacc :
  forall nopat el ic wacc,
    ic > 0 -> nopat - el > wacc * ic ->
    calculate_saroic nopat el ic > wacc.
Proof.
  intros nopat el ic wacc Hic H.
  unfold calculate_saroic, Rdiv.
  apply Rmult_lt_reg_r with ic; [exact Hic |].
  rewrite Rmult_assoc, Rinv_l by (apply Rgt_not_eq; exact Hic).
  lra.
Qed.
