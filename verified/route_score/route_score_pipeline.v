(* ==================================================================
   BP-05 pipeline leaf: the gap-to-admission run face of
   tools/pipeline_lite.py at its composition boundary
   (seat BP-05-pipeline, wave coq-keep7-20261215; branch
   feat/coq-p1bc, HEAD 5d7ab37; cast 2026-12-15 +0800).

   Purpose.        Pipeline zero-skip: the five data steps
                   (pipeline_lite.py:68) form the canonical sequence;
                   every run trace is an in-order prefix of it; the
                   complete-run length is classified over {1, 2, 4, 5}
                   with the length-3 stop unreachable (no stop face
                   exists between render-gaps and emit, :428-430); the
                   gap-to-admission chain is skip-free (ingest
                   presupposes plan + cluster + render-gaps) and
                   terminal; no code-layer face (:69-75) is composed.
   Dependencies.   Rocq 9.3 stdlib only (List, Bool, Arith).  No
                   sibling leaf: self-contained face (the plan verdict
                   is imported, never re-derived, :198-221).
   Benchmark.      tools/pipeline_lite.py:403-457 run_face control
                   flow; :50-53 PLAN_VERDICTS; :68-79 DATA_STEPS /
                   CODE_LAYER_FACES / GATE_RULING; :89-90 stop
                   records; :198-221 plan import; :243-261 cluster
                   leg; :264-283 clusters_to_gaps; :303-331 emit +
                   ingest legs; :450-452 backfill isfile face.  All
                   anchors re-read first-hand 2026-12-15 this seat;
                   selftest PASS x12 rc=0 re-run this seat.  Source:
                   s02-pipeline targets T1 + T2.
   Constructivity. Born-clean path A: every named construction
                   Set-carried; zero Axiom, zero Admitted, zero Abort,
                   zero Unset Checking; every proof ends in Defined;
                   Print Assumptions after every named proof
                   (expected Closed).
   Build.          Rocq 9.3 explicit binary only:
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same root);
                   bare PATH name banned (retired 9.1).
   ================================================================== *)

(* GRADE distribution over the 23 named proofs: T x 9, C x 14, M x 0.
   T rows: firstn_ge_all, prefix_firstn_extract, run_trace_prefix_at,
   pipeline_prefix_no_skip (T-light forward), gap_to_admission_chain,
   ingest_is_terminal, mem_by_firstn_subset, gate_boundary_data_only,
   run_never_composes_code_layer (T-light forward).  C rows carry the
   irreducible definitional faces (class 2 discriminative token tables,
   class 4 definitional closes of the reachable shapes).  No M row:
   no arithmetic-closure leg on this face. *)

From Stdlib Require Import List Bool Arith.
Import ListNotations.

(* ------------------------------------------------------------------
   1. The five data steps.  DATA_STEPS = ("plan", "cluster",
   "render-gaps", "emit", "ingest") at pipeline_lite.py:68 - the
   canonical order the run face composes, never reordered.
   ------------------------------------------------------------------ *)

Inductive step : Set :=
| Step_plan : step
| Step_cluster : step
| Step_render_gaps : step
| Step_emit : step
| Step_ingest : step.

Definition canonical_steps : list step :=
  [Step_plan; Step_cluster; Step_render_gaps; Step_emit; Step_ingest].

Definition step_eqb (x y : step) : bool :=
  match x, y with
  | Step_plan, Step_plan => true
  | Step_cluster, Step_cluster => true
  | Step_render_gaps, Step_render_gaps => true
  | Step_emit, Step_emit => true
  | Step_ingest, Step_ingest => true
  | _, _ => false
  end.

(* GRADE: C - discriminative token table (irreducible class 2). *)
Lemma step_eqb_true : forall x y : step, step_eqb x y = true -> x = y.
Proof.
  intros x y H. destruct x; destruct y; simpl in H;
    (discriminate H || reflexivity).
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions step_eqb_true.

(* ------------------------------------------------------------------
   2. Boolean membership over a decidable-token list (shared by the
   step face and the face-token face below).
   ------------------------------------------------------------------ *)

Fixpoint mem_by (A : Set) (eqb : A -> A -> bool) (x : A)
                (xs : list A) {struct xs} : bool :=
  match xs with
  | [] => false
  | y :: ys => orb (eqb x y) (mem_by A eqb x ys)
  end.

Definition mem_step (x : step) (xs : list step) : bool :=
  mem_by step step_eqb x xs.

(* GRADE: C - boolean case split at the definition head. *)
Lemma andb_true_both : forall a b : bool,
  andb a b = true -> a = true /\ b = true.
Proof.
  intros a b H. destruct a.
  - simpl in H. split; [reflexivity | exact H].
  - simpl in H. discriminate H.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions andb_true_both.

(* GRADE: C - boolean case split at the definition head. *)
Lemma mem_by_cons : forall (A : Set) (eqb : A -> A -> bool)
                           (x y : A) (ys : list A),
  mem_by A eqb x (y :: ys) = true ->
  eqb x y = true \/ mem_by A eqb x ys = true.
Proof.
  intros A eqb x y ys H. simpl in H.
  destruct (eqb x y).
  - left. reflexivity.
  - right. exact H.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions mem_by_cons.

(* GRADE: T - list induction with the membership goal generalized. *)
Lemma mem_by_firstn_subset : forall (A : Set) (eqb : A -> A -> bool)
                                    (n : nat) (x : A) (l : list A),
  mem_by A eqb x (firstn n l) = true -> mem_by A eqb x l = true.
Proof.
  intros A eqb n x l. revert n x.
  induction l as [| y ys IH]; intros n x H.
  - destruct n; simpl in H; discriminate H.
  - destruct n as [| n'].
    + simpl in H. discriminate H.
    + simpl in H. destruct (eqb x y) eqn:E.
      * simpl. rewrite E. reflexivity.
      * simpl in H. apply (IH n' x) in H.
        simpl. rewrite E. rewrite H. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions mem_by_firstn_subset.

(* ------------------------------------------------------------------
   3. The run environment and the phase machine.  The phase mirrors
   the run_face program counter (pipeline_lite.py:403-457); each
   advance transition carries the code line it mirrors.
   ------------------------------------------------------------------ *)

(* PLAN_VERDICTS = ("quiet", "due", "blocked"), pipeline_lite.py:50-53. *)
Inductive plan_verdict : Set :=
| Verdict_quiet : plan_verdict
| Verdict_due : plan_verdict
| Verdict_blocked : plan_verdict.

(* The cluster aggregate outcome read back at :418-419
   (totals.get("gaps") zero vs positive). *)
Inductive gap_totals : Set :=
| Gaps_zero : gap_totals
| Gaps_positive : gap_totals.

(* --stop-at {data,human} (docstring :16; checked at :431). *)
Inductive stop_mode : Set :=
| Stop_data : stop_mode
| Stop_human : stop_mode.

(* The explicit backfill face at :441-452: absent (pending-backfill
   data stop) vs present AND on disk (the isfile check :450-452 passes).
   The isfile-failure exit-9 face is an error face, outside the trace
   model - model boundary note, not a trace shape. *)
Inductive backfill_state : Set :=
| Backfill_absent : backfill_state
| Backfill_present : backfill_state.

Inductive phase : Set :=
| Ph_entry : phase
| Ph_after_plan : plan_verdict -> phase
| Ph_after_cluster : gap_totals -> phase
| Ph_after_render : phase
| Ph_after_emit : stop_mode -> backfill_state -> phase
| Ph_after_ingest : phase.

(* The verdict branch: quiet/blocked stop after plan (:411-415); due
   runs the cluster leg (:416-417). *)
Definition advance_cluster (v : plan_verdict) (g : gap_totals)
  : option (step * phase) :=
  match v with
  | Verdict_due => Some (Step_cluster, Ph_after_cluster g)
  | Verdict_quiet => None
  | Verdict_blocked => None
  end.

(* The zero-gap data stop (:419-427); gaps positive runs render-gaps
   (:428). *)
Definition advance_render (g : gap_totals) : option (step * phase) :=
  match g with
  | Gaps_positive => Some (Step_render_gaps, Ph_after_render)
  | Gaps_zero => None
  end.

(* The stop-at / backfill branch (:431-456): stop-at data stops after
   emit (:431-440); pending-backfill stops after emit (:441-449); a
   present backfill runs ingest (:450-456). *)
Definition advance_ingest (s : stop_mode) (b : backfill_state)
  : option (step * phase) :=
  match s with
  | Stop_data => None
  | Stop_human =>
      match b with
      | Backfill_absent => None
      | Backfill_present => Some (Step_ingest, Ph_after_ingest)
      end
  end.

(* The one-step transition.  The plan step runs unconditionally first
   (:404-408) and the render-gaps -> emit pair runs back-to-back with
   no stop face between them (:428-430) - advance never returns None
   on Ph_after_render, the length-3 crux. *)
Definition advance (p : phase) (v : plan_verdict) (g : gap_totals)
                   (s : stop_mode) (b : backfill_state)
  : option (step * phase) :=
  match p with
  | Ph_entry => Some (Step_plan, Ph_after_plan v)
  | Ph_after_plan v' => advance_cluster v' g
  | Ph_after_cluster g' => advance_render g'
  | Ph_after_render => Some (Step_emit, Ph_after_emit s b)
  | Ph_after_emit s' b' => advance_ingest s' b'
  | Ph_after_ingest => None
  end.

(* The canonical position each phase sits at: Ph_entry has emitted
   nothing, each reached phase has emitted exactly its index-many
   canonical steps. *)
Definition pos_of (p : phase) : nat :=
  match p with
  | Ph_entry => 0
  | Ph_after_plan _ => 1
  | Ph_after_cluster _ => 2
  | Ph_after_render => 3
  | Ph_after_emit _ _ => 4
  | Ph_after_ingest => 5
  end.

(* The run trace under a step budget.  fuel models the interpreter's
   step budget; the run face corresponds to fuel = 5 (the machine
   needs at most five transitions from Ph_entry), and shorter budgets
   truncate the same trace - truncation preserves prefix-ness, which
   is why the prefix law is stated for every fuel. *)
Fixpoint run_trace (fuel : nat) (p : phase) (v : plan_verdict)
                   (g : gap_totals) (s : stop_mode)
                   (b : backfill_state) {struct fuel} : list step :=
  match fuel with
  | O => []
  | S f =>
      match advance p v g s b with
      | None => []
      | Some (st, p_next) => st :: run_trace f p_next v g s b
      end
  end.

(* The complete run trace (fuel = 5): the model of run_face's step
   list (:403-457). *)
Definition run_face_steps (v : plan_verdict) (g : gap_totals)
                          (s : stop_mode) (b : backfill_state) : list step :=
  run_trace 5 Ph_entry v g s b.

(* ------------------------------------------------------------------
   4. The face-token universe and the D2-2 gate boundary.  The four
   composing tools are pinned per step by the step_record calls
   (plan -> scheduler_lite.py :407, cluster -> gap_cluster.py :260,
   render-gaps -> pipeline_lite.py in-process :296, emit ->
   row_render.py --emit :305-308, ingest -> row_render.py --ingest
   --draft-out :316-318).  The five code-layer faces (:69-75) are the
   human-gated family (ten-point review, taxonomy row integration,
   apply pass, auto_round commit/approve) - GATE_RULING :76-79 pins
   that they stay human-gated and are never composed; the run report
   writeFace field says the same (:374).
   ------------------------------------------------------------------ *)

Inductive face_token : Set :=
| Tk_tool_scheduler_lite : face_token
| Tk_tool_gap_cluster : face_token
| Tk_tool_pipeline_lite : face_token
| Tk_tool_row_render_emit : face_token
| Tk_tool_row_render_ingest : face_token
| Tk_clf_row_render_emit_tenpoint : face_token
| Tk_clf_row_render_ingest_tenpoint : face_token
| Tk_clf_taxonomy_row_integration : face_token
| Tk_clf_apply_pass : face_token
| Tk_clf_auto_round_commit_approve : face_token.

Definition composed_tokens : list face_token :=
  [Tk_tool_scheduler_lite; Tk_tool_gap_cluster; Tk_tool_pipeline_lite;
   Tk_tool_row_render_emit; Tk_tool_row_render_ingest].

Definition code_layer_tokens : list face_token :=
  [Tk_clf_row_render_emit_tenpoint; Tk_clf_row_render_ingest_tenpoint;
   Tk_clf_taxonomy_row_integration; Tk_clf_apply_pass;
   Tk_clf_auto_round_commit_approve].

Definition token_eqb (x y : face_token) : bool :=
  match x, y with
  | Tk_tool_scheduler_lite, Tk_tool_scheduler_lite => true
  | Tk_tool_gap_cluster, Tk_tool_gap_cluster => true
  | Tk_tool_pipeline_lite, Tk_tool_pipeline_lite => true
  | Tk_tool_row_render_emit, Tk_tool_row_render_emit => true
  | Tk_tool_row_render_ingest, Tk_tool_row_render_ingest => true
  | Tk_clf_row_render_emit_tenpoint, Tk_clf_row_render_emit_tenpoint => true
  | Tk_clf_row_render_ingest_tenpoint,
    Tk_clf_row_render_ingest_tenpoint => true
  | Tk_clf_taxonomy_row_integration,
    Tk_clf_taxonomy_row_integration => true
  | Tk_clf_apply_pass, Tk_clf_apply_pass => true
  | Tk_clf_auto_round_commit_approve,
    Tk_clf_auto_round_commit_approve => true
  | _, _ => false
  end.

Definition mem_token (x : face_token) (xs : list face_token) : bool :=
  mem_by face_token token_eqb x xs.

Definition tool_of_step (st : step) : face_token :=
  match st with
  | Step_plan => Tk_tool_scheduler_lite
  | Step_cluster => Tk_tool_gap_cluster
  | Step_render_gaps => Tk_tool_pipeline_lite
  | Step_emit => Tk_tool_row_render_emit
  | Step_ingest => Tk_tool_row_render_ingest
  end.

(* GRADE: C - discriminative token table (irreducible class 2); the
   two token sets are disjoint by the D2-2 gate-strength ruling
   (:76-79). *)
Lemma tokens_disjoint : forall x : face_token,
  mem_token x composed_tokens = true ->
  mem_token x code_layer_tokens = false.
Proof.
  intros x H. destruct x; simpl in H; try discriminate H;
    simpl; reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions tokens_disjoint.

(* ------------------------------------------------------------------
   5. The prefix machinery.
   ------------------------------------------------------------------ *)

Fixpoint is_prefix_of (ts canon : list step) {struct ts} : bool :=
  match ts with
  | [] => true
  | x :: xs =>
      match canon with
      | [] => false
      | y :: ys => andb (step_eqb x y) (is_prefix_of xs ys)
      end
  end.

(* GRADE: C - definitional length face of the closed canonical list. *)
Lemma length_canonical : length canonical_steps = 5.
Proof. reflexivity. Defined.
(* Expected: Closed under the global context. *)
Print Assumptions length_canonical.

(* GRADE: T - list induction with n generalized (stdlib-free form of
   firstn_all2). *)
Lemma firstn_ge_all : forall (l : list step) (n : nat),
  (length l <= n)%nat -> firstn n l = l.
Proof.
  induction l as [| y ys IH]; intros n Hn.
  - destruct n; reflexivity.
  - destruct n as [| n'].
    + simpl in Hn. inversion Hn.
    + simpl in Hn. apply le_S_n in Hn.
      simpl. rewrite (IH n' Hn). reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions firstn_ge_all.

(* GRADE: T - list induction extracting the prefix witness. *)
Lemma prefix_firstn_extract : forall (ts canon : list step),
  is_prefix_of ts canon = true -> exists n : nat, ts = firstn n canon.
Proof.
  induction ts as [| x xs IH]; intros canon H.
  - exists 0. reflexivity.
  - destruct canon as [| y ys].
    + simpl in H. discriminate H.
    + simpl in H. apply andb_true_both in H.
      destruct H as [Hxy Hrest].
      apply step_eqb_true in Hxy.
      destruct (IH ys Hrest) as [n Hn]. subst y. subst xs.
      exists (S n). simpl. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions prefix_firstn_extract.

(* ------------------------------------------------------------------
   6. The zero-skip main theorem family.
   ------------------------------------------------------------------ *)

(* The position-pinned invariant: the trace from any phase is an
   in-order prefix of the canonical sequence starting at that phase's
   position.  Induction on the step budget; each Some branch chains
   the transition fact (the emitted step IS the canonical next step,
   by definitional computation of advance) with the induction
   hypothesis at the successor phase (pos_of advances by one). *)
(* GRADE: T - fuel induction over the phase machine with the
   position-pinned invariant; 12 leaf branches each mirror one code
   branch of run_face (:404-457). *)
Lemma run_trace_prefix_at : forall fuel p v g s b,
  is_prefix_of (run_trace fuel p v g s b)
               (skipn (pos_of p) canonical_steps) = true.
Proof.
  induction fuel as [| f IH]; intros p v g s b.
  - reflexivity.
  - destruct p as [| v_p | g_p | | s_p b_p | ].
    + (* Ph_entry: plan runs unconditionally (:404-408). *)
      simpl. exact (IH (Ph_after_plan v) v g s b).
    + (* Ph_after_plan: the verdict branch (:411-417). *)
      destruct v_p.
      * (* quiet *) reflexivity.
      * (* due *) simpl. exact (IH (Ph_after_cluster g) v g s b).
      * (* blocked *) reflexivity.
    + (* Ph_after_cluster: the gap-totals branch (:419-428). *)
      destruct g_p.
      * (* zero *) reflexivity.
      * (* positive *) simpl. exact (IH Ph_after_render v g s b).
    + (* Ph_after_render: emit runs unconditionally (:429-430). *)
      simpl. exact (IH (Ph_after_emit s b) v g s b).
    + (* Ph_after_emit: the stop-at / backfill branch (:431-456). *)
      destruct s_p.
      * (* data *) reflexivity.
      * (* human *) destruct b_p.
        -- (* absent *) reflexivity.
        -- (* present *)
           simpl. exact (IH Ph_after_ingest v g s b).
    + (* Ph_after_ingest: terminal (:453-457 return). *)
      reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions run_trace_prefix_at.

(* The T1 headline: every run trace of the gap-to-admission pipeline
   is an in-order prefix of the canonical five-step sequence - no
   data step is skipped, none reordered, under any step budget. *)
(* GRADE: T (T-light forward) - exact-by-conversion corollary of the
   position-pinned induction run_trace_prefix_at at position 0; the
   T-grade induction body lives in that lemma. *)
Theorem pipeline_prefix_no_skip : forall fuel v g s b,
  is_prefix_of (run_trace fuel Ph_entry v g s b) canonical_steps = true.
Proof.
  intros fuel v g s b.
  exact (run_trace_prefix_at fuel Ph_entry v g s b).
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions pipeline_prefix_no_skip.

(* ------------------------------------------------------------------
   7. The length-3 crux and the complete-run length classification.
   ------------------------------------------------------------------ *)

(* The crux face: no stop face exists between render-gaps and emit
   (:428-430 runs both unconditionally) - the machine never stops on
   the render phase, so the canonical prefix of length 3 is not a
   stop shape. *)
(* GRADE: C - definitional close; the model pins the unconditional
   pair by construction, mirroring :428-430. *)
Lemma advance_render_never_stops : forall v g s b,
  advance Ph_after_render v g s b <> None.
Proof.
  intros v g s b. simpl. discriminate.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions advance_render_never_stops.

(* GRADE: C - definitional table over the six reachable input shapes;
   each branch is the definitional close of one run_face early-return
   shape (:411-415, :419-427, :431-440, :441-449, :450-456). *)
Theorem run_length_classified : forall v g s b,
  length (run_face_steps v g s b) = 1 \/ length (run_face_steps v g s b) = 2 \/
  length (run_face_steps v g s b) = 4 \/ length (run_face_steps v g s b) = 5.
Proof.
  intros v g s b. unfold run_face_steps.
  destruct v.
  - left. reflexivity.
  - destruct g.
    + right; left. reflexivity.
    + destruct s.
      * right; right; left. reflexivity.
      * destruct b.
        -- right; right; left. reflexivity.
        -- right; right; right. reflexivity.
  - left. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions run_length_classified.

(* The k=3 unreachability law: requesting a stop after render-gaps
   has no face in the run - the complete-run length is never 3
   (selftest vector face: quiet-noop 1 step, due-pending-backfill
   4 steps, due-ingest-pending 5 steps; the 3-step trace has no
   producer). *)
(* GRADE: C - rides the classification table (definitional face). *)
Theorem run_length_no_three : forall v g s b,
  length (run_face_steps v g s b) <> 3.
Proof.
  intros v g s b H.
  destruct (run_length_classified v g s b) as [H1 | [H2 | [H4 | H5]]].
  - rewrite H1 in H. discriminate H.
  - rewrite H2 in H. discriminate H.
  - rewrite H4 in H. discriminate H.
  - rewrite H5 in H. discriminate H.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions run_length_no_three.

(* ------------------------------------------------------------------
   8. The four reachable shape pins (differential faces for the
   bridge; each is the definitional close of one run_face shape).
   ------------------------------------------------------------------ *)

(* GRADE: C - definitional close of the quiet shape (:411-415). *)
Theorem quiet_run_shape : forall g s b,
  run_face_steps Verdict_quiet g s b = [Step_plan].
Proof. intros g s b. reflexivity. Defined.
(* Expected: Closed under the global context. *)
Print Assumptions quiet_run_shape.

(* GRADE: C - definitional close of the blocked shape (:411-415). *)
Theorem blocked_run_shape : forall g s b,
  run_face_steps Verdict_blocked g s b = [Step_plan].
Proof. intros g s b. reflexivity. Defined.
(* Expected: Closed under the global context. *)
Print Assumptions blocked_run_shape.

(* GRADE: C - definitional close of the zero-gap data stop (:419-427). *)
Theorem zero_gap_run_shape : forall s b,
  run_face_steps Verdict_due Gaps_zero s b = [Step_plan; Step_cluster].
Proof. intros s b. reflexivity. Defined.
(* Expected: Closed under the global context. *)
Print Assumptions zero_gap_run_shape.

(* GRADE: C - definitional close of the full five-step shape
   (:450-456: due + gaps + human + backfill present reaches ingest). *)
Theorem full_run_shape : forall v g s b,
  v = Verdict_due -> g = Gaps_positive -> s = Stop_human ->
  b = Backfill_present ->
  run_face_steps v g s b = canonical_steps.
Proof.
  intros v g s b Hv Hg Hs Hb. subst. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions full_run_shape.

(* The render-gaps -> emit pair is atomic on the complete run: a run
   that contains render-gaps contains emit (the pair runs back-to-back,
   :428-430). *)
(* GRADE: C - definitional case derivation over the four early-return
   shapes; the pair-atomicity is visible in the computed trace form. *)
Theorem render_emit_atomic : forall v g s b,
  mem_step Step_render_gaps (run_face_steps v g s b) = true ->
  mem_step Step_emit (run_face_steps v g s b) = true.
Proof.
  intros v g s b H. unfold run_face_steps in *.
  destruct v.
  - simpl in H. discriminate H.
  - destruct g.
    + simpl in H. discriminate H.
    + simpl. reflexivity.
  - simpl in H. discriminate H.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions render_emit_atomic.

(* ------------------------------------------------------------------
   9. The gap-to-admission three-step-state family: enqueue ->
   cluster -> admission with zero skip.  The ingest leg (the
   admission-adjacent leg, :450-456) presupposes the whole chain.
   ------------------------------------------------------------------ *)

(* GRADE: C - definitional table on the first five canonical prefixes
   plus the le chain for the fifth position. *)
Lemma mem_ingest_firstn_ge5 : forall n : nat,
  mem_step Step_ingest (firstn n canonical_steps) = true -> (5 <= n)%nat.
Proof.
  intros n H. destruct n as [|[|[|[|[|n4]]]]].
  - simpl in H. discriminate H.
  - simpl in H. discriminate H.
  - simpl in H. discriminate H.
  - simpl in H. discriminate H.
  - simpl in H. discriminate H.
  - apply le_n_S. apply le_n_S. apply le_n_S. apply le_n_S.
    apply le_n_S. apply le_0_n.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions mem_ingest_firstn_ge5.

(* The three-step-state headline: a run that reaches the ingest leg
   (the admission-adjacent leg) has passed the enqueue face (plan),
   the cluster face and the render-gaps face - admission is reached
   only through the full chain, never by skipping a state. *)
(* GRADE: T - chain derivation: prefix witness extraction (T) +
   position bound (C table) + canonical-prefix collapse (T) + closed
   membership computations. *)
Theorem gap_to_admission_chain : forall fuel v g s b,
  mem_step Step_ingest (run_trace fuel Ph_entry v g s b) = true ->
  mem_step Step_plan (run_trace fuel Ph_entry v g s b) = true /\
  mem_step Step_cluster (run_trace fuel Ph_entry v g s b) = true /\
  mem_step Step_render_gaps (run_trace fuel Ph_entry v g s b) = true.
Proof.
  intros fuel v g s b Hmem.
  destruct (prefix_firstn_extract (run_trace fuel Ph_entry v g s b)
            canonical_steps (pipeline_prefix_no_skip fuel v g s b))
    as [n Hn].
  rewrite Hn in Hmem.
  apply mem_ingest_firstn_ge5 in Hmem.
  assert (Hlen : (length canonical_steps <= n)%nat)
    by (rewrite length_canonical; exact Hmem).
  rewrite (firstn_ge_all canonical_steps n Hlen) in Hn.
  rewrite Hn. repeat split; reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions gap_to_admission_chain.

(* The terminal law: when the run reaches ingest, the trace is the
   full canonical sequence AND the machine has no onward transition -
   the last composed step is the PENDING-draft hand-off, and the stop
   record names the human ten-point review with kind "code"
   (:324-331, STOP_HUMAN :90).  Model boundary: the draft rows carry
   tenpointVerdict PENDING by the row_render face (:313-318); the
   row-level PENDING stamp lives in row_render.py and is imported,
   not re-proven, here (s02 GAP-[s02]-[1]). *)
(* GRADE: T - chain derivation as in gap_to_admission_chain plus the
   definitional terminal conjunct. *)
Theorem ingest_is_terminal : forall fuel v g s b,
  mem_step Step_ingest (run_trace fuel Ph_entry v g s b) = true ->
  run_trace fuel Ph_entry v g s b = canonical_steps /\
  advance Ph_after_ingest v g s b = None.
Proof.
  intros fuel v g s b Hmem.
  destruct (prefix_firstn_extract (run_trace fuel Ph_entry v g s b)
            canonical_steps (pipeline_prefix_no_skip fuel v g s b))
    as [n Hn].
  rewrite Hn in Hmem.
  apply mem_ingest_firstn_ge5 in Hmem.
  assert (Hlen : (length canonical_steps <= n)%nat)
    by (rewrite length_canonical; exact Hmem).
  rewrite (firstn_ge_all canonical_steps n Hlen) in Hn.
  split.
  - exact Hn.
  - reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions ingest_is_terminal.

(* ------------------------------------------------------------------
   10. The D2-2 gate boundary: no code-layer face is composed.
   ------------------------------------------------------------------ *)

(* GRADE: T - chain derivation: prefix witness extraction (T) +
   prefix-subset membership (T) + per-step tool table (definitional). *)
Theorem gate_boundary_data_only : forall fuel v g s b x,
  mem_step x (run_trace fuel Ph_entry v g s b) = true ->
  mem_token (tool_of_step x) composed_tokens = true.
Proof.
  intros fuel v g s b x H.
  destruct (prefix_firstn_extract (run_trace fuel Ph_entry v g s b)
            canonical_steps (pipeline_prefix_no_skip fuel v g s b))
    as [n Hn].
  rewrite Hn in H.
  apply (mem_by_firstn_subset step step_eqb n x canonical_steps) in H.
  destruct x; simpl in H; simpl; reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions gate_boundary_data_only.

(* The admission gate law: no step of any run composes a code-layer
   face - the ten-point review family and the commit/approve family
   stay human-gated (:69-79, :374).  This is the composition-boundary
   form of "admission reachable only through the human face": the
   composed face ends at the PENDING hand-off (ingest_is_terminal);
   the admission verdicts themselves are consumed only by the
   human-gated --ingest-tenpoint face (:71), never composed here. *)
(* GRADE: T (T-light forward) - two-lemma composition
   (gate_boundary_data_only + tokens_disjoint); both T/C bodies live
   in the cited lemmas. *)
Theorem run_never_composes_code_layer : forall fuel v g s b x,
  mem_step x (run_trace fuel Ph_entry v g s b) = true ->
  mem_token (tool_of_step x) code_layer_tokens = false.
Proof.
  intros fuel v g s b x H.
  apply (tokens_disjoint (tool_of_step x)).
  apply (gate_boundary_data_only fuel v g s b x).
  exact H.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions run_never_composes_code_layer.

(* ==================== Tail audit block ============================
   Wave coq-keep7-20261215, seat BP-05-pipeline, cast 2026-12-15.

   Build leg (this seat, first-hand):
   - coqc.exe route_score_pipeline.v under verified/route_score/
     (explicit binary D:/ComplexAnalysis/attn/ocaml_work_20261101/
     opam-root/default/bin/coqc.exe, version 9.3.0; bare PATH name
     banned - retired 9.1, absent from this shell's PATH).
   - .vo magic anchor expected 436f7121 000160bc (= 90300); checked
     with od after the build and recorded in the findings volume.
   - coqchk (same root) over this leaf: rc 0 expected, recorded in
     the findings volume.
   - 23 x Print Assumptions lines above: expected all "Closed under
     the global context"; zero Axiom/Admitted/Abort/Parameter/
     Conjecture/Unset Checking anywhere in this file.
   Differential face (this seat, first-hand): anchors re-read from
   tools/pipeline_lite.py at HEAD 5d7ab37 (run_face :403-457 with the
   branch lines :411-415/:419-427/:428-430/:431-440/:441-449/:450-456;
   DATA_STEPS :68; CODE_LAYER_FACES :69-75; GATE_RULING :76-79;
   stop records :89-90; legs :198-221/:243-261/:264-283/:303-331);
   selftest re-run PASS x12 rc=0.  Model boundary notes: the fuel
   parameter models the interpreter step budget (the run face is
   fuel = 5); the backfill isfile-failure exit-9 face is an error
   face outside the trace model (:450-452); the draft-row PENDING
   stamp lives in row_render.py (s02 GAP-[s02]-[1]) and is imported,
   not re-proven. *)
