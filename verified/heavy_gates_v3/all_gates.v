From Stdlib Require Import Extraction.
Require Export joint_heavy_gate.
Require Export split_release_gate.

Extraction Language OCaml.
Extraction "all_gates.ml"
  joint_heavy_gate.route_gate
  joint_heavy_gate.red_leaf_gate
  joint_heavy_gate.step0_gate
  joint_heavy_gate.retry_token_ok
  joint_heavy_gate.cache_prefix_intact
  joint_heavy_gate.universal_claim_ok
  joint_heavy_gate.effective_exponent
  joint_heavy_gate.budget_gate
  split_release_gate.valid_layer_assignment
  split_release_gate.split_conserved_v2
  split_release_gate.slim_equiv_v2_ok
  split_release_gate.registry_migration_ok
  split_release_gate.ready_for_set_inflow
  split_release_gate.release_verdict
  split_release_gate.rel_exit_code
  split_release_gate.filter_program_consts
  split_release_gate.extract_list_cost
  split_release_gate.module_coverage_ok
  split_release_gate.bridge_capture_ok
  split_release_gate.allows_gate_class
  split_release_gate.disposition_tag
  split_release_gate.ticket_allows_gate.
