open Ascii
open BinInt
open BinNums
open Datatypes
open String
open Backoff_model

type __ = Obj.t

val delays_length_all : __

val delays_length : __

val delays_default_length : __

val delays_zero_empty : __

val delays_positive : __

val delays_default_positive : __

val cap_shape : coq_Z -> nat option

val negative_invalid : __

val cap_invalid_exactly : __

val cap_valid_shape : __

val cap_roundtrip : __

val is_digit : ascii -> bool

val all_digits : string -> bool

val digit_val_spec : __

val digit_range_core : __

val digit_val_range : __

val all_digits_head : __

val parse_digits_total : __

val parse_digits_mono : __

val is_digit_false : __

val parse_digits_reject : __

val parse_nonneg : __

val parse_accept : __

val parse_reject_nondigit : __

val parse_reject_form : __

val parse_value_classify : __

val parse_classify_total : __

val is_retry_int_classify : __

val is_retry_int_reject : __

val is_retry_complete : __
