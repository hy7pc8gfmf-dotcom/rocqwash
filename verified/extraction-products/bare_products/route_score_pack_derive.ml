open Ascii
open BinNums
open Datatypes
open List
open ListDef
open QArith_base
open String

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type coq_Json =
| JNull
| JBool of bool
| JNum of coq_Q
| JStr of string
| JArr of coq_Json list
| JObj of (string, coq_Json) prod list

(** val json_type_name : coq_Json -> string **)

let json_type_name = function
| JNull ->
  String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))))))))
| JBool _ ->
  String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), EmptyString)))))))
| JNum _ ->
  String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))))
| JStr _ ->
  String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), EmptyString)))))
| JArr _ ->
  String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), EmptyString)))))))
| JObj _ ->
  String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_true, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))))

(** val jfind : string -> (string, coq_Json) prod list -> coq_Json option **)

let rec jfind k = function
| Coq_nil -> None
| Coq_cons (p, m') ->
  let Coq_pair (k', v) = p in
  (match eqb k k' with
   | Coq_true -> Some v
   | Coq_false -> jfind k m')

(** val in_string : string -> string list -> bool **)

let rec in_string k = function
| Coq_nil -> Coq_false
| Coq_cons (k', l') ->
  (match eqb k k' with
   | Coq_true -> Coq_true
   | Coq_false -> in_string k l')

(** val is_object : coq_Json -> bool **)

let is_object = function
| JObj _ -> Coq_true
| _ -> Coq_false

(** val spec_keys : coq_Json -> string list **)

let spec_keys = function
| JObj m -> map fst m
| _ -> Coq_nil

(** val value_at : string -> coq_Json -> coq_Json option **)

let value_at k = function
| JObj m -> jfind k m
| _ -> None

(** val in_key : string -> coq_Json -> bool **)

let in_key k = function
| JObj m -> existsb (fun kv -> eqb k (fst kv)) m
| _ -> Coq_false

(** val face_nonempty : coq_Json -> bool **)

let face_nonempty = function
| JNull -> Coq_false
| JStr s -> negb (eqb s EmptyString)
| JArr l ->
  negb (match l with
        | Coq_nil -> Coq_true
        | Coq_cons (_, _) -> Coq_false)
| JObj m ->
  negb (match m with
        | Coq_nil -> Coq_true
        | Coq_cons (_, _) -> Coq_false)
| _ -> Coq_true

(** val post_deltas_of : coq_Json -> coq_Json **)

let post_deltas_of = function
| JObj m ->
  (match jfind (String ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false,
           Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii
           (Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true,
           Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
           Coq_false, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
           (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
           Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii
           (Coq_true, Coq_true, Coq_true, Coq_true, Coq_true, Coq_false,
           Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
           Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
           (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
           Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
           (Coq_false, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
           Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
           Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
           (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false,
           Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
           (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
           Coq_true, Coq_false)), EmptyString)))))))))))))))))))))) m with
   | Some v -> v
   | None -> JNull)
| _ -> JNull

(** val coq_SPEC_TOP_KEYS : string list **)

let coq_SPEC_TOP_KEYS =
  Coq_cons ((String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))),
    (Coq_cons ((String ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))))))), (Coq_cons ((String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), EmptyString)))))))))))), (Coq_cons ((String ((Ascii
    (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))), (Coq_cons ((String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))))))))),
    (Coq_cons ((String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_false)), EmptyString)))))))))))))))))))))))), (Coq_cons
    ((String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), EmptyString)))))))))))))), (Coq_cons ((String ((Ascii
    (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), EmptyString)))))))))))))))))))), Coq_nil)))))))))))))))

(** val coq_REQUIRED_KEYS : string list **)

let coq_REQUIRED_KEYS =
  Coq_cons ((String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))), (Coq_cons ((String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))), (Coq_cons ((String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_false)), EmptyString)))))))))))))))))))))))), Coq_nil)))))

type coq_Red =
| RUnknownKeys of string list
| RMisplacedEvidence
| REmptyKey of string
| RMissingKey of string
| RNonObject of string

(** val unknown_keys : (string, coq_Json) prod list -> string list **)

let unknown_keys m =
  filter (fun k -> negb (in_string k coq_SPEC_TOP_KEYS)) (map fst m)

(** val unknown_red : (string, coq_Json) prod list -> coq_Red list **)

let unknown_red m =
  match unknown_keys m with
  | Coq_nil -> Coq_nil
  | Coq_cons (_, _) -> Coq_cons ((RUnknownKeys (unknown_keys m)), Coq_nil)

(** val misplaced_red : coq_Json -> coq_Red list **)

let misplaced_red pd =
  match match in_key (String ((Ascii (Coq_true, Coq_false, Coq_true,
                Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
                ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
                Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
                Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
                Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
                Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
                ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false,
                Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
                Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
                Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false,
                Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
                ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false,
                Coq_true, Coq_true, Coq_false)), EmptyString))))))))))))))))
                pd with
        | Coq_true -> Coq_true
        | Coq_false ->
          in_key (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
            Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
            (Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
            Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
            Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
            (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
            Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
            (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
            Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true,
            Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
            (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
            Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
            (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
            Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
            Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
            (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
            Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
            (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
            Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
            Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_false)),
            EmptyString)))))))))))))))))))))))) pd with
  | Coq_true -> Coq_cons (RMisplacedEvidence, Coq_nil)
  | Coq_false -> Coq_nil

(** val required_gap_red :
    string -> (string, coq_Json) prod list -> coq_Json -> coq_Red list **)

let required_gap_red k m pd =
  match jfind k m with
  | Some v ->
    (match face_nonempty v with
     | Coq_true -> Coq_nil
     | Coq_false -> Coq_cons ((REmptyKey k), Coq_nil))
  | None ->
    (match in_key k pd with
     | Coq_true -> Coq_nil
     | Coq_false -> Coq_cons ((RMissingKey k), Coq_nil))

(** val validate_object : (string, coq_Json) prod list -> coq_Red list **)

let validate_object m =
  app (unknown_red m)
    (app (misplaced_red (post_deltas_of (JObj m)))
      (flat_map (fun k -> required_gap_red k m (post_deltas_of (JObj m)))
        coq_REQUIRED_KEYS))

(** val validate_spec_top : coq_Json -> coq_Red list **)

let validate_spec_top spec = match spec with
| JObj m -> validate_object m
| _ -> Coq_cons ((RNonObject (json_type_name spec)), Coq_nil)

(** val coq_FACET_FIELDS : string list **)

let coq_FACET_FIELDS =
  Coq_cons ((String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), EmptyString)))))))))))))))))))))))), (Coq_cons
    ((String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))))))), (Coq_cons ((String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))))))))), (Coq_cons ((String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))))))))))))), Coq_nil)))))))

(** val claimed_facets :
    (string, coq_Json) prod list -> (string, coq_Json) prod list **)

let claimed_facets pd =
  map (fun k -> Coq_pair (k,
    (match jfind k pd with
     | Some v -> v
     | None -> JNull)))
    coq_FACET_FIELDS

(** val facet_positive : coq_Json -> bool **)

let facet_positive = function
| JBool b -> b
| JNum q -> negb (coq_Qle_bool q { coq_Qnum = Z0; coq_Qden = Coq_xH })
| _ -> Coq_false

type coq_Outcome =
| AdvanceClaimed
| NoAdvanceClaimed

(** val claimed_outcome : (string, coq_Json) prod list -> coq_Outcome **)

let claimed_outcome pd =
  match existsb (fun kv -> facet_positive (snd kv)) (claimed_facets pd) with
  | Coq_true -> AdvanceClaimed
  | Coq_false -> NoAdvanceClaimed

(** val jfind_some_in : __ **)

let jfind_some_in =
  __

(** val in_string_true_in : __ **)

let in_string_true_in =
  __

(** val in_string_of_In : __ **)

let in_string_of_In =
  __

(** val filter_all_false : __ **)

let filter_all_false =
  __

(** val filter_nil_all_false : __ **)

let filter_nil_all_false =
  __

(** val flat_map_all_nil : __ **)

let flat_map_all_nil =
  __

(** val flat_map_nil_all_nil : __ **)

let flat_map_nil_all_nil =
  __

(** val existsb_all_false : __ **)

let existsb_all_false =
  __

(** val forallb_all_true : __ **)

let forallb_all_true =
  __

(** val forallb_true_all : __ **)

let forallb_true_all =
  __

(** val facet_lookup_agreement : __ **)

let facet_lookup_agreement =
  __

(** val claimed_facets_hit : __ **)

let claimed_facets_hit =
  __

(** val facet_nonpositive_strict : __ **)

let facet_nonpositive_strict =
  __

(** val unknown_red_nil : __ **)

let unknown_red_nil =
  __

(** val unknown_red_nonnil : __ **)

let unknown_red_nonnil =
  __

(** val coq_T_D1_facets_exactly_four_default_null : __ **)

let coq_T_D1_facets_exactly_four_default_null =
  __

(** val coq_T_D2_zero_claim_law : __ **)

let coq_T_D2_zero_claim_law =
  __

(** val coq_T_D3_positive_claim_law : __ **)

let coq_T_D3_positive_claim_law =
  __

(** val coq_T_D4_claimed_outcome_advance_iff_positive : __ **)

let coq_T_D4_claimed_outcome_advance_iff_positive =
  __

(** val coq_T_D5_claim_is_strictly_positive : __ **)

let coq_T_D5_claim_is_strictly_positive =
  __

(** val coq_T_D6_derivation_pure_in_facets : __ **)

let coq_T_D6_derivation_pure_in_facets =
  __

(** val required_ok :
    string -> (string, coq_Json) prod list -> coq_Json -> bool **)

let required_ok k m pd =
  match jfind k m with
  | Some v -> face_nonempty v
  | None -> in_key k pd

(** val required_satisfied :
    (string, coq_Json) prod list -> coq_Json -> bool **)

let required_satisfied m pd =
  forallb (fun k -> required_ok k m pd) coq_REQUIRED_KEYS

(** val keys_whitelisted : (string, coq_Json) prod list -> bool **)

let keys_whitelisted m =
  forallb (fun k -> in_string k coq_SPEC_TOP_KEYS) (map fst m)

(** val no_misplaced : coq_Json -> bool **)

let no_misplaced pd =
  negb
    (match in_key (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
             Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
             (Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
             Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
             Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
             (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
             Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
             (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
             Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true,
             Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
             (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
             Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
             (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
             Coq_true, Coq_false)), EmptyString)))))))))))))))) pd with
     | Coq_true -> Coq_true
     | Coq_false ->
       in_key (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
         Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
         (Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
         Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
         Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
         (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
         Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
         (Coq_true, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true,
         Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true,
         Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
         (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false,
         Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
         Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
         Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
         Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii
         (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
         Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
         Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
         (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_true,
         Coq_true, Coq_false, Coq_false)), EmptyString))))))))))))))))))))))))
         pd)

(** val wellformed : coq_Json -> bool **)

let wellformed = function
| JObj m ->
  (match keys_whitelisted m with
   | Coq_true ->
     (match no_misplaced (post_deltas_of (JObj m)) with
      | Coq_true -> required_satisfied m (post_deltas_of (JObj m))
      | Coq_false -> Coq_false)
   | Coq_false -> Coq_false)
| _ -> Coq_false

(** val validate_object_no_red_iff_wellformed : __ **)

let validate_object_no_red_iff_wellformed =
  __

(** val coq_T_K1_validate_spec_top_no_red_iff_wellformed : __ **)

let coq_T_K1_validate_spec_top_no_red_iff_wellformed =
  __

(** val dvec_null : (string, coq_Json) prod list **)

let dvec_null =
  Coq_cons ((Coq_pair ((String ((Ascii (Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))))))))), JNull)), (Coq_cons ((Coq_pair
    ((String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))))))))))))), JNull)), (Coq_cons ((Coq_pair ((String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), EmptyString)))))))))))))))))))))))), JNull)), (Coq_cons
    ((Coq_pair ((String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
    (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), EmptyString)))))))))))))))))))))))))))), JNull)),
    Coq_nil)))))))

(** val diff_derive_null : __ **)

let diff_derive_null =
  __

(** val diff_derive_positive : __ **)

let diff_derive_positive =
  __

(** val diff_derive_zero_strict : __ **)

let diff_derive_zero_strict =
  __

(** val diff_derive_negative : __ **)

let diff_derive_negative =
  __

(** val diff_derive_bool_true : __ **)

let diff_derive_bool_true =
  __

(** val diff_derive_bool_false_and_string : __ **)

let diff_derive_bool_false_and_string =
  __

(** val dvec_clean : coq_Json **)

let dvec_clean =
  JObj (Coq_cons ((Coq_pair ((String ((Ascii (Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString)))))))))))), (JStr (String ((Ascii (Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_true, Coq_true, Coq_false)),
    EmptyString))))), (Coq_cons ((Coq_pair ((String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))))))))),
    (JStr (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)),
    EmptyString))))))), (Coq_cons ((Coq_pair ((String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_false)), EmptyString)))))))))))))))))))))))), (JStr (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false)), EmptyString))))))))))))))))))), Coq_nil))))))

(** val diff_validate_clean : __ **)

let diff_validate_clean =
  __

(** val diff_validate_unknown : __ **)

let diff_validate_unknown =
  __

(** val diff_validate_action_in_post_clean : __ **)

let diff_validate_action_in_post_clean =
  __

(** val diff_validate_scalar_required_not_empty : __ **)

let diff_validate_scalar_required_not_empty =
  __

(** val diff_validate_empty_string_evidence : __ **)

let diff_validate_empty_string_evidence =
  __

(** val diff_validate_misplaced : __ **)

let diff_validate_misplaced =
  __
