open Datatypes
open List
open ListDef
open Nat

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val isnilb : 'a1 list -> bool **)

let rec isnilb = function
| Coq_nil -> Coq_true
| Coq_cons (_, _) -> Coq_false

(** val memb : nat -> nat list -> bool **)

let rec memb b = function
| Coq_nil -> Coq_false
| Coq_cons (b', t) ->
  (match PeanoNat.Nat.eqb b b' with
   | Coq_true -> Coq_true
   | Coq_false -> memb b t)

type jv =
| JNull
| JBool of bool
| JNum of nat
| JStr of nat
| JArr of jv list
| JObj of (nat, jv) prod list

type slot =
| SAction
| SEvidence
| SEvidenceMd5

(** val is_container : jv -> bool **)

let is_container = function
| JArr _ -> Coq_true
| JObj _ -> Coq_true
| _ -> Coq_false

(** val c01_is_empty : jv -> bool **)

let c01_is_empty = function
| JArr l -> isnilb l
| JObj kvs -> isnilb kvs
| _ -> Coq_true

(** val c01_shape_ok : slot -> jv -> bool **)

let c01_shape_ok s v =
  match s with
  | SAction -> (match v with
                | JObj _ -> Coq_true
                | _ -> Coq_false)
  | _ -> (match v with
          | JArr _ -> Coq_true
          | _ -> Coq_false)

(** val c01_gate : slot -> jv -> bool **)

let c01_gate s v =
  match c01_shape_ok s v with
  | Coq_true -> negb (c01_is_empty v)
  | Coq_false -> Coq_false

(** val c01_gate_exact : __ **)

let c01_gate_exact =
  __

(** val c01_gate_scalar_false : __ **)

let c01_gate_scalar_false =
  __

(** val c01_gate_typed_true : __ **)

let c01_gate_typed_true =
  __

(** val c01_shape_container : __ **)

let c01_shape_container =
  __

type spec3 = { sp_action : jv; sp_evidence : jv; sp_evidence_md5 : jv }

(** val sp_val : spec3 -> slot -> jv **)

let sp_val sp = function
| SAction -> sp.sp_action
| SEvidence -> sp.sp_evidence
| SEvidenceMd5 -> sp.sp_evidence_md5

(** val required_slots : slot list **)

let required_slots =
  Coq_cons (SAction, (Coq_cons (SEvidence, (Coq_cons (SEvidenceMd5,
    Coq_nil)))))

(** val gates_all : spec3 -> slot list -> bool **)

let rec gates_all sp = function
| Coq_nil -> Coq_true
| Coq_cons (s, t) ->
  (match c01_gate s (sp_val sp s) with
   | Coq_true -> gates_all sp t
   | Coq_false -> Coq_false)

(** val spec3_gated : spec3 -> bool **)

let spec3_gated sp =
  gates_all sp required_slots

(** val c01_spec_falsy_rejected : __ **)

let c01_spec_falsy_rejected =
  __

(** val c01_spec_action_complete : __ **)

let c01_spec_action_complete =
  __

(** val c01_spec_evidence_complete : __ **)

let c01_spec_evidence_complete =
  __

(** val c01_spec_evidence_md5_complete : __ **)

let c01_spec_evidence_md5_complete =
  __

(** val falsy_grid : (slot, jv) prod list **)

let falsy_grid =
  app (map (fun s -> Coq_pair (s, (JBool Coq_false))) required_slots)
    (app (map (fun s -> Coq_pair (s, (JNum O))) required_slots)
      (app (map (fun s -> Coq_pair (s, (JStr O))) required_slots)
        (map (fun s -> Coq_pair (s, JNull)) required_slots)))

(** val c01_vec_falsy_grid : __ **)

let c01_vec_falsy_grid =
  __

(** val v_typed_spec : spec3 **)

let v_typed_spec =
  { sp_action = (JObj (Coq_cons ((Coq_pair ((S O), (JNum (S O)))), Coq_nil)));
    sp_evidence = (JArr (Coq_cons ((JStr (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))),
    (Coq_cons ((JStr (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))),
    Coq_nil))))); sp_evidence_md5 = (JArr (Coq_cons ((JStr (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))),
    Coq_nil))) }

(** val c01_vec_typed_spec : __ **)

let c01_vec_typed_spec =
  __

(** val bNL : nat **)

let bNL =
  S (S (S (S (S (S (S (S (S (S O)))))))))

(** val bCR : nat **)

let bCR =
  S (S (S (S (S (S (S (S (S (S (S (S (S O))))))))))))

type lrow = { rid : nat; rverdict : nat }

(** val canon : lrow -> nat list **)

let canon r =
  Coq_cons ((S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))),
    (Coq_cons
    ((add (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S
       O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))
       (mul (S (S O)) r.rid)),
    (Coq_cons ((S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S
    O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))),
    (Coq_cons
    ((add (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
       (S (S (S (S (S (S (S (S (S
       O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))
       (mul (S (S O)) r.rverdict)),
    (Coq_cons ((S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
    (S (S (S (S (S (S
    O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))),
    Coq_nil)))))))))

(** val c22_field_off : __ **)

let c22_field_off =
  __

(** val decode : nat list -> lrow option **)

let decode = function
| Coq_nil -> None
| Coq_cons (b1, l0) ->
  (match l0 with
   | Coq_nil -> None
   | Coq_cons (b2, l1) ->
     (match l1 with
      | Coq_nil -> None
      | Coq_cons (b3, l2) ->
        (match l2 with
         | Coq_nil -> None
         | Coq_cons (b4, l3) ->
           (match l3 with
            | Coq_nil -> None
            | Coq_cons (b5, l4) ->
              (match l4 with
               | Coq_nil ->
                 (match match match PeanoNat.Nat.eqb b1 (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S (S (S (S (S (S (S (S (S (S (S (S
                                      (S (S
                                      O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))) with
                              | Coq_true ->
                                PeanoNat.Nat.eqb b3 (S (S (S (S (S (S (S (S (S
                                  (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                                  (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                                  (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                                  (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                                  (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                                  (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                                  (S (S
                                  O)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))
                              | Coq_false -> Coq_false with
                        | Coq_true ->
                          PeanoNat.Nat.eqb b5 (S (S (S (S (S (S (S (S (S (S (S
                            (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                            (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                            (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                            (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                            (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S (S
                            (S (S (S (S (S (S
                            O))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))
                        | Coq_false -> Coq_false with
                  | Coq_true -> Some { rid = b2; rverdict = b4 }
                  | Coq_false -> None)
               | Coq_cons (_, _) -> None)))))

(** val trim_cr1 : nat list -> nat list **)

let trim_cr1 l =
  match rev l with
  | Coq_nil -> l
  | Coq_cons (b, rest) ->
    (match PeanoNat.Nat.eqb bCR b with
     | Coq_true -> rev rest
     | Coq_false -> l)

(** val lines_go : bool -> nat list -> nat list -> nat list list **)

let rec lines_go fresh cur = function
| Coq_nil ->
  (match fresh with
   | Coq_true -> Coq_nil
   | Coq_false -> Coq_cons (cur, Coq_nil))
| Coq_cons (b, rest) ->
  (match PeanoNat.Nat.eqb bNL b with
   | Coq_true -> Coq_cons (cur, (lines_go Coq_true Coq_nil rest))
   | Coq_false -> lines_go Coq_false (app cur (Coq_cons (b, Coq_nil))) rest)

(** val lines_of : nat list -> nat list list **)

let lines_of l =
  lines_go Coq_true Coq_nil l

(** val lastb_go : nat option -> nat list -> nat option **)

let rec lastb_go fb = function
| Coq_nil -> fb
| Coq_cons (b, rest) -> lastb_go (Some b) rest

(** val lastb : nat list -> nat option **)

let lastb l =
  lastb_go None l

(** val ends_nl : nat list -> bool **)

let ends_nl l =
  match lastb l with
  | Some b -> PeanoNat.Nat.eqb bNL b
  | None -> Coq_false

(** val sep_needed : nat list -> bool **)

let sep_needed f =
  match lastb f with
  | Some b -> negb (PeanoNat.Nat.eqb bNL b)
  | None -> Coq_false

(** val append_quiet : nat list -> lrow -> nat list **)

let append_quiet f r =
  app f (app (canon r) (Coq_cons (bNL, Coq_nil)))

(** val append_sep : nat list -> lrow -> nat list **)

let append_sep f r =
  app f (Coq_cons (bNL, (app (canon r) (Coq_cons (bNL, Coq_nil)))))

(** val safe_append : nat list -> lrow -> nat list **)

let safe_append f r =
  match sep_needed f with
  | Coq_true -> append_sep f r
  | Coq_false -> append_quiet f r

(** val naive_append : nat list -> lrow -> nat list **)

let naive_append f r =
  app f (app (canon r) (Coq_cons (bNL, Coq_nil)))

(** val line_ok : nat list -> bool **)

let line_ok l =
  match trim_cr1 l with
  | Coq_nil -> Coq_true
  | Coq_cons (n, l0) ->
    (match decode (Coq_cons (n, l0)) with
     | Some _ -> Coq_true
     | None -> Coq_false)

(** val forallb_line : nat list list -> bool **)

let rec forallb_line = function
| Coq_nil -> Coq_true
| Coq_cons (l, t) ->
  (match line_ok l with
   | Coq_true -> forallb_line t
   | Coq_false -> Coq_false)

(** val read_ok : nat list -> bool **)

let read_ok f =
  forallb_line (lines_of f)

(** val forallb_line_app : __ **)

let forallb_line_app =
  __

(** val initl : nat list list -> nat list list **)

let rec initl = function
| Coq_nil -> Coq_nil
| Coq_cons (l, t) ->
  (match t with
   | Coq_nil -> Coq_nil
   | Coq_cons (_, _) -> Coq_cons (l, (initl t)))

(** val lastl : nat list list -> nat list **)

let rec lastl = function
| Coq_nil -> Coq_nil
| Coq_cons (l, t) -> (match t with
                      | Coq_nil -> l
                      | Coq_cons (_, _) -> lastl t)

(** val forallb_line_lastl : __ **)

let forallb_line_lastl =
  __

(** val c22_snoc_nonnil : __ **)

let c22_snoc_nonnil =
  __

(** val c22_app_nonnil : __ **)

let c22_app_nonnil =
  __

(** val c22_lastb_go_none : __ **)

let c22_lastb_go_none =
  __

(** val c22_lastb_none_nil : __ **)

let c22_lastb_none_nil =
  __

(** val c22_ends_nl_from_lastb : __ **)

let c22_ends_nl_from_lastb =
  __

(** val c22_sep_true_not_ends : __ **)

let c22_sep_true_not_ends =
  __

(** val c22_canon_no_nl : __ **)

let c22_canon_no_nl =
  __

(** val c22_canon_ends_false : __ **)

let c22_canon_ends_false =
  __

(** val c22_canon_trim_id : __ **)

let c22_canon_trim_id =
  __

(** val c22_canon_line_ok : __ **)

let c22_canon_line_ok =
  __

(** val c22_trim_noop_canon_tail : __ **)

let c22_trim_noop_canon_tail =
  __

(** val c22_lines_go_nonnil : __ **)

let c22_lines_go_nonnil =
  __

(** val c22_lastl_cons_nonnil : __ **)

let c22_lastl_cons_nonnil =
  __

(** val c22_initl_cons_nonnil : __ **)

let c22_initl_cons_nonnil =
  __

(** val c22_lastl_snoc : __ **)

let c22_lastl_snoc =
  __

(** val c22_lastl_nonl_nonnil : __ **)

let c22_lastl_nonl_nonnil =
  __

(** val c22_lastb_go_app : __ **)

let c22_lastb_go_app =
  __

(** val c22_lastb_go_nonnil : __ **)

let c22_lastb_go_nonnil =
  __

(** val c22_lastb_app_nonnil : __ **)

let c22_lastb_app_nonnil =
  __

(** val c22_ends_nl_app_canon : __ **)

let c22_ends_nl_app_canon =
  __

(** val c22_app_tail_nonnil : __ **)

let c22_app_tail_nonnil =
  __

(** val c22_decode_extends_none : __ **)

let c22_decode_extends_none =
  __

(** val c22_lines_go_single_chunk : __ **)

let c22_lines_go_single_chunk =
  __

(** val c22_lines_go_app_ends_nl : __ **)

let c22_lines_go_app_ends_nl =
  __

(** val c22_lines_go_cons_fold : __ **)

let c22_lines_go_cons_fold =
  __

(** val c22_lines_go_app_nonl : __ **)

let c22_lines_go_app_nonl =
  __

(** val c22_lines_of_app_ends_nl : __ **)

let c22_lines_of_app_ends_nl =
  __

(** val c22_ends_nl_single : __ **)

let c22_ends_nl_single =
  __

(** val c22_lines_go_empty : __ **)

let c22_lines_go_empty =
  __

(** val c22_lines_go_single_nl_acc : __ **)

let c22_lines_go_single_nl_acc =
  __

(** val c22_ends_nl_cons_cons : __ **)

let c22_ends_nl_cons_cons =
  __

(** val c22_lines_go_app_single_nl : __ **)

let c22_lines_go_app_single_nl =
  __

(** val c22_lines_go_app_nl_prefix : __ **)

let c22_lines_go_app_nl_prefix =
  __

(** val c22_canon_go_term : __ **)

let c22_canon_go_term =
  __

(** val c22_rows_preserved : __ **)

let c22_rows_preserved =
  __

(** val c22_append_read_ok : __ **)

let c22_append_read_ok =
  __

(** val c22_line_ok_none : __ **)

let c22_line_ok_none =
  __

(** val c22_fused_unreadable : __ **)

let c22_fused_unreadable =
  __

(** val c22_naive_append_corrupts : __ **)

let c22_naive_append_corrupts =
  __

type face = nat

type digest = nat

type manifest = (face, digest) prod list

(** val find_entry : manifest -> face -> digest option **)

let rec find_entry m f =
  match m with
  | Coq_nil -> None
  | Coq_cons (p, t) ->
    let Coq_pair (f', d) = p in
    (match PeanoNat.Nat.eqb f' f with
     | Coq_true -> Some d
     | Coq_false -> find_entry t f)

type mstat =
| FAbsent
| FMismatch
| FMatch

(** val stat_ok : mstat -> bool **)

let stat_ok = function
| FMatch -> Coq_true
| _ -> Coq_false

(** val face_stat : manifest -> (face -> digest) -> face -> mstat **)

let face_stat m dg f =
  match find_entry m f with
  | Some d ->
    (match PeanoNat.Nat.eqb d (dg f) with
     | Coq_true -> FMatch
     | Coq_false -> FMismatch)
  | None -> FAbsent

(** val verify_all : manifest -> (face -> digest) -> face list -> bool **)

let rec verify_all m dg = function
| Coq_nil -> Coq_true
| Coq_cons (f, t) ->
  (match stat_ok (face_stat m dg f) with
   | Coq_true -> verify_all m dg t
   | Coq_false -> Coq_false)

type verdict =
| VERIFIED
| DRIFT

(** val verdict_of : manifest -> (face -> digest) -> face list -> verdict **)

let verdict_of m dg fs =
  match verify_all m dg fs with
  | Coq_true -> VERIFIED
  | Coq_false -> DRIFT

(** val verdict_prefix :
    manifest option -> (face -> digest) -> face list -> verdict **)

let verdict_prefix tbl dg fs =
  match tbl with
  | Some m ->
    (match verify_all m dg fs with
     | Coq_true -> VERIFIED
     | Coq_false -> DRIFT)
  | None -> VERIFIED

(** val c29_empty_manifest_drift : __ **)

let c29_empty_manifest_drift =
  __

(** val c29_valid_manifest_verified : __ **)

let c29_valid_manifest_verified =
  __

(** val c29_gate_flip : __ **)

let c29_gate_flip =
  __

(** val c29_prefix_false_green : __ **)

let c29_prefix_false_green =
  __

(** val dgn : face -> digest **)

let dgn _ =
  S (S (S (S (S (S (S O))))))

(** val fs4 : face list **)

let fs4 =
  Coq_cons ((S O), (Coq_cons ((S (S O)), (Coq_cons ((S (S (S O))), (Coq_cons
    ((S (S (S (S O)))), Coq_nil)))))))

(** val mValid : manifest **)

let mValid =
  Coq_cons ((Coq_pair ((S O), (S (S (S (S (S (S (S O))))))))), (Coq_cons
    ((Coq_pair ((S (S O)), (S (S (S (S (S (S (S O))))))))), (Coq_cons
    ((Coq_pair ((S (S (S O))), (S (S (S (S (S (S (S O))))))))), (Coq_cons
    ((Coq_pair ((S (S (S (S O)))), (S (S (S (S (S (S (S O))))))))),
    Coq_nil)))))))

(** val mZero : manifest **)

let mZero =
  Coq_cons ((Coq_pair ((S O), O)), (Coq_cons ((Coq_pair ((S (S O)), O)),
    (Coq_cons ((Coq_pair ((S (S (S O))), O)), (Coq_cons ((Coq_pair ((S (S (S
    (S O)))), O)), Coq_nil)))))))

(** val c29_vec_empty_manifest : __ **)

let c29_vec_empty_manifest =
  __

(** val c29_vec_valid_manifest : __ **)

let c29_vec_valid_manifest =
  __

(** val c29_vec_zero_digests : __ **)

let c29_vec_zero_digests =
  __

(** val c29_vec_partial_table : __ **)

let c29_vec_partial_table =
  __

(** val c29_vec_prefix_bug : __ **)

let c29_vec_prefix_bug =
  __
