open Ascii
open BinInt
open BinNums
open Datatypes
open String
open Backoff_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val delays_length_all : __ **)

let delays_length_all =
  __

(** val delays_length : __ **)

let delays_length =
  __

(** val delays_default_length : __ **)

let delays_default_length =
  __

(** val delays_zero_empty : __ **)

let delays_zero_empty =
  __

(** val delays_positive : __ **)

let delays_positive =
  __

(** val delays_default_positive : __ **)

let delays_default_positive =
  __

(** val cap_shape : coq_Z -> nat option **)

let cap_shape z =
  match Z.ltb z Z0 with
  | Coq_true -> None
  | Coq_false -> Some (Z.to_nat z)

(** val negative_invalid : __ **)

let negative_invalid =
  __

(** val cap_invalid_exactly : __ **)

let cap_invalid_exactly =
  __

(** val cap_valid_shape : __ **)

let cap_valid_shape =
  __

(** val cap_roundtrip : __ **)

let cap_roundtrip =
  __

(** val is_digit : ascii -> bool **)

let is_digit ch =
  match digit_val ch with
  | Some _ -> Coq_true
  | None -> Coq_false

(** val all_digits : string -> bool **)

let rec all_digits = function
| EmptyString -> Coq_true
| String (ch, rest) ->
  (match is_digit ch with
   | Coq_true -> all_digits rest
   | Coq_false -> Coq_false)

(** val digit_val_spec : __ **)

let digit_val_spec =
  __

(** val digit_range_core : __ **)

let digit_range_core =
  __

(** val digit_val_range : __ **)

let digit_val_range =
  __

(** val all_digits_head : __ **)

let all_digits_head =
  __

(** val parse_digits_total : __ **)

let parse_digits_total =
  __

(** val parse_digits_mono : __ **)

let parse_digits_mono =
  __

(** val is_digit_false : __ **)

let is_digit_false =
  __

(** val parse_digits_reject : __ **)

let parse_digits_reject =
  __

(** val parse_nonneg : __ **)

let parse_nonneg =
  __

(** val parse_accept : __ **)

let parse_accept =
  __

(** val parse_reject_nondigit : __ **)

let parse_reject_nondigit =
  __

(** val parse_reject_form : __ **)

let parse_reject_form =
  __

(** val parse_value_classify : __ **)

let parse_value_classify =
  __

(** val parse_classify_total : __ **)

let parse_classify_total =
  __

(** val is_retry_int_classify : __ **)

let is_retry_int_classify =
  __

(** val is_retry_int_reject : __ **)

let is_retry_int_reject =
  __

(** val is_retry_complete : __ **)

let is_retry_complete =
  __
