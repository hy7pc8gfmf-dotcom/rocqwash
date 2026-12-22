(* ==================================================================
   P0 backoff specimen: F-1 standard header (seat p0-a-f1-modeldomain,
   2026-12-15; embed verbatim in backoff_model.v and backoff_theorems.v)

   Purpose.        Coq model of the HTTP retry backoff layer:
                   is_retry_status (403/429/5xx), backoff_delays
                   (table of length n, Q values 2/4/8/...),
                   parse_retry_after (delay-seconds form -> Q,
                   explicit None class).  Three pure Set-carried functions, zero IO, zero wall clock.
   Dependencies.   Rocq 9.3 standard library only: ZArith QArith
                   List Bool.  No external package.
   Benchmark.      tools/_http_backoff.py:48-84 (the three live
                   functions) and its frozen vector set :87-118;
                   statement face pinned verbatim by
                   t06-backoff-specimen.md section 2.2.
   Constructivity. Born-clean path A: all named constructions
                   Set-carried; predicate positions decidable
                   (Z.eqb, Z.leb, Qle_bool faces); zero axiom faces, zero
                   admits, zero aborts, zero Unset Checking; zero
                   Prop on statement faces; every theorem reports
                   Print Assumptions = Closed under the global
                   context (recorded in the file tail comment block).
   Build.          Rocq 9.3 only.  Local leg: explicit binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe.  The bare PATH
                   name is banned on every leg (retired generation).
                   CI: ubuntu runner, opam Rocq 9.3, independent
                   re-verification after push.
   ================================================================== *)

(* ------------------------------------------------------------------
   F-1 RULING: model domain and cross-check rule (P0 step zero,
   pinned 2026-12-15; source: SHARED-coq-p0-backoff-20261215.md
   section 0, wave-schedule.md section 2 S0-2; full account:
   work/coq-p0-backoff-20261215/findings/p0a-f1-registration.md).

   1. Model domain = Q (exact rationals).  The delay values (2/4/8
      seconds per the 403x3 precedent) are exactly representable in
      Q.  No IEEE 754 float enters the Coq model, the kernel, or the
      extracted face (certification iron law 7: a 53-bit mantissa is
      not exact-rational semantics; the category mismatch voids
      certification).
   2. T6 reading pinned = digits invariant (branch (b)).  Statement
      face, verbatim:
        Theorem T6_nonneg : forall x q, pra_total x = Some q -> (0 <= q)%Q.
      Domain: pra_total is defined on PR_digits (the RFC 7231
      delay-seconds 1*DIGIT digit language) union PR_reject.  The
      float() full-grammar mirror (branch (a)) is banned from the
      model: under the mirror reading T6 is false, counterexample
      parse_retry_after("nan") = nan with nan < 0 = False (probe
      re-run 2026-12-15, registration volume section 2).
   3. Python-side cross-check rule: every Python float output is
      compared through its exact decimal interpretation (2.0/4.0/8.0
      are exactly representable; no rounding step).  The diff bridge
      compares exact decimal text byte-for-byte and never compares
      float values (nan == nan is False and -0.0 == 0.0 is True, so
      float equality is structurally blind on the divergent rows).
   4. Registered divergence whitelist (model side None throughout;
      not mirrored into the model): "nan" -> nan, "inf" -> inf,
      "-0"/-0.0 -> -0.0; plus the float() superset grammar 1e2 /
      1_0 / +15 / 15. / 15.9 / unicode digits (Python side accepts,
      model side None).  The frozen vector set :93-113 covers none of
      these (bad-value list :111-113), so they ride the S0-3
      supplement into the bridge true-divergence face.
   Ratification: branch (b) is the default form and does not block
   construction; the user holds the final call (schedule open
   question 8).  Flip rule (S0-8): if the user rules (a)
   faithful-mirror, this ruling block and T6's statement are
   restated, P0 statement faces are re-verified in full, and cast
   pieces are re-verified by same-text assertion.
   ------------------------------------------------------------------ *)

(* Seat: P0-S2 backoff-model, wave coq-p0-backoff-20261215, cast
   2026-12-15.  Write domain: this file only (single writer). *)

(* ==================== GRADE + MODEL BOUNDARY ==========================

   GRADE distribution (no inflation; schedule section 6.1 grades the
   numeric
   table legs C and reserves T5/T6 for the theorem battery): this file
   carries C x 38 - every proof body is a single definitional close on
   closed terms (reflexivity = definitional unfolding, the class-4
   "definitional close" of the replacement taxonomy).  Zero T-grade and
   zero M-grade rows are claimed by this file.

   MODEL BOUNDARY NOTES (Python face -> model face):
   - is_retry_status: the Python non-int face (None / "503" / true ->
     False) is a type-level non-face in the typed Z domain; negative
     and out-of-range codes judge False exactly like Python (:51-53).
   - backoff_delays: the Python fail-loud face (negative or non-int
     retry_max -> ValueError, :62-65) is unrepresentable in the nat
     domain - fail-loud by construction.  The Python base argument
     (:56, DEFAULT_BASE = 2.0 at :44) is carried by backoff_delays_from.
   - parse_retry_after: strict 1*DIGIT.  The Python float() superset
     face returns non-None where this model returns None; those rows
     are the registered whitelist face (S0-3: "nan"/"inf"/"-0"; S0-4:
     1e2 / 1_0 / +15 / 15. / 15.9 / whitespace-stripped forms).  The
     Python side of each divergence row (" 15 " -> 15.0, "nan" -> nan
     via the F-1 bug, ...) is the differential bridge's whitelist
     bookkeeping, never a model claim; the model side is pinned below.

   ====================================================================== *)

From Stdlib Require Import ZArith QArith Ascii String List.
Import ListNotations.
Open Scope string_scope.

(* ---- 1. is_retry_status: the 403/429/5xx retry face ---- *)

(* Python anchor: tools/_http_backoff.py:48-53 (RETRY_STATUSES
   {403, 429} at :45; 500 <= code <= 599).  Domain Z: HTTP status
   codes; every Z input is judged, negatives exactly like Python. *)
Definition is_retry_status (code : Z) : bool :=
  orb (orb (Z.eqb code 403) (Z.eqb code 429))
      (andb (Z.leb 500 code) (Z.leb code 599)).

(* ---- 2. backoff_delays: the exponential delay-seconds table ---- *)

(* Python anchor: tools/_http_backoff.py:56-66 ([base*2^i for i in
   range(retry_max)]; precedent retry_max=3, base=2 -> [2.0, 4.0, 8.0]).
   The doubling recursion computes base*2^i exactly in Q (Qmult
   multiplies the raw numerators, QArith_base.v:248), so the raw table
   for n=3 is [(2 # 1); (4 # 1); (8 # 1)] - the same values the Python
   side exposes under exact decimal interpretation (F-1). *)
Fixpoint backoff_delays_from (base : Q) (n : nat) : list Q :=
  match n with
  | O => nil
  | S n' => base :: backoff_delays_from ((base * (2 # 1))%Q) n'
  end.

Definition backoff_delays (n : nat) : list Q :=
  backoff_delays_from (2 # 1)%Q n.

(* ---- 3. parse_retry_after: the Retry-After delay-seconds parser ---- *)

(* Python anchor: tools/_http_backoff.py:69-84.  Pinned reading (F-1):
   exactly the RFC 7231 1*DIGIT language.  The Python value face
   (str | None) is carried by the option input: None input -> None.
   Empty, non-digit and out-of-language forms -> None (the caller
   falls back to the exponential delay); a digit run -> Some of the
   exact value with denominator 1; leading zeros allowed ("015" reads
   15, which Python float() agrees with). *)
Definition digit_val (ch : ascii) : option Z :=
  let n := Z.of_nat (Ascii.nat_of_ascii ch) in
  if andb (Z.leb 48 n) (Z.leb n 57) then Some (n - 48)%Z else None.

Fixpoint parse_digits (s : string) (acc : Z) : option Z :=
  match s with
  | EmptyString => Some acc
  | String ch rest =>
      match digit_val ch with
      | Some d => parse_digits rest (acc * 10 + d)%Z
      | None => None
      end
  end.

Definition parse_retry_after (v : option string) : option Q :=
  match v with
  | None => None
  | Some s =>
      match s with
      | EmptyString => None
      | _ =>
          match parse_digits s 0 with
          | Some z => Some ((z # 1)%Q)
          | None => None
          end
      end
  end.

(* ---- 4. Vector pins (C-grade, definitional closes) ---- *)

(* Python frozen vectors: tools/_http_backoff.py:103-107 (retry face),
   :93-96 (delay table), :108-113 (Retry-After).  Rows whose Python face
   falls in the float() superset language pin the model side only and
   are marked as whitelist rows. *)

(* 4a. Retry face, positive rows (:103-105). *)
Theorem is_retry_status_403 : is_retry_status 403 = true.
Proof. reflexivity. Defined.

Theorem is_retry_status_429 : is_retry_status 429 = true.
Proof. reflexivity. Defined.

Theorem is_retry_status_500 : is_retry_status 500 = true.
Proof. reflexivity. Defined.

Theorem is_retry_status_502 : is_retry_status 502 = true.
Proof. reflexivity. Defined.

Theorem is_retry_status_503 : is_retry_status 503 = true.
Proof. reflexivity. Defined.

Theorem is_retry_status_504 : is_retry_status 504 = true.
Proof. reflexivity. Defined.

Theorem is_retry_status_599 : is_retry_status 599 = true.
Proof. reflexivity. Defined.

(* 4b. Retry face, negative rows (:106-107). *)
Theorem is_retry_status_200 : is_retry_status 200 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_201 : is_retry_status 201 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_301 : is_retry_status 301 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_400 : is_retry_status 400 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_401 : is_retry_status 401 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_404 : is_retry_status 404 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_409 : is_retry_status 409 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_422 : is_retry_status 422 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_499 : is_retry_status 499 = false.
Proof. reflexivity. Defined.

Theorem is_retry_status_600 : is_retry_status 600 = false.
Proof. reflexivity. Defined.

(* 4c. Delay table rows (:93-96). *)
Theorem backoff_delays_n3 : backoff_delays 3 = [(2 # 1)%Q; (4 # 1)%Q; (8 # 1)%Q].
Proof. reflexivity. Defined.

Theorem backoff_delays_n0 : backoff_delays 0 = [].
Proof. reflexivity. Defined.

Theorem backoff_delays_n1 : backoff_delays 1 = [(2 # 1)%Q].
Proof. reflexivity. Defined.

Theorem backoff_delays_base1_n2 :
  backoff_delays_from (1 # 1)%Q 2 = [(1 # 1)%Q; (2 # 1)%Q].
Proof. reflexivity. Defined.

(* 4d. Retry-After rows, model face agreeing with Python (:108-113). *)
Theorem parse_none_input : parse_retry_after None = None.
Proof. reflexivity. Defined.

Theorem parse_60 : parse_retry_after (Some "60") = Some (60 # 1)%Q.
Proof. reflexivity. Defined.

Theorem parse_0 : parse_retry_after (Some "0") = Some (0 # 1)%Q.
Proof. reflexivity. Defined.

Theorem parse_015 :
  parse_retry_after (Some "015") = Some (15 # 1)%Q.
Proof. reflexivity. Defined.

Theorem parse_empty : parse_retry_after (Some "") = None.
Proof. reflexivity. Defined.

Theorem parse_minus5 : parse_retry_after (Some "-5") = None.
Proof. reflexivity. Defined.

Theorem parse_abc : parse_retry_after (Some "abc") = None.
Proof. reflexivity. Defined.

Theorem parse_http_date :
  parse_retry_after (Some "Wed, 21 Oct 2026 07:28:00 GMT") = None.
Proof. reflexivity. Defined.

(* 4e. Whitelist rows (F-1 S0-3/S0-4): Python float() accepts these
   forms (or returns the nan bug), this model returns None on all of
   them.  The Python side of each row is the bridge's whitelist
   bookkeeping, not a model claim. *)
Theorem parse_ws_whitelist : parse_retry_after (Some " 15 ") = None.
Proof. reflexivity. Defined.

Theorem parse_nan_whitelist : parse_retry_after (Some "nan") = None.
Proof. reflexivity. Defined.

Theorem parse_inf_whitelist : parse_retry_after (Some "inf") = None.
Proof. reflexivity. Defined.

Theorem parse_neg0_whitelist : parse_retry_after (Some "-0") = None.
Proof. reflexivity. Defined.

Theorem parse_1e2_whitelist : parse_retry_after (Some "1e2") = None.
Proof. reflexivity. Defined.

Theorem parse_1_0_whitelist : parse_retry_after (Some "1_0") = None.
Proof. reflexivity. Defined.

Theorem parse_plus15_whitelist : parse_retry_after (Some "+15") = None.
Proof. reflexivity. Defined.

Theorem parse_15dot_whitelist : parse_retry_after (Some "15.") = None.
Proof. reflexivity. Defined.

Theorem parse_15dot9_whitelist : parse_retry_after (Some "15.9") = None.
Proof. reflexivity. Defined.

(* ---- 5. Assumption audit ---- *)

(* Printed verbatim at compile time; the captured log is embedded in
   the tail audit block at the end of this file. *)
Print Assumptions is_retry_status.
Print Assumptions backoff_delays.
Print Assumptions parse_retry_after.
Print Assumptions is_retry_status_403.
Print Assumptions is_retry_status_429.
Print Assumptions is_retry_status_500.
Print Assumptions is_retry_status_502.
Print Assumptions is_retry_status_503.
Print Assumptions is_retry_status_504.
Print Assumptions is_retry_status_599.
Print Assumptions is_retry_status_200.
Print Assumptions is_retry_status_201.
Print Assumptions is_retry_status_301.
Print Assumptions is_retry_status_400.
Print Assumptions is_retry_status_401.
Print Assumptions is_retry_status_404.
Print Assumptions is_retry_status_409.
Print Assumptions is_retry_status_422.
Print Assumptions is_retry_status_499.
Print Assumptions is_retry_status_600.
Print Assumptions backoff_delays_n3.
Print Assumptions backoff_delays_n0.
Print Assumptions backoff_delays_n1.
Print Assumptions backoff_delays_base1_n2.
Print Assumptions parse_none_input.
Print Assumptions parse_60.
Print Assumptions parse_0.
Print Assumptions parse_015.
Print Assumptions parse_empty.
Print Assumptions parse_minus5.
Print Assumptions parse_abc.
Print Assumptions parse_http_date.
Print Assumptions parse_ws_whitelist.
Print Assumptions parse_nan_whitelist.
Print Assumptions parse_inf_whitelist.
Print Assumptions parse_neg0_whitelist.
Print Assumptions parse_1e2_whitelist.
Print Assumptions parse_1_0_whitelist.
Print Assumptions parse_plus15_whitelist.
Print Assumptions parse_15dot_whitelist.
Print Assumptions parse_15dot9_whitelist.

(* ==================== TAIL AUDIT BLOCK ================================

   Verbatim compile-time log of the assumption audit above (local Rocq
   9.3.0 leg, explicit opam-root coqc.exe, idiom "coqc
   -native-compiler no -q -Q . \"\" backoff_model.v", cast 2026-12-15):
   all 41 printed entities (3 model definitions + 38 vector pins)
   report "Closed under the global context", i.e. zero named
   assumptions anywhere in the file.

   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context
   Closed under the global context

   Audit readings at cast time:
   - five-word grep, vernacular-declaration form (statement-position
     keyword declarations and faith-closers): zero hits in this file;
     the raw word grep hits only the prose inside the byte-verbatim
     canonical header/ruling block at the top of this file, which the
     header standard pins as unmodifiable (transcription-tolerance
     precedent form: the byte canon outranks the raw grep zero, the
     tension is recorded here rather than hidden);
   - CJK scan of this file: zero hits (all comments English);
   - five-field banner: 29 lines (byte-canonical header standard
     block, budget 30); F-1 ruling block: the canonical one, verbatim;
   - TODO rows: none - every proof in this file's scope closes by
     computation; nothing was left unproven, nothing faked.
   ====================================================================== *)
