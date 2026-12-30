open Ascii
open BinInt
open BinNums
open Datatypes
open QArith_base
open String

type __ = Obj.t

val is_retry_status : coq_Z -> bool

val backoff_delays_from : coq_Q -> nat -> coq_Q list

val backoff_delays : nat -> coq_Q list

val digit_val : ascii -> coq_Z option

val parse_digits : string -> coq_Z -> coq_Z option

val parse_retry_after : string option -> coq_Q option

val is_retry_status_403 : __

val is_retry_status_429 : __

val is_retry_status_500 : __

val is_retry_status_502 : __

val is_retry_status_503 : __

val is_retry_status_504 : __

val is_retry_status_599 : __

val is_retry_status_200 : __

val is_retry_status_201 : __

val is_retry_status_301 : __

val is_retry_status_400 : __

val is_retry_status_401 : __

val is_retry_status_404 : __

val is_retry_status_409 : __

val is_retry_status_422 : __

val is_retry_status_499 : __

val is_retry_status_600 : __

val backoff_delays_n3 : __

val backoff_delays_n0 : __

val backoff_delays_n1 : __

val backoff_delays_base1_n2 : __

val parse_none_input : __

val parse_60 : __

val parse_0 : __

val parse_015 : __

val parse_empty : __

val parse_minus5 : __

val parse_abc : __

val parse_http_date : __

val parse_ws_whitelist : __

val parse_nan_whitelist : __

val parse_inf_whitelist : __

val parse_neg0_whitelist : __

val parse_1e2_whitelist : __

val parse_1_0_whitelist : __

val parse_plus15_whitelist : __

val parse_15dot_whitelist : __

val parse_15dot9_whitelist : __
