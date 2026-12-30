# survey-integ-002 · SETCI-RSI-INTEG-002 · 分家普查席报告（全只读·快照制·指纹双闸）

席位：survey-分家普查（零 CPU 律：全席零编译/零提取/零认证/零推送；唯一动作＝读文件/解析/指纹实测）。
普查窗：2026-12-19T08:12:05Z（16:12+08）起·兄弟沙箱可能在飞·快照制·逐家时戳见 inventory `homes[].snapshot_utc`。

## 判定行

**9 家分家实扫确认（与波令 9 家一致·逐字首动作 8 行触帽后无帽复扫＝第 9 家 _setci-uploadfix-20261219）；原始 92 行→九字段指纹闸一（活家址 12 行一查）命中 78 条＝恰聚 12 簇（活家址 12 行逐行被整窝拷贝·ts 零漂移·零字段改动）→闸二（批内跨家互查）零互抄→去重 M=14→回流 M'=14（9 带 prov·5 缺）；skirtland-rsi 汇总窝实证（13 行=12 拷+1 自有）；新候选 3 件（cand-prsi-401 finalized／cand-prsi-draft 前身·家根 data 面／cand-res87-301）＋cand-101 旧变体滞留 inv119；新类预注册 E12-c upload-channel-etimedout 双窝独立（push-rsi＋uploadfix·registry 两窝 E1-E11 未动）；零新蒸馏（distill-integration 5fea8284 五窝与活家址逐字节同）；noise 三版（v3 cbba73da 独 uploadfix＝6684d20 败炉刷新面·doctor 独占写）。**

## 一、首动作与实勘（任务①）

逐字首动作输出 8 行（帽 `[:8]` 触顶）；无帽复扫恰 9 家＝**以实扫为准 9 家**，与波令已知 9 家一致（第 9 家＝`_setci-uploadfix-20261219`，波令行数 14 实测相符；inv119=6／monsterclean=3 两家波令未记数·如实补记）。

各家行数实测：inv119 6／monsterclean 3／res87 4／skirtland 17／skirtland-rsi 13／skirtprep 7／uplpatch 13／push-rsi 15／uploadfix 14＝**92 行**（波令 ~90 相符）。活家址 `_setci-rsi-20261216/ledger.jsonl` 12 行（md5 9ddbcd04）＝闸一基准。活家址无 rsi-work 目录（实勘 false）＝分家克隆面均在分家家内。

## 二、回流清单（任务②·指纹去重双闸）

行指纹＝九字段（剔 prov）规范化 JSON（键排序·紧凑分隔符）md5；fp8（再剔 ts）为 ts 移位检测副闸——契约 `setci-rsi-ledger-row/1` 字段集 {run_id,cand_id,round,wall_ms,compiled,keep,judge_pack_md5,verdict,ts,prov?}。

**对账表：原始 N=92 →（闸一：−78·聚 12 簇）→ 14 →（闸二：−0）→ M=14 → 回流 M'=14。**

- 闸一：78 条拷贝按活家址指纹恰聚 **12 簇**＝活家址 12 行逐行对应：L1/L2 各被 9/9 窝携带，L3..L12 各被 6 窝携带。每簇 ts 单一值＝**真拷贝零漂移**（fp8 副闸在 14 条新行上对活家址 fp8 反查亦零命中＝无 ts 移位变体）。
- 闸二：14 条新行批内互查零互抄、零同窝重复（cross_home_count 全=1）。
- schema 机械核验：92 行九字段全守·`violations=0`·`parse_errors=0`。
- **skirtland-rsi 汇总窝实证**：13 行中 12 行＝活家址 12 行逐行同指纹（L1-12↔live L1-12），仅 L13 自有（skirtland-init·round SKIRTLAND-RSI-20261219·15:40:32+08＝批内最新落行）。
- **回流 14 行全文**（9 字段＋fp9＋source_home 首见窝＋first_line＋cross_home_count＋has_prov＋raw_row 全文）落盘 `../data/integ-inventory-002.json` `rows_to_integrate`（遵卡 ENG-report-slice-truncation-kills-pending-items：决策字段全文先写盘）。首见窝以实扫序（字典序）为准：res87 L4→skirtland L13-17→skirtland-rsi L13→skirtprep L7→uplpatch L13→push-rsi L13/14/15→uploadfix L13/14。
- 14 行中 5 行缺 prov（res87 L4／skirtprep L7／push-rsi L14/L15／uploadfix L14）＝prov 系 2026-12-19 修正案可选字段，回流席 append 时补 `source_home`＋`integrated_at`。append-only 律在役：已存在行禁改。
- 78 条剔除行的完整映射（home·line·fp9·live_lines）全量在卷 `excluded_duplicate_rows`。
- O10 如实转记：skirtland init4 行载 LEDGER-FACE-NOTE（r3→r4 manifest 间 ledger md5 漂移而行数不变 15）——处置权在波令判席，普查席照录。

## 三、新候选（任务③）

| cand | 窝·落点 | md5 | 状态 |
|---|---|---|---|
| cand-prsi-401 | push-rsi·rsi-work/candidates/ | 42b8af05ff995f5b7c464440cf929c60（9570B） | **finalized**（oj-prsi 2026-12-19）＝波令已知新面·7 字段 chain chainType SOURCE |
| cand-prsi-draft | push-rsi·**家根 data/**（rsi-work 之外） | be9ce9ea986a878ca87a56a2a162a9cc（6093B） | draft＝401 的前身（两件 status 字段互证·byte-spine 同）＝波令已知新面·入册以 finalized 401 为准 |
| cand-res87-301 | res87·rsi-work/candidates/ | 0767f170d0fd9f805d0b2e33309dbace（9995B） | report 件（final_accounting_317／monster_disposal_proposal／devtree_precedent·judge_pack 9a84bb0a·L4 行 verdict=no-advance-claimed） |

变体登记（非新件）：inv119 rsi-work 的 `cand-101-inv119-wound-prescriptions.json`＝**旧变体**（eafa25c1/11015B）vs 活家址＋skirtland 系五窝 final 面（2f6c8f4c/11083B）——克隆时点早于 INTEG-001 cand-int 定稿或未同步；回流以活家址面为准。其余共享 cand-001..005/cand-skirt-201 各窝 md5 与活家址同＝非新件。

## 四、新类预注册与蒸馏（任务④）

- **E12-c `upload-channel-etimedout`·双窝独立预注册（本轮唯一新类）**：
  - push-rsi 家根 `findings/rsi-doctor.md` :4/:31/:77/:101/:110/:115（findings-only＋L14 doctor 行 verdict 内嵌；案=#84 50286088272＋#85 50368629723 steps16/18 upload red·gates 全 success·jobs API 实读）；
  - uploadfix 家根 `findings/rsi-doctor.md` :70-87（**结构化 JSON 块·id "E12-c"**＋L14 doctor 行内嵌；三路探针 api 200x2／github.com:443 split／artifacts getaddrinfo-failed x2）。
  - registry 状态：两窝 `errors/registry.json` md5 同为 1d734062…（E1..E11·7373B）＝与活家址全同＝**E12 尚未入册任何窝**；入册按 growth law 归 doctor/registry-int 席（E10-c/E11-c 判例形），普查席不代判。
  - 两窝各自还载 GAP 票（GAP-[PUSHRSI]-4／GAP-[UPLOADFIX]-3/-4）与 exp 卡（EXP-20261219-0006/0007/0008）——如实登记。
- 非 E 类 PRM 预注册：**新 1 件**＝push-rsi 家根 `findings/prereg-fcast-prsi.json`（fcast-prsi-prereg/1·judged_at 02:45:20Z·pack d74a0763·grade G1 面拆分）；inv120/mclean 两件为 INTEG-001 已登记旧面＝非本轮新。
- 其余七窝 findings 的 E1x-c 词面零新增命中（E10-c/E11-c 引文均指向 INTEG-001 已判例）。
- **蒸馏：零新件**。`bank/distill-integration-20261219.md`（16159B·5fea8284b3d547f5cd5b1b1f43e73640）在活家址＋skirtland/skirtland-rsi/uplpatch/push-rsi/uploadfix 五窝逐字节同件＝INTEG-001 蒸馏已回填；四旧窝（inv119/monsterclean/res87/skirtprep）无此件（携带不对称·照实登记）。distill-obs001/obs002 九窝+活家址全同。

## 五、noise 清单（三版·一手点数）

| 版 | md5 | 字节 | 分段（一手点数） | 在窝 |
|---|---|---|---|---|
| v1 旧 | 690ac5e5a3a884677d8235dd30a5e675 | 13723 | segments 3·observation_wave 10 | inv119/monsterclean/res87/skirtprep（四旧窝零刷新） |
| v2 integ | ef0b34e31d16b24a56272dc79d894ced | 24435 | segments 3·observation_wave 10·integ_wave_20261219 13 | **活家址（现值）**＋skirtland/skirtland-rsi/uplpatch/push-rsi |
| v3 doctor | cbba73dac8ebbea30410d8b1158d4c2d | 29293 | segments 3·observation_wave 10·integ_wave 13·**doctor_wave_20261219 13** | 独 uploadfix＝**6684d20 败炉样本刷新面**（doctor 收据：floor 重算 n=10 wall 93.5%／success-only 21.1%／gate7 50.1% CV16.2·fresh 0.06d·stale-after 2026-12-26） |

noise 写权＝doctor 独占（contract noise_write_authority）：**回流席不得以分家 noise 件刷新活家址**；v3 是否上翻活家址由 doctor/doc-int 席按 7d 新鲜律裁。

## 六、快照时戳逐家登记（任务⑤）

普查扫描时点 2026-12-19T08:12:05-06Z（逐家同批·inventory `homes[].snapshot_utc`）。各家 ledger mtime（UTC）：inv119 12-18T03:56:40Z／monsterclean 12-18T19:53:42Z／res87 12-18T21:01:19Z／skirtland 12-19T06:30:23Z／skirtland-rsi **12-19T07:40:32Z（批内最新落行 15:40:32+08）**／skirtprep 12-18T23:02:02Z／uplpatch 12-19T01:56:53Z／push-rsi 12-19T03:11:46Z／uploadfix 12-19T02:05:44Z。家根层普查面（cand-/prereg-/rsi-doctor/distill/WAVE-ORDER 关键字面）逐窝清单＋bulk 件数在 inventory `homes[].home_level_faces`（inv119 旧工作面数千件含 vo-cache 缓存＝bulk 计数不逐件列舉·零 CPU）。

## 七、PRM 独立读与消费登记

- `prm_ledger --read --domain SETCI-PUSH-RSI-20261219`：1/274 行命中＝id PRM-SETCI-PUSH-RSI-20261219-SETCI-PUSH-RSI-2-7653addc·verdict **admitted**·ts 03:07:09Z——push-rsi L15 行自报主张**独立复核成立**。
- `prm_ledger --state --domain SETCI-RSI-INTEG-002`：exit 9＝本波域无 admission 轮（typed 数据·如实登记）。
- 经验检索：『回流整合』『cross-home』『分家』经 exp_list 全量 26 行索引＝**连续第二波零命中·查无如实登记**（依面提示不 variate 重查）。
- MCP 实弹：skills_get／capability_index(summary)／exp_list／prm_ledger×2（读面）／exp_append（batch=SETCI-RSI-INTEG-002·**id=EXP-20261219-0028**）。【不适用登记】：prm_pack/prm_score/prm_route（普查席无候选主张/无盲判行/无路由三元组）；prm_ledger --append（普查席非 admission 面·读面已实弹）；tree_audit（零 .v 树面消费·各家收据在卷如 uploadfix data/tree_audit-rsiwork-uploadfix-doctor.json exit 0 全零）。
- 【CLI-face 登记】：python -I 解析 ledger/noise/registry/prereg＋md5/mtime 指纹实测＝解析面（非 rocqwash 工具 CLI 活调）；find/grep/ls/wc 清点检索；gh api 零调用。
- 写面仅波令点名三件：`data/integ-inventory-002.json`（105960B）＋本报告＋`findings/prm-feedback/survey-分家普查-integ002.json`（**新件**——INTEG-001 同名反馈件在卷·append-only 不覆写）；活家址受护面（ledger/candidates/errors-registry/noise）零触碰。

## 八、观察（fail-loud 登记）

- **O1** 快照制：skirtland-rsi 批内最新落行 15:40:32+08 在普查窗前一刻——兄弟席可能续飞，回流席整合时必须重读各家 ledger。
- **O2** 跨家互抄拓扑：live L1/L2 被 9/9 窝携带·L3-12 各 6 窝；78 条全为逐字节忠实拷贝（簇内 ts 单一·零字段漂移）＝拷贝非变体。
- **O3** prov 覆盖 9/14；缺 prov 五行见 §二。
- **O4** E12-c 双窝同案同签（#84/#85）＝跨窝证据互证·但两窝收据互不为源（各自独立 jobs API 实读）。
- **O5** push-rsi 家根 PRSI 波面（data/cand-prsi-draft.json＋findings/_wave-prsi.md＋prm-feedback/packcaster-prsi.json）为 rsi-work 外新面——已全量入 inventory。
- **O6** noise v3 独 uploadfix；四旧窝 v1 零刷新（res87 mtime 新而字节同＝touch 非改）。

—— survey-integ-002 落盘 2026-12-19 16:2x+08·单源只读·快照制·指纹双闸 ——
