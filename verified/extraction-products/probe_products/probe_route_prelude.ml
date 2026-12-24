
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type bool =
| True
| False

type nat =
| O
| S of nat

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

(** val app : 'a1 list -> 'a1 list -> 'a1 list **)

let rec app l m =
  match l with
  | Nil -> m
  | Cons (a, l1) -> Cons (a, (app l1 m))

(** val leb : nat -> nat -> bool **)

let rec leb n m =
  match n with
  | O -> True
  | S n' -> (match m with
             | O -> False
             | S m' -> leb n' m')

(** val map : ('a1 -> 'a2) -> 'a1 list -> 'a2 list **)

let rec map f = function
| Nil -> Nil
| Cons (a, l0) -> Cons ((f a), (map f l0))

(** val existsb : ('a1 -> bool) -> 'a1 list -> bool **)

let rec existsb f = function
| Nil -> False
| Cons (a, l0) -> (match f a with
                   | True -> True
                   | False -> existsb f l0)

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

(** val verdict_eqb : verdict -> verdict -> bool **)

let verdict_eqb a b =
  match a with
  | MATCH -> (match b with
              | MATCH -> True
              | _ -> False)
  | MISMATCH -> (match b with
                 | MISMATCH -> True
                 | _ -> False)
  | INSUFFICIENT -> (match b with
                     | INSUFFICIENT -> True
                     | _ -> False)

(** val grade_eqb : grade -> grade -> bool **)

let grade_eqb a b =
  match a with
  | G1 -> (match b with
           | G1 -> True
           | _ -> False)
  | G2 -> (match b with
           | G2 -> True
           | _ -> False)
  | G3 -> (match b with
           | G3 -> True
           | _ -> False)

(** val confidence_eqb : confidence -> confidence -> bool **)

let confidence_eqb a b =
  match a with
  | HIGH -> (match b with
             | HIGH -> True
             | _ -> False)
  | MED -> (match b with
            | MED -> True
            | _ -> False)
  | LOW -> (match b with
            | LOW -> True
            | _ -> False)

(** val route_eqb : route -> route -> bool **)

let route_eqb a b =
  match a with
  | Release -> (match b with
                | Release -> True
                | _ -> False)
  | Spot_check -> (match b with
                   | Spot_check -> True
                   | _ -> False)
  | Full_audit -> (match b with
                   | Full_audit -> True
                   | _ -> False)
  | Escalate -> (match b with
                 | Escalate -> True
                 | _ -> False)

(** val route_eqb_refl : __ **)

let route_eqb_refl =
  __

(** val verdicts : verdict list **)

let verdicts =
  Cons (MATCH, (Cons (MISMATCH, (Cons (INSUFFICIENT, Nil)))))

(** val grades : grade list **)

let grades =
  Cons (G1, (Cons (G2, (Cons (G3, Nil)))))

(** val confidences : confidence list **)

let confidences =
  Cons (HIGH, (Cons (MED, (Cons (LOW, Nil)))))

(** val routes : route list **)

let routes =
  Cons (Release, (Cons (Spot_check, (Cons (Full_audit, (Cons (Escalate,
    Nil)))))))

(** val member_eqb : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> bool **)

let member_eqb eqab x l =
  existsb (fun y -> eqab x y) l

(** val routes_cover : __ **)

let routes_cover =
  __

(** val cross : 'a1 list -> 'a2 list -> ('a1, 'a2) prod list **)

let rec cross xs ys =
  match xs with
  | Nil -> Nil
  | Cons (x, xs') -> app (map (fun y -> Pair (x, y)) ys) (cross xs' ys)

type cell = (verdict, (grade, confidence) prod) prod

(** val cell_eqb : cell -> cell -> bool **)

let cell_eqb x y =
  match verdict_eqb (fst x) (fst y) with
  | True ->
    (match grade_eqb (fst (snd x)) (fst (snd y)) with
     | True -> confidence_eqb (snd (snd x)) (snd (snd y))
     | False -> False)
  | False -> False

(** val grid27 : cell list **)

let grid27 =
  cross verdicts (cross grades confidences)

(** val grid_member : cell -> bool **)

let grid_member z =
  existsb (fun w -> cell_eqb z w) grid27

(** val grid27_complete : __ **)

let grid27_complete =
  __

(** val scrutiny_rank : route -> nat **)

let scrutiny_rank = function
| Release -> O
| Spot_check -> S O
| Full_audit -> S (S O)
| Escalate -> S (S (S O))

(** val scrutiny_le : route -> route -> bool **)

let scrutiny_le r s =
  leb (scrutiny_rank r) (scrutiny_rank s)
