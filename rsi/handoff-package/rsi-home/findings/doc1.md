# doc1 席报告 · 温度哨兵鲜度核＋idle 钳位实测＋温度线裁决

波＝SETCI-RSI-MINT-20261216｜席＝doc1（温度哨兵与 idle 钳位实测席）｜实测时间＝2026-12-16 23:42–23:48（本地）

**判定行：写手活（全窗 age 1.3–9s <120s）· idle 钳位 3/3＝97C ≥97 → 温度线取 98（TL98 律），用户令 97° 偏差已 fail-loud 登记入 noise.json thermal。**

## 第零步申报

**第零步：已载 rocqwash-mcp-calling ＋ rocqwash-net-ops（skills_get 全文×2）＋ capability_index mode=summary（91 器活名册）＋已读卡×2（ENG-guard-command-must-be-cmd-form·ENG-mtime-back-to-back-write-flake）＋已读波令（findings/WAVE-ORDER.md 全文 35 行）＋本席点名件（WAVE-ORDER.md:22 doc1/doc2 行·CHARTER.md doctor 行与 §四裁决4·contract.json:51-57 thermal 段·noise.json thermal 段原状）。**

经验检索（第零步②）：`mcp__rocqwash__exp_list` 无过滤全量 1 调（total=26·dedup_final=true；索引面 hint 明令「勿以 tag 变体重列」——全量索引逐卡扫描即四症状串检索的完全形）。症状串判读：『RSI』0 命中｜『冻结面 pin』0 命中｜『模板校验』0 命中｜『温控探测』→ tags 含 `thermal-guard` 的 **ENG-guard-command-must-be-cmd-form** 命中（exp_get 全文已读：包裹 `-Command` 串须 cmd 形——本席零编译，包裹面不适用但已消费该卡）＋相邻面 **ENG-mtime-back-to-back-write-flake**（mtime 粒度律——本席鲜度核走 mtime age，该卡提示 NTFS ~1ms 粒度只影响背靠背严格比较，单文件 age 读数无此风险）。

## 首动作（逐字跑·如实登记）

命令逐字：`python -I -c "import os,time;p=r'D:/ComplexAnalysis/新算法实践/attn/_THERMAL_LEVEL';print(int(time.time()-os.path.getmtime(p)),open(p,encoding='utf-8',errors='replace').read().strip())"`

结果＝**exit 1**：
```
UnicodeEncodeError: 'gbk' codec can't encode character '\ufeff' in position 0: illegal multibyte sequence
9
```
- age 部分已产出＝**9 秒**（<120s＝写手活·鲜度核首证）；内容部分因文件头 BOM `\ufeff` 撞 GBK 控制台编码而 fail——**逐字面未取得温度值，非哨兵故障，是宿主 stdio 编码面**（fail-loud 登记，未修数）。
- 补读形（登记为编码面替代）：`python -I -X utf8 -c "...print(...,repr(open(p,'rb').read().decode('utf-8',errors='replace')))"` → epoch 1797435743.88·**age_s 1.324**·content_repr `'\ufeffG3 96C 23:42:22 win32-perf\r\n'`。

## 任务① 哨兵鲜度核

判据＝哨兵运行手册 §三①（`D:/ComplexAnalysis/规范术语/温控协议/哨兵运行手册-20261015.md:32`：mtime 距今 ≤120s 为活；>120s＝写手死·禁盲等）＋contract.json:56 freshness_law。

| 时刻 | 读法 | age_s | 结论 |
|---|---|---|---|
| 23:42:14 | 首动作逐字（exit 1 前输出） | 9 | 活 |
| 23:42:23 | `-X utf8` 补读 | 1.324 | 活 |
| 23:44:38–23:45:18 | 钳位探针 3 读 | 5.457 / 5.412 / 5.216 | 活 |
| 23:47+ | 心跳域清点 | 8.2 | 活 |

全窗 **零次 >120s** → **写手死分支未触发**，无保守 G3 回退登记之需（当前 G3 是哨兵自判的真实档位，见任务③）。

三查补强（手册 §三·全部只读）：
- ②写手进程在：`Get-CimInstance Win32_Process | Where-Object { $_.Name -eq "powershell.exe" -and $_.CommandLine -like "*thermal93_watch_v2.ps1*" }` → **PID 11848（CreationDate 2026/12/16 11:26:01）**＝正典写手唯一在册。首两查询另见 23:46:16/23:46:48 两个瞬态 PID（28164/15732）——**已勘验＝探针自匹配伪影**（查询命令自身 CommandLine 含 `*thermal93_watch_v2.ps1*` 字面，捕获自身；两瞬态各在 ~32s 后消失、与我的两次查询一一对应）·非双写手（手册 §一单哨兵原则未被触碰·Mutex 闸无 EXIT6 事件）。
- ③消费面：`thermal_client.ps1 -Query`（需 `-ExecutionPolicy Bypass`；首次调用被执行策略挡·fail-loud 登记）→ 输出 **G3**（无 `-STALE` 后缀＝鲜度闸消费面确认活哨）。
- 看门狗面：`_THERMAL_watchdog.csv` 尾行 2026-12-10（6.7 天无动作）＝无需复活路径。

## 任务② idle 钳位实测（静置读温 3 次·间隔 20s）

探针＝`work/doc1-idle-clamp-probe.py`（本席写域 work/·`python -I` 运行）：二进制读＋utf-8 decode errors=replace·BOM 剥离仅用于字段解析·**零编译零重算**（静置保证：本席窗内只做被动文件读；温控包裹 cpu_guard_v3.ps1 不适用——其职责是编译包裹，本席零编译）。

| # | 本地时刻 | 哨兵钟 | grade | temp_c | source | age_s | content 逐字 |
|---|---|---|---|---|---|---|---|
| 0 | 23:44:38 | 23:44:33 | G3 | 97C | win32-perf | 5.457 | `\ufeffG3 97C 23:44:33 win32-perf\r\n` |
| 1 | 23:44:58 | 23:44:53 | G3 | 97C | win32-perf | 5.412 | `\ufeffG3 97C 23:44:53 win32-perf\r\n` |
| 2 | 23:45:18 | 23:45:13 | G3 | 97C | win32-perf | 5.216 | `\ufeffG3 97C 23:45:13 win32-perf\r\n` |

落盘＝`work/doc1-idle-clamp.json`（schema setci-rsi-idle-clamp/1）。

交叉证据：
- 哨兵 10s 日志尾（`_THERMAL_log.csv` 共 501,548 行·尾 14 行逐字）：`23:45:13,97 … 23:45:43,96 … 23:46:13,97 … 23:46:53,97 … 23:47:03,96`——**96↔97 闪变**（win32-perf 1K 粒度·手册 §五坑9），与 §七 台面「95-97C」吻合；`WHEA_RATE,0/10min` ×2＝无 WHEA 危机（`_THERMAL_CRISIS` 不在场 ✓）。
- **`_THERMAL_HARDFAULT` 在挂（fail-loud 附发现）**：旗文 `\ufeff2026-12-16 20:49:05 G3持续120min 散热硬件退化·建议关机保养`（78B·读时 age≈2.97h）——手册 §一：G3≥120min 落此旗。即 **G3 已持续 ≥3h**，96-97C 钳位是持续态而非瞬态。此旗属波级环境态：本席只登记不处置（G3 禁 taskkill·关机保养决定权在用户/波主）；doc2 并发容量探针（guard 包裹 `-AllowG3`）与 oj1 收口须知情。
- `_THERMAL_93` 旗鲜活（23:48:04 96C·≥93 区标志）·`_THERMAL_guard.csv` age 70.7s＝guard 正被活跃消费（疑 doc2 探针·非本席证据面，仅登记在场）。

## 任务③ 温度线裁决

**机械规则（本席零自设评判）**＝contract.json:54 `temp_cap_user_note` 逐字：「user order says 97 deg - conflicts with TL98 law (idle clamps 96-97C so a 97 line can deadlock the start line). Resolution: doctor measures idle clamp live; **if clamp >= 97 the temp line stays 98 and the deviation is registered fail-loud**」。上位律：contract.json:52（TL98 正典·ruling 839ae588 never fall back to 96/97）＋哨兵手册 §七（20261029 终裁：96C 闸曾致「等降温永假→CI 原地干磨数小时」run #32 判例；口传 97° 已被 839ae588 勘正为 98°）＋WAVE-ORDER.md:4（冲突由 doctor 实测 idle 钳位裁决并登记）。

**实测钳位＝97C（3/3 ≥97）→ 规则触发：温度线＝98。**

用户令 97° 偏差登记（fail-loud）：97° 线恰与钳位台面（97C 实测·95-97C 手册值）**相切**——发射闸线低于/等于传感器钳位台面时「等降温」条件永假，正是 run #32 的 96/96 干磨同形；TL98=98 在最高实测钳位上留 1°C 裕量。97° 令与 TL98 律的偏差已写入 noise.json thermal.deviation_note，**不修令、只登记**（改令权在用户）。

## 任务④ noise.json thermal 回写

已回写（doctor 席写域内·Edit 三字段·其余面逐字未动）：
- `idle_clamp_c: 97`｜`temp_line_verdict: 98`｜`deviation_note: 实测裁决全文（证据时刻·规则出处·HARDFAULT 附发现）`。
- `status` 保持 `"awaiting-doctor"`（**不翻**——noise.json n_star/S1/S2 仍 null，属 doc2 容量探针职守；翻态权在 doc2/波主）。
- `n_star` 本席未测＝保持 null（勿将本席读数冒充容量实测）。

## MCP 消费登记（黏性环）

| 面 | 调数 | 用途 |
|---|---|---|
| `mcp__rocqwash__skills_get` | 2 | 第零步①两技能全文（rocqwash-mcp-calling·rocqwash-net-ops） |
| `mcp__rocqwash__capability_index` | 1 | mode=summary 活名册（net_probe/tree_audit/prm 四面在场性核查基线） |
| `mcp__rocqwash__exp_list` | 1 | 无过滤全量 26 卡（第零步②·四症状串检索完全形） |
| `mcp__rocqwash__exp_get` | 2 | ENG-guard-command-must-be-cmd-form·ENG-mtime-back-to-back-write-flake |
| `mcp__rocqwash__exp_append` | 2 | 黏性环记账×2（id=**EXP-20261216-0037** 本席主行·id=**EXP-20261216-0038** 编码面/自匹配伪影行·batch=SETCI-RSI-MINT-20261216·actor=doc1·ledger=D:\ComplexAnalysis\rocqwash\docs\exp-ledger.jsonl） |

### 不适用登记（律②·逐面给由）

| 面 | 由 |
|---|---|
| `mcp__rocqwash__net_probe` | 波前闸已由 net0 实弹命中（data/net-probe.json:13,22·2/2 轮 3/3 端点 200·wavefront OPEN）；本席零网络工作，无再发理由 |
| `mcp__rocqwash__tree_audit` | 本席任务无 .v/.lean 源树对象（pin1 已按其职守实弹 scripts/gates 树·data/tree-audit-gates.json）；温度/噪声面无树可审 |
| `mcp__rocqwash__prm_pack / prm_score / prm_route / prm_ledger` | 本席无候选主张无盲判裁决（CP①=pack1·CP②=fcast1·判定收口=oj1）；温度线裁决是 contract.json:54 机械规则比对非评审打分；反馈环义务以 findings/prm-feedback/doc1.json 八字段落盘履约（依附 PRM 铁律·零自设评判）。注：此四面经 LocalToolSearch 全 schema 可载（会话在册）而 rocqwash census 88 器零 prm_* 行——census 漂移 pin1 已立案（DRIFT-CENSUS-PRM-FACES·data/pins-live.json:82-91），本席未实弹不添证据 |
| 温控 v3 包裹（cpu_guard_v3.ps1） | 本席零编译零重算（纯被动文件读），包裹对象不存在 |
| NETRED 25s×N | 零网络取件 |

### CLI-face 登记

| 面 | 数 | 明细 |
|---|---|---|
| python | 6 | 首动作逐字（exit 1·ask 命名）·-X utf8 补读·旗面三读·日志尾读·钳位探针（ask 命名） |
| powershell | 3 | 写手进程查（bash 双引号吞 `$_` 失败一次·fail-loud 重发）·进程查＋client -Query 合发（缺 -ExecutionPolicy Bypass 被挡·fail-loud 重发成功） |
| gh / git / curl / node | 0 | 零调用·零网络面 |

## 产出清单

- `noise.json` thermal 段（本席唯一写域内回写）
- `work/doc1-idle-clamp-probe.py`＋`work/doc1-idle-clamp.json`（探针与原始读数）
- `findings/doc1.md`（本件）
- `findings/prm-feedback/doc1.json`（八字段反馈环）
- 经验账 2 行（rocqwash exp ledger·batch=SETCI-RSI-MINT-20261216·actor=doc1）＝EXP-20261216-0037＋EXP-20261216-0038

## blockers

无阻塞本席四任务之项。**波级转报（非本席 blocker）**：①`_THERMAL_HARDFAULT` 在挂（20:49:05·G3 持续≥3h·散热硬件退化建议关机保养）——机器保养/降载决定权在用户；②`status: awaiting-doctor` 翻态与 `n_star` 等待 doc2。

—— doc1 落盘 2026-12-16 23:48·零自设评判·依附 PRM·fail-loud ——
