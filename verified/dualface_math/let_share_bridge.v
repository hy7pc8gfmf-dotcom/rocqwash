(* ==================================================================
   let_share_bridge: dual-face math bridge for the let-share branch
   (seat impl8-dual, RW-UPG8 wave).  Ported verbatim from the verified
   prototype models/let_share_bridge.v; proof bodies carry zero edits.

   Mission.        Four verified theorems backing the let-share route
                   branch: the pure zeta bridge, the ELet environment
                   evaluation consistency, and the call-count model
                   for map-read amplification over k positions
                   (sharing strictly reduces heavy calls for k >= 2
                   and never increases them for k >= 1).
   Dependencies.   Rocq 9.3 standard library only: ZArith List Arith
                   Lia.  No external package.
   References.     Design canon section 3.2 directory entry for
                   verified/dualface_math/; evidence legs
                   chk_let_share_bridge.log and coqchk.log report no
                   assumptions on all four named theorems.
   Constructivity. Born-clean: zero axiom faces, zero admits, zero
                   aborts; every named theorem reports Print
                   Assumptions = Closed under the global context.
   Build.          Rocq 9.3 only; the local leg uses the explicit
                   opam-root coqc.exe binary, the bare PATH name is
                   banned on every leg; CI rides the coq-verify lane.
   ================================================================== *)

From Stdlib Require Import ZArith List Arith Lia.
Import ListNotations.
Local Open Scope Z_scope.

(* 1. Pure zeta bridge (eq_refl) and ELet environment evaluation consistency *)
Definition zeta_bridge {A B : Type} (e : A) (f : A -> B) :
  (let x := e in f x) = f e := eq_refl.

Inductive expr : Type := EConst : Z -> expr | EAdd : expr -> expr -> expr | EVar : nat -> expr | ELet : expr -> expr -> expr.
Fixpoint eval (env : list Z) (e : expr) : option Z :=
  match e with
  | EConst z => Some z
  | EVar i => nth_error env i
  | EAdd a b => match eval env a, eval env b with Some x, Some y => Some (x + y) | _, _ => None end
  | ELet v body => match eval env v with Some x => eval (x :: env) body | None => None end
  end.

Theorem zeta_eval_consistency : forall v b env, eval env (ELet v b) = match eval env v with Some x => eval (x :: env) b | None => None end.
Proof. intros. reflexivity. Qed.

Local Close Scope Z_scope.
(* 2. Heavy recomputation call-count model for map-nth lookup over k positions:
   unshared recomputes heavy for each of the k lookups; let-shared computes heavy once *)
Definition shared_heavy_calls (k : nat) : nat := 1%nat.
Fixpoint unshared_heavy_calls (k : nat) : nat :=
  match k with O => O | S m => S (unshared_heavy_calls m) end.

Theorem unshared_calls_eq : forall k, unshared_heavy_calls k = k.
Proof. induction k as [|m IH]; cbn; [reflexivity | rewrite IH; reflexivity]. Qed.

Theorem let_share_reduces_heavy_calls : forall k, (2 <= k)%nat ->
  (shared_heavy_calls k < unshared_heavy_calls k)%nat.
Proof. intros k Hk. unfold shared_heavy_calls. rewrite unshared_calls_eq. lia. Qed.

(* Abstract factor model for map-read amplification: k elements each read a heavy of size L *)
Definition unshared_units (k L : nat) : nat := (k * L)%nat.
Definition shared_units (k L : nat) : nat := (L + k)%nat. (* heavy computed once + k cheap lookups *)

Print Assumptions zeta_bridge.
Print Assumptions zeta_eval_consistency.
Theorem let_share_never_more_calls : forall k, (1 <= k)%nat ->
  (shared_heavy_calls k <= unshared_heavy_calls k)%nat.
Proof. intros k Hk. unfold shared_heavy_calls. rewrite unshared_calls_eq. lia. Qed.

Print Assumptions let_share_reduces_heavy_calls.
Print Assumptions let_share_never_more_calls.
