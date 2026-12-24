open BinInt
open BinNums
open Datatypes
open List
open Nat
open QArith_base
open Ledger_model

type __ = Obj.t

val decided_key : nat

val metric_decided : ledger_row -> coq_Q option

val coq_Qofnat : nat -> coq_Q

val valid_decided_bound : ledger_row -> bool

val decided_le_pilot_n : __

val fold_state_some_row : __

val state_decided_le_pilot_n : __

val frozen_Qofnat_anchor : __

val frozen_denom_row_eq : ledger_row

val frozen_decided_bound_eq_row : __

val frozen_denom_row_multi : ledger_row

val frozen_metric_decided_first_match : __

val frozen_denom_row_over : ledger_row

val frozen_decided_bound_over_reject : __

val frozen_denom_row_none : ledger_row

val frozen_metric_decided_none : __
