open BinNums
open Datatypes
open Nat
open QArith_base
open Ledger_model

type __ = Obj.t

val state_fold_app_neq : __

val state_frame : __

val seen_set_idempotence : __

val seen_set_idempotence_id_axis : __

val replay_zero_new_rows : __

val rubric_ver_closed : __

val rubric_ver_all_nodup : __

val rubric_ver_roundtrip : __

val rubric_ver_unknown_name_none : __

val row_rubric_ver_in_inventory : __

val frozen_row_a : ledger_row

val frozen_row_b : ledger_row

val frozen_row_c : ledger_row

val frozen_replay_row : ledger_row

val frozen_ledger : ledger_row list

val frozen_state_later_recording : __

val frozen_state_unrecorded_none : __

val frozen_replay_id_axis : __

val frozen_replay_fp_axis : __

val frozen_state_matches : bool

val frozen_state_matches_true : __

val frozen_row_shape_ok : bool

val frozen_row_shape_certificate : __
