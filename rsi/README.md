# SETCI-RSI · Set CI 修复&维护&推送递归自改进系统（v2.0·依附 PRM/MCP）

> 本目录将 ConstructiveWorld 战役的 RSI 系统正本落岸至 Rocqwash（PRM/MCP 生态正本仓）。
> 系统零自设评判：判定环＝prm_pack→盲预注册→prm_score→prm_route→prm_ledger（--state 自证）；
> 记忆环＝exp 卡＋gap_cluster；反馈环＝八字段 prm_feedback。全部判定读数来自本仓 MCP 面工具。

> **废立指针（2026-12-23·RW-UPG4-20261223 波·AUDIT-MASTER-20261222.md §三-7 单树单门裁定）**：本目录下 `system/` 与 `handoff-package/` 为 E12 世代冻结的出处快照（其 errors/registry.json 止于 E12），已由仓内 `RSI-SetCI/`（活正本·E21/RX-21/RSIREV 世代）收敛取代；八锚门（`.github/workflows/rsi-anchors-gate.yml`＋`tests/t_rsi_anchors.py`）自本裁定起只测 `RSI-SetCI/system-core/`。两快照按「留 pointer 不删树」处置，保留 #246 世代 provenance；修正案正本＝`RSI-SetCI/system-core/anchors.json` 2026-12-23 修正案条目。

## 目录

```
rsi/
├── system/            # 系统正本（活家址快照·2026-12-19）
│   ├── CANON.md               # 程序法：推送八步/修复七步/处方引用强制（v1.1）
│   ├── prescriptions.md       # 处方库：10 条判例三段链（病灶→处方→验证）
│   ├── contract.json          # 冻结面/可变面/防 reward-hacking 不变量（origin-blob pin）
│   ├── anchors.json           # 八锚（宪法级 md5 钉·改动即红线停）
│   ├── CHARTER.md / VERSION.md# 宪章 + 系统状态面 v2.0
│   ├── errors/registry.json   # 错误登记册 E1-E12（每类带 doctor 机械签名）
│   ├── noise.json             # 分层噪声地板（74.1%/21.1%/32.8%）
│   ├── ledger.jsonl           # 26 行实战账（append-only·cross-home prov）
│   ├── candidates/ judge/ bank/ data/ findings/
│   └── wf-*.dwf.ts            # 七个工作流脚本（五步模板/观测波/整合波/正典波）
└── handoff-package/   # 外发包 v5.1（供推送席直接取用的冻结分发副本·209 件）
```

## 实战战绩（六波全绿·零编译观测环两圈）

| 波 | 成果 |
|---|---|
| MINT | 系统铸造＋四路实测（pin/登记册/doctor/模板）·PRM admitted |
| OBS-001 | 观测首圈：候选对答案 4/4·#76 红→#77 绿同位炉证·PRM admitted |
| OBS-002 | 六件 born-clean 根因定谳＋修法三判据审计＋pin rendition 缺陷捕获 |
| INTEG-001/002 | 九家分家指纹去重回流（92→78→14·账 26 行 prov 全带）·消费环补全 |
| CANON-001 | 处方库 10 条判例链＋31 条对抗审→CANON v1.1·外发包 v4 |

> **账面注记（2026-12-20·PRM-REM-20261220 remit-branch 席）**：SETCI-RSI／PRM-RELPKG 域校准行已真实落岸——本地账 `docs/prm-calibration-ledger.jsonl` 中 domain 前缀命中 17 行（12 域·MINT/OBS-001/OBS-002/INTEG-001×2/CANON-001/INTEG-002/PRM-RELPKG-20261219/FIXUPLOAD-001/QUEUE-001/SEEDX-001/MACOFF-001/DOCREV-001×5）逐字 append-only 回流至分支 `fix/remediation-20261220`（基点 origin/main 4d9149b）同名文件；域外行（小写 setci-rsi-* 变体／FIXG5-20261216／SETCI-PUSH-*）按 SHARED-BRIEF §三禁代回流未动。落岸后 `prm_ledger --read` rc 0 全账可解析。rsi/system/README.md 无存，本注记落 rsi 树 README 面；八锚 md5 钉不受扰（tests/t_rsi_anchors.py 例 #95 已入套件）。

## 防 reward hacking 四反制（InfraRSI arXiv:2611.11558 同构落地）

1. 闸语义冻结＋闸脚本 origin-blob md5 pin（含 gate7_extract_baseline.json）
2. compiled≈全树不降＋skip 增长必过侧车三查验真（缩树冒充加速=违规）
3. 超时提帽必附 S14 分类（噪声数据 doctor 独占写）
4. 读数独立（gh/api 直读·禁自报）＋绿判四证只在终验
