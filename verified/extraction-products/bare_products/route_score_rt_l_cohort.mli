open Datatypes
open Nat
open Ledger_model

type __ = Obj.t

val valid_cohort : ledger_row -> bool

val fold_state_some_row : __

val admitted_state_has_nonempty_cohort : __

val frozen_cohort_row_pending : ledger_row

val frozen_cohort_zero_pilot_pending : __

val frozen_cohort_row_admitted : ledger_row

val frozen_cohort_zero_pilot_admitted_reject : __

val frozen_cohort_row_admitted_ok : ledger_row

val frozen_cohort_nonzero_pilot_admitted : __

val frozen_cohort_ledger : ledger_row list

val frozen_cohort_ledger_all_valid : __
