open Ascii
open Datatypes
open List
open Nat
open QArith_base
open String

type admission_verdict =
| Av_admitted
| Av_not_admitted
| Av_pending

(** val admission_verdict_eqb :
    admission_verdict -> admission_verdict -> bool **)

let admission_verdict_eqb a b =
  match a with
  | Av_admitted -> (match b with
                    | Av_admitted -> Coq_true
                    | _ -> Coq_false)
  | Av_not_admitted ->
    (match b with
     | Av_not_admitted -> Coq_true
     | _ -> Coq_false)
  | Av_pending -> (match b with
                   | Av_pending -> Coq_true
                   | _ -> Coq_false)

type rubric_ver =
| Rv_1_0
| Rv_1_1
| Rv_1_2
| Rv_1_3
| Rv_1_3_20261212
| Rv_1_4
| Rv_1_4r1
| Rv_1_4r1_20261213

(** val rubric_ver_all : rubric_ver list **)

let rubric_ver_all =
  Coq_cons (Rv_1_0, (Coq_cons (Rv_1_1, (Coq_cons (Rv_1_2, (Coq_cons (Rv_1_3,
    (Coq_cons (Rv_1_3_20261212, (Coq_cons (Rv_1_4, (Coq_cons (Rv_1_4r1,
    (Coq_cons (Rv_1_4r1_20261213, Coq_nil)))))))))))))))

(** val rubric_ver_eqb : rubric_ver -> rubric_ver -> bool **)

let rubric_ver_eqb a b =
  match a with
  | Rv_1_0 -> (match b with
               | Rv_1_0 -> Coq_true
               | _ -> Coq_false)
  | Rv_1_1 -> (match b with
               | Rv_1_1 -> Coq_true
               | _ -> Coq_false)
  | Rv_1_2 -> (match b with
               | Rv_1_2 -> Coq_true
               | _ -> Coq_false)
  | Rv_1_3 -> (match b with
               | Rv_1_3 -> Coq_true
               | _ -> Coq_false)
  | Rv_1_3_20261212 ->
    (match b with
     | Rv_1_3_20261212 -> Coq_true
     | _ -> Coq_false)
  | Rv_1_4 -> (match b with
               | Rv_1_4 -> Coq_true
               | _ -> Coq_false)
  | Rv_1_4r1 -> (match b with
                 | Rv_1_4r1 -> Coq_true
                 | _ -> Coq_false)
  | Rv_1_4r1_20261213 ->
    (match b with
     | Rv_1_4r1_20261213 -> Coq_true
     | _ -> Coq_false)

(** val rubric_ver_in : rubric_ver -> bool **)

let rubric_ver_in rv =
  existsb (fun v -> rubric_ver_eqb v rv) rubric_ver_all

(** val rubric_ver_nodupb : rubric_ver list -> bool **)

let rec rubric_ver_nodupb = function
| Coq_nil -> Coq_true
| Coq_cons (a, l') ->
  (match negb (existsb (fun b -> rubric_ver_eqb a b) l') with
   | Coq_true -> rubric_ver_nodupb l'
   | Coq_false -> Coq_false)

(** val rv_name : rubric_ver -> string **)

let rv_name = function
| Rv_1_0 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), EmptyString)))))))))))))))))
| Rv_1_1 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), EmptyString)))))))))))))))))
| Rv_1_2 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), EmptyString)))))))))))))))))
| Rv_1_3 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), EmptyString)))))))))))))))))
| Rv_1_3_20261212 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)),
    EmptyString)))))))))))))))))))))))))))))))))))
| Rv_1_4 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), EmptyString)))))))))))))))))
| Rv_1_4r1 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), EmptyString)))))))))))))))))))))
| Rv_1_4r1_20261213 ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)),
    EmptyString)))))))))))))))))))))))))))))))))))))))

(** val rv_of_name : string -> rubric_ver option **)

let rv_of_name s =
  match eqb s (rv_name Rv_1_0) with
  | Coq_true -> Some Rv_1_0
  | Coq_false ->
    (match eqb s (rv_name Rv_1_1) with
     | Coq_true -> Some Rv_1_1
     | Coq_false ->
       (match eqb s (rv_name Rv_1_2) with
        | Coq_true -> Some Rv_1_2
        | Coq_false ->
          (match eqb s (rv_name Rv_1_3) with
           | Coq_true -> Some Rv_1_3
           | Coq_false ->
             (match eqb s (rv_name Rv_1_3_20261212) with
              | Coq_true -> Some Rv_1_3_20261212
              | Coq_false ->
                (match eqb s (rv_name Rv_1_4) with
                 | Coq_true -> Some Rv_1_4
                 | Coq_false ->
                   (match eqb s (rv_name Rv_1_4r1) with
                    | Coq_true -> Some Rv_1_4r1
                    | Coq_false ->
                      (match eqb s (rv_name Rv_1_4r1_20261213) with
                       | Coq_true -> Some Rv_1_4r1_20261213
                       | Coq_false -> None)))))))

type ledger_row = { row_id : nat; row_domain : nat; row_round : nat;
                    row_rubric_ver : rubric_ver; row_pilot_n : nat;
                    row_metrics : (nat, coq_Q) prod list;
                    row_verdict : admission_verdict; row_actor : nat;
                    row_batch : nat; row_fp : nat }

(** val state_step :
    nat -> admission_verdict option -> ledger_row -> admission_verdict option **)

let state_step d acc row =
  match Nat.eqb row.row_domain d with
  | Coq_true -> Some row.row_verdict
  | Coq_false -> acc

(** val state_of : nat -> ledger_row list -> admission_verdict option **)

let state_of d l =
  fold_left (state_step d) l None

(** val id_axis_hit : nat -> ledger_row list -> bool **)

let id_axis_hit i l =
  existsb (fun row -> Nat.eqb row.row_id i) l

(** val fp_axis_hit : nat -> ledger_row list -> bool **)

let fp_axis_hit k l =
  existsb (fun row -> Nat.eqb row.row_fp k) l

(** val append_row : ledger_row list -> ledger_row -> ledger_row list **)

let append_row l r =
  match id_axis_hit r.row_id l with
  | Coq_true -> l
  | Coq_false ->
    (match fp_axis_hit r.row_fp l with
     | Coq_true -> l
     | Coq_false -> app l (Coq_cons (r, Coq_nil)))
