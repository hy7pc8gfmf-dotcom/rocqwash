
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val cast_order_nodup : __ **)

let cast_order_nodup =
  __
