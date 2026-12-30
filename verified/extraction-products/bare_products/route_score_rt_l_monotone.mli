open Datatypes
open List
open Nat
open Ledger_model

type __ = Obj.t

val rv_rank : rubric_ver -> nat

val pair_ok : ledger_row -> ledger_row -> bool

val domain_monotone : ledger_row list -> bool

val last_dom_rv : nat -> ledger_row list -> rubric_ver option

val monotone_guard : ledger_row list -> ledger_row -> bool

val leb_refl_b : __

val leb_trans_b : __

val eqb_third : __

val andb_assoc_b : __

val andb_true_r_b : __

val forallb_intro : __

val forallb_in_true : __

val forallb_app_b : __

val last_dom_rv_in : __

val last_dom_rv_some_of_in : __

val last_dom_none_no_row : __

val monotone_le_last : __

val domain_monotone_app_true : __

val append_preserves_domain_monotone : __

val frozen_rv_rank_alias : __

val frozen_mono_row_a : ledger_row

val frozen_mono_row_b : ledger_row

val frozen_mono_row_c : ledger_row

val frozen_mono_ledger : ledger_row list

val frozen_domain_monotone_alias_step : __

val frozen_mono_degrading : ledger_row

val frozen_domain_monotone_degradation : __

val frozen_domain_monotone_cross_domain : __

val frozen_mono_append_row : ledger_row

val frozen_monotone_guard_instance : __

val frozen_append_preserves_monotone_instance : __
