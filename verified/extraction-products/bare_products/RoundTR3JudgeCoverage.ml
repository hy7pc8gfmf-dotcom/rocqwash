
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val judge_coverage_exact : __ **)

let judge_coverage_exact =
  __
