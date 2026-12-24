open Datatypes
open Score_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val frozen_rows_sb1 : score_row list **)

let frozen_rows_sb1 =
  Coq_cons ((row_of MATCH Coq_true), (Coq_cons ((row_of MISMATCH Coq_false),
    (Coq_cons ((row_of REFUSAL Coq_true), (Coq_cons
    ((row_of SEAT_FAILED Coq_true), Coq_nil)))))))

(** val frozen_rows_sb2 : score_row list **)

let frozen_rows_sb2 =
  Coq_cons ((row_of MATCH Coq_false), (Coq_cons ((row_of MISMATCH Coq_true),
    Coq_nil)))

(** val frozen_rows_sb3 : score_row list **)

let frozen_rows_sb3 =
  Coq_nil

(** val frozen_rows_sb4 : score_row list **)

let frozen_rows_sb4 =
  Coq_cons ((row_of REFUSAL Coq_true), Coq_nil)

(** val bridge_sb1_counts : __ **)

let bridge_sb1_counts =
  __

(** val bridge_sb1_per_label : __ **)

let bridge_sb1_per_label =
  __

(** val bridge_sb1_zero_tolerance_ok : __ **)

let bridge_sb1_zero_tolerance_ok =
  __

(** val bridge_sb1_rates : __ **)

let bridge_sb1_rates =
  __

(** val bridge_sb2_counts : __ **)

let bridge_sb2_counts =
  __

(** val bridge_sb2_zero_tolerance_trips : __ **)

let bridge_sb2_zero_tolerance_trips =
  __

(** val bridge_sb2_rates : __ **)

let bridge_sb2_rates =
  __

(** val bridge_sb3_counts : __ **)

let bridge_sb3_counts =
  __

(** val bridge_sb3_empty_batch_null : __ **)

let bridge_sb3_empty_batch_null =
  __

(** val bridge_sb3_zero_tolerance_ok : __ **)

let bridge_sb3_zero_tolerance_ok =
  __

(** val bridge_sb4_counts : __ **)

let bridge_sb4_counts =
  __

(** val bridge_sb4_split_denominators : __ **)

let bridge_sb4_split_denominators =
  __
