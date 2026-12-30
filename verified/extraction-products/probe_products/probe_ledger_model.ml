
type bool =
| True
| False

(** val negb : bool -> bool **)

let negb = function
| True -> False
| False -> True

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type ('a, 'b) prod =
| Pair of 'a * 'b

type 'a list =
| Nil
| Cons of 'a * 'a list

(** val app : 'a1 list -> 'a1 list -> 'a1 list **)

let rec app l m =
  match l with
  | Nil -> m
  | Cons (a, l1) -> Cons (a, (app l1 m))

(** val eqb : nat -> nat -> bool **)

let rec eqb n m =
  match n with
  | O -> (match m with
          | O -> True
          | S _ -> False)
  | S n' -> (match m with
             | O -> False
             | S m' -> eqb n' m')

type positive =
| XI of positive
| XO of positive
| XH

type z =
| Z0
| Zpos of positive
| Zneg of positive

(** val eqb0 : bool -> bool -> bool **)

let eqb0 b1 b2 =
  match b1 with
  | True -> b2
  | False -> (match b2 with
              | True -> False
              | False -> True)

(** val fold_left : ('a1 -> 'a2 -> 'a1) -> 'a2 list -> 'a1 -> 'a1 **)

let rec fold_left f l a0 =
  match l with
  | Nil -> a0
  | Cons (b, l0) -> fold_left f l0 (f a0 b)

(** val existsb : ('a1 -> bool) -> 'a1 list -> bool **)

let rec existsb f = function
| Nil -> False
| Cons (a, l0) -> (match f a with
                   | True -> True
                   | False -> existsb f l0)

type q = { qnum : z; qden : positive }

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

(** val eqb1 : ascii -> ascii -> bool **)

let eqb1 a b =
  let Ascii (a0, a1, a2, a3, a4, a5, a6, a7) = a in
  let Ascii (b0, b1, b2, b3, b4, b5, b6, b7) = b in
  (match match match match match match match eqb0 a0 b0 with
                                       | True -> eqb0 a1 b1
                                       | False -> False with
                                 | True -> eqb0 a2 b2
                                 | False -> False with
                           | True -> eqb0 a3 b3
                           | False -> False with
                     | True -> eqb0 a4 b4
                     | False -> False with
               | True -> eqb0 a5 b5
               | False -> False with
         | True -> eqb0 a6 b6
         | False -> False with
   | True -> eqb0 a7 b7
   | False -> False)

type string =
| EmptyString
| String of ascii * string

(** val eqb2 : string -> string -> bool **)

let rec eqb2 s1 s2 =
  match s1 with
  | EmptyString ->
    (match s2 with
     | EmptyString -> True
     | String (_, _) -> False)
  | String (c1, s1') ->
    (match s2 with
     | EmptyString -> False
     | String (c2, s2') ->
       (match eqb1 c1 c2 with
        | True -> eqb2 s1' s2'
        | False -> False))

type admission_verdict =
| Av_admitted
| Av_not_admitted
| Av_pending

(** val admission_verdict_eqb :
    admission_verdict -> admission_verdict -> bool **)

let admission_verdict_eqb a b =
  match a with
  | Av_admitted -> (match b with
                    | Av_admitted -> True
                    | _ -> False)
  | Av_not_admitted -> (match b with
                        | Av_not_admitted -> True
                        | _ -> False)
  | Av_pending -> (match b with
                   | Av_pending -> True
                   | _ -> False)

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
  Cons (Rv_1_0, (Cons (Rv_1_1, (Cons (Rv_1_2, (Cons (Rv_1_3, (Cons
    (Rv_1_3_20261212, (Cons (Rv_1_4, (Cons (Rv_1_4r1, (Cons
    (Rv_1_4r1_20261213, Nil)))))))))))))))

(** val rubric_ver_eqb : rubric_ver -> rubric_ver -> bool **)

let rubric_ver_eqb a b =
  match a with
  | Rv_1_0 -> (match b with
               | Rv_1_0 -> True
               | _ -> False)
  | Rv_1_1 -> (match b with
               | Rv_1_1 -> True
               | _ -> False)
  | Rv_1_2 -> (match b with
               | Rv_1_2 -> True
               | _ -> False)
  | Rv_1_3 -> (match b with
               | Rv_1_3 -> True
               | _ -> False)
  | Rv_1_3_20261212 -> (match b with
                        | Rv_1_3_20261212 -> True
                        | _ -> False)
  | Rv_1_4 -> (match b with
               | Rv_1_4 -> True
               | _ -> False)
  | Rv_1_4r1 -> (match b with
                 | Rv_1_4r1 -> True
                 | _ -> False)
  | Rv_1_4r1_20261213 -> (match b with
                          | Rv_1_4r1_20261213 -> True
                          | _ -> False)

(** val rubric_ver_in : rubric_ver -> bool **)

let rubric_ver_in rv =
  existsb (fun v -> rubric_ver_eqb v rv) rubric_ver_all

(** val rubric_ver_nodupb : rubric_ver list -> bool **)

let rec rubric_ver_nodupb = function
| Nil -> True
| Cons (a, l') ->
  (match negb (existsb (fun b -> rubric_ver_eqb a b) l') with
   | True -> rubric_ver_nodupb l'
   | False -> False)

(** val rv_name : rubric_ver -> string **)

let rv_name = function
| Rv_1_0 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))
| Rv_1_1 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))
| Rv_1_2 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))
| Rv_1_3 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (True, True, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))
| Rv_1_3_20261212 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (True, True, False, False, True, True, False, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    (String ((Ascii (False, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, False, True, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))))))))))))))))))))
| Rv_1_4 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (False, False, True, False, True, True, False, False)),
    EmptyString)))))))))))))))))
| Rv_1_4r1 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (False, False, True, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, True, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))))))
| Rv_1_4r1_20261213 ->
  String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, False, False, False, True, False, True, False)),
    (String ((Ascii (False, True, False, False, True, False, True, False)),
    (String ((Ascii (True, False, True, True, False, False, True, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, True, False, True, False, False)),
    (String ((Ascii (False, False, True, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, True, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (True, False, True, True, False, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    (String ((Ascii (False, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    (String ((Ascii (False, True, True, False, True, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (False, True, False, False, True, True, False, False)),
    (String ((Ascii (True, False, False, False, True, True, False, False)),
    (String ((Ascii (True, True, False, False, True, True, False, False)),
    EmptyString)))))))))))))))))))))))))))))))))))))))

(** val rv_of_name : string -> rubric_ver option **)

let rv_of_name s =
  match eqb2 s (rv_name Rv_1_0) with
  | True -> Some Rv_1_0
  | False ->
    (match eqb2 s (rv_name Rv_1_1) with
     | True -> Some Rv_1_1
     | False ->
       (match eqb2 s (rv_name Rv_1_2) with
        | True -> Some Rv_1_2
        | False ->
          (match eqb2 s (rv_name Rv_1_3) with
           | True -> Some Rv_1_3
           | False ->
             (match eqb2 s (rv_name Rv_1_3_20261212) with
              | True -> Some Rv_1_3_20261212
              | False ->
                (match eqb2 s (rv_name Rv_1_4) with
                 | True -> Some Rv_1_4
                 | False ->
                   (match eqb2 s (rv_name Rv_1_4r1) with
                    | True -> Some Rv_1_4r1
                    | False ->
                      (match eqb2 s (rv_name Rv_1_4r1_20261213) with
                       | True -> Some Rv_1_4r1_20261213
                       | False -> None)))))))

type ledger_row = { row_id : nat; row_domain : nat; row_round : nat;
                    row_rubric_ver : rubric_ver; row_pilot_n : nat;
                    row_metrics : (nat, q) prod list;
                    row_verdict : admission_verdict; row_actor : nat;
                    row_batch : nat; row_fp : nat }

(** val state_step :
    nat -> admission_verdict option -> ledger_row -> admission_verdict option **)

let state_step d acc row =
  match eqb row.row_domain d with
  | True -> Some row.row_verdict
  | False -> acc

(** val state_of : nat -> ledger_row list -> admission_verdict option **)

let state_of d l =
  fold_left (state_step d) l None

(** val id_axis_hit : nat -> ledger_row list -> bool **)

let id_axis_hit i l =
  existsb (fun row -> eqb row.row_id i) l

(** val fp_axis_hit : nat -> ledger_row list -> bool **)

let fp_axis_hit k l =
  existsb (fun row -> eqb row.row_fp k) l

(** val append_row : ledger_row list -> ledger_row -> ledger_row list **)

let append_row l r =
  match id_axis_hit r.row_id l with
  | True -> l
  | False ->
    (match fp_axis_hit r.row_fp l with
     | True -> l
     | False -> app l (Cons (r, Nil)))
