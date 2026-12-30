
type bool =
| True
| False

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type ('a, 'b) prod =
| Pair of 'a * 'b

(** val fst : ('a1, 'a2) prod -> 'a1 **)

let fst = function
| Pair (x, _) -> x

(** val snd : ('a1, 'a2) prod -> 'a2 **)

let snd = function
| Pair (_, y) -> y

type 'a list =
| Nil
| Cons of 'a * 'a list

module Nat =
 struct
  (** val leb : nat -> nat -> bool **)

  let rec leb n m =
    match n with
    | O -> True
    | S n' -> (match m with
               | O -> False
               | S m' -> leb n' m')

  (** val ltb : nat -> nat -> bool **)

  let ltb n m =
    leb (S n) m
 end

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

(** val fold_left : ('a1 -> 'a2 -> 'a1) -> 'a2 list -> 'a1 -> 'a1 **)

let rec fold_left f l a0 =
  match l with
  | Nil -> a0
  | Cons (b, l0) -> fold_left f l0 (f a0 b)

type string =
| EmptyString
| String of ascii * string

type verdict =
| MATCH
| MISMATCH
| INSUFFICIENT

type grade =
| G1
| G2
| G3

type confidence =
| HIGH
| MED
| LOW

type route =
| Release
| Spot_check
| Full_audit
| Escalate

(** val scrutiny_rank : route -> nat **)

let scrutiny_rank = function
| Release -> O
| Spot_check -> S O
| Full_audit -> S (S O)
| Escalate -> S (S (S O))

type envelope = { env_chain_id : string option; env_step_no : string option;
                  env_pack_md5 : string option; env_pack_ref : string option }

type row = { row_verdict : verdict; row_grade : grade;
             row_confidence : confidence; row_ref : envelope }

type routed = { routed_row : row; routed_route : route }

(** val arb_combine :
    (nat, routed) prod option -> (nat, routed) prod option -> (nat, routed)
    prod option **)

let arb_combine base cur =
  match base with
  | Some p ->
    let Pair (j, w) = p in
    (match cur with
     | Some p0 ->
       let Pair (j2, w2) = p0 in
       (match Nat.ltb (scrutiny_rank w.routed_route)
                (scrutiny_rank w2.routed_route) with
        | True -> Some (Pair (j2, w2))
        | False -> Some (Pair (j, w)))
     | None -> base)
  | None -> cur

(** val arb_fold :
    (nat, (nat, routed) prod option) prod -> routed -> (nat, (nat, routed)
    prod option) prod **)

let arb_fold acc p =
  Pair ((S (fst acc)), (arb_combine (snd acc) (Some (Pair ((fst acc), p)))))

(** val arbitrate : routed list -> (nat, routed) prod option **)

let arbitrate l =
  snd (fold_left arb_fold l (Pair (O, None)))
