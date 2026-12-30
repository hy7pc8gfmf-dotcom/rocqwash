open BinNums
open Datatypes
open Nat
open QArith_base
open Ledger_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val state_fold_app_neq : __ **)

let state_fold_app_neq =
  __

(** val state_frame : __ **)

let state_frame =
  __

(** val seen_set_idempotence : __ **)

let seen_set_idempotence =
  __

(** val seen_set_idempotence_id_axis : __ **)

let seen_set_idempotence_id_axis =
  __

(** val replay_zero_new_rows : __ **)

let replay_zero_new_rows =
  __

(** val rubric_ver_closed : __ **)

let rubric_ver_closed =
  __

(** val rubric_ver_all_nodup : __ **)

let rubric_ver_all_nodup =
  __

(** val rubric_ver_roundtrip : __ **)

let rubric_ver_roundtrip =
  __

(** val rubric_ver_unknown_name_none : __ **)

let rubric_ver_unknown_name_none =
  __

(** val row_rubric_ver_in_inventory : __ **)

let row_rubric_ver_in_inventory =
  __

(** val frozen_row_a : ledger_row **)

let frozen_row_a =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S O))))))))))); row_domain = (S (S
    (S (S (S (S (S O))))))); row_round = (S O); row_rubric_ver = Rv_1_2;
    row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))); row_metrics = (Coq_cons ((Coq_pair (O, { coq_Qnum =
    (Zpos Coq_xH); coq_Qden = (Coq_xO Coq_xH) })), Coq_nil)); row_verdict =
    Av_pending; row_actor = (S (S (S O))); row_batch = (S (S (S (S (S O)))));
    row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_row_b : ledger_row **)

let frozen_row_b =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S O)))))))))))); row_domain =
    (S (S (S (S (S (S (S (S (S O))))))))); row_round = (S (S O));
    row_rubric_ver = Rv_1_4r1; row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S O)))))))))))))))); row_metrics = (Coq_cons ((Coq_pair ((S
    O), { coq_Qnum = (Zpos (Coq_xI Coq_xH)); coq_Qden = (Coq_xO (Coq_xO
    Coq_xH)) })), Coq_nil)); row_verdict = Av_admitted; row_actor = (S (S (S
    O))); row_batch = (S (S (S (S (S O))))); row_fp = (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_row_c : ledger_row **)

let frozen_row_c =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S O)))))))))))));
    row_domain = (S (S (S (S (S (S (S O))))))); row_round = (S (S O));
    row_rubric_ver = Rv_1_3_20261212; row_pilot_n = (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S O)))))))))))))))))))))));
    row_metrics = (Coq_cons ((Coq_pair (O, { coq_Qnum = (Zpos Coq_xH);
    coq_Qden = Coq_xH })), Coq_nil)); row_verdict = Av_admitted; row_actor =
    (S (S (S (S O)))); row_batch = (S (S (S (S (S (S O)))))); row_fp = (S (S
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
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_replay_row : ledger_row **)

let frozen_replay_row =
  { row_id = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))));
    row_domain = (S (S (S (S (S (S (S O))))))); row_round = (S O);
    row_rubric_ver = Rv_1_2; row_pilot_n = (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S O)))))))))))))))); row_metrics = (Coq_cons ((Coq_pair (O,
    { coq_Qnum = (Zpos Coq_xH); coq_Qden = (Coq_xO Coq_xH) })), Coq_nil));
    row_verdict = Av_pending; row_actor = (S (S (S O))); row_batch = (S (S (S
    (S (S O))))); row_fp = (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) }

(** val frozen_ledger : ledger_row list **)

let frozen_ledger =
  Coq_cons (frozen_row_a, (Coq_cons (frozen_row_b, (Coq_cons (frozen_row_c,
    Coq_nil)))))

(** val frozen_state_later_recording : __ **)

let frozen_state_later_recording =
  __

(** val frozen_state_unrecorded_none : __ **)

let frozen_state_unrecorded_none =
  __

(** val frozen_replay_id_axis : __ **)

let frozen_replay_id_axis =
  __

(** val frozen_replay_fp_axis : __ **)

let frozen_replay_fp_axis =
  __

(** val frozen_state_matches : bool **)

let frozen_state_matches =
  match state_of (S (S (S (S (S (S (S O))))))) frozen_ledger with
  | Some v -> admission_verdict_eqb v Av_admitted
  | None -> Coq_false

(** val frozen_state_matches_true : __ **)

let frozen_state_matches_true =
  __

(** val frozen_row_shape_ok : bool **)

let frozen_row_shape_ok =
  match eqb frozen_row_a.row_pilot_n (S (S (S (S (S (S (S (S (S (S (S (S (S (S
          (S (S O)))))))))))))))) with
  | Coq_true ->
    (match eqb frozen_row_b.row_round (S (S O)) with
     | Coq_true ->
       (match eqb frozen_row_c.row_batch (S (S (S (S (S (S O)))))) with
        | Coq_true ->
          (match eqb frozen_row_a.row_actor (S (S (S O))) with
           | Coq_true -> eqb (length frozen_row_b.row_metrics) (S O)
           | Coq_false -> Coq_false)
        | Coq_false -> Coq_false)
     | Coq_false -> Coq_false)
  | Coq_false -> Coq_false

(** val frozen_row_shape_certificate : __ **)

let frozen_row_shape_certificate =
  __
