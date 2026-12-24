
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

type ('a, 'b) prod =
| Pair of 'a * 'b

type 'a list =
| Nil
| Cons of 'a * 'a list

val app : 'a1 list -> 'a1 list -> 'a1 list

val eqb : nat -> nat -> bool

type positive =
| XI of positive
| XO of positive
| XH

type z =
| Z0
| Zpos of positive
| Zneg of positive

val eqb0 : bool -> bool -> bool

val fold_left : ('a1 -> 'a2 -> 'a1) -> 'a2 list -> 'a1 -> 'a1

val existsb : ('a1 -> bool) -> 'a1 list -> bool

type q = { qnum : z; qden : positive }

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

val eqb1 : ascii -> ascii -> bool

type string =
| EmptyString
| String of ascii * string

val eqb2 : string -> string -> bool

type admission_verdict =
| Av_admitted
| Av_not_admitted
| Av_pending

val admission_verdict_eqb : admission_verdict -> admission_verdict -> bool

type rubric_ver =
| Rv_1_0
| Rv_1_1
| Rv_1_2
| Rv_1_3
| Rv_1_3_20261212
| Rv_1_4
| Rv_1_4r1
| Rv_1_4r1_20261213

val rubric_ver_all : rubric_ver list

val rubric_ver_eqb : rubric_ver -> rubric_ver -> bool

val rubric_ver_in : rubric_ver -> bool

val rubric_ver_nodupb : rubric_ver list -> bool

val rv_name : rubric_ver -> string

val rv_of_name : string -> rubric_ver option

type ledger_row = { row_id : nat; row_domain : nat; row_round : nat;
                    row_rubric_ver : rubric_ver; row_pilot_n : nat;
                    row_metrics : (nat, q) prod list;
                    row_verdict : admission_verdict; row_actor : nat;
                    row_batch : nat; row_fp : nat }

val state_step :
  nat -> admission_verdict option -> ledger_row -> admission_verdict option

val state_of : nat -> ledger_row list -> admission_verdict option

val id_axis_hit : nat -> ledger_row list -> bool

val fp_axis_hit : nat -> ledger_row list -> bool

val append_row : ledger_row list -> ledger_row -> ledger_row list
