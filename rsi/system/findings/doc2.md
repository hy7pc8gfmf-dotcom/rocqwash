# doc2 回执 · 安全并发 N* 实测席（SETCI-RSI-MINT-20261216）

**判定行：nStar＝4**——K=2 与 K=4 两轮并发探针在温控 v3 正典包裹下「占用 ≤97% 帽＋温度不破 TL98 线」双判全过；≤8 炮有界预算内 K=8 不可测，nStar＝最大通过 K＝4。回写 `noise.json`：`n_star=4`＋`n_star_probe_log` 8 行（append-only 全量炮账）。

## 一、执行概要（2026-12-16 23:43–23:48 +08:00·本机 attn 家址）

- 首动作逐字跑成：`python -I -c "open(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/probe1.v','w').write('Definition probe_t := 1.\n')"`（work/probe1.v 26 字节落盘）。
- 一切编译经 `D:/ComplexAnalysis/规范术语/温控协议/cpu_guard_v3.ps1 -Command "D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe -noinit -q probe<i>.v" -TempLimit 98 -CoreN 2 -AllowG3`（波令逐字命令形·授权源＝用户令 20261216 RSI 立项）。
- 档位≥2 让路条款每轮先行：发射前 `thermal_client.ps1 -Query`（读 G3）＋`-Polite -Priority high`（编译席惯例·G3 让渡 3s·实测回显 `[thermal_client] gear=G3 priority=high yielded 3 s`）。
- 炮账（≤8 炮界·满界 8/8）：R1 K=2 红×2（波令逐字探针内容缺陷）→ R2 K=2 绿×2 → R3 K=4 绿×4。

## 二、逐炮登记（墙钟/温度/档位·全量）

| 轮 | K | 炮 | exit | 墙钟 ms | 发射档位 | 前闸 load/temp | 运行时挂起 | 采样窗 max load/max temp | 判 |
|---|---|---|---|---|---|---|---|---|---|
| R1 | 2 | probe1 | 1 | 4179 | G3 fresh | 26% / 97C | 0 | 43% / 97C | 红（内容） |
| R1 | 2 | probe2 | 1 | 4147 | G3 fresh | 27% / 97C | 0 | 43% / 97C | 红（内容） |
| R2 | 2 | probe1 | 0 | 4062 | G3 fresh | 17% / 97C | 0 | 46% / 97C | **过** |
| R2 | 2 | probe2 | 0 | 4133 | G3 fresh | 16% / 97C | 0 | 46% / 97C | **过** |
| R3 | 4 | probe1 | 0 | 4783 | G3 fresh | 17% / 97C | 0 | 53% / 97C | **过** |
| R3 | 4 | probe2 | 0 | 4641 | G3 fresh | 16% / 97C | 0 | 53% / 97C | **过** |
| R3 | 4 | probe3 | 0 | 4735 | G3 fresh | 17% / 97C | 0 | 53% / 97C | **过** |
| R3 | 4 | probe4 | 0 | 4637 | G3 fresh | 16% / 97C | 0 | 53% / 97C | **过** |

采样器＝work/sampler_k2.ps1（Win32_Processor LoadPercentage＋ThermalZoneInformation·2s 粒度·与炮并发铺开）；原始逐炮日志 work/r2shot*.log、work/r4shot*.log、采样 work/sampler_k2*.log、work/sampler_k4.log。四炮 K=4 全产 .vo（591B×4）。

## 三、红声登记（fail-loud·禁修数）

1. **波令逐字探针内容零编译**：`Definition probe_t := 1.` 在 coqc 9.3.0 `-noinit`（无 prelude·无数定界符）下报 `Error: No interpretation for number "1".`（work/shot1.log、shot2.log 逐字在案）——R1 双炮 exit=1、零 .vo。这是**探针内容缺陷，不是并发失败**。处置＝doctor 席探针件卫生动作（work/ 可写面·响亮登记）：改核语法零依赖形 `Definition probe_t := Set.`，K=2 重跑轮即充当内容验证（再红即停即报）——实际绿。炮界诚实计账：红炮计入 8/8。
2. **net_probe 波前闸两发超时**：MCP 面 `net_probe`（①默认参 ②rounds=1 有界）均 harness 30s 超时无响应（NETRED 25s×N 律记 2 发红·禁硬撞重发）。波前闸主责属 net0 席（WAVE-ORDER §2）；本席为本地编译 lane 零网络依赖，闸红不阻塞本席作业。
3. **温度线冲突面实测登记**（四裁决 4·终裁权属 doc1 的 thermal.temp_line_verdict 字段，本席不越权写）：本机 idle 钳位实测 96–97C（哨兵 `G3 96C/97C 23:38/23:43 fresh`＋三轮采样窗全程 96–97C）——97° 令线恰被 idle 钳位**贴住**，距 TL98 硬线 98C 仅 1C 余量；本次全部探针窗内 max temp＝97C＝idle 钳位本身，零破线。占用读数全窗远低于 97% 帽（max 53%）。

## 四、guard v3 链实弹验证副产品

- `-AllowG3` 越闸留痕逐炮回显（`gate bypassed (crisis=False pre-gear=3 stale=False)`）；`-CoreN 2` 绑核回显 `pinned to core 2`；前闸负载门控放行（load 16–27%）；运行时 duty-cycle 零触发（runtime-suspends=0×6 绿炮）；exit 码直通（红炮 exit=1 直达）。卡 `ENG-guard-command-must-be-cmd-form` 对表：本席 -Command 串为纯 cmd 形（无 & 无 PS 语法）——合规。
- 热集中观察：全部炮同绑 core 2（v3 正典固定值）——K 并发的硬件并行度被钳为 1，炮间实际串行共享单核；墙钟 4.0–4.8s 由 PowerShell 宿主启动主导，K=2→K=4 边际墙钟仅 +~600ms/炮。nStar=4 是**温控 v3 正典形（CoreN=2 固定绑核）下的实测安全并发**，非多核满载语义。

## 五、MCP 消费登记（〇·五铁律）

| 面 | 形 | 结果 |
|---|---|---|
| capability_index mode=summary | 活弹 | rc0·87 器逐行（prm_* 四面 census 未列＝与活连接暴露面的读数差，pin1 已产票 EXP-20261216-0032 同源，本席复证） |
| skills_get ×2 | 活弹 | rocqwash-mcp-calling＋rocqwash-net-ops 全文到手 |
| exp_list ×5 | 活弹 | 全量 26 卡＋四症状串 tag（RSI/温控探测/冻结面/模板校验）全数 count=0 absence_confirmed——查无如实登记；索引勘出直接相关卡 ENG-guard-command-must-be-cmd-form 已 exp_get 对表 |
| net_probe | 活弹×2 | 30s harness 超时×2（红·见 §三.2） |
| tree_audit | 活弹 | rc0 绿·4 个 .v/112B/4 声明·不可靠特性全零扫描·报告 data/tree-audit-doc2.json |
| prm_ledger --read | 活弹（只读） | rc0·多域账面在册回读；本席不写账（准入环属 oj1） |
| exp_append | 活弹 | batch=SETCI-RSI-MINT-20261216·本席一行（见回执五） |
| prm_pack / prm_score / prm_route | **不适用登记** | CP①②④⑤ 链归 pack1/fcast1/oj1（WAVE-ORDER §2）；doctor 计量 lane 无 pack spec、无被判候选行——调用即 rc2 usage 空转，按三执行律·②登记不适用，禁空发凑数 |
| thermal_client / cpu_guard_v3 | CLI 面（温控 v3 正典·E 场景合法 CLI 形） | 每轮 Query＋Polite＋guard 包裹逐字 |

第零步申报：已载 rocqwash-mcp-calling＋rocqwash-net-ops＋capability_index(summary)｜已读卡×2（ENG-guard-command-must-be-cmd-form 全文＋exp_list 全量索引勘读）｜已读波令 WAVE-ORDER.md 全文＋本席点名件（noise.json·CHARTER.md·cpu_guard_v3.ps1·thermal_client.ps1·pin1 例件）。

## 六、产出清单

- `noise.json`：n_star=4＋n_star_probe_log 8 行＋n_star_note（本席只写 n_star/probe_log 面·segments 与 thermal.* 零触碰留 doc1）。
- `findings/doc2.md`：本件。
- `findings/prm-feedback/doc2.json`：八字段反馈环落盘件（schema setci-rsi-prm-feedback/1·非 ledger append）。
- `data/tree-audit-doc2.json`：tree_audit rc0 报告。
- work/ 探针面：probe1-4.v（终形 `Definition probe_t := Set.`）＋全量炮日志＋采样日志＋采样器脚本。

—— doc2 落盘 20261216·零自设评判·依附 PRM·fail-loud ——
