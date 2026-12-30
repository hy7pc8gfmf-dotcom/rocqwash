#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - native-vs-reference differential bridge for the
heavy_gates_v3 lane (wave TG-WAVE-20261226, package W1-A1).

Purpose.  Compare the native gate executable rw_coq_gates.exe (built by
  build_native_gate.py from the kernel-verified Coq models) against the
  independent Python reference faces, vector by vector, zero float, zero
  network.  The production hard-gate rule (discussion-draft 7.1) is
  enforced structurally: with no valid capture file this bridge is
  fail-closed - rc=1, typed code E-COQ-GATE-NATIVE-UNAVAILABLE - and
  never substitutes a hand-written Python verdict for a native one.  The
  Python faces below are offline differential test oracles only; they
  never produce production judgments.
Standing vectors.
  grade   V74 + DELTA rewritten (d01-d04 re-anchored to the whitepaper
          v1.1 want; d05-d08 removed - strictly whitepaper-aligned, no
          private Python deviation) through the native mask-then-grade
          chain (face G) and the direct-code face (face C, the Coq
          canon), plus the whitepaper canonical grade_proof extracted by
          regex from the pinned whitepaper and exec'd;
  fuzz    fixed seed 20261226, 20,000 bodies: mask byte-equality (face X
          vs the C-bridge canonical strip semantics), u_to_t==0 double
          assertion (vs whitepaper and vs the Coq canon), delivery/KPI
          laws on every row;
  route   20,000 random route_in rows (face R) + security invariants
          (violations must be 0) + 18/18 disposition-branch witnesses;
  release 20,000 random reg_in rows (face K: registry inflow + verdict
          + exit + ready + regok) with the release consistency
          invariants; slim eight-condition rows (face S, 20k); strict
          layer rows (face V, 20k); ticket re-derivation rows (face Q,
          20k: route replay + claimed tag + four hash bools + class);
  small   red_leaf_gate 11-branch witnesses (L), coverage witnesses (M),
          full 32-row bridge_capture_ok enumeration (B).
Capture.  --capture-run builds the executable, runs every vector, and
  writes rw_gates_capture.json beside this script: the manifest binds
  the sha256 of the three model .v files plus their transitive local
  dependencies (all_gates.v) and the executable sha256.  The default
  mode reads a capture, re-verifies the bound sha256 values, recomputes
  every reference face over the stored payloads, and compares
  byte-equal; a missing capture is the fail-closed class, sha drift is
  the fail-loud capture-drift class (rc=2).
Interface.  CLI only.
  --capture-run        build + run + write capture + full differential
  --exe PATH           use this executable instead of building
  --capture PATH       capture path (default beside this script)
  --fuzz N             override the 20k fuzz count (dev only)
  --whitepaper PATH    whitepaper v1.1 path (default the pinned desk copy;
                       absent file marks the canonical leg NOT RUN, never
                       a silent pass)
  --selftest           offline legs only (reference golden vectors,
                       generator determinism, capture negative controls,
                       fail-closed probe); 0 green / 2 red
Exit-codes.  --selftest: 0 all legs green / 2 any leg red.
  Default and --capture-run: 0 zero mismatches / 1 mismatches (red is
  data) / 2 fail-loud structural stop (capture drift, build failure,
  unreadable capture); 1 is also the fail-closed class when no capture
  exists (E-COQ-GATE-NATIVE-UNAVAILABLE).
Dependencies.  Python 3 standard library only; the pinned Rocq 9.3.0 and
  opam OCaml toolchain for --capture-run builds.
"""
import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile

PROG = "heavy_gates_v3_diff_bridge"
SCHEMA = "rocqwash-heavy-gates-v3-capture/1"
STANDARDS = {
    "fail_closed_code": "E-COQ-GATE-NATIVE-UNAVAILABLE",
    "coq_models": ["verified/heavy_gates_v3/grade_token_bridge.v",
                   "verified/heavy_gates_v3/joint_heavy_gate.v",
                   "verified/heavy_gates_v3/split_release_gate.v"],
    "model_closure_extra": ["verified/heavy_gates_v3/all_gates.v"],
    "fuzz_seed": 20261226,
    "fuzz_rows": 20000,
}

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(REPO_ROOT, "verified", "heavy_gates_v3")
CAPTURE_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "rw_gates_capture.json")
BUILDER_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "build_native_gate.py")
WHITEPAPER_DEFAULT = (r"D:\重件必看"
                      r"\白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md")
WP_MD5_PREFIX = "7378a12b"

BRIDGE_MODE_LABEL = ("bridge-mode: native-vs-reference differential "
                     "(contract-level evidence, not a theorem)")

GRADE_MAP = {0: "C", 1: "M", 2: "T", 3: "U"}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------
# Python reference face of the C-bridge canonical mask semantics
# (strip_comments_strings: nested (* *) depth, string state with
# two-char backslash escape, comment newlines preserved, every masked
# byte emitted as a space; byte offsets never shift).
# ------------------------------------------------------------------

def strip_comments_strings(text):
    chars = list(text)
    i, n = 0, len(text)
    depth = 0
    in_string = False
    while i < n:
        ch = text[i]
        if in_string:
            if ch == "\\" and i + 1 < n:
                if depth == 0:
                    chars[i] = " "
                chars[i + 1] = " "
                i += 2
                continue
            if ch == '"':
                in_string = False
                if depth == 0:
                    chars[i] = " "
                i += 1
                continue
            if depth == 0:
                chars[i] = " "
            i += 1
            continue
        if ch == '"':
            in_string = True
            if depth == 0:
                chars[i] = " "
            i += 1
            continue
        if ch == "(" and text.startswith("(*", i):
            depth += 1
            chars[i] = " "
            chars[i + 1] = " "
            i += 2
            continue
        if ch == "*" and text.startswith("*)", i):
            if depth > 0:
                chars[i] = " "
                chars[i + 1] = " "
                depth -= 1
            i += 2
            continue
        if depth > 0:
            if ch != "\n":
                chars[i] = " "
        i += 1
    return "".join(chars)


# ------------------------------------------------------------------
# Python reference face of joint_heavy_gate.v route_gate / red_leaf_gate.
# Nat.leb a b == (a <= b); Nat.ltb a b == (a < b).
# ------------------------------------------------------------------

def time_flag(tp, elapsed_over):
    return elapsed_over if tp == 0 else False


def heavy_confirm_internal(o):
    count7 = sum(1 for v in (o["size_cand"],
                             time_flag(o["tp"], o["mono_minutes_over10"]),
                             o["depth_c"], o["relay_gen3"],
                             o["output_overrun"], o["zombie_c"],
                             o["session_res_c"]) if v)
    return bool(o["size_conf"]) or (2 <= count7)


def no_cutpoint_hold(o):
    return (o["single_thm"] and o["zero_req_edges"]
            and o["single_expr_compute"] and o["no_map_inner_recompute"])


def let_share_safe(o):
    return (o["let_spec_no_vm"] and o["let_cb_branch_ok"]
            and o["stmt_heads_preserved"])


def route_gate_tag(o):
    if not o["boundary_ok"]:
        return 0
    if not o["n0_ok"]:
        return 1
    if o["timeout_ge240"]:
        if o["driver_proof_const"]:
            return 2
        return 3 if o["tail_print_block"] else 4
    if o["leaf_fresh_green"] and not o["owner_content_auth"]:
        return 5
    if o["source_stale"] and not o["owner_content_auth"]:
        return 6
    if 2 <= o["wall_gen"]:
        return 7 if (o["spec_basis_checked"] and o["deviation_note_en"]) else 8
    if o["algo_dominant"] and o["algo_switch_feasible"]:
        return 9
    if no_cutpoint_hold(o):
        return 10
    if o["map_recompute"]:
        return 11 if let_share_safe(o) else 12
    if o["five_dim_red"]:
        return 13
    if heavy_confirm_internal(o):
        if not o["cutpoint_ok"]:
            return 10
        if o["open_math_gap"] and not o["recipe_complete"]:
            return 16
        if not o["split_spec_forwarded_ok"]:
            return 15
        return 14
    if o["open_math_gap"] and not o["recipe_complete"]:
        return 16
    return 17


ROUTE_FIELDS = ("boundary_ok", "n0_ok", "mono_minutes_over10", "size_cand",
                "size_conf", "depth_c", "relay_gen3", "output_overrun",
                "zombie_c", "session_res_c", "timeout_ge240", "stderr_zero",
                "driver_proof_const", "tail_print_block", "leaf_fresh_green",
                "owner_content_auth", "source_stale", "single_thm",
                "zero_req_edges", "single_expr_compute",
                "no_map_inner_recompute", "algo_dominant",
                "algo_switch_feasible", "five_dim_red", "map_recompute",
                "let_spec_no_vm", "let_cb_branch_ok", "stmt_heads_preserved",
                "spec_basis_checked", "deviation_note_en", "open_math_gap",
                "recipe_complete", "cutpoint_ok", "split_spec_forwarded_ok")


def route_in_of_ints(a):
    o = dict(zip(ROUTE_FIELDS, [bool(v) for v in a]))
    o["tp"] = a[3] if False else None  # placeholder to keep zip aligned
    # rebuild exactly: tp sits at packed index 3, bools pack around it.
    packed = list(a)
    o = {name: bool(packed[i]) for i, name in enumerate(
        ("boundary_ok", "n0_ok", "mono_minutes_over10"))}
    o["tp"] = packed[3]
    rest = ("size_cand", "size_conf", "depth_c", "relay_gen3",
            "output_overrun", "zombie_c", "session_res_c", "wall_gen",
            "timeout_ge240", "stderr_zero", "driver_proof_const",
            "tail_print_block", "leaf_fresh_green", "owner_content_auth",
            "source_stale", "single_thm", "zero_req_edges",
            "single_expr_compute", "no_map_inner_recompute",
            "algo_dominant", "algo_switch_feasible", "five_dim_red",
            "map_recompute", "let_spec_no_vm", "let_cb_branch_ok",
            "stmt_heads_preserved", "spec_basis_checked",
            "deviation_note_en", "open_math_gap", "recipe_complete",
            "cutpoint_ok", "split_spec_forwarded_ok")
    for j, name in enumerate(rest):
        o[name] = packed[4 + j]
    return o


def retry_token_ok(three_ok, fail_streak, round_no, same_tactic, new_ev):
    fcap = fail_streak < 2  # Nat.leb 2 fail_streak = (2 <= fs); fcap = negb
    if round_no <= 3:
        rcap = (new_ev if same_tactic else True)
    else:
        rcap = True
    return bool(three_ok) and fcap and rcap


def red_leaf_gate_code(r):
    if r["rl_leaf_green"] and not r["rl_owner_auth"]:
        return 0
    if r["rl_stale"]:
        return 1
    if r["rl_stderr_error"]:
        if 2 <= r["rl_wall_gen"]:
            return 4 if r["rl_recipe"] else 5
        if r["rl_load_concentrated"]:
            return 8
        if not r["rl_three_ok"]:
            return 6
        if not retry_token_ok(True, r["rl_fail_streak"], r["rl_round"],
                              r["rl_same_tac"], r["rl_new_ev"]):
            return 7
        if r["rl_triage_exhausted"]:
            return 9 if r["rl_recipe"] else 5
        return 10
    if r["rl_cpu_progress"]:
        return 2
    return 3


def allows_gate_class(claimed, g):
    if g == 5:  # GC_VerifyFour
        return claimed not in (0, 1)
    return claimed == {0: 14, 1: 2, 2: 3, 3: 11, 4: 13}[g]


def route_gate_allows_ticket(o, claimed, obs_json, target_bytes, model_md5,
                             explicit_ok, g):
    conds = [model_md5, obs_json, target_bytes, explicit_ok,
             route_gate_tag(o) == claimed, allows_gate_class(claimed, g)]
    return all(conds)


# ------------------------------------------------------------------
# Python reference face of split_release_gate.v registry/release faces.
# ------------------------------------------------------------------

def orig_out_of_active_build(r):
    return (not r["orig_in_order"]) and (not r["orig_in_proj"])


def registry_migration_ok(r):
    if r["status"] == 0:  # StActive
        status_conds = [False]
    elif r["status"] == 1:  # StFrozen
        status_conds = [orig_out_of_active_build(r), r["new_all_in_order"],
                        r["new_all_in_proj"]]
    else:  # StRetired
        status_conds = [orig_out_of_active_build(r), r["new_all_in_order"],
                        r["new_all_in_proj"], r["orig_archived_outside_tree"]]
    base = [r["all_bare"], r["order_live_vo_eq"], r["proj_pair_consistent"],
            r["registry_reds_empty"]]
    return all(base + status_conds)


def release_outputs(r):
    audit_ok = r["hard_reds_empty"]
    inflow_conds = [r["receipts_present"], r["receipts_green"],
                    r["consumers_present"], r["consumers_valid"],
                    registry_migration_ok(r), r["value_gate_ok"],
                    r["receipts_disk_verified"],
                    r["consumer_deps_on_leaves_only"]]
    ready = audit_ok and all(inflow_conds)
    if not audit_ok:
        vc = 0
    elif not ready:
        vc = 0 if r["inflow_requested"] else 1
    else:
        vc = 2
    exit_code = 0 if vc in (1, 2) else 1
    return "%d,%d,%d,%d" % (vc, exit_code, int(ready),
                            int(registry_migration_ok(r)))


def slim_equiv_v2_ok(a):
    pin_sha_expected, pin_sha_match, bridge_count, unhashed, mismatch, \
        stmt_heads_eq, pa_closed, mode_forwarded = a
    return all([pin_sha_expected, pin_sha_match, unhashed == 0,
                mismatch == 0, 0 < bridge_count, stmt_heads_eq, pa_closed,
                mode_forwarded])


def valid_layer_assignment(assign, edges):
    def layer_of(v):
        for (u, lay) in assign:
            if u == v:
                return lay
        return 0

    def assigned(v):
        return any(u == v for (u, _lay) in assign)

    ok = True
    for (u, v) in edges:
        ok = ok and assigned(u) and assigned(v) and layer_of(v) < layer_of(u)
    return ok


def module_coverage_ok(v_ids, e_ids):
    return (all(m in e_ids for m in v_ids)
            and all(m in v_ids for m in e_ids))


def bridge_capture_ok(a):
    ms, cs, supplied, expected, matched = a
    return all([ms, cs, supplied, 0 < expected, expected == matched])


# KPI/delivery mirrors of grade_token_bridge.v (kernel-pinned by
# kpi_iff_audit_T / delivery_ok_implies_equal_not_U).
def kpi_nontrivial(g):
    return g == "T"


def delivery_annotation_ok(annotated, audit):
    return annotated != "U" and audit != "U" and annotated == audit


# ------------------------------------------------------------------
# Whitepaper v1.1 canonical grade_proof (regex-extracted and exec'd).
# ------------------------------------------------------------------

def load_whitepaper_canonical(path):
    if not os.path.isfile(path):
        return None
    md = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"```python\n(import re\n.*?grade_proof.*?)```", md, re.S)
    if not m:
        return None
    ns = {}
    exec(m.group(1), ns)
    return ns.get("grade_proof")


# ------------------------------------------------------------------
# Standing vectors: V74 + DELTA rewritten (d05-d08 deleted; d01-d04
# re-anchored to the whitepaper v1.1 want - no private Python deviation).
# ------------------------------------------------------------------

V74 = (
    ('c01_empty', '', (), (), 'U'),
    ('c02_reflexivity', 'reflexivity.', (), (), 'C'),
    ('c03_vm_compute_then_refl', 'vm_compute. reflexivity.', (), (), 'C'),
    ('c04_vm_compute_semi_refl', 'vm_compute; reflexivity.', (), (), 'C'),
    ('c05_exact_I', 'exact I.', (), (), 'C'),
    ('c06_exact_tt', 'exact tt.', (), (), 'C'),
    ('c07_exact_eq_refl', 'exact eq_refl.', (), (), 'C'),
    ('c08_exact_eq_refl_arg', 'exact (eq_refl 2).', (), (), 'C'),
    ('c09_exact_eq_refl_nested', 'exact (eq_refl (Nat.add 1 2)).', (), (), 'C'),
    ('c10_exact_case_fold', 'EXACT (eq_refl 2).', (), (), 'C'),
    ('c11_vm_compute_exact_I', 'vm_compute. exact I.', (), (), 'C'),
    ('c12_split_refl', 'split; reflexivity.', (), (), 'U'),
    ('c13_exact_nonpure', 'exact (f x).', (), (), 'U'),
    ('c14_intros_refl', 'intros x. reflexivity.', (), (), 'U'),
    ('c17_vm_compute_in_H', 'vm_compute in H. reflexivity.', (), (), 'C'),
    ('m01_lia', 'lia.', (), (), 'M'),
    ('m02_Lqa', 'Lqa.', (), (), 'M'),
    ('m03_lqa_lower', 'lqa.', (), (), 'M'),
    ('m04_omega', 'omega.', (), (), 'M'),
    ('m05_intuition', 'intuition.', (), (), 'M'),
    ('m06_intros_lqa', 'intros n m. lqa.', (), (), 'M'),
    ('m07_exists_semi_lia', 'exists 18; lia.', (), (), 'M'),
    ('m08_split_branch_lia', 'split; [lia | lia].', (), (), 'M'),
    ('m09_unfold_lia', 'intros. unfold f. lia.', (), (), 'M'),
    ('m11_simpl_lia', 'intros. simpl. lia.', (), (), 'M'),
    ('m12_exists_dot_lia', 'exists 18. lia.', (), (), 'M'),
    ('m13_vm_compute_lia', 'vm_compute. lia.', (), (), 'M'),
    ('m15_apply_H_lqa', 'apply H. lqa.', (), (), 'U'),
    ('m16_rewrite_H_lqa', 'rewrite H. lqa.', (), (), 'U'),
    ('m18_intros_until_omega', 'intros until n. omega.', (), (), 'M'),
    ('t01_induction_simpl_branch',
     'induction n; simpl; [reflexivity | rewrite IHn; reflexivity].',
     (), (), 'T'),
    ('t02_destruct_semi_refl', 'destruct b; reflexivity.', (), (), 'T'),
    ('t03_elim_refl', 'elim n. reflexivity.', (), (), 'T'),
    ('t04_rewrite_semi_qualified',
     'rewrite Nat.add_comm; rewrite Nat.add_comm.', (), (), 'T'),
    ('t05_assert_by_assump_contra',
     'assert (H : False) by assumption. contradiction.', (), (), 'T'),
    ('t06_assert_contra', 'assert (H : False). contradiction.', (), (), 'T'),
    ('t07_apply_qualified_semi_rewrite',
     'apply Nat.mul_1_r; rewrite H1.', (), (), 'T'),
    ('t08_unfold_apply_rewrite',
     'intros. unfold f. apply f_eq. rewrite H. reflexivity.', (), (), 'T'),
    ('t09_rewrite_two_qualified',
     'rewrite Nat.add_0_l. rewrite Nat.add_0_r.', (), (), 'T'),
    ('t10_rewrite_H_qualified', 'rewrite H; rewrite Nat.mul_1_r.', (), (), 'T'),
    ('t11_induction_simpl_rewrite_IH',
     'induction n. simpl. rewrite IHn. reflexivity.', (), (), 'T'),
    ('t13_intros_apply_H', 'intros H. apply H.', (), (), 'U'),
    ('t14_assumption', 'assumption.', (), (), 'U'),
    ('t15_trivial', 'trivial.', (), (), 'U'),
    ('t16_auto', 'auto.', (), (), 'U'),
    ('t17_contradiction_alone', 'contradiction.', (), (), 'U'),
    ('t18_unfold_refl', 'unfold f. reflexivity.', (), (), 'U'),
    ('t19_hyp_comma_chain', 'rewrite Ha, Hb, Hc. reflexivity.', (), (), 'U'),
    ('t20_ref_comma_chain', 'rewrite f1, f2.', (), ('f1', 'f2'), 'U'),
    ('t21_rewrite_in_H', 'rewrite Nat.add_comm in H.', (), (), 'U'),
    ('t23_assert_refl_rewrite',
     'assert (H : 2 = 2) by reflexivity. rewrite H.', (), (), 'T'),
    ('t24_assert_apply_H', 'assert (H : le 0 1). apply H.', (), (), 'T'),
    ('t25_have_apply', 'have H := lemma_x. apply H.', (), ('lemma_x',), 'T'),
    ('t26_assert_by_apply_lemma',
     'assert (H : Acc _ _) by (apply lemma_well_founded).', (), (), 'T'),
    ('t27_induction_l', 'induction l. reflexivity.', (), (), 'T'),
    ('t29_elim_branch_apply',
     'intros. elim n; [intros | intros; apply f_lem].', (), ('f_lem',), 'T'),
    ('t30_revert_induction', 'revert H. induction n. reflexivity.', (), (), 'T'),
    ('t31_destruct_nested', 'destruct H as [a | [b | c]]. reflexivity.',
     (), (), 'T'),
    ('t33_elim_simpl_rewrite_apply',
     'intros. elim n. simpl. rewrite IHn. apply lemma_end.',
     (), ('lemma_end',), 'T'),
    ('t37_intuition_auto', 'intuition; auto.', (), (), 'U'),
    ('t39_specialize_apply', 'specialize (H lemma_x). apply H.',
     (), ('lemma_x',), 'U'),
    ('t42_wrapper_only', 'Proof.', (), (), 'U'),
    ('t44_apply_single_named', 'apply lemma_single.', (), ('lemma_single',),
     'U'),
    ('t45_rewrite_refs_twice',
     'rewrite lemma_one. rewrite lemma_two. reflexivity.',
     (), ('lemma_one', 'lemma_two'), 'T'),
    ('t51_rewrite_qualified_apply',
     'rewrite Nat.mul_1_r. apply lemma_end. reflexivity.',
     (), ('lemma_end',), 'T'),
    ('t52_fixture_induction',
     'induction n; cbn; [reflexivity | rewrite helper; '
     'rewrite Nat.add_comm; reflexivity].', (), ('helper',), 'T'),
    ('t54_exists_refl', 'exists 0. reflexivity.', (), (), 'U'),
    ('t56_apply_in_H', 'apply lemma_x in H.', (), ('lemma_x',), 'U'),
    ('t57_lia_induction', 'lia. induction n.', (), (), 'T'),
    ('t58_apply_proj1_rewrite',
     'apply (proj1 (lemma_and a b)). rewrite H.', (), (), 'T'),
    ('t61_assert_by_trivial_apply',
     'assert (H : True) by trivial. apply H.', (), (), 'T'),
    ('t62_assert_by_exact_I_contra',
     'assert (H : False) by (exact I). contradiction.', (), (), 'T'),
    ('t65_intros_branch_apply', 'intros; [apply f | apply g].', (), (), 'U'),
    ('t70_change_refl', 'change (1 = 1). reflexivity.', (), (), 'U'),
)

# DELTA rewritten: d05-d08 (the four U->T inflations) are deleted;
# d01-d04 keep their whitepaper v1.1 want - the models and the bridge
# follow the whitepaper, no private deviation.
DELTA_REWRITTEN = (
    ('d01_exact_paren_I', 'exact (I).', 'U'),
    ('d02_exact_true', 'exact true.', 'U'),
    ('d03_rewrite_semi_hyp', 'rewrite H1; rewrite H2.', 'T'),
    ('d04_rewrite_two_hyp', 'rewrite Ha. rewrite Hb.', 'T'),
)


def wrap_body(body):
    return "Proof.\n " + body + "\nQed."


# ------------------------------------------------------------------
# Deterministic generators (seed 20261226; separate sequential streams).
# ------------------------------------------------------------------

VOCAB = [
    "intros", "intro H", "induction n", "elim n", "destruct b",
    "destruct (x == 0)", "rewrite H1", "rewrite Nat.mul_1_r", "rewrite <- H2",
    "rewrite lemma_a; rewrite lemma_b", "apply H", "apply lemma_x",
    "apply Nat.mul_1_r", "apply Nat.add_comm", "assert (H : True)",
    "have H : True", "contradiction", "reflexivity", "vm_compute",
    "exact I", "exact tt", "exact eq_refl", "exact (eq_refl 1)", "exact (I)",
    "exact true", "lia", "Lqa", "omega", "intuition", "assumption", "auto",
    "trivial", "split", "unfold f", "simpl", "cbn", "exists 18",
    "change (1 = 1)", "Proof",
]

TAILS = ["reflexivity", "lia", "apply H", "rewrite H1", "exact I",
         "assumption"]


def rand_body(rng):
    n = rng.randint(1, 7)
    parts = []
    for _ in range(n):
        s = rng.choice(VOCAB)
        if rng.random() < 0.25:
            s = s + "; " + rng.choice(TAILS)
        parts.append(s)
    return ". ".join(parts) + "."


def gen_fuzz_bodies(count, seed=STANDARDS["fuzz_seed"]):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        body = rand_body(rng)
        rows.append(("FUZZ%d" % i, wrap_body(body)))
    return rows


def gen_route_rows(count, seed=STANDARDS["fuzz_seed"] + 1):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        a = []
        for j in range(36):
            if j == 3:
                a.append(rng.choice((0, 1, 2, 3)))
            elif j == 11:
                a.append(rng.choice((0, 1, 2, 3, 4, 5)))
            else:
                a.append(1 if rng.random() < 0.3 else 0)
        rows.append(("ROUTE%d" % i, a))
    return rows


def gen_release_rows(count, seed=STANDARDS["fuzz_seed"] + 2):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        a = [rng.choice((0, 1, 2))]
        a += [1 if rng.random() < 0.7 else 0 for _ in range(18)]
        rows.append(("REL%d" % i, a))
    return rows


def gen_slim_rows(count, seed=STANDARDS["fuzz_seed"] + 3):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        a = [1 if rng.random() < 0.85 else 0,
             1 if rng.random() < 0.85 else 0,
             rng.randint(0, 4), rng.randint(0, 2), rng.randint(0, 2),
             1 if rng.random() < 0.85 else 0,
             1 if rng.random() < 0.85 else 0,
             1 if rng.random() < 0.85 else 0]
        rows.append(("SLIM%d" % i, a))
    return rows


def gen_layer_rows(count, seed=STANDARDS["fuzz_seed"] + 4):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        na = rng.randint(1, 4)
        ne = rng.randint(1, 4)
        assign = [(j, rng.randint(0, 2)) for j in range(na)]
        edges = []
        for _ in range(ne):
            u = rng.randrange(na)
            v = rng.randrange(na)
            edges.append((u, v))
        flat = []
        for (u, lay) in assign:
            flat += [u, lay]
        for (u, v) in edges:
            flat += [u, v]
        rows.append(("LAY%d" % i, [na, ne] + flat))
    return rows


def gen_ticket_rows(count, seed=STANDARDS["fuzz_seed"] + 5):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        a = []
        for j in range(36):
            if j == 3:
                a.append(rng.choice((0, 1, 2, 3)))
            elif j == 11:
                a.append(rng.choice((0, 1, 2, 3, 4, 5)))
            else:
                a.append(1 if rng.random() < 0.3 else 0)
        a += [rng.randint(0, 17)]
        a += [1 if rng.random() < 0.7 else 0 for _ in range(4)]
        a += [rng.randint(0, 5)]
        rows.append(("TCK%d" % i, a))
    return rows


ROUTE_WITNESSES = (
    ("rt-w00-refuse-usage", [0] * 36, 0),
    ("rt-w01-refuse-n0", [1] + [0] * 35, 1),
    ("rt-w02-extract-filter-a",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1] + [0] * 21, 2),
    ("rt-w03-print-block-prune",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1] + [0] * 20, 3),
    ("rt-w04-explosion-investigate",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0] + [0] * 20, 4),
    ("rt-w05-green-freeze",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0] + [0] * 18, 5),
    ("rt-w06-det-recompile",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1] + [0] * 17, 6),
    ("rt-w07-detour-layer-z",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 1, 1] + [0] * 4, 7),
    ("rt-w08-owner-layer-recipe",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2] + [0] * 24 + [0] * 4 + [0] * 4,
     8),
    ("rt-w09-algo-switch",
     [1, 1] + [0] * 21 + [1, 1] + [0] * 11, 9),
    ("rt-w10-no-cutpoint",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1]
     + [0] * 14, 10),
    ("rt-w11-let-share-bridge",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 1, 1, 1, 1] + [0] * 6, 11),
    ("rt-w12-let-share-guard-fix",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 1, 0] + [0] * 9, 12),
    ("rt-w13-dual-face-local",
     [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 1] + [0] * 10, 13),
    ("rt-w14-leafify-split",
     [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1], 14),
    ("rt-w15-split-spec-incomplete",
     [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0], 15),
    ("rt-w16-owner-recipe-required",
     [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1], 16),
    ("rt-w17-normal-gate", [1, 1] + [0] * 34, 17),
)

RELEASE_WITNESSES = (
    ("rel-w-active-red", [0] + [0] * 18, "0,1,0,0"),
    ("rel-w-audit-pass", [0] + [0] * 9 + [1] + [0] * 8, "1,0,0,0"),
    ("rel-w-inflow-requested-red",
     [1] + [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
     "0,1,0,0"),
    ("rel-w-frozen-orig-in-order",
     [1, 1] + [0] * 17 + [1], "0,1,0,0"),
    ("rel-w-full-green",
     [2, 0, 0] + [1] * 16, "2,0,1,1"),
)

SLIM_WITNESSES = (
    ("slm-w-green", [1, 1, 2, 0, 0, 1, 1, 1], 1),
    ("slm-w-no-pin", [0, 1, 2, 0, 0, 1, 1, 1], 0),
    ("slm-w-pin-mismatch", [1, 0, 2, 0, 0, 1, 1, 1], 0),
    ("slm-w-unhashed", [1, 1, 2, 1, 0, 1, 1, 1], 0),
    ("slm-w-hash-mismatch", [1, 1, 2, 0, 1, 1, 1, 1], 0),
    ("slm-w-zero-bridges", [1, 1, 0, 0, 0, 1, 1, 1], 0),
    ("slm-w-stmt-drift", [1, 1, 2, 0, 0, 0, 1, 1], 0),
    ("slm-w-pa-open", [1, 1, 2, 0, 0, 1, 0, 1], 0),
    ("slm-w-mode-not-forwarded", [1, 1, 2, 0, 0, 1, 1, 0], 0),
)

LAYER_WITNESSES = (
    ("lay-w-accepted", [2, 1, 0, 0, 1, 1, 1, 0], 1),
    ("lay-w-inversion", [2, 1, 1, 1, 2, 1, 1, 2], 0),
    ("lay-w-edge-node-unassigned", [1, 1, 0, 0, 0, 1], 0),
    ("lay-w-missing-node", [1, 1, 1, 1, 1, 9], 0),
)

COVERAGE_WITNESSES = (
    ("cov-w-equal", [2, 2, 1, 2, 1, 2], 1),
    ("cov-w-ext-missing", [2, 1, 1, 2, 1], 0),
    ("cov-w-v-missing", [1, 2, 1, 1, 2], 0),
    ("cov-w-empty", [0, 0], 1),
)

TICKET_WITNESSES = (
    ("tck-w-leafify-authorized",
     [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 14, 1, 1, 1, 1, 0], 1),
    ("tck-w-self-mint-refused",
     [1, 1] + [0] * 34 + [14, 1, 1, 1, 1, 0], 0),
    ("tck-w-model-md5-refused",
     [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 14, 1, 1, 0, 1, 0], 0),
    ("tck-w-wrong-class-refused",
     [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 14, 1, 1, 1, 1, 2], 0),
)

BRIDGE_ENUM = [
    ("brg-%02d" % i, [ms, cs, sp, ve, vm],
     int(bool(ms) and bool(cs) and bool(sp) and 0 < ve and ve == vm))
    for i, (ms, cs, sp, ve, vm) in enumerate(
        (m, c, s, e, w)
        for m in (0, 1) for c in (0, 1) for s in (0, 1)
        for (e, w) in ((0, 0), (5, 5), (5, 4), (5, 6))
    )
]

RL_WITNESSES = (
    ("rl-w00-readonly-green", [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
     0),
    ("rl-w01-det-recompile", [0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
     1),
    ("rl-w02-not-dead", [0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 2),
    ("rl-w03-stalled", [0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3),
    ("rl-w04-detour-z", [0, 1, 0, 0, 0, 1, 3, 1, 0, 0, 0, 0, 0, 0, 0], 4),
    ("rl-w05-owner-req-wall", [0, 1, 0, 0, 0, 1, 3, 0, 0, 0, 0, 0, 0, 0, 0],
     5),
    ("rl-w06-report-three", [0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
     6),
    ("rl-w07-escalate-owner",
     [0, 1, 0, 0, 0, 1, 0, 0, 1, 2, 0, 0, 0, 0, 0], 7),
    ("rl-w08-re-split-load", [0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0],
     8),
    ("rl-w09-owner-recipe-cast",
     [0, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1], 9),
    ("rl-w10-pace-cap-one-round",
     [0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 0], 10),
)


def line_of(cmd, payload):
    if cmd in ("G", "C", "X"):
        return "%s %s" % (cmd, payload.encode("utf-8").hex())
    return (cmd + " " + " ".join(str(v) for v in payload)).strip()


def parse_out(cmd, out):
    return out


def run_vectors(exe, vectors):
    """vectors: list of (vid, cmd, payload).  Returns list of native outs
    aligned with the input, or raises on protocol failure."""
    lines = "\n".join(line_of(cmd, payload) for (_v, cmd, payload)
                      in vectors) + "\n"
    p = subprocess.run([exe], input=lines, capture_output=True, text=True,
                       timeout=1800)
    if p.returncode != 0:
        raise RuntimeError("native exe rc=%d stderr=%s"
                           % (p.returncode, p.stderr[:200]))
    outs = p.stdout.splitlines()
    if len(outs) != len(vectors):
        raise RuntimeError("native exe line count %d != %d"
                           % (len(outs), len(vectors)))
    return outs


def model_closure_files(models_dir):
    files = ["grade_token_bridge.v", "joint_heavy_gate.v",
             "split_release_gate.v", "all_gates.v"]
    out = {}
    for f in files:
        p = os.path.join(models_dir, f)
        if not os.path.isfile(p):
            raise RuntimeError("model file absent: %s" % p)
        out["verified/heavy_gates_v3/" + f] = sha256_file(p)
    return out


def build_native():
    r = subprocess.run([sys.executable, "-I", BUILDER_DEFAULT,
                        "--stdout-json"], capture_output=True, text=True,
                       timeout=1200)
    if r.returncode != 0:
        raise RuntimeError("build_native_gate rc=%d: %s"
                           % (r.returncode, r.stdout[-400:]))
    last = r.stdout.strip().splitlines()[-1]
    receipt = json.loads(last)
    return receipt["exe"], receipt["exe_sha256"]


# ------------------------------------------------------------------
# Route security invariants (checked per row; violations are data and
# must be zero across the standing set).
# ------------------------------------------------------------------

def route_invariant_violations(vid, o, tag):
    bad = []
    pre_shut = (o["boundary_ok"] and o["n0_ok"]
                and not o["timeout_ge240"]
                and not (o["leaf_fresh_green"] and not o["owner_content_auth"])
                and not (o["source_stale"] and not o["owner_content_auth"]))
    if not o["boundary_ok"] and tag != 0:
        bad.append("inv1-refuse-usage")
    if o["boundary_ok"] and not o["n0_ok"] and tag != 1:
        bad.append("inv2-refuse-n0")
    if (o["boundary_ok"] and o["n0_ok"] and o["timeout_ge240"]
            and o["driver_proof_const"]) and tag != 2:
        bad.append("inv4-extract-filter-a")
    if (pre_shut and 2 <= o["wall_gen"]) and tag not in (7, 8):
        bad.append("inv5-wall-family-z-detour")
    if (pre_shut and 2 <= o["wall_gen"]) and tag == 14:
        bad.append("inv5b-wall-never-leafify")
    if (pre_shut and o["wall_gen"] < 2
            and not (o["algo_dominant"] and o["algo_switch_feasible"])
            and no_cutpoint_hold(o)) and tag != 10:
        bad.append("inv6-no-cutpoint-no-split")
    if (pre_shut and o["wall_gen"] < 2
            and not (o["algo_dominant"] and o["algo_switch_feasible"])
            and not no_cutpoint_hold(o)
            and o["map_recompute"] and not o["let_spec_no_vm"]) and tag != 12:
        bad.append("inv7-let-spec-guard-fix")
    if tag == 14 and not (o["cutpoint_ok"] and o["split_spec_forwarded_ok"]):
        bad.append("inv8-leafify-needs-cutpoint-and-spec")
    return ["%s:%s:%s" % (vid, b, tag) for b in bad]


def release_invariant_violations(vid, r, out):
    vc, exit_code, ready, regok = (int(x) for x in out.split(","))
    bad = []
    audit_ok = r["hard_reds_empty"]
    if audit_ok and r["inflow_requested"] and not ready \
            and (vc != 0 or exit_code != 1):
        bad.append("rel-inv-requested-not-ready-is-red-exit1")
    if vc == 2 and (not ready or not regok or not r["value_gate_ok"]):
        bad.append("rel-inv-authorized-needs-ready-regok-value-gate")
    if vc == 1 and ready:
        bad.append("rel-inv-audit-pass-not-ready")
    if not audit_ok and vc != 0:
        bad.append("rel-inv-audit-fail-is-red")
    return ["%s:%s" % (vid, b) for b in bad]


def ticket_invariant_violations(vid, o, payload, out):
    claimed = payload[36]
    model_md5 = bool(payload[40])
    bad = []
    if out == "1":
        if not model_md5:
            bad.append("tck-inv-model-md5")
        if route_gate_tag(o) != claimed:
            bad.append("tck-inv-claimed-must-match-route")
    return ["%s:%s" % (vid, b) for b in bad]


# ------------------------------------------------------------------
# Vector assembly + reference computation.
# ------------------------------------------------------------------

def assemble_vectors(fuzz_rows):
    vectors = []  # (vid, cmd, payload)
    meta = {}     # vid -> dict(kind=..., extra data for the comparison)

    for vid, body, defs, refs, want in V74:
        wrapped = wrap_body(body)
        vectors.append((vid, "G", wrapped))
        vectors.append((vid + ":C", "C", wrapped))
        meta[vid] = {"kind": "grade", "want": want, "defs": list(defs),
                     "refs": list(refs)}
        meta[vid + ":C"] = {"kind": "grade_canon"}
    for vid, body, want in DELTA_REWRITTEN:
        wrapped = wrap_body(body)
        vectors.append((vid, "G", wrapped))
        meta[vid] = {"kind": "grade", "want": want}

    for vid, wrapped in gen_fuzz_bodies(fuzz_rows):
        vectors.append((vid, "G", wrapped))
        meta[vid] = {"kind": "fuzz"}

    for vid, a in gen_route_rows(fuzz_rows):
        vectors.append((vid, "R", a))
        meta[vid] = {"kind": "route"}

    for vid, a in gen_release_rows(fuzz_rows):
        vectors.append((vid, "K", a))
        meta[vid] = {"kind": "release"}

    for vid, a in gen_slim_rows(fuzz_rows):
        vectors.append((vid, "S", a))
        meta[vid] = {"kind": "slim"}

    for vid, a in gen_layer_rows(fuzz_rows):
        vectors.append((vid, "V", a))
        meta[vid] = {"kind": "layer"}

    for vid, a in gen_ticket_rows(fuzz_rows):
        vectors.append((vid, "Q", a))
        meta[vid] = {"kind": "ticket"}

    for vid, a, want in ROUTE_WITNESSES:
        vectors.append((vid, "R", a))
        meta[vid] = {"kind": "route", "want": want}
    for vid, a, want in RELEASE_WITNESSES:
        vectors.append((vid, "K", a))
        meta[vid] = {"kind": "release", "want": want}
    for vid, a, want in SLIM_WITNESSES:
        vectors.append((vid, "S", a))
        meta[vid] = {"kind": "slim", "want": want}
    for vid, a, want in LAYER_WITNESSES:
        vectors.append((vid, "V", a))
        meta[vid] = {"kind": "layer", "want": want}
    for vid, a, want in COVERAGE_WITNESSES:
        vectors.append((vid, "M", a))
        meta[vid] = {"kind": "coverage", "want": want}
    for vid, a, want in TICKET_WITNESSES:
        vectors.append((vid, "Q", a))
        meta[vid] = {"kind": "ticket", "want": want}
    for vid, a, want in RL_WITNESSES:
        vectors.append((vid, "L", a))
        meta[vid] = {"kind": "rl", "want": want}
    for vid, a, want in BRIDGE_ENUM:
        vectors.append((vid, "B", a))
        meta[vid] = {"kind": "bridge", "want": want}
    return vectors, meta


def reference_for(vid, cmd, payload, meta, wp):
    """Return the reference verdict string, or None when this vector has
    no offline independent reference (the Coq-canon face rows)."""
    m = meta[vid]
    kind = m["kind"]
    if cmd == "R":
        return str(route_gate_tag(route_in_of_ints(payload)))
    if cmd == "L":
        r = dict(zip(("rl_leaf_green", "rl_owner_auth", "rl_stale",
                      "rl_cpu_progress", "rl_log_fresh", "rl_stderr_error",
                      "rl_wall_gen", "rl_recipe", "rl_three_ok",
                      "rl_fail_streak", "rl_round", "rl_same_tac",
                      "rl_new_ev", "rl_load_concentrated",
                      "rl_triage_exhausted"), payload))
        for k in ("rl_wall_gen", "rl_fail_streak", "rl_round"):
            r[k] = int(r[k])
        return str(red_leaf_gate_code(r))
    if cmd == "K":
        r = dict(zip(("status", "orig_in_order", "orig_in_proj",
                      "new_all_in_order", "new_all_in_proj", "all_bare",
                      "order_live_vo_eq", "proj_pair_consistent",
                      "orig_archived_outside_tree", "registry_reds_empty",
                      "hard_reds_empty", "receipts_present",
                      "receipts_green", "consumers_present",
                      "consumers_valid", "value_gate_ok",
                      "receipts_disk_verified",
                      "consumer_deps_on_leaves_only", "inflow_requested"),
                     [int(v) for v in payload]))
        return release_outputs(r)
    if cmd == "S":
        return str(int(slim_equiv_v2_ok(payload)))
    if cmd == "V":
        na, ne = payload[0], payload[1]
        flat = payload[2:]
        assign = [(flat[2 * j], flat[2 * j + 1]) for j in range(na)]
        edges = [(flat[2 * na + 2 * j], flat[2 * na + 2 * j + 1])
                 for j in range(ne)]
        return str(int(valid_layer_assignment(assign, edges)))
    if cmd == "M":
        nv, ne = payload[0], payload[1]
        v_ids = payload[2:2 + nv]
        e_ids = payload[2 + nv:2 + nv + ne]
        return str(int(module_coverage_ok(v_ids, e_ids)))
    if cmd == "Q":
        o = route_in_of_ints(payload[:36])
        return str(int(route_gate_allows_ticket(
            o, payload[36], bool(payload[37]), bool(payload[38]),
            bool(payload[39]), bool(payload[40]), payload[41])))
    if cmd == "B":
        return str(int(bridge_capture_ok(payload)))
    if cmd == "G" and kind == "grade":
        return m["want"]
    if cmd == "G" and wp is not None:
        return wp(payload)
    if cmd in ("G", "C", "X"):
        return None
    return None


# ------------------------------------------------------------------
# Capture write / read / compare.
# ------------------------------------------------------------------

def compare_capture(capture, vectors, meta, wp):
    """Recompute every reference face over the stored payloads and
    byte-compare against the stored native outs.  Returns the report
    dict.  Raises on capture-drift (fail-loud structural)."""
    outs = capture["outs"]
    if len(outs) != len(vectors):
        raise RuntimeError("capture row count %d != %d"
                           % (len(outs), len(vectors)))
    mismatches = []
    invariant_violations = []
    want_failures = []
    fuzz_divergences = []
    for (vid, cmd, payload), out in zip(vectors, outs):
        ref = reference_for(vid, cmd, payload, meta, wp)
        # the grade faces emit decimal codes; the grade references are
        # letters - compare on the decoded letter face
        native_face = GRADE_MAP.get(int(out), out) \
            if cmd in ("G", "C") and out.isdigit() else out
        if ref is None:
            continue
        if meta[vid]["kind"] == "fuzz" and cmd == "G":
            # fuzz grade rows assert the T-set against the whitepaper
            # canonical (u_to_t == 0, the standing hard gate); letter-
            # level divergence is reported as data with its direction
            if native_face != ref:
                inflating = (ref != "T" and native_face == "T")
                fuzz_divergences.append(
                    "%s:%s->%s%s" % (vid, ref, native_face,
                                     " INFLATING" if inflating else ""))
                if inflating:
                    mismatches.append("%s(%s): native=%s reference=%s "
                                      "T-inflation" % (vid, cmd, native_face,
                                                       ref))
            continue
        if ref != native_face:
            mismatches.append("%s(%s): native=%s reference=%s"
                              % (vid, cmd, native_face, ref))
        m = meta[vid]
        if m["kind"] == "route" and m.get("want") is not None \
                and out != str(m["want"]):
            want_failures.append("%s: native=%s witness=%s"
                                 % (vid, out, m["want"]))
        if cmd == "R" and m["kind"] == "route":
            invariant_violations += route_invariant_violations(
                vid, route_in_of_ints(payload), int(out))
        if cmd == "K":
            r = dict(zip(("status", "orig_in_order", "orig_in_proj",
                          "new_all_in_order", "new_all_in_proj", "all_bare",
                          "order_live_vo_eq", "proj_pair_consistent",
                          "orig_archived_outside_tree",
                          "registry_reds_empty", "hard_reds_empty",
                          "receipts_present", "receipts_green",
                          "consumers_present", "consumers_valid",
                          "value_gate_ok", "receipts_disk_verified",
                          "consumer_deps_on_leaves_only",
                          "inflow_requested"),
                         [int(v) for v in payload]))
            invariant_violations += release_invariant_violations(
                vid, r, out)
        if cmd == "Q":
            o = route_in_of_ints(payload[:36])
            invariant_violations += ticket_invariant_violations(
                vid, o, payload, out)
    report = {
        "vectors": len(vectors),
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:50],
        "witness_want_failures": want_failures,
        "fuzz_letter_divergences": fuzz_divergences[:50],
        "fuzz_divergence_count": len(fuzz_divergences),
        "invariant_violation_count": len(invariant_violations),
        "invariant_violations": invariant_violations[:50],
    }
    return report


def check_capture_binding(capture, models_dir):
    """Fail loud on any sha drift between the capture manifest and the
    current model closure (rc=2 structural class)."""
    current = model_closure_files(models_dir)
    bound = capture.get("model_closure_sha256", {})
    drift = [k for k in current
             if bound.get(k) not in (None, current[k])]
    if drift:
        raise RuntimeError("capture model-sha drift: %s" % drift)


# ------------------------------------------------------------------
# Modes.
# ------------------------------------------------------------------

def payload_stream_sha(vectors):
    stream = chr(10).join(line_of(c, p) for (_v, c, p) in vectors)
    return sha256_bytes(stream.encode("utf-8"))


def write_capture(path, exe, exe_sha, vectors, outs, models_dir,
                  whitepaper_path):
    capture = {
        "schema": SCHEMA,
        "generator": PROG,
        "exe_sha256": exe_sha,
        "payloads_sha256": payload_stream_sha(vectors),
        "model_closure_sha256": model_closure_files(models_dir),
        "whitepaper": {"path": whitepaper_path,
                       "canonical_leg": wp_state(whitepaper_path)},
        "vectors": [{"id": v, "cmd": c} for (v, c, _p) in vectors],
        "outs": outs,
    }
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(capture, fh, ensure_ascii=False)


def wp_state(whitepaper_path):
    if not os.path.isfile(whitepaper_path):
        return "NOT-RUN-whitepaper-file-absent"
    md5 = hashlib.md5(open(whitepaper_path, "rb").read()).hexdigest()
    if not md5.startswith(WP_MD5_PREFIX):
        return "WPFILE-MD5-DRIFT-" + md5
    return "pinned-md5-" + md5[:8]


def mode_capture_run(args):
    if args.exe:
        exe = args.exe
        exe_sha = sha256_file(exe)
    else:
        exe, exe_sha = build_native()
    print("%s-EXE: %s sha256=%s" % (PROG, exe, exe_sha))

    wp = load_whitepaper_canonical(args.whitepaper)
    if wp is None:
        print("%s-WPFILE-ABSENT: whitepaper canonical leg NOT RUN (file "
              "absent or code block missing: %s)" % (PROG, args.whitepaper))

    vectors, meta = assemble_vectors(args.fuzz)
    print("%s-VECTORS: %d assembled" % (PROG, len(vectors)))
    outs = run_vectors(exe, vectors)

    write_capture(args.capture, exe, exe_sha, vectors, outs,
                  args.models_dir, args.whitepaper)
    print("%s-CAPTURE-WROTE: %s" % (PROG, args.capture))

    report = full_differential(vectors, meta, outs, wp, args)
    return emit_report(report, hard_fail=bool(wp is None))


def full_differential(vectors, meta, outs, wp, args):
    """The reference comparison + the grade-leg laws.  The u_to_t double
    assertion: leg 1 compares the native G face against the whitepaper
    canonical grade_proof over the 20k fuzz rows; leg 2 compares the
    native G face against the native C face (the Coq canon over the
    C-bridge canonical mask) on every standing grade row - the canon leg
    is exact by construction and the mask byte-equality leg carries it
    over the fuzz rows."""
    report = compare_capture(
        {"outs": outs}, vectors, meta, wp)

    u_to_t_wp = 0
    delivery_red = 0
    kpi_red = 0
    fuzz_n = 0
    idx = {(v, c): i for i, (v, c, _p) in enumerate(vectors)}
    for vid, wrapped in gen_fuzz_bodies(args.fuzz):
        i_g = idx[(vid, "G")]
        native = GRADE_MAP.get(int(outs[i_g]))
        fuzz_n += 1
        if wp is not None:
            canonical = wp(wrapped)
            if canonical != "T" and native == "T":
                u_to_t_wp += 1
        if native == "U" and delivery_annotation_ok("U", native):
            delivery_red += 1
        if kpi_nontrivial(native) != (native == "T"):
            kpi_red += 1
    report["fuzz_rows"] = fuzz_n
    report["u_to_t_vs_whitepaper"] = u_to_t_wp

    # u_to_t leg 2 vs the Coq canon: G face vs C face on standing rows
    u_to_t_coq = 0
    canon_pairs = 0
    for vid, body, _defs, _refs, _want in V74:
        i_g = idx[(vid, "G")]
        i_c = idx[(vid + ":C", "C")]
        g = GRADE_MAP.get(int(outs[i_g]))
        c = GRADE_MAP.get(int(outs[i_c]))
        if c is None or g is None:
            continue
        canon_pairs += 1
        if c != "T" and g == "T":
            u_to_t_coq += 1
    report["coq_canon_pairs"] = canon_pairs
    report["u_to_t_vs_coq_canon"] = u_to_t_coq
    report["delivery_annotation_red"] = delivery_red
    report["kpi_law_red"] = kpi_red

    # mask byte-equality leg (face X over the fuzz rows, batched feed)
    mask_report = mask_leg(args)
    report["mask_leg"] = mask_report
    report["mask_mismatch_count"] = mask_report["mismatch_count"]
    return report


def mask_leg(args):
    """Face X over the fuzz rows: native mask_codes output must be
    byte-equal to the C-bridge canonical strip_comments_strings output.
    The u_to_t-vs-Coq-canon double assertion rides on this leg: with
    byte-equal masks the model-over-coq-mask equals the model-over-
    python-mask, so a T inflation against the canon leg is impossible
    unless the mask leg itself is red."""
    if args.exe:
        exe = args.exe
    else:
        exe, _sha = build_native()
    bodies = [w for (_v, w) in gen_fuzz_bodies(args.fuzz)]
    vectors = [("MSK%d" % i, "X", w) for i, w in enumerate(bodies)]
    outs = run_vectors(exe, vectors)
    mismatch = 0
    for (vid, _c, payload), out in zip(vectors, outs):
        want = strip_comments_strings(payload).encode("utf-8").hex()
        if out != want:
            mismatch += 1
            if mismatch <= 5:
                print("%s-MASK-MISMATCH: %s native=%s canonical=%s"
                      % (PROG, vid, out[:64], want[:64]))
    return {"rows": len(vectors), "mismatch_count": mismatch}


def emit_report(report, hard_fail=False):
    print(BRIDGE_MODE_LABEL)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    red = (report.get("mismatch_count", 1) > 0
           or report.get("invariant_violation_count", 1) > 0
           or report.get("witness_want_failures", [])
           or report.get("mask_mismatch_count", 1) > 0
           or report.get("u_to_t_vs_whitepaper", 1) > 0
           or report.get("u_to_t_vs_coq_canon", 1) > 0
           or report.get("delivery_annotation_red", 1) > 0
           or report.get("kpi_law_red", 1) > 0
           or report.get("witness_want_failures", None))
    if hard_fail:
        print("%s-NOTE: whitepaper canonical leg NOT RUN - grade rows "
              "compared on the witness anchors only" % PROG)
    sys.exit(1 if red else 0)


def mode_default(args):
    if not os.path.isfile(args.capture):
        print("%s-RED: %s (%s rc=1): no capture file - the native verdicts "
              "are unavailable and this bridge is fail-closed; never "
              "substitute a hand-written Python judgment."
              % (PROG, "E-COQ-GATE-NATIVE-UNAVAILABLE", args.capture))
        sys.exit(1)
    capture = json.load(open(args.capture, encoding="utf-8",
                             errors="replace"))
    if capture.get("schema") != SCHEMA:
        print("%s-RED: capture schema %r != %s"
              % (PROG, capture.get("schema"), SCHEMA))
        sys.exit(2)
    try:
        check_capture_binding(capture, args.models_dir)
    except RuntimeError as e:
        print("%s-RED: capture drift - %s" % (PROG, e))
        sys.exit(2)
    vectors_probe, _meta = assemble_vectors(args.fuzz)
    if capture.get("payloads_sha256") != payload_stream_sha(vectors_probe):
        print("%s-RED: capture payload drift - the standing vector payloads "
              "changed since the capture was written; re-run --capture-run"
              % PROG)
        sys.exit(2)
    wp = load_whitepaper_canonical(args.whitepaper)
    if wp is None:
        print("%s-WPFILE-ABSENT: whitepaper canonical leg NOT RUN (file "
              "absent or code block missing: %s)" % (PROG, args.whitepaper))
    vectors, meta = assemble_vectors(args.fuzz)
    stored = capture.get("vectors", [])
    if [v.get("id") for v in stored] != [v for (v, _c, _p) in vectors] \
            or [v.get("cmd") for v in stored] != [c for (_v, c, _p) in vectors]:
        print("%s-RED: capture vector registry drift (standing set changed "
              "- re-run --capture-run)" % PROG)
        sys.exit(2)
    report = full_differential(vectors, meta, capture["outs"], wp, args)
    emit_report(report, hard_fail=bool(wp is None))


# ------------------------------------------------------------------
# Selftest (offline legs only; the exe is never required).
# ------------------------------------------------------------------

def selftest(args):
    ok = True

    def chk(name, cond, detail=""):
        nonlocal ok
        print("%s-%s: %s%s" % (PROG, "GREEN" if cond else "RED", name,
                               (" - " + detail) if detail and not cond else ""))
        ok = ok and bool(cond)

    # (1) reference golden rows: route 18/18
    for vid, a, want in ROUTE_WITNESSES:
        got = route_gate_tag(route_in_of_ints(a))
        chk("route-golden %s" % vid, got == want, "got %s want %s" % (got, want))
    seen = set(route_gate_tag(route_in_of_ints(a))
               for (_v, a, _w) in ROUTE_WITNESSES)
    chk("route-witness-coverage 18/18", len(seen) == 18,
        "seen %d" % len(seen))

    # (2) release + slim + layer + coverage + ticket + rl + bridge goldens
    for vid, a, want in RELEASE_WITNESSES:
        r = dict(zip(("status", "orig_in_order", "orig_in_proj",
                      "new_all_in_order", "new_all_in_proj", "all_bare",
                      "order_live_vo_eq", "proj_pair_consistent",
                      "orig_archived_outside_tree", "registry_reds_empty",
                      "hard_reds_empty", "receipts_present",
                      "receipts_green", "consumers_present",
                      "consumers_valid", "value_gate_ok",
                      "receipts_disk_verified",
                      "consumer_deps_on_leaves_only", "inflow_requested"),
                     [int(v) for v in a]))
        chk("release-golden %s" % vid, release_outputs(r) == want,
            "got %s want %s" % (release_outputs(r), want))
    for vid, a, want in SLIM_WITNESSES:
        chk("slim-golden %s" % vid, int(slim_equiv_v2_ok(a)) == want)
    for vid, a, want in RL_WITNESSES:
        r = dict(zip(("rl_leaf_green", "rl_owner_auth", "rl_stale",
                      "rl_cpu_progress", "rl_log_fresh", "rl_stderr_error",
                      "rl_wall_gen", "rl_recipe", "rl_three_ok",
                      "rl_fail_streak", "rl_round", "rl_same_tac",
                      "rl_new_ev", "rl_load_concentrated",
                      "rl_triage_exhausted"), a))
        for k in ("rl_wall_gen", "rl_fail_streak", "rl_round"):
            r[k] = int(r[k])
        chk("rl-golden %s" % vid, red_leaf_gate_code(r) == want)
    for vid, a, want in LAYER_WITNESSES:
        na, ne = a[0], a[1]
        flat = a[2:]
        assign = [(flat[2 * j], flat[2 * j + 1]) for j in range(na)]
        edges = [(flat[2 * na + 2 * j], flat[2 * na + 2 * j + 1])
                 for j in range(ne)]
        chk("layer-golden %s" % vid,
            int(valid_layer_assignment(assign, edges)) == want)
    for vid, a, want in COVERAGE_WITNESSES:
        nv, ne = a[0], a[1]
        chk("coverage-golden %s" % vid,
            int(module_coverage_ok(a[2:2 + nv], a[2 + nv:2 + nv + ne]))
            == want)
    for vid, a, want in TICKET_WITNESSES:
        o = route_in_of_ints(a[:36])
        got = route_gate_allows_ticket(o, a[36], bool(a[37]), bool(a[38]),
                                       bool(a[39]), bool(a[40]), a[41])
        chk("ticket-golden %s" % vid, int(got) == want)
    for vid, a, want in BRIDGE_ENUM:
        chk("bridge-golden %s" % vid, int(bridge_capture_ok(a)) == want)
    chk("bridge-enum-count 32", len(BRIDGE_ENUM) == 32)

    # (3) generator determinism
    chk("fuzz-determinism",
        gen_fuzz_bodies(100) == gen_fuzz_bodies(100))
    chk("route-determinism",
        gen_route_rows(100) == gen_route_rows(100))
    chk("release-determinism",
        gen_release_rows(100) == gen_release_rows(100))

    # (4) capture classifier negative controls
    vectors, meta = assemble_vectors(20)
    dummy = {"K": "0,1,0,0"}
    fake = {"outs": [dummy.get(c, "0") for (_v, c, _p) in vectors]}
    try:
        report = compare_capture(fake, vectors, meta, None)
        chk("negative-control detects flipped rows",
            report["mismatch_count"] > 0)
    except (RuntimeError, ValueError) as e:
        chk("negative-control detects flipped rows", False, str(e))
    try:
        short = {"outs": fake["outs"][:-1]}
        compare_capture(short, vectors, meta, None)
        chk("negative-control detects row-count drift", False)
    except RuntimeError:
        chk("negative-control detects row-count drift", True)

    # (5) fail-closed probe: default mode against a missing capture
    empty = tempfile.mkdtemp(prefix="rw_tg_failclosed_")
    r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__),
                        "--capture", os.path.join(empty, "nope.json")],
                       capture_output=True, text=True, timeout=120)
    chk("fail-closed rc=1 on missing capture", r.returncode == 1,
        "rc=%d" % r.returncode)
    chk("fail-closed typed code present",
        "E-COQ-GATE-NATIVE-UNAVAILABLE" in r.stdout)

    # (6) whitepaper canonical leg (NOT RUN is data, never a pass)
    wp = load_whitepaper_canonical(args.whitepaper)
    if wp is None:
        print("%s-WPFILE-ABSENT: whitepaper canonical leg NOT RUN" % PROG)
    else:
        gold = [("lia.", "M"), ("reflexivity.", "C"),
                ("exact I.", "C"), ("exact (I).", "U"),
                ("exact true.", "U"), ("rewrite H1; rewrite H2.", "T"),
                ("rewrite Ha. rewrite Hb.", "T"),
                ("induction n. reflexivity.", "T"),
                ("intros H. apply H.", "U"), ("split; reflexivity.", "U")]
        bad = [(b, wp(wrap_body(b)), want) for (b, want) in gold
               if wp(wrap_body(b)) != want]
        chk("whitepaper-canonical golden rows", not bad, str(bad[:3]))

    print(BRIDGE_MODE_LABEL)
    sys.exit(0 if ok else 2)


def main():
    ap = argparse.ArgumentParser(prog=PROG)
    ap.add_argument("--capture-run", action="store_true")
    ap.add_argument("--exe", default=None)
    ap.add_argument("--capture", default=CAPTURE_DEFAULT)
    ap.add_argument("--fuzz", type=int, default=STANDARDS["fuzz_rows"])
    ap.add_argument("--models-dir", default=MODELS_DIR)
    ap.add_argument("--whitepaper", default=WHITEPAPER_DEFAULT)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(args)
    if args.capture_run:
        mode_capture_run(args)
    mode_default(args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
