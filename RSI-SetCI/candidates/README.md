# candidates/ 候选格式（run 步输入）

一候选一文件一变。文件名 `cand-<seq>-<slug>.json`：

```json
{
  "schema": "setci-rsi-candidate/1",
  "id": "cand-001-cache-path-reorder",
  "tier": "primary-refine",          // 或 seed-explore（低优·先让路）
  "one_change": "exactly one parameter change, stated in one sentence",
  "target_surface": "gate_script_config | rsi_lab_yml | local_runner_param",
  "target_path": "scripts/gates/gate5_vodep_quarantine.py#CONTROL_BASES",
  "before": "…", "after": "…",
  "prediction": {"segment": "S1|S2", "metric": "wall_ms", "direction": "down", "min_gain_pct": 5},
  "anti_hack_checklist": {"compiled_count_unchanged": true, "gate_pins_unchanged": true, "timeout_change_s14": null}
}
```

纪律：`one_change` 只许一处差异（diff 审计按此断言）；`prediction` 是预注册素材（CP②盲预注册读它）；tier=seed-explore 的候选在温控降档时先让路。
