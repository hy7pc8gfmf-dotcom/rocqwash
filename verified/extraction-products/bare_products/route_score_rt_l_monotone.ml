open Datatypes
open List
open Nat
open Ledger_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val rv_rank : rubric_ver -> nat **)

let rv_rank = function
| Rv_1_0 -> O
| Rv_1_1 -> S O
| Rv_1_2 -> S (S O)
| Rv_1_3 -> S (S (S O))
| Rv_1_3_20261212 -> S (S (S O))
| Rv_1_4 -> S (S (S (S O)))
| _ -> S (S (S (S (S O))))

(** val pair_ok : ledger_row -> ledger_row -> bool **)

let pair_ok a b =
  match negb (eqb a.row_domain b.row_domain) with
  | Coq_true -> Coq_true
  | Coq_false -> leb (rv_rank a.row_rubric_ver) (rv_rank b.row_rubric_ver)

(** val domain_monotone : ledger_row list -> bool **)

let rec domain_monotone = function
| Coq_nil -> Coq_true
| Coq_cons (a, l') ->
  (match forallb (fun b -> pair_ok a b) l' with
   | Coq_true -> domain_monotone l'
   | Coq_false -> Coq_false)

(** val last_dom_rv : nat -> ledger_row list -> rubric_ver option **)

let rec last_dom_rv d = function
| Coq_nil -> None
| Coq_cons (a, l') ->
  (match last_dom_rv d l' with
   | Some rv -> Some rv
   | None ->
     (match eqb a.row_domain d with
      | Coq_true -> Some a.row_rubric_ver
      | Coq_false -> None))

(** val monotone_guard : ledger_row list -> ledger_row -> bool **)

let monotone_guard l r =
  match last_dom_rv r.row_domain l with
  | Some rv -> leb (rv_rank rv) (rv_rank r.row_rubric_ver)
  | None -> Coq_true

(** val leb_refl_b : __ **)

let leb_refl_b =
  __

(** val leb_trans_b : __ **)

let leb_trans_b =
  __

(** val eqb_third : __ **)

let eqb_third =
  __

(** val andb_assoc_b : __ **)

let andb_assoc_b =
  __

(** val andb_true_r_b : __ **)

let andb_true_r_b =
  __

(** val forallb_intro : __ **)

let forallb_intro =
  __

(** val forallb_in_true : __ **)

let forallb_in_true =
  __

(** val forallb_app_b : __ **)

let forallb_app_b =
  __

(** val last_dom_rv_in : __ **)

let last_dom_rv_in =
  __

(** val last_dom_rv_some_of_in : __ **)

let last_dom_rv_some_of_in =
  __

(** val last_dom_none_no_row : __ **)

let last_dom_none_no_row =
  __

(** val monotone_le_last : __ **)

let monotone_le_last =
  __

(** val domain_monotone_app_true : __ **)

let domain_monotone_app_true =
  __

(** val append_preserves_domain_monotone : __ **)

let append_preserves_domain_monotone =
  __

(** val frozen_rv_rank_alias : __ **)

let frozen_rv_rank_alias =
  __

(** val frozen_mono_row_a : ledger_row **)

let frozen_mono_row_a =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))); row_domain = (S (S (S (S (S
    O))))); row_round = (S O); row_rubric_ver = Rv_1_3; row_pilot_n = (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S O)))))))))))))))); row_metrics =
    Coq_nil; row_verdict = Av_admitted; row_actor = (S (S (S O))); row_batch =
    (S (S (S (S (S O))))); row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S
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
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_mono_row_b : ledger_row **)

let frozen_mono_row_b =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))); row_domain = (S (S (S (S (S
    O))))); row_round = (S (S O)); row_rubric_ver = Rv_1_3_20261212;
    row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))); row_metrics = Coq_nil; row_verdict = Av_admitted;
    row_actor = (S (S (S O))); row_batch = (S (S (S (S (S O))))); row_fp = (S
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
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_mono_row_c : ledger_row **)

let frozen_mono_row_c =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))); row_domain = (S (S (S (S (S
    (S (S (S (S O))))))))); row_round = (S (S O)); row_rubric_ver = Rv_1_4r1;
    row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))); row_metrics = Coq_nil; row_verdict = Av_admitted;
    row_actor = (S (S (S (S O)))); row_batch = (S (S (S (S (S (S O))))));
    row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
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
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_mono_ledger : ledger_row list **)

let frozen_mono_ledger =
  Coq_cons (frozen_mono_row_a, (Coq_cons (frozen_mono_row_b, (Coq_cons
    (frozen_mono_row_c, Coq_nil)))))

(** val frozen_domain_monotone_alias_step : __ **)

let frozen_domain_monotone_alias_step =
  __

(** val frozen_mono_degrading : ledger_row **)

let frozen_mono_degrading =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))); row_domain = (S (S (S (S (S
    O))))); row_round = (S (S (S O))); row_rubric_ver = Rv_1_2; row_pilot_n =
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S O))))))))))))))));
    row_metrics = Coq_nil; row_verdict = Av_admitted; row_actor = (S (S (S (S
    O)))); row_batch = (S (S (S (S (S (S O)))))); row_fp = (S (S (S (S (S (S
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
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_domain_monotone_degradation : __ **)

let frozen_domain_monotone_degradation =
  __

(** val frozen_domain_monotone_cross_domain : __ **)

let frozen_domain_monotone_cross_domain =
  __

(** val frozen_mono_append_row : ledger_row **)

let frozen_mono_append_row =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))); row_domain = (S (S (S (S
    (S O))))); row_round = (S (S (S O))); row_rubric_ver = Rv_1_4r1;
    row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))); row_metrics = Coq_nil; row_verdict = Av_admitted;
    row_actor = (S (S (S (S O)))); row_batch = (S (S (S (S (S (S O))))));
    row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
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
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_monotone_guard_instance : __ **)

let frozen_monotone_guard_instance =
  __

(** val frozen_append_preserves_monotone_instance : __ **)

let frozen_append_preserves_monotone_instance =
  __
