open Datatypes
open List
open ListDef
open Nat

type __ = Obj.t

val isnilb : 'a1 list -> bool

val memb : nat -> nat list -> bool

type jv =
| JNull
| JBool of bool
| JNum of nat
| JStr of nat
| JArr of jv list
| JObj of (nat, jv) prod list

type slot =
| SAction
| SEvidence
| SEvidenceMd5

val is_container : jv -> bool

val c01_is_empty : jv -> bool

val c01_shape_ok : slot -> jv -> bool

val c01_gate : slot -> jv -> bool

val c01_gate_exact : __

val c01_gate_scalar_false : __

val c01_gate_typed_true : __

val c01_shape_container : __

type spec3 = { sp_action : jv; sp_evidence : jv; sp_evidence_md5 : jv }

val sp_val : spec3 -> slot -> jv

val required_slots : slot list

val gates_all : spec3 -> slot list -> bool

val spec3_gated : spec3 -> bool

val c01_spec_falsy_rejected : __

val c01_spec_action_complete : __

val c01_spec_evidence_complete : __

val c01_spec_evidence_md5_complete : __

val falsy_grid : (slot, jv) prod list

val c01_vec_falsy_grid : __

val v_typed_spec : spec3

val c01_vec_typed_spec : __

val bNL : nat

val bCR : nat

type lrow = { rid : nat; rverdict : nat }

val canon : lrow -> nat list

val c22_field_off : __

val decode : nat list -> lrow option

val trim_cr1 : nat list -> nat list

val lines_go : bool -> nat list -> nat list -> nat list list

val lines_of : nat list -> nat list list

val lastb_go : nat option -> nat list -> nat option

val lastb : nat list -> nat option

val ends_nl : nat list -> bool

val sep_needed : nat list -> bool

val append_quiet : nat list -> lrow -> nat list

val append_sep : nat list -> lrow -> nat list

val safe_append : nat list -> lrow -> nat list

val naive_append : nat list -> lrow -> nat list

val line_ok : nat list -> bool

val forallb_line : nat list list -> bool

val read_ok : nat list -> bool

val forallb_line_app : __

val initl : nat list list -> nat list list

val lastl : nat list list -> nat list

val forallb_line_lastl : __

val c22_snoc_nonnil : __

val c22_app_nonnil : __

val c22_lastb_go_none : __

val c22_lastb_none_nil : __

val c22_ends_nl_from_lastb : __

val c22_sep_true_not_ends : __

val c22_canon_no_nl : __

val c22_canon_ends_false : __

val c22_canon_trim_id : __

val c22_canon_line_ok : __

val c22_trim_noop_canon_tail : __

val c22_lines_go_nonnil : __

val c22_lastl_cons_nonnil : __

val c22_initl_cons_nonnil : __

val c22_lastl_snoc : __

val c22_lastl_nonl_nonnil : __

val c22_lastb_go_app : __

val c22_lastb_go_nonnil : __

val c22_lastb_app_nonnil : __

val c22_ends_nl_app_canon : __

val c22_app_tail_nonnil : __

val c22_decode_extends_none : __

val c22_lines_go_single_chunk : __

val c22_lines_go_app_ends_nl : __

val c22_lines_go_cons_fold : __

val c22_lines_go_app_nonl : __

val c22_lines_of_app_ends_nl : __

val c22_ends_nl_single : __

val c22_lines_go_empty : __

val c22_lines_go_single_nl_acc : __

val c22_ends_nl_cons_cons : __

val c22_lines_go_app_single_nl : __

val c22_lines_go_app_nl_prefix : __

val c22_canon_go_term : __

val c22_rows_preserved : __

val c22_append_read_ok : __

val c22_line_ok_none : __

val c22_fused_unreadable : __

val c22_naive_append_corrupts : __

type face = nat

type digest = nat

type manifest = (face, digest) prod list

val find_entry : manifest -> face -> digest option

type mstat =
| FAbsent
| FMismatch
| FMatch

val stat_ok : mstat -> bool

val face_stat : manifest -> (face -> digest) -> face -> mstat

val verify_all : manifest -> (face -> digest) -> face list -> bool

type verdict =
| VERIFIED
| DRIFT

val verdict_of : manifest -> (face -> digest) -> face list -> verdict

val verdict_prefix :
  manifest option -> (face -> digest) -> face list -> verdict

val c29_empty_manifest_drift : __

val c29_valid_manifest_verified : __

val c29_gate_flip : __

val c29_prefix_false_green : __

val dgn : face -> digest

val fs4 : face list

val mValid : manifest

val mZero : manifest

val c29_vec_empty_manifest : __

val c29_vec_valid_manifest : __

val c29_vec_zero_digests : __

val c29_vec_partial_table : __

val c29_vec_prefix_bug : __
