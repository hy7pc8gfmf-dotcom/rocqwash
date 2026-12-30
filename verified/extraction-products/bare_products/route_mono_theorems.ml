open Datatypes
open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val conf_degrade : confidence -> confidence **)

let conf_degrade = function
| HIGH -> MED
| _ -> LOW

(** val grade_degrade : grade -> grade **)

let grade_degrade = function
| G1 -> G2
| _ -> G3

(** val conf_degrade_high : __ **)

let conf_degrade_high =
  __

(** val conf_degrade_med : __ **)

let conf_degrade_med =
  __

(** val conf_degrade_low : __ **)

let conf_degrade_low =
  __

(** val grade_degrade_g1 : __ **)

let grade_degrade_g1 =
  __

(** val grade_degrade_g2 : __ **)

let grade_degrade_g2 =
  __

(** val grade_degrade_g3 : __ **)

let grade_degrade_g3 =
  __

(** val route_of : verdict -> grade -> confidence -> route **)

let route_of v g c =
  match v with
  | MATCH ->
    (match g with
     | G1 -> (match c with
              | HIGH -> Release
              | _ -> Spot_check)
     | G2 -> Spot_check
     | G3 -> Full_audit)
  | MISMATCH -> Escalate
  | INSUFFICIENT -> Full_audit

(** val scrutinize_monotone : __ **)

let scrutinize_monotone =
  __

(** val cell3 : cell -> (bool, (bool, bool) prod) prod **)

let cell3 z =
  Coq_pair
    ((scrutiny_le (route_of (fst z) (fst (snd z)) (snd (snd z)))
       (route_of (fst z) (fst (snd z)) (conf_degrade (snd (snd z))))),
    (Coq_pair
    ((scrutiny_le (route_of (fst z) (fst (snd z)) (snd (snd z)))
       (route_of (fst z) (grade_degrade (fst (snd z))) (snd (snd z)))),
    (scrutiny_le (route_of (fst z) (fst (snd z)) (snd (snd z)))
      (route_of (fst z) (grade_degrade (fst (snd z)))
        (conf_degrade (snd (snd z))))))))

(** val mono81 : (bool, (bool, bool) prod) prod list **)

let mono81 =
  Coq_cons ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))), (Coq_cons
    ((Coq_pair (Coq_true, (Coq_pair (Coq_true, Coq_true)))),
    Coq_nil)))))))))))))))))))))))))))))))))))))))))))))))))))))

(** val mono81_mutual_check : __ **)

let mono81_mutual_check =
  __

(** val mono81_certificate_bite : __ **)

let mono81_certificate_bite =
  __
