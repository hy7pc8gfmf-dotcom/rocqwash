open BinInt
open BinNums
open Datatypes
open List
open PeanoNat
open QArith_base

type __ = Obj.t

type metric_name =
| Coq_triage_classes
| Coq_regression_vectors
| Coq_taxonomy_rows
| Coq_cure_patterns
| Coq_mcp_roster
| Coq_selftest_vectors
| Coq_repair_action_rate
| Coq_b_gate_ready_classes
| Coq_calibration_agreement_rate

type family_tag =
| Coq_strength
| Coq_gap_fill

val frozen_family : metric_name -> family_tag

val nine_names : metric_name list

type mval =
| Cnt of coq_Z
| Rate of coq_Q

val mval_le : mval -> mval -> bool

val mval_eqb : mval -> mval -> bool

val mval_lt : mval -> mval -> bool

type reading_val = mval option

val le_opt : reading_val -> reading_val -> bool

type metric_vals = metric_name -> reading_val

val gate_ok : metric_vals -> metric_vals -> bool

type digest = nat list

type sha_hex = nat list

val genesis_prev : digest

type snapshot = { sn_from : sha_hex; sn_to : sha_hex; sn_body : nat list }

type line = { l_seq : nat; l_prev : digest; l_from : sha_hex; l_to : 
              sha_hex; l_digest : digest }

val payload_bytes : line -> nat list

val mk_line : nat -> nat list -> nat list -> nat list -> line

val mk_line_digest_canon : __

val default_line : line

val nat_list_eqb : nat list -> nat list -> bool

val genesis_ok : line -> bool

val link_ok : line -> line -> bool

val chain_from : line -> line list -> bool

val chain_ok : line list -> bool

val seal_next : line list -> snapshot -> line

val append_attempt : line list -> snapshot -> line list option
