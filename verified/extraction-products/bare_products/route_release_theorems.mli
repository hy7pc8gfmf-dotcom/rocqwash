open Datatypes
open Route_model
open Route_prelude

type __ = Obj.t

val release_cell : cell

val release_cell_maps_release : __

val release_forces_conj : __

val release_forces_cell : __

val release_contrapositive : __

val release_contrapositive_cell : __

val release_dec : __

val non_release_scrutiny_positive : __

type rrow = (cell, route) prod

val row27 : rrow list

val release_row : rrow

val is_release_row : rrow -> bool

val is_release_row_true : __

val row27_length : __

val release_rows_count_one : __

val release_rows_singleton : __

val row_function_route : rrow -> route

val row_table_route : rrow -> route

val row27_agrees_function : __

val in_filter_release : __

val row27_release_unique : __
