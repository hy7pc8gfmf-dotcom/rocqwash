
type bool =
| True
| False

val negb : bool -> bool

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type 'a list =
| Nil
| Cons of 'a * 'a list

val length : 'a1 list -> nat

val app : 'a1 list -> 'a1 list -> 'a1 list

type comparison =
| Eq
| Lt
| Gt

val compOpp : comparison -> comparison

module Nat :
 sig
  val eqb : nat -> nat -> bool
 end

val last : 'a1 list -> 'a1 -> 'a1

val forallb : ('a1 -> bool) -> 'a1 list -> bool

type positive =
| XI of positive
| XO of positive
| XH

type z =
| Z0
| Zpos of positive
| Zneg of positive

module Pos :
 sig
  val succ : positive -> positive

  val add : positive -> positive -> positive

  val add_carry : positive -> positive -> positive

  val mul : positive -> positive -> positive

  val compare_cont : comparison -> positive -> positive -> comparison

  val compare : positive -> positive -> comparison

  val eqb : positive -> positive -> bool
 end

module Z :
 sig
  val mul : z -> z -> z

  val compare : z -> z -> comparison

  val leb : z -> z -> bool

  val eqb : z -> z -> bool
 end

type q = { qnum : z; qden : positive }

val qeq_bool : q -> q -> bool

val qle_bool : q -> q -> bool

type metric_name =
| Triage_classes
| Regression_vectors
| Taxonomy_rows
| Cure_patterns
| Mcp_roster
| Selftest_vectors
| Repair_action_rate
| B_gate_ready_classes
| Calibration_agreement_rate

val nine_names : metric_name list

type mval =
| Cnt of z
| Rate of q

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

val default_line : line

val nat_list_eqb : nat list -> nat list -> bool

val genesis_ok : line -> bool

val link_ok : line -> line -> bool

val chain_from : line -> line list -> bool

val chain_ok : line list -> bool

val seal_next : line list -> snapshot -> line

val append_attempt : line list -> snapshot -> line list option
