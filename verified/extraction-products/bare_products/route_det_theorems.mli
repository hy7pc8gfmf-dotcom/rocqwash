open Route_prelude

type __ = Obj.t

val route_decide : verdict -> grade -> confidence -> route

val det_grid27_route : verdict -> grade -> confidence -> route

val route_decide_deterministic : __

val route_decide_grid27_agrees : __

val route_decide_transport : __

val route_decide_same_triple_same_route : __

val route_decide_in_vocabulary : __
