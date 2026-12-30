open Datatypes
open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val route_total : __ **)

let route_total =
  __

(** val expected27 : route list **)

let expected27 =
  Coq_cons (Release, (Coq_cons (Spot_check, (Coq_cons (Spot_check, (Coq_cons
    (Spot_check, (Coq_cons (Spot_check, (Coq_cons (Spot_check, (Coq_cons
    (Full_audit, (Coq_cons (Full_audit, (Coq_cons (Full_audit, (Coq_cons
    (Escalate, (Coq_cons (Escalate, (Coq_cons (Escalate, (Coq_cons (Escalate,
    (Coq_cons (Escalate, (Coq_cons (Escalate, (Coq_cons (Escalate, (Coq_cons
    (Escalate, (Coq_cons (Escalate, (Coq_cons (Full_audit, (Coq_cons
    (Full_audit, (Coq_cons (Full_audit, (Coq_cons (Full_audit, (Coq_cons
    (Full_audit, (Coq_cons (Full_audit, (Coq_cons (Full_audit, (Coq_cons
    (Full_audit, (Coq_cons (Full_audit,
    Coq_nil)))))))))))))))))))))))))))))))))))))))))))))))))))))

(** val route_grid27_computes : __ **)

let route_grid27_computes =
  __

(** val witness_cell : route -> cell **)

let witness_cell = function
| Release -> Coq_pair (MATCH, (Coq_pair (G1, HIGH)))
| Spot_check -> Coq_pair (MATCH, (Coq_pair (G1, MED)))
| Full_audit -> Coq_pair (INSUFFICIENT, (Coq_pair (G1, HIGH)))
| Escalate -> Coq_pair (MISMATCH, (Coq_pair (G1, HIGH)))

(** val route_coverage_complete : __ **)

let route_coverage_complete =
  __

(** val route_bidi : __ **)

let route_bidi =
  __

(** val witness_in_grid27 : __ **)

let witness_in_grid27 =
  __
