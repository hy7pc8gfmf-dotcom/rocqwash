open Datatypes
open Route_prelude

type __ = Obj.t

val conf_degrade : confidence -> confidence

val grade_degrade : grade -> grade

val conf_degrade_high : __

val conf_degrade_med : __

val conf_degrade_low : __

val grade_degrade_g1 : __

val grade_degrade_g2 : __

val grade_degrade_g3 : __

val route_of : verdict -> grade -> confidence -> route

val scrutinize_monotone : __

val cell3 : cell -> (bool, (bool, bool) prod) prod

val mono81 : (bool, (bool, bool) prod) prod list

val mono81_mutual_check : __

val mono81_certificate_bite : __
