open Ascii
open Datatypes
open List
open ListDef
open PeanoNat
open String
open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type envelope = { env_chain_id : string option; env_step_no : string option;
                  env_pack_md5 : string option; env_pack_ref : string option }

(** val empty_env : envelope **)

let empty_env =
  { env_chain_id = None; env_step_no = None; env_pack_md5 = None;
    env_pack_ref = None }

type row = { row_verdict : verdict; row_grade : grade;
             row_confidence : confidence; row_ref : envelope }

type routed = { routed_row : row; routed_route : route }

(** val arb_route_of : verdict -> grade -> confidence -> route **)

let arb_route_of v g c =
  match v with
  | MATCH ->
    (match g with
     | G1 ->
       (match confidence_eqb c HIGH with
        | Coq_true -> Release
        | Coq_false -> Spot_check)
     | G2 -> Spot_check
     | G3 -> Full_audit)
  | MISMATCH -> Escalate
  | INSUFFICIENT -> Full_audit

(** val route_row : row -> routed **)

let route_row r =
  { routed_row = r; routed_route =
    (arb_route_of r.row_verdict r.row_grade r.row_confidence) }

(** val arb_dflt : routed **)

let arb_dflt =
  { routed_row = { row_verdict = MATCH; row_grade = G1; row_confidence = HIGH;
    row_ref = empty_env }; routed_route = Release }

(** val arb_combine :
    (nat, routed) prod option -> (nat, routed) prod option -> (nat, routed)
    prod option **)

let arb_combine base cur =
  match base with
  | Some p ->
    let Coq_pair (j, w) = p in
    (match cur with
     | Some p0 ->
       let Coq_pair (j2, w2) = p0 in
       (match Nat.ltb (scrutiny_rank w.routed_route)
                (scrutiny_rank w2.routed_route) with
        | Coq_true -> Some (Coq_pair (j2, w2))
        | Coq_false -> Some (Coq_pair (j, w)))
     | None -> base)
  | None -> cur

(** val arb_fold :
    (nat, (nat, routed) prod option) prod -> routed -> (nat, (nat, routed)
    prod option) prod **)

let arb_fold acc p =
  Coq_pair ((S (fst acc)),
    (arb_combine (snd acc) (Some (Coq_pair ((fst acc), p)))))

(** val arbitrate : routed list -> (nat, routed) prod option **)

let arbitrate l =
  snd (fold_left arb_fold l (Coq_pair (O, None)))

(** val arbitrate_aux :
    nat -> routed list -> (nat, (nat, routed) prod option) prod **)

let rec arbitrate_aux i = function
| Coq_nil -> Coq_pair (i, None)
| Coq_cons (p, ps) ->
  let Coq_pair (i2, acc) = arbitrate_aux (S i) ps in
  Coq_pair (i2, (arb_combine (Some (Coq_pair (i, p))) acc))

(** val arbitrate_from : nat -> routed list -> (nat, routed) prod option **)

let rec arbitrate_from i = function
| Coq_nil -> None
| Coq_cons (p, ps) ->
  (match arbitrate_from (S i) ps with
   | Some p0 ->
     let Coq_pair (j, w) = p0 in
     (match Nat.ltb (scrutiny_rank p.routed_route)
              (scrutiny_rank w.routed_route) with
      | Coq_true -> Some (Coq_pair (j, w))
      | Coq_false -> Some (Coq_pair (i, p)))
   | None -> Some (Coq_pair (i, p)))

(** val arb_combine_assoc : __ **)

let arb_combine_assoc =
  __

(** val arbitrate_aux_index : __ **)

let arbitrate_aux_index =
  __

(** val arb_fold_general : __ **)

let arb_fold_general =
  __

(** val arb_fold_none : __ **)

let arb_fold_none =
  __

(** val arbitrate_aux_snd : __ **)

let arbitrate_aux_snd =
  __

(** val arbitrate_from_none_eq : __ **)

let arbitrate_from_none_eq =
  __

(** val arbitrate_from_winner : __ **)

let arbitrate_from_winner =
  __

(** val arbitrate_eq_from : __ **)

let arbitrate_eq_from =
  __

(** val arbitrate_none : __ **)

let arbitrate_none =
  __

(** val arbitrate_winner_member : __ **)

let arbitrate_winner_member =
  __

(** val arbitrate_winner_at_index : __ **)

let arbitrate_winner_at_index =
  __

(** val arbitrate_governing_maximal : __ **)

let arbitrate_governing_maximal =
  __

(** val arbitrate_tie_earliest : __ **)

let arbitrate_tie_earliest =
  __

(** val reenvelope : envelope -> row -> row **)

let reenvelope e r =
  { row_verdict = r.row_verdict; row_grade = r.row_grade; row_confidence =
    r.row_confidence; row_ref = e }

(** val restamp : envelope -> routed -> routed **)

let restamp e p =
  { routed_row = (reenvelope e p.routed_row); routed_route = p.routed_route }

(** val restamped : envelope -> routed list -> routed list **)

let restamped e l =
  map (restamp e) l

(** val route_ref_irrelevant : __ **)

let route_ref_irrelevant =
  __

(** val restamp_route : __ **)

let restamp_route =
  __

(** val restamped_route_map : __ **)

let restamped_route_map =
  __

(** val governing_pair :
    (nat, routed) prod option -> (nat, route) prod option **)

let governing_pair = function
| Some p -> let Coq_pair (j, w) = p in Some (Coq_pair (j, w.routed_route))
| None -> None

(** val arbitrate_governing_ext : __ **)

let arbitrate_governing_ext =
  __

(** val arbitrate_envelope_irrelevant : __ **)

let arbitrate_envelope_irrelevant =
  __

(** val arb_combine_wrong :
    (nat, routed) prod option -> (nat, routed) prod option -> (nat, routed)
    prod option **)

let arb_combine_wrong base cur =
  match base with
  | Some p ->
    let Coq_pair (j, w) = p in
    (match cur with
     | Some p0 ->
       let Coq_pair (j2, w2) = p0 in
       (match Nat.leb (scrutiny_rank w.routed_route)
                (scrutiny_rank w2.routed_route) with
        | Coq_true -> Some (Coq_pair (j2, w2))
        | Coq_false -> Some (Coq_pair (j, w)))
     | None -> base)
  | None -> cur

(** val arb_fold_wrong :
    (nat, (nat, routed) prod option) prod -> routed -> (nat, (nat, routed)
    prod option) prod **)

let arb_fold_wrong acc p =
  Coq_pair ((S (fst acc)),
    (arb_combine_wrong (snd acc) (Some (Coq_pair ((fst acc), p)))))

(** val arbitrate_wrongfold : routed list -> (nat, routed) prod option **)

let arbitrate_wrongfold l =
  snd (fold_left arb_fold_wrong l (Coq_pair (O, None)))

(** val arb_row_esc_a : routed **)

let arb_row_esc_a =
  route_row { row_verdict = MISMATCH; row_grade = G1; row_confidence = HIGH;
    row_ref = empty_env }

(** val arb_row_esc_b : routed **)

let arb_row_esc_b =
  route_row { row_verdict = MISMATCH; row_grade = G3; row_confidence = LOW;
    row_ref = { env_chain_id = (Some (String ((Ascii (Coq_true, Coq_true,
    Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_false, Coq_false, Coq_false, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_false, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))))))));
    env_step_no = (Some (String ((Ascii (Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_false)), EmptyString)));
    env_pack_md5 = (Some (String ((Ascii (Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_true, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false, Coq_false)), (String ((Ascii (Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_true, Coq_false)), EmptyString)))))))))));
    env_pack_ref = (Some (String ((Ascii (Coq_false, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String ((Ascii
    (Coq_true, Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_false, Coq_true,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String
    ((Ascii (Coq_false, Coq_true, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)), (String ((Ascii
    (Coq_false, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_false, Coq_false, Coq_false,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true,
    Coq_true, Coq_false, Coq_false, Coq_false, Coq_true, Coq_true,
    Coq_false)), (String ((Ascii (Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_false, Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_false,
    Coq_true, Coq_true, Coq_true, Coq_false, Coq_true, Coq_false, Coq_false)),
    (String ((Ascii (Coq_false, Coq_true, Coq_false, Coq_true, Coq_false,
    Coq_true, Coq_true, Coq_false)), (String ((Ascii (Coq_true, Coq_true,
    Coq_false, Coq_false, Coq_true, Coq_true, Coq_true, Coq_false)), (String
    ((Ascii (Coq_true, Coq_true, Coq_true, Coq_true, Coq_false, Coq_true,
    Coq_true, Coq_false)), (String ((Ascii (Coq_false, Coq_true, Coq_true,
    Coq_true, Coq_false, Coq_true, Coq_true, Coq_false)),
    EmptyString))))))))))))))))))))))))))))))))))) } }

(** val arbitrate_fold_trap_control : __ **)

let arbitrate_fold_trap_control =
  __

(** val arb_grid_routes : route list **)

let arb_grid_routes =
  map (fun z -> arb_route_of (fst z) (fst (snd z)) (snd (snd z))) grid27

(** val arb_anchor_grid27 : __ **)

let arb_anchor_grid27 =
  __

(** val arb_batch_ar : routed list **)

let arb_batch_ar =
  Coq_cons
    ((route_row { row_verdict = MATCH; row_grade = G1; row_confidence = HIGH;
       row_ref = empty_env }),
    (Coq_cons
    ((route_row { row_verdict = INSUFFICIENT; row_grade = G3; row_confidence =
       MED; row_ref = empty_env }),
    (Coq_cons
    ((route_row { row_verdict = MISMATCH; row_grade = G2; row_confidence =
       LOW; row_ref = empty_env }),
    Coq_nil)))))

(** val arb_anchor_governing : __ **)

let arb_anchor_governing =
  __

(** val arb_anchor_empty : __ **)

let arb_anchor_empty =
  __

(** val arb_anchor_env_route : __ **)

let arb_anchor_env_route =
  __

(** val arb_anchor_env_governing : __ **)

let arb_anchor_env_governing =
  __
