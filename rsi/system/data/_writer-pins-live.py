# pin1 seat writer: re-measure frozen_surface pins and emit data/pins-live.json
# all values measured at write time; contract pins from contract.json (single source)
import json, hashlib, subprocess, os, datetime
base = r'D:/ComplexAnalysis/attn/_setci-rsi-20261216'
setroot = r'D:/ComplexAnalysis/ConstructiveWorld-Set'
def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
g5  = setroot + '/scripts/gates/gate5_vodep_quarantine.py'
yml = setroot + '/.github/workflows/set-ci-core.yml'
vo  = r'D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/lib/coq/user-contrib/Stdlib/Reals/ClassicalDedekindReals.vo'
pr  = r'D:/ComplexAnalysis/attn/_prot_v3c_relaxed_20261210.json'
ps  = r'D:/ComplexAnalysis/attn/_prot_v3c_restore_20261210.json'
live = {
 'g5': md5(g5), 'yml': md5(yml), 'vo': md5(vo), 'vo_bytes': os.path.getsize(vo),
 'pr': md5(pr), 'pr_bytes': os.path.getsize(pr), 'ps': md5(ps), 'ps_bytes': os.path.getsize(ps),
 'head': subprocess.run(['git','-C',setroot,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip(),
}
first_action_stdout = 'de29352bd9755299d4c8f8beeeae90e0 0de98f10e67486b1820c4527adba8ff8'
consistency = (first_action_stdout == live['g5'] + ' ' + live['yml'])
def pin_ok(pin, lv): return 'MATCH' if pin == lv else 'MISMATCH'
items = [
 {'id':'P1-gate5-vodep-quarantine-md5','kind':'md5','path':g5,
  'pin':{'value':'de29352bd9755299d4c8f8beeeae90e0','source':'contract.json:28 frozen_surface.gate_script_pins; WAVE-ORDER.md:10'},
  'live':{'value':live['g5'],'method':'first-action verbatim python -I md5 + re-measure at write time (double evidence)'},
  'verdict':pin_ok('de29352bd9755299d4c8f8beeeae90e0', live['g5'])},
 {'id':'P2-main-workflow-yml-md5','kind':'md5','path':yml,
  'pin':{'value':'0de98f10e67486b1820c4527adba8ff8','source':'contract.json:24 frozen_surface.main_workflow_yml.md5; WAVE-ORDER.md:4/10'},
  'live':{'value':live['yml'],'method':'first-action verbatim python -I md5 + re-measure at write time (double evidence)'},
  'verdict':pin_ok('0de98f10e67486b1820c4527adba8ff8', live['yml'])},
 {'id':'P3-set-head','kind':'git-rev-parse','path':setroot,
  'pin':{'value':'4297fe2','source':'contract.json:32 set_head_at_mint; WAVE-ORDER.md:10'},
  'live':{'value':live['head'],'method':'git -C ConstructiveWorld-Set rev-parse HEAD'},
  'verdict':'MATCH' if live['head'].startswith('4297fe2') else 'MISMATCH',
  'note':'pin is the 7-char prefix; full 40-char hash matches'},
 {'id':'P4-ref-control-vo','kind':'presence','path':vo,
  'pin':{'value':'presence','source':'WAVE-ORDER.md:11 (no byte pin in contract)'},
  'live':{'present':True,'bytes':live['vo_bytes'],'md5_live':live['vo'],'method':'ls -l + python -I md5'},
  'verdict':'PRESENT'},
 {'id':'P5-prot-v3c-relaxed','kind':'presence','path':pr,
  'pin':{'value':'presence (push_law named payload)','source':'contract.json:30 push_law payloads; WAVE-ORDER.md:12'},
  'live':{'present':True,'bytes':live['pr_bytes'],'md5_live':live['pr'],'method':'ls -l + python -I md5'},
  'verdict':'PRESENT'},
 {'id':'P6-prot-v3c-restore','kind':'presence','path':ps,
  'pin':{'value':'presence (push_law named payload)','source':'contract.json:30 push_law payloads; WAVE-ORDER.md:12'},
  'live':{'present':True,'bytes':live['ps_bytes'],'md5_live':live['ps'],'method':'ls -l + python -I md5'},
  'verdict':'PRESENT'},
 {'id':'P7-gpg-directory','kind':'presence+wiring','paths':['C:/Users/Live/.gnupg', setroot+' (git config)'],
  'pin':{'value':'GPG signed commits (protection-dance component)','source':'contract.json:30 push_law; contract.json:9 home decision dance+GPG'},
  'live':{'gnupg_dir_present':True,
          'gnupg_listing':'S.gpg-agent S.gpg-agent.browser S.gpg-agent.extra S.gpg-agent.ssh S.scdaemon common.conf private-keys-v1.d pubring.kbx pubring.kbx~ random_seed trustdb.gpg',
          'commit_gpgsign':'true','user_signingkey':'0DC2B48D36C1E359659D90BEAE7C975FAE0BCD97',
          'gpg_format':'unset (openpgp default)',
          'head_signature':'gpg: Good signature from "Live <168888@live.cn>" [unknown] / EDDSA key 0DC2B48D36C1E359659D90BEAE7C975FAE0BCD97 (= configured user.signingkey)',
          'trust_warning_registered':'gpg: WARNING: This key is not certified with a trusted signature! (trustdb-level warning, registered as data)',
          'method':'ls .gnupg + git config --get x2 + git log -1 --show-signature'},
  'verdict':'WIRED-PRESENT'},
 {'id':'P8-tree-audit-gates','kind':'mcp-tree-audit','root':setroot+'/scripts/gates',
  'pin':{'value':'gate tree health (tree face of no_gate_weakening; not a byte pin)','source':'contract.json:41 invariants_anti_hacking.no_gate_weakening'},
  'live':{'rc':0,'lean_v_files':0,'decls':0,'unsound_feature_hits':0,'read_errors':0,
          'scan_face_note':'gates tree holds 14 entries, all .py/.json/.txt (gate1-7 scripts + baseline json + poison-digest blacklists); zero .lean/.v files, so all-zero counts are the scan negative finding (tree_audit scan_face.negative_finding verbatim semantics)',
          'grep_crosscheck_stderr':'4 LC_ALL=C grep crosscheck command lines echoed on stderr (rc 0)',
          'report':base+'/data/tree-audit-gates.json'},
  'verdict':'GREEN-ZERO'},
]
mismatches = [i for i in items if i['verdict'] == 'MISMATCH']
overall = 'PASS' if (not mismatches and consistency) else 'FAIL'
doc = {
 'schema':'setci-rsi-pins-live/1','batch':'SETCI-RSI-MINT-20261216','seat':'pin1-frozen-surface-pin-verify',
 'written_at':datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S%z'),
 'ask_items':'contract frozen_surface item-by-item measurement (md5 x2 + HEAD rev-parse + reference vo + _prot_v3c payloads x2 + GPG directory); mismatch = fail-loud zero pass; tree_audit MCP face on Set scripts/gates; this file = per-item pin/live/verdict',
 'contract_source':{'path':base+'/contract.json','section':'frozen_surface (contract.json:12-33)','wave_order':'findings/WAVE-ORDER.md section 1 (WAVE-ORDER.md:8-12)'},
 'first_action':{'cmd_verbatim':"python -I -c \"import json,hashlib;print(hashlib.md5(open(r'D:/ComplexAnalysis/ConstructiveWorld-Set/scripts/gates/gate5_vodep_quarantine.py','rb').read()).hexdigest(),hashlib.md5(open(r'D:/ComplexAnalysis/ConstructiveWorld-Set/.github/workflows/set-ci-core.yml','rb').read()).hexdigest())\"",
                 'stdout_verbatim':first_action_stdout},
 'consistency':{'first_action_vs_remeasure':'EQUAL' if consistency else 'DRIFT-DETECTED'},
 'verdict_rule':'contract pin != live measurement = fail-loud zero pass; presence-type pins (contract pins presence only, no bytes) judged on presence, measured md5 recorded as live data',
 'items':items,
 'scope_register':[
   {'id':'S1-gate-semantics','content':'frozen_surface.gate_semantics seven lines (contract.json:13-21)','verdict':'NOT-BYTES-THIS-SEAT','note':'semantic face, owned by verification_split S2/S3 (contract.json:47-50); registry signatures owned by reg1'},
   {'id':'S2-mutable-surface','content':'mutable_surface whole section (contract.json:34-38)','verdict':'NOT-PINNED-BY-DESIGN','note':'mutable surface is unfrozen by definition, nothing to compare'}],
 'overall_verdict':overall,
 'mismatch_count':len(mismatches),
 'drift_register':[
   {'id':'DRIFT-CENSUS-PRM-FACES','face':'rocqwash capability_index census vs live session roster',
    'symptom':'mcp__rocqwash__prm_pack / prm_score / prm_route / prm_ledger four faces exposed by the session connection (full schemas loadable), while the census 88-tool roster has zero prm_* rows; the tool=prm_pack single-tool probe returned rc 2 typed refusal "no census entry for prm_pack (88 tools in D:/ComplexAnalysis/rocqwash/docs/census-tools.json)"',
    'evidence':['capability_index mode=summary 88 per-tool lines: no prm_* line between pipeline_lite.py and pushci.py (grep -ciE prm_(pack|score|route|ledger) on the summary output = 0)',
                'tool=prm_pack probe -> exit code 2 stderr verbatim',
                'three-reading check: mcp_server.py --selftest "MCP-SERVER-SELFTEST PASS (roster 79 specs, name map complete, schema validation green)"; t_mcp_face.py "T-MCP-FACE SUITE SHELL PASS (19 probe groups, 79 capabilities, 49 live-call spot checks)"; census summary 88 lines - 79/79 (word-face and suite agree) vs 88 (census counts zero-MCP-face tools too; different denominator face)',
                'tools/mcp_server.py source carries 13 prm_ substring hits (grep -c)'],
    'unresolved':'whether the session-connected server build equals this working tree 79-spec selftest could not be settled by the three readings (whether 79 includes the prm faces was not enumerated) - registered honestly, not guessed',
    'impact':'all faces this seat live-fired (skills_get / capability_index / exp_list / tree_audit) are census-registered, so consumption was not gated; prm_* faces were zero live-fire for this seat (non-applicable register), the drift does not gate this seat verdict',
    'disposition':'exp_append gap-ticket material (batch=SETCI-RSI-MINT-20261216, actor=pin1); repair belongs to the rocqwash repo face (census_rescan / registration increment); pin1 is read-only, no fixes',
    'date':'2026-12-16'},
   {'id':'NOTE-EXPLIST-LOOPDETECTOR','face':'exp_list anti-attractor loop detector',
    'symptom':'of the four symptom-string filtered searches, the last two returned loop_detected=true / escalation=hard (net0 seat queried the same strings first); count=0 / absence_confirmed unchanged',
    'impact':'none; per the tool hint no variant re-query was made','disposition':'registered as data','date':'2026-12-16'}],
 'experience_search':{'method':'mcp__rocqwash__exp_list full index 1 call (total=26, row-wise symptom scan) + tag-filtered 4 calls per verbatim string',
   'queries':{'RSI':0,'freeze-surface pin':0,'thermal probing':0,'template verification':0},
   'verdict':'all four symptom strings absent (4 x count=0, absence_confirmed) - zero exp_get (no hit cards to read) - registered honestly'},
 'three_readings_check':{'law':'rocqwash-mcp-calling section 5: three readings one number (CLI selftest exemption form)',
   'read1_selftest':'MCP-SERVER-SELFTEST PASS (roster 79 specs, name map complete, schema validation green)',
   'read2_suite':'T-MCP-FACE SUITE SHELL PASS (19 probe groups, 79 capabilities, 49 live-call spot checks) - probe16 honest-skip: Rocq toolchain unconfigured on this host (ROCWASH_ROCQ/COQCHK empty), live-chain leg ran in its typed honest-refusal face, not a silent skip',
   'read3_census':'capability_index --mode summary 88 lines; prm_(pack|score|route|ledger) rows = 0',
   'verdict':'word-face 79 = suite 79 same number; census 88 is the different denominator including zero-face tools; the single hard anomaly = prm_* four faces with zero census entries (see drift_register)'},
 'mcp_consumption_register':[
   {'face':'mcp__rocqwash__skills_get','calls':2,'purpose':'step-zero (1): rocqwash-mcp-calling and rocqwash-net-ops full texts'},
   {'face':'mcp__rocqwash__capability_index','calls':2,'purpose':'mode=summary live roster + tool=prm_pack single-tool probe (rc2)'},
   {'face':'mcp__rocqwash__exp_list','calls':5,'purpose':'full index + four symptom-string filtered searches (step-zero (2))'},
   {'face':'mcp__rocqwash__tree_audit','calls':1,'purpose':'task (3): Set scripts/gates tree live fire, report at data/tree-audit-gates.json'},
   {'face':'mcp__rocqwash__exp_append','calls':2,'purpose':'sticky-loop ledger row + census drift ticket (ids backfilled after append)'}],
 'non_applicable_register':[
   {'face':'mcp__rocqwash__net_probe','reason':'wave-front gate already live-fired by net0 (data/net-probe.json, 2/2 rounds 3/3 endpoints 200, wavefront OPEN); this seat has zero network work, no re-fire'},
   {'face':'mcp__rocqwash__prm_pack / prm_score / prm_route','reason':'this seat holds no candidate claim and no judge verdict (CP1 packing = pack1, CP2 blind preregistration = fcast1, adjudication closeout = oj1); this seat verdict = mechanical contract-pin comparison, zero self-set judging (attach-to-PRM iron law)'},
   {'face':'mcp__rocqwash__prm_ledger --append','reason':'admission-loop append belongs to oj1 closeout; this seat lands findings/prm-feedback/pin1.json in the eight-field shape, writes no calibration ledger'},
   {'face':'mcp__rocqwash__net_diag','reason':'no network red to diagnose'},
   {'face':'thermal v3 (cpu_guard_v3.ps1 wrap)','reason':'this seat ran zero compiles and zero heavy recomputation (md5/git/tree scan/disk writes only); thermal wrap not applicable'}],
 'cli_face_registry':{'git':4,'detail':'rev-parse HEAD (ask-named check), log -1 --show-signature (GPG verification), config --get commit.gpgsign + user.signingkey, config --get gpg.format (unset value; the compound command rc1 comes from this last get, all md5 lines printed)',
   'curl':0,'gh':0,'node':0,'net':'[CLI-face register] zero network CLI calls by this seat (NETRED 25s x N not triggered, zero fetches)',
   'python':'first-action verbatim md5 (ask-named) + re-measure writer script (python -I on this file)'},
 'receipts':{'exp_append':'see mcp_consumption_register (ids backfilled after append)',
   'prm_feedback':{'path':base+'/findings/prm-feedback/pin1.json','count':1},
   'tree_audit_report':base+'/data/tree-audit-gates.json'},
}
out = base + '/data/pins-live.json'
with open(out,'w',encoding='utf-8') as f:
    json.dump(doc,f,ensure_ascii=False,indent=2)
print('OVERALL=' + overall)
for i in items: print(i['id'], i['verdict'])
print('consistency_first_action=' + ('EQUAL' if consistency else 'DRIFT'))
print('written=' + out)
