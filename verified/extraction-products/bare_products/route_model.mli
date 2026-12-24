open Datatypes
open Route_prelude

type __ = Obj.t

val decide : verdict -> grade -> confidence -> route

val decide_cell : cell -> route

val decide_cell_agrees : __
