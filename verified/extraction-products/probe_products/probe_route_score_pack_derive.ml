
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type bool =
| True
| False

type 'a list =
| Nil
| Cons of 'a * 'a list

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

type string =
| EmptyString
| String of ascii * string

type red =
| RUnknownKeys of string list
| RMisplacedEvidence
| REmptyKey of string
| RMissingKey of string
| RNonObject of string

(** val forallb_true_all : __ **)

let forallb_true_all =
  __
