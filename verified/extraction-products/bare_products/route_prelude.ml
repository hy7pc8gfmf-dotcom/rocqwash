open Datatypes
open List
open ListDef
open Nat

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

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
              | MATCH -> Coq_true
              | _ -> Coq_false)
  | MISMATCH -> (match b with
                 | MISMATCH -> Coq_true
                 | _ -> Coq_false)
  | INSUFFICIENT -> (match b with
                     | INSUFFICIENT -> Coq_true
                     | _ -> Coq_false)

(** val grade_eqb : grade -> grade -> bool **)

let grade_eqb a b =
  match a with
  | G1 -> (match b with
           | G1 -> Coq_true
           | _ -> Coq_false)
  | G2 -> (match b with
           | G2 -> Coq_true
           | _ -> Coq_false)
  | G3 -> (match b with
           | G3 -> Coq_true
           | _ -> Coq_false)

(** val confidence_eqb : confidence -> confidence -> bool **)

let confidence_eqb a b =
  match a with
  | HIGH -> (match b with
             | HIGH -> Coq_true
             | _ -> Coq_false)
  | MED -> (match b with
            | MED -> Coq_true
            | _ -> Coq_false)
  | LOW -> (match b with
            | LOW -> Coq_true
            | _ -> Coq_false)

(** val route_eqb : route -> route -> bool **)

let route_eqb a b =
  match a with
  | Release -> (match b with
                | Release -> Coq_true
                | _ -> Coq_false)
  | Spot_check -> (match b with
                   | Spot_check -> Coq_true
                   | _ -> Coq_false)
  | Full_audit -> (match b with
                   | Full_audit -> Coq_true
                   | _ -> Coq_false)
  | Escalate -> (match b with
                 | Escalate -> Coq_true
                 | _ -> Coq_false)

(** val verdict_eqb_refl : __ **)

let verdict_eqb_refl =
  __

(** val grade_eqb_refl : __ **)

let grade_eqb_refl =
  __

(** val confidence_eqb_refl : __ **)

let confidence_eqb_refl =
  __

(** val route_eqb_refl : __ **)

let route_eqb_refl =
  __

(** val verdicts : verdict list **)

let verdicts =
  Coq_cons (MATCH, (Coq_cons (MISMATCH, (Coq_cons (INSUFFICIENT, Coq_nil)))))

(** val grades : grade list **)

let grades =
  Coq_cons (G1, (Coq_cons (G2, (Coq_cons (G3, Coq_nil)))))

(** val confidences : confidence list **)

let confidences =
  Coq_cons (HIGH, (Coq_cons (MED, (Coq_cons (LOW, Coq_nil)))))

(** val routes : route list **)

let routes =
  Coq_cons (Release, (Coq_cons (Spot_check, (Coq_cons (Full_audit, (Coq_cons
    (Escalate, Coq_nil)))))))

(** val verdicts_length : __ **)

let verdicts_length =
  __

(** val grades_length : __ **)

let grades_length =
  __

(** val confidences_length : __ **)

let confidences_length =
  __

(** val routes_length : __ **)

let routes_length =
  __

(** val member_eqb : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> bool **)

let member_eqb eqab x l =
  existsb (fun y -> eqab x y) l

(** val nodup_check : ('a1 -> 'a1 -> bool) -> 'a1 list -> bool **)

let rec nodup_check eqab = function
| Coq_nil -> Coq_true
| Coq_cons (x, xs) ->
  (match negb (existsb (fun y -> eqab x y) xs) with
   | Coq_true -> nodup_check eqab xs
   | Coq_false -> Coq_false)

(** val verdicts_cover : __ **)

let verdicts_cover =
  __

(** val grades_cover : __ **)

let grades_cover =
  __

(** val confidences_cover : __ **)

let confidences_cover =
  __

(** val routes_cover : __ **)

let routes_cover =
  __

(** val cross : 'a1 list -> 'a2 list -> ('a1, 'a2) prod list **)

let rec cross xs ys =
  match xs with
  | Coq_nil -> Coq_nil
  | Coq_cons (x, xs') ->
    app (map (fun y -> Coq_pair (x, y)) ys) (cross xs' ys)

(** val map_length_gen : __ **)

let map_length_gen =
  __

(** val app_length_gen : __ **)

let app_length_gen =
  __

(** val cross_length : __ **)

let cross_length =
  __

type cell = (verdict, (grade, confidence) prod) prod

(** val cell_eqb : cell -> cell -> bool **)

let cell_eqb x y =
  match verdict_eqb (fst x) (fst y) with
  | Coq_true ->
    (match grade_eqb (fst (snd x)) (fst (snd y)) with
     | Coq_true -> confidence_eqb (snd (snd x)) (snd (snd y))
     | Coq_false -> Coq_false)
  | Coq_false -> Coq_false

(** val grid27 : cell list **)

let grid27 =
  cross verdicts (cross grades confidences)

(** val grid_member : cell -> bool **)

let grid_member z =
  existsb (fun w -> cell_eqb z w) grid27

(** val grid27_length : __ **)

let grid27_length =
  __

(** val grid27_complete : __ **)

let grid27_complete =
  __

(** val grid27_nodup : __ **)

let grid27_nodup =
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

(** val scrutiny_rank_release : __ **)

let scrutiny_rank_release =
  __

(** val scrutiny_rank_spot_check : __ **)

let scrutiny_rank_spot_check =
  __

(** val scrutiny_rank_full_audit : __ **)

let scrutiny_rank_full_audit =
  __

(** val scrutiny_rank_escalate : __ **)

let scrutiny_rank_escalate =
  __

(** val scrutiny_le_refl : __ **)

let scrutiny_le_refl =
  __

(** val scrutiny_le_total : __ **)

let scrutiny_le_total =
  __

(** val scrutiny_le_antisym : __ **)

let scrutiny_le_antisym =
  __

(** val scrutiny_le_trans : __ **)

let scrutiny_le_trans =
  __

(** val scrutiny_escalate_top : __ **)

let scrutiny_escalate_top =
  __

(** val scrutiny_release_bottom : __ **)

let scrutiny_release_bottom =
  __
