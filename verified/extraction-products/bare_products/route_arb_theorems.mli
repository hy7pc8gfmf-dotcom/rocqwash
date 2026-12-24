open Ascii
open Datatypes
open List
open ListDef
open PeanoNat
open String
open Route_prelude

type __ = Obj.t

type envelope = { env_chain_id : string option; env_step_no : string option;
                  env_pack_md5 : string option; env_pack_ref : string option }

val empty_env : envelope

type row = { row_verdict : verdict; row_grade : grade;
             row_confidence : confidence; row_ref : envelope }

type routed = { routed_row : row; routed_route : route }

val arb_route_of : verdict -> grade -> confidence -> route

val route_row : row -> routed

val arb_dflt : routed

val arb_combine :
  (nat, routed) prod option -> (nat, routed) prod option -> (nat, routed) prod
  option

val arb_fold :
  (nat, (nat, routed) prod option) prod -> routed -> (nat, (nat, routed) prod
  option) prod

val arbitrate : routed list -> (nat, routed) prod option

val arbitrate_aux :
  nat -> routed list -> (nat, (nat, routed) prod option) prod

val arbitrate_from : nat -> routed list -> (nat, routed) prod option

val arb_combine_assoc : __

val arbitrate_aux_index : __

val arb_fold_general : __

val arb_fold_none : __

val arbitrate_aux_snd : __

val arbitrate_from_none_eq : __

val arbitrate_from_winner : __

val arbitrate_eq_from : __

val arbitrate_none : __

val arbitrate_winner_member : __

val arbitrate_winner_at_index : __

val arbitrate_governing_maximal : __

val arbitrate_tie_earliest : __

val reenvelope : envelope -> row -> row

val restamp : envelope -> routed -> routed

val restamped : envelope -> routed list -> routed list

val route_ref_irrelevant : __

val restamp_route : __

val restamped_route_map : __

val governing_pair : (nat, routed) prod option -> (nat, route) prod option

val arbitrate_governing_ext : __

val arbitrate_envelope_irrelevant : __

val arb_combine_wrong :
  (nat, routed) prod option -> (nat, routed) prod option -> (nat, routed) prod
  option

val arb_fold_wrong :
  (nat, (nat, routed) prod option) prod -> routed -> (nat, (nat, routed) prod
  option) prod

val arbitrate_wrongfold : routed list -> (nat, routed) prod option

val arb_row_esc_a : routed

val arb_row_esc_b : routed

val arbitrate_fold_trap_control : __

val arb_grid_routes : route list

val arb_anchor_grid27 : __

val arb_batch_ar : routed list

val arb_anchor_governing : __

val arb_anchor_empty : __

val arb_anchor_env_route : __

val arb_anchor_env_governing : __
