open Ascii
open BinNums
open Datatypes
open List
open ListDef
open QArith_base
open String

type __ = Obj.t

type coq_Json =
| JNull
| JBool of bool
| JNum of coq_Q
| JStr of string
| JArr of coq_Json list
| JObj of (string, coq_Json) prod list

val json_type_name : coq_Json -> string

val jfind : string -> (string, coq_Json) prod list -> coq_Json option

val in_string : string -> string list -> bool

val is_object : coq_Json -> bool

val spec_keys : coq_Json -> string list

val value_at : string -> coq_Json -> coq_Json option

val in_key : string -> coq_Json -> bool

val face_nonempty : coq_Json -> bool

val post_deltas_of : coq_Json -> coq_Json

val coq_SPEC_TOP_KEYS : string list

val coq_REQUIRED_KEYS : string list

type coq_Red =
| RUnknownKeys of string list
| RMisplacedEvidence
| REmptyKey of string
| RMissingKey of string
| RNonObject of string

val unknown_keys : (string, coq_Json) prod list -> string list

val unknown_red : (string, coq_Json) prod list -> coq_Red list

val misplaced_red : coq_Json -> coq_Red list

val required_gap_red :
  string -> (string, coq_Json) prod list -> coq_Json -> coq_Red list

val validate_object : (string, coq_Json) prod list -> coq_Red list

val validate_spec_top : coq_Json -> coq_Red list

val coq_FACET_FIELDS : string list

val claimed_facets :
  (string, coq_Json) prod list -> (string, coq_Json) prod list

val facet_positive : coq_Json -> bool

type coq_Outcome =
| AdvanceClaimed
| NoAdvanceClaimed

val claimed_outcome : (string, coq_Json) prod list -> coq_Outcome

val jfind_some_in : __

val in_string_true_in : __

val in_string_of_In : __

val filter_all_false : __

val filter_nil_all_false : __

val flat_map_all_nil : __

val flat_map_nil_all_nil : __

val existsb_all_false : __

val forallb_all_true : __

val forallb_true_all : __

val facet_lookup_agreement : __

val claimed_facets_hit : __

val facet_nonpositive_strict : __

val unknown_red_nil : __

val unknown_red_nonnil : __

val coq_T_D1_facets_exactly_four_default_null : __

val coq_T_D2_zero_claim_law : __

val coq_T_D3_positive_claim_law : __

val coq_T_D4_claimed_outcome_advance_iff_positive : __

val coq_T_D5_claim_is_strictly_positive : __

val coq_T_D6_derivation_pure_in_facets : __

val required_ok : string -> (string, coq_Json) prod list -> coq_Json -> bool

val required_satisfied : (string, coq_Json) prod list -> coq_Json -> bool

val keys_whitelisted : (string, coq_Json) prod list -> bool

val no_misplaced : coq_Json -> bool

val wellformed : coq_Json -> bool

val validate_object_no_red_iff_wellformed : __

val coq_T_K1_validate_spec_top_no_red_iff_wellformed : __

val dvec_null : (string, coq_Json) prod list

val diff_derive_null : __

val diff_derive_positive : __

val diff_derive_zero_strict : __

val diff_derive_negative : __

val diff_derive_bool_true : __

val diff_derive_bool_false_and_string : __

val dvec_clean : coq_Json

val diff_validate_clean : __

val diff_validate_unknown : __

val diff_validate_action_in_post_clean : __

val diff_validate_scalar_required_not_empty : __

val diff_validate_empty_string_evidence : __

val diff_validate_misplaced : __
