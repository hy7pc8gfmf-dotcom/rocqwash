open Datatypes
open Nat
open Ledger_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val valid_cohort : ledger_row -> bool **)

let valid_cohort r =
  match r.row_verdict with
  | Av_pending -> Coq_true
  | _ -> negb (eqb r.row_pilot_n O)

(** val fold_state_some_row : __ **)

let fold_state_some_row =
  __

(** val admitted_state_has_nonempty_cohort : __ **)

let admitted_state_has_nonempty_cohort =
  __

(** val frozen_cohort_row_pending : ledger_row **)

let frozen_cohort_row_pending =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))); row_domain = (S (S (S (S (S O))))); row_round = (S
    O); row_rubric_ver = Rv_1_2; row_pilot_n = O; row_metrics = Coq_nil;
    row_verdict = Av_pending; row_actor = (S (S (S O))); row_batch = (S (S (S
    (S (S O))))); row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_cohort_zero_pilot_pending : __ **)

let frozen_cohort_zero_pilot_pending =
  __

(** val frozen_cohort_row_admitted : ledger_row **)

let frozen_cohort_row_admitted =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))); row_domain = (S (S (S (S (S O))))); row_round =
    (S (S O)); row_rubric_ver = Rv_1_2; row_pilot_n = O; row_metrics =
    Coq_nil; row_verdict = Av_admitted; row_actor = (S (S (S O))); row_batch =
    (S (S (S (S (S O))))); row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_cohort_zero_pilot_admitted_reject : __ **)

let frozen_cohort_zero_pilot_admitted_reject =
  __

(** val frozen_cohort_row_admitted_ok : ledger_row **)

let frozen_cohort_row_admitted_ok =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S O))))))))))))))))))))))); row_domain = (S (S (S (S (S (S O))))));
    row_round = (S (S O)); row_rubric_ver = Rv_1_4r1; row_pilot_n = (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S O)))))))))))))))); row_metrics =
    Coq_nil; row_verdict = Av_admitted; row_actor = (S (S (S (S O))));
    row_batch = (S (S (S (S (S (S O)))))); row_fp = (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_cohort_nonzero_pilot_admitted : __ **)

let frozen_cohort_nonzero_pilot_admitted =
  __

(** val frozen_cohort_ledger : ledger_row list **)

let frozen_cohort_ledger =
  Coq_cons (frozen_cohort_row_pending, (Coq_cons
    (frozen_cohort_row_admitted_ok, (Coq_cons ({ row_id = (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))); row_domain = (S (S (S (S (S (S (S (S O))))))));
    row_round = (S (S (S O))); row_rubric_ver = Rv_1_2; row_pilot_n = O;
    row_metrics = Coq_nil; row_verdict = Av_pending; row_actor = (S (S (S (S
    O)))); row_batch = (S (S (S (S (S (S O)))))); row_fp = (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) },
    Coq_nil)))))

(** val frozen_cohort_ledger_all_valid : __ **)

let frozen_cohort_ledger_all_valid =
  __
