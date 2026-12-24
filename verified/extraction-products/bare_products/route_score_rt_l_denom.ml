open BinInt
open BinNums
open Datatypes
open List
open Nat
open QArith_base
open Ledger_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val decided_key : nat **)

let decided_key =
  O

(** val metric_decided : ledger_row -> coq_Q option **)

let metric_decided r =
  match find (fun p -> eqb (fst p) decided_key) r.row_metrics with
  | Some p -> Some (snd p)
  | None -> None

(** val coq_Qofnat : nat -> coq_Q **)

let coq_Qofnat n =
  inject_Z (Z.of_nat n)

(** val valid_decided_bound : ledger_row -> bool **)

let valid_decided_bound r =
  match metric_decided r with
  | Some q -> coq_Qle_bool q (coq_Qofnat r.row_pilot_n)
  | None -> Coq_true

(** val decided_le_pilot_n : __ **)

let decided_le_pilot_n =
  __

(** val fold_state_some_row : __ **)

let fold_state_some_row =
  __

(** val state_decided_le_pilot_n : __ **)

let state_decided_le_pilot_n =
  __

(** val frozen_Qofnat_anchor : __ **)

let frozen_Qofnat_anchor =
  __

(** val frozen_denom_row_eq : ledger_row **)

let frozen_denom_row_eq =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S O))))))))))))))))))))))))))))))); row_domain =
    (S (S (S (S (S (S (S O))))))); row_round = (S O); row_rubric_ver = Rv_1_2;
    row_pilot_n = (S (S (S (S (S O))))); row_metrics = (Coq_cons ((Coq_pair
    (O, { coq_Qnum = (Zpos Coq_xH); coq_Qden = Coq_xH })), Coq_nil));
    row_verdict = Av_admitted; row_actor = (S (S (S O))); row_batch = (S (S (S
    (S (S O))))); row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_decided_bound_eq_row : __ **)

let frozen_decided_bound_eq_row =
  __

(** val frozen_denom_row_multi : ledger_row **)

let frozen_denom_row_multi =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S O))))))))))))))))))))))))))))))));
    row_domain = (S (S (S (S (S (S (S O))))))); row_round = (S (S O));
    row_rubric_ver = Rv_1_4r1; row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S O)))))))))))))))); row_metrics = (Coq_cons ((Coq_pair ((S
    O), { coq_Qnum = (Zpos (Coq_xO Coq_xH)); coq_Qden = (Coq_xI Coq_xH) })),
    (Coq_cons ((Coq_pair (O, { coq_Qnum = (Zpos Coq_xH); coq_Qden =
    Coq_xH })), Coq_nil)))); row_verdict = Av_admitted; row_actor = (S (S (S
    O))); row_batch = (S (S (S (S (S O))))); row_fp = (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_metric_decided_first_match : __ **)

let frozen_metric_decided_first_match =
  __

(** val frozen_denom_row_over : ledger_row **)

let frozen_denom_row_over =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S O)))))))))))))))))))))))))))))))));
    row_domain = (S (S (S (S (S (S (S O))))))); row_round = (S (S (S O)));
    row_rubric_ver = Rv_1_2; row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S O)))))))))))))))); row_metrics = (Coq_cons ((Coq_pair (O,
    { coq_Qnum = (Zpos (Coq_xI (Coq_xO (Coq_xO (Coq_xO Coq_xH))))); coq_Qden =
    Coq_xH })), Coq_nil)); row_verdict = Av_admitted; row_actor = (S (S (S
    O))); row_batch = (S (S (S (S (S O))))); row_fp = (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_decided_bound_over_reject : __ **)

let frozen_decided_bound_over_reject =
  __

(** val frozen_denom_row_none : ledger_row **)

let frozen_denom_row_none =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S O))))))))))))))))))))))))))))))))));
    row_domain = (S (S (S (S (S (S (S (S O)))))))); row_round = (S O);
    row_rubric_ver = Rv_1_2; row_pilot_n = O; row_metrics = Coq_nil;
    row_verdict = Av_pending; row_actor = (S (S (S (S O)))); row_batch = (S (S
    (S (S (S (S O)))))); row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_metric_decided_none : __ **)

let frozen_metric_decided_none =
  __
