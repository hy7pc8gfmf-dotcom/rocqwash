open Ascii
open BinInt
open BinNums
open Datatypes
open QArith_base
open String

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val is_retry_status : coq_Z -> bool **)

let is_retry_status code =
  match match Z.eqb code (Zpos (Coq_xI (Coq_xI (Coq_xO (Coq_xO (Coq_xI (Coq_xO
                (Coq_xO (Coq_xI Coq_xH))))))))) with
        | Coq_true -> Coq_true
        | Coq_false ->
          Z.eqb code (Zpos (Coq_xI (Coq_xO (Coq_xI (Coq_xI (Coq_xO (Coq_xI
            (Coq_xO (Coq_xI Coq_xH))))))))) with
  | Coq_true -> Coq_true
  | Coq_false ->
    (match Z.leb (Zpos (Coq_xO (Coq_xO (Coq_xI (Coq_xO (Coq_xI (Coq_xI (Coq_xI
             (Coq_xI Coq_xH))))))))) code with
     | Coq_true ->
       Z.leb code (Zpos (Coq_xI (Coq_xI (Coq_xI (Coq_xO (Coq_xI (Coq_xO
         (Coq_xI (Coq_xO (Coq_xO Coq_xH))))))))))
     | Coq_false -> Coq_false)

(** val backoff_delays_from : coq_Q -> nat -> coq_Q list **)

let rec backoff_delays_from base = function
| O -> Coq_nil
| S n' ->
  Coq_cons (base,
    (backoff_delays_from
      (coq_Qmult base { coq_Qnum = (Zpos (Coq_xO Coq_xH)); coq_Qden =
        Coq_xH })
      n'))

(** val backoff_delays : nat -> coq_Q list **)

let backoff_delays n =
  backoff_delays_from { coq_Qnum = (Zpos (Coq_xO Coq_xH)); coq_Qden = Coq_xH }
    n

(** val digit_val : ascii -> coq_Z option **)

let digit_val ch =
  let n = Z.of_nat (nat_of_ascii ch) in
  (match match Z.leb (Zpos (Coq_xO (Coq_xO (Coq_xO (Coq_xO (Coq_xI
                 Coq_xH)))))) n with
         | Coq_true ->
           Z.leb n (Zpos (Coq_xI (Coq_xO (Coq_xO (Coq_xI (Coq_xI Coq_xH))))))
         | Coq_false -> Coq_false with
   | Coq_true ->
     Some (Z.sub n (Zpos (Coq_xO (Coq_xO (Coq_xO (Coq_xO (Coq_xI Coq_xH)))))))
   | Coq_false -> None)

(** val parse_digits : string -> coq_Z -> coq_Z option **)

let rec parse_digits s acc =
  match s with
  | EmptyString -> Some acc
  | String (ch, rest) ->
    (match digit_val ch with
     | Some d ->
       parse_digits rest
         (Z.add (Z.mul acc (Zpos (Coq_xO (Coq_xI (Coq_xO Coq_xH))))) d)
     | None -> None)

(** val parse_retry_after : string option -> coq_Q option **)

let parse_retry_after = function
| Some s ->
  (match s with
   | EmptyString -> None
   | String (_, _) ->
     (match parse_digits s Z0 with
      | Some z -> Some { coq_Qnum = z; coq_Qden = Coq_xH }
      | None -> None))
| None -> None

(** val is_retry_status_403 : __ **)

let is_retry_status_403 =
  __

(** val is_retry_status_429 : __ **)

let is_retry_status_429 =
  __

(** val is_retry_status_500 : __ **)

let is_retry_status_500 =
  __

(** val is_retry_status_502 : __ **)

let is_retry_status_502 =
  __

(** val is_retry_status_503 : __ **)

let is_retry_status_503 =
  __

(** val is_retry_status_504 : __ **)

let is_retry_status_504 =
  __

(** val is_retry_status_599 : __ **)

let is_retry_status_599 =
  __

(** val is_retry_status_200 : __ **)

let is_retry_status_200 =
  __

(** val is_retry_status_201 : __ **)

let is_retry_status_201 =
  __

(** val is_retry_status_301 : __ **)

let is_retry_status_301 =
  __

(** val is_retry_status_400 : __ **)

let is_retry_status_400 =
  __

(** val is_retry_status_401 : __ **)

let is_retry_status_401 =
  __

(** val is_retry_status_404 : __ **)

let is_retry_status_404 =
  __

(** val is_retry_status_409 : __ **)

let is_retry_status_409 =
  __

(** val is_retry_status_422 : __ **)

let is_retry_status_422 =
  __

(** val is_retry_status_499 : __ **)

let is_retry_status_499 =
  __

(** val is_retry_status_600 : __ **)

let is_retry_status_600 =
  __

(** val backoff_delays_n3 : __ **)

let backoff_delays_n3 =
  __

(** val backoff_delays_n0 : __ **)

let backoff_delays_n0 =
  __

(** val backoff_delays_n1 : __ **)

let backoff_delays_n1 =
  __

(** val backoff_delays_base1_n2 : __ **)

let backoff_delays_base1_n2 =
  __

(** val parse_none_input : __ **)

let parse_none_input =
  __

(** val parse_60 : __ **)

let parse_60 =
  __

(** val parse_0 : __ **)

let parse_0 =
  __

(** val parse_015 : __ **)

let parse_015 =
  __

(** val parse_empty : __ **)

let parse_empty =
  __

(** val parse_minus5 : __ **)

let parse_minus5 =
  __

(** val parse_abc : __ **)

let parse_abc =
  __

(** val parse_http_date : __ **)

let parse_http_date =
  __

(** val parse_ws_whitelist : __ **)

let parse_ws_whitelist =
  __

(** val parse_nan_whitelist : __ **)

let parse_nan_whitelist =
  __

(** val parse_inf_whitelist : __ **)

let parse_inf_whitelist =
  __

(** val parse_neg0_whitelist : __ **)

let parse_neg0_whitelist =
  __

(** val parse_1e2_whitelist : __ **)

let parse_1e2_whitelist =
  __

(** val parse_1_0_whitelist : __ **)

let parse_1_0_whitelist =
  __

(** val parse_plus15_whitelist : __ **)

let parse_plus15_whitelist =
  __

(** val parse_15dot_whitelist : __ **)

let parse_15dot_whitelist =
  __

(** val parse_15dot9_whitelist : __ **)

let parse_15dot9_whitelist =
  __
