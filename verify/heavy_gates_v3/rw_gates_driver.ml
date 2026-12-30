(* rw_gates_driver.ml - stdin/stdout line protocol for the native gate
   executable rw_coq_gates.exe (wave TG-WAVE-20261226, package W1-A1).
   One line in, one line out, flush per line.  Command letters:
     C <hex>  grade_masked_codes over the given byte codes (0=C 1=M 2=T 3=U)
     G <hex>  mask-then-grade chain: grade_masked_codes (mask_codes codes)
     X <hex>  mask echo: hex of mask_codes codes (byte-for-byte diff leg)
     R <36i>  route_gate disposition tag (0..17)
     L <15i>  red_leaf_gate repair action code (0..10)
     K <19i>  release verdict "vc,exit,ready,regok"
     S <8i>   slim_equiv_v2_ok bit
     V na ne <2na+2ne ints>  valid_layer_assignment bit
     M nv ne <nv+ne ints>    module_coverage_ok bit
     Q <36i> claimed obs tgt md5 expf class  ticket_allows_gate bit
     B <5i>   bridge_capture_ok bit
   Module G = All_gates carries the joint/split gate faces; module
   G1 = Grade_token_bridge carries the mask/grade faces.  No decision
   logic lives here: every verdict is a direct call into the extracted
   Coq functions. *)

module G = All_gates
module G1 = Grade_token_bridge

let b_of_int n = if n <> 0 then G.True else G.False
let int_of_b x = match x with G.True -> 1 | G.False -> 0

let rec to_nat n = if n <= 0 then G.O else G.S (to_nat (n - 1))
let rec int_of_nat n = match n with G.O -> 0 | G.S k -> 1 + int_of_nat k

let rec to_nat1 n = if n <= 0 then G1.O else G1.S (to_nat1 (n - 1))
let rec int_of_nat1 n = match n with G1.O -> 0 | G1.S k -> 1 + int_of_nat1 k

let rec nat_list_of_ints a start len =
  if len <= 0 then G.Nil
  else G.Cons (to_nat a.(start), nat_list_of_ints a (start + 1) (len - 1))

let rec pair_list_of_ints a start npairs =
  if npairs <= 0 then G.Nil
  else G.Cons (G.Pair (to_nat a.(start), to_nat a.(start + 1)),
               pair_list_of_ints a (start + 2) (npairs - 1))

let prov_of_int n = match n with
  | 0 -> G.PcClean | 1 -> G.PcQueued | 2 -> G.PcEstimated | _ -> G.PcMissing

let disp_of_tag n = match n with
  | 0 -> G.R_RefuseUsage | 1 -> G.R_RefuseN0 | 2 -> G.R_ExtractFilterA
  | 3 -> G.R_PrintBlockPrune | 4 -> G.R_ExplosionInvestigate
  | 5 -> G.R_GreenFreeze | 6 -> G.R_DetRecompileOnly
  | 7 -> G.R_DetourLayerZ | 8 -> G.R_OwnerLayerRecipe
  | 9 -> G.R_AlgoSwitch | 10 -> G.R_NoCutpointNoSplit
  | 11 -> G.R_LetShareBridge | 12 -> G.R_LetShareBridgeGuardFix
  | 13 -> G.R_DualFaceLocal | 14 -> G.R_LeafifySplit
  | 15 -> G.R_SplitSpecIncomplete | 16 -> G.R_OwnerRecipeRequired
  | _ -> G.R_NormalGate

let gate_class_of_tag n = match n with
  | 0 -> G.GC_Leafify | 1 -> G.GC_ExtractFilterA | 2 -> G.GC_PrintPrune
  | 3 -> G.GC_LetShare | 4 -> G.GC_DualFace | _ -> G.GC_VerifyFour

let rl_code d = match d with
  | G.RL_ReadOnlyGreen -> 0 | G.RL_DetRecompileStale -> 1
  | G.RL_NotDeadStillCompiling -> 2 | G.RL_StalledDoubleCheck -> 3
  | G.RL_DetourLayerZ -> 4 | G.RL_OwnerRecipeRequired -> 5
  | G.RL_ReportThreeRequired -> 6 | G.RL_EscalateOwner -> 7
  | G.RL_ReSplitLoad -> 8 | G.RL_OwnerRecipeCast -> 9
  | G.RL_PaceCapOneRound -> 10

let mk_route a off : G.route_in =
  { G.boundary_ok = b_of_int a.(off);
    G.n0_ok = b_of_int a.(off+1);
    G.mono_minutes_over10 = b_of_int a.(off+2);
    G.tp = prov_of_int a.(off+3);
    G.size_cand = b_of_int a.(off+4);
    G.size_conf = b_of_int a.(off+5);
    G.depth_c = b_of_int a.(off+6);
    G.relay_gen3 = b_of_int a.(off+7);
    G.output_overrun = b_of_int a.(off+8);
    G.zombie_c = b_of_int a.(off+9);
    G.session_res_c = b_of_int a.(off+10);
    G.wall_gen = to_nat a.(off+11);
    G.timeout_ge240 = b_of_int a.(off+12);
    G.stderr_zero = b_of_int a.(off+13);
    G.driver_proof_const = b_of_int a.(off+14);
    G.tail_print_block = b_of_int a.(off+15);
    G.leaf_fresh_green = b_of_int a.(off+16);
    G.owner_content_auth = b_of_int a.(off+17);
    G.source_stale = b_of_int a.(off+18);
    G.single_thm = b_of_int a.(off+19);
    G.zero_req_edges = b_of_int a.(off+20);
    G.single_expr_compute = b_of_int a.(off+21);
    G.no_map_inner_recompute = b_of_int a.(off+22);
    G.algo_dominant = b_of_int a.(off+23);
    G.algo_switch_feasible = b_of_int a.(off+24);
    G.five_dim_red = b_of_int a.(off+25);
    G.map_recompute = b_of_int a.(off+26);
    G.let_spec_no_vm = b_of_int a.(off+27);
    G.let_cb_branch_ok = b_of_int a.(off+28);
    G.stmt_heads_preserved = b_of_int a.(off+29);
    G.spec_basis_checked = b_of_int a.(off+30);
    G.deviation_note_en = b_of_int a.(off+31);
    G.open_math_gap = b_of_int a.(off+32);
    G.recipe_complete = b_of_int a.(off+33);
    G.cutpoint_ok = b_of_int a.(off+34);
    G.split_spec_forwarded_ok = b_of_int a.(off+35) }

let grade_code g = match g with
  | G1.GC -> 0 | G1.GM -> 1 | G1.GT -> 2 | G1.GU -> 3

let byte_of_hex h i =
  let hexval c =
    match c with
    | '0' .. '9' -> Char.code c - Char.code '0'
    | 'a' .. 'f' -> Char.code c - Char.code 'a' + 10
    | 'A' .. 'F' -> Char.code c - Char.code 'A' + 10
    | _ -> 0
  in
  hexval h.[i] * 16 + hexval h.[i + 1]

let rec rev1 l acc =
  match l with
  | G1.Nil -> acc
  | G1.Cons (x, xs) -> rev1 xs (G1.Cons (x, acc))

let build_codes h =
  let rec go h i acc =
    if i >= String.length h then rev1 acc G1.Nil
    else go h (i + 2) (G1.Cons (to_nat1 (byte_of_hex h i), acc))
  in
  go h 0 G1.Nil

let codes_to_hex codes =
  let buf = Buffer.create 64 in
  let rec go c =
    match c with
    | G1.Nil -> ()
    | G1.Cons (n, rest) ->
        Buffer.add_string buf (Printf.sprintf "%02x" (int_of_nat1 n));
        go rest
  in
  go codes;
  Buffer.contents buf

let handle_line line =
  let parts = List.filter (fun s -> s <> "") (String.split_on_char ' ' line) in
  let toks = Array.of_list parts in
  let tok i = int_of_string toks.(i) in
  match toks.(0) with
  | "C" ->
      string_of_int (grade_code (G1.grade_masked_codes (build_codes toks.(1))))
  | "G" ->
      string_of_int (grade_code (G1.grade_masked_codes
                                   (G1.mask_codes (build_codes toks.(1)))))
  | "X" ->
      codes_to_hex (G1.mask_codes (build_codes toks.(1)))
  | "R" ->
      let o = mk_route (Array.map int_of_string (Array.sub toks 1 36)) 0 in
      string_of_int (int_of_nat (G.disposition_tag (G.route_gate o)))
  | "L" ->
      let a = Array.map int_of_string (Array.sub toks 1 15) in
      let r : G.rl_in =
        { G.rl_leaf_green = b_of_int a.(0); G.rl_owner_auth = b_of_int a.(1);
          G.rl_stale = b_of_int a.(2); G.rl_cpu_progress = b_of_int a.(3);
          G.rl_log_fresh = b_of_int a.(4); G.rl_stderr_error = b_of_int a.(5);
          G.rl_wall_gen = to_nat a.(6); G.rl_recipe = b_of_int a.(7);
          G.rl_three_ok = b_of_int a.(8); G.rl_fail_streak = to_nat a.(9);
          G.rl_round = to_nat a.(10); G.rl_same_tac = b_of_int a.(11);
          G.rl_new_ev = b_of_int a.(12); G.rl_load_concentrated = b_of_int a.(13);
          G.rl_triage_exhausted = b_of_int a.(14) } in
      string_of_int (rl_code (G.red_leaf_gate r))
  | "K" ->
      let a = Array.map int_of_string (Array.sub toks 1 19) in
      let st = match a.(0) with 0 -> G.StActive | 1 -> G.StFrozen | _ -> G.StRetired in
      let r : G.reg_in =
        { G.status = st; G.orig_in_order = b_of_int a.(1);
          G.orig_in_proj = b_of_int a.(2); G.new_all_in_order = b_of_int a.(3);
          G.new_all_in_proj = b_of_int a.(4); G.all_bare = b_of_int a.(5);
          G.order_live_vo_eq = b_of_int a.(6); G.proj_pair_consistent = b_of_int a.(7);
          G.orig_archived_outside_tree = b_of_int a.(8);
          G.registry_reds_empty = b_of_int a.(9); G.hard_reds_empty = b_of_int a.(10);
          G.receipts_present = b_of_int a.(11); G.receipts_green = b_of_int a.(12);
          G.consumers_present = b_of_int a.(13); G.consumers_valid = b_of_int a.(14);
          G.value_gate_ok = b_of_int a.(15);
          G.receipts_disk_verified = b_of_int a.(16);
          G.consumer_deps_on_leaves_only = b_of_int a.(17);
          G.inflow_requested = b_of_int a.(18) } in
      let rv = G.release_verdict r in
      let vc = match rv with
        | G.RelRed -> 0 | G.RelAuditPassOnly -> 1 | G.RelSetInflowAuthorized -> 2 in
      Printf.sprintf "%d,%d,%d,%d" vc
        (int_of_nat (G.rel_exit_code rv))
        (int_of_b (G.ready_for_set_inflow r))
        (int_of_b (G.registry_migration_ok r))
  | "S" ->
      let a = Array.map int_of_string (Array.sub toks 1 8) in
      let s : G.slim_in =
        { G.pin_sha_expected = b_of_int a.(0); G.pin_sha_match = b_of_int a.(1);
          G.bridge_count = to_nat a.(2); G.unhashed_bridges = to_nat a.(3);
          G.bridge_hash_mismatch = to_nat a.(4); G.stmt_heads_eq = b_of_int a.(5);
          G.bridges_pa_closed = b_of_int a.(6); G.mode_forwarded = b_of_int a.(7) } in
      string_of_int (int_of_b (G.slim_equiv_v2_ok s))
  | "V" ->
      let na = tok 1 and ne = tok 2 in
      let a = Array.map int_of_string (Array.sub toks 3 (2*na + 2*ne)) in
      let assign = pair_list_of_ints a 0 na in
      let edges = pair_list_of_ints a (2*na) ne in
      string_of_int (int_of_b (G.valid_layer_assignment assign edges))
  | "M" ->
      let nv = tok 1 and ne = tok 2 in
      let a = Array.map int_of_string (Array.sub toks 3 (nv + ne)) in
      let v = nat_list_of_ints a 0 nv in
      let e = nat_list_of_ints a nv ne in
      string_of_int (int_of_b (G.module_coverage_ok v e))
  | "Q" ->
      let a = Array.map int_of_string (Array.sub toks 1 36) in
      let o = mk_route a 0 in
      let claimed = disp_of_tag (tok 37) in
      let t : G.ticket_in =
        { G.claimed = claimed;
          G.obs_json_sha_match = b_of_int (tok 38);
          G.target_bytes_sha_match = b_of_int (tok 39);
          G.model_md5_match = b_of_int (tok 40);
          G.explicit_obs_sha_field_consistent = b_of_int (tok 41) } in
      let g = gate_class_of_tag (tok 42) in
      string_of_int (int_of_b (G.ticket_allows_gate o t g))
  | "B" ->
      let ms = b_of_int (tok 1) and cs = b_of_int (tok 2) and sp = b_of_int (tok 3) in
      let ve = tok 4 and vm = tok 5 in
      let b : G.bridge_in =
        { G.b_model_sha_match = ms; G.b_capture_sha_match = cs;
          G.b_capture_supplied = sp; G.b_vectors_expected = to_nat ve;
          G.b_vectors_matched = to_nat vm } in
      string_of_int (int_of_b (G.bridge_capture_ok b))
  | _ -> "ERR"

let () =
  try
    while true do
      let line = read_line () in
      print_string (handle_line line ^ "\n");
      flush stdout
    done
  with End_of_file -> ()
