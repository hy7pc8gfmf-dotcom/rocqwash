# registry-int · 新类审判卷（SETCI-RSI-INTEG-002 · 零 CPU · 2026-12-19）

- 席：`registry-int`（登记册新类审判席·写权面唯一＝`errors/registry.json` dated append·本波点名活家址写席）
- 波令：`findings/WAVE-ORDER-INTEG-002.md`（全文已读）＋ `contract.json` 全文（amendments 三修正案段：2026-12-17 pin 重面／2026-12-19 prov 字段＋baseline 1463／2026-12-19b canon law）
- 快照时点（如实登记）：开工锚重测 **2026-12-19 晚（本会话）** pre-append registry md5＝`1d734062fed979f49beb5420d62783b6`（7373B·E1..E11·与 INTEG001 判例链、survey 普查、八家分册同值）；post-append 读数同会话。兄弟沙箱全程只读（快照制·可能在飞）。
- **判定行：E12（upload-channel-etimedout）真类·正式入册**（两病案本席逐字实读在卷＋可执行 doctor 签名 channel-probe·本波 doctor 席实跑）；**留置不入册 2 形**：prereg-fcast-prsi.json（非 E 类·CP2 PRM 预注册·归候选准入链）／push-rsi 巡检 E8 RED＋E2-md5 面 RED（既有类·非新类）；**无 E13+ 候选**（十家实扫·含快照后新增 g7fp 家）。**registry.md5 已变 1d734062…→494af4e9…·波主须刷新 anchors**（anchors.json registry pin＋dated amendment 归波主）。

## 〇、第零步申报（首回复开头已申报·此处存档）

- 已载技能：`rocqwash-mcp-calling` 全文（`mcp__rocqwash__skills_get`）＋ `mcp__rocqwash__capability_index mode=summary`（**88 器**活读数逐器行·本席两次实读逐行清点复核同值）。
- 已读卡：`mcp__rocqwash__exp_list` 全量索引 **26 卡**；症状串检索『回流整合』『cross-home』『分家』三查 **count=0 查无**（如实登记·未产 exp_get——无命中卡可读；连续第三波查无如实登记）。
- 已读波令：`WAVE-ORDER-INTEG-002.md` 全文（9 行）＋ `contract.json` 全文（amendments 段 line 28-32 三修正案）。

## 一、任务① 预注册段读取＋其他新类候选实扫

- **首动作空匹配如实登记**：逐字命令 `python -I -c "…glob.glob(r'D:/ComplexAnalysis/attn/*rsi-work/findings/*.md')[:10]"` **零输出**——rsi-work 系两层嵌套（`attn/<home>/rsi-work`），单星模式够不着；修正形 `D:/ComplexAnalysis/attn/*/rsi-work/findings/*.md` 复得文件集（g7fp 家 findings 系 INTEG001 代汇总副本）。家根层 findings（doctor/预注册真落点）另行实读。
- **E10/E11 已于 INTEG001 入册**（registry.json:79-93·status 带 dated·本轮只审 E12 起顺延——照波令）。
- **E12-c 唯一新类预注册·两落点**（本席逐字实读）：
  1. `_setci-push-rsi-20261219/findings/rsi-doctor.md:31-37`（findings-only 预注册·案体＝#84/#85 两炉·提签名 type `upload-channel-audit`）＋:77 巡检表行＋_wave-prsi.md:41-42,88 引用。
  2. `_setci-uploadfix-20261219/findings/rsi-doctor.md:74-96`（结构化 JSON 预注册·type `channel-probe`＋executable_form＋exp 卡 EXP-20261219-0006）＋ledger 行 uploadfix-doctor-20261219 L14 verdict 内嵌 E12-c。
- **无其他新类**：`grep -rn -E "E1[2-9]"` 十家家根层 findings 实扫（含九家普查＋快照后新增 `_m2s317-g7fp-20261219`·该家 findings 仅 WAVE-ORDER.md＋rsi-init.md·init 席自述其 registry 漂移裁定＝E10/E11 lawful growth 非新类）——**E12-c 外零命中·无 E13+ 候选**。survey 普查判例同形（inventory `newClassPreregistrations:1·newClassPreregSites:2`·本席独立复核一致）。
- 两落点 registry 状态核验：两 home rsi-work registry md5 均 `1d734062…`（＝live pre-append 值·E1..E11）——E12 未在任何 registry 入册，与 growth law「registry-int 席审判后正式入册」链条相接。

## 二、任务② 逐类审判（真类标准＝有病案＋有可执行 doctor 签名）

### E12 `upload-channel-etimedout` — 判：真类·入册

| 面 | 证据（本席实读/实跑） |
|---|---|
| 病案 #84（已发生） | run **50286088272**（#84·push·2026-12-18·wall 403.2min·head 51c0fce）：`_setci-push-rsi-20261219/rsi-work/noise.json` integ 面 `furnace_window[5]` 本席 python -I 实读逐字＝conclusion `failure`·red_exit_step「upload_vo_trust_cache（step16 failure 64s；step18 upload coqchk logs failure 22s；gate7/coqchk/gate2/gate5 步全 success＝基础设施红非闸红）」·data_source jobs-api job 155104319815；`:447` 行即 push-rsi doctor 引证面 |
| 病案 #85（已发生·步面逐字） | run **50368629723**（#85·workflow_dispatch·2026-12-18T19:11:41Z→2026-12-19T00:39:44Z·wall 328.1min）：`_setci-uploadfix-20261219/rsi-work/data/furnace-50368629723-run.json` 本席实读＝id/run_number 85/conclusion failure/head 51c0fce 逐字；`-jobs.json` 步面本席实读＝**步16 'Upload vo trust cache (cross-machine sync)' → failure**·**步18 'Upload coqchk logs' → failure**·步10 gate7／步13 gate5／步14 coqchk／步17 gate2 全 **success**·**翻窗证据＝步12 'Upload tree-stats' → success**（红前 2h 上传面曾活＝深窗族签名） |
| 通道旁证 | `_setci-uploadfix-20261219/rsi-work/data/net-probe-uploadfix-doctor.json`（doctor 席本波实跑三路读数：api.github.com 200×2／github.com:443 分裂／artifacts.github.com getaddrinfo-failed×2＝DNS 未解）；noise v3 doctor 块 sample #85（seat_id rsi-doctor-uf·S14 ambient-red 分类在卷） |
| 分类面（S14 型在卷） | 两案 formal=failure 而四证步全绿＝纯网络面 ambient-red；noise doctor 块自带「内容面四证全绿——timeout-cap 提帽不适用面·contract timeout_change_law」注记 |
| doctor 签名（可执行·零编译） | 判定合并两落点取正形 type **`channel-probe`**：三路分域各证（net_probe ≥2 稳定轮·跨域推及禁）＋runs/jobs API 只读步面复核＋翻窗证据并录（恒定死与翻窗处置异形）＋S14 infrastructure-red vs content-red 强制分类＋基础设施红不计闸/认证判定且禁提帽/禁内容面改动当「修」（timeout_change_law 同族适用）＋红窗未愈禁 dispatch/rerun。executable_form＝`mcp__rocqwash__net_probe`＋匿名 curl GET runs/jobs——**零编译可执行·本波 doctor 席已实跑**（net_probe rc0 两轮逐字在卷＋API 原始件两件在卷·本席复读成立）；push-rsi 落点提出的 S14/非阻塞/补救落岸检查条款并入 check 文本 |
| 反面核验（无类可容） | 本席自读 registry E1..E11（registry.json:6-93）：E5 最近族但辖编译步 cap；E1/E2/E6 控制面解析、E3/E4 工作流脚本解析、E7 push 对齐、E8 波令序律、E9 共享文件读守卫、E10/E11 staged .v 批——**零类覆盖上传通道红**（push-rsi doctor §1 cross-table 同判·独立一致） |

### 入册记录（append-only·dated）

- 文件＝`errors/registry.json`（活家址·唯一写权面）。方式＝Edit 工具在 classes 数组尾 append 一对象（E12·格式照册六字段 id/name/case/doctor_signature/status/exp_card·status 带 dated＋两落点引证·exp_card 照册 `pending-link`·E12-c 引证卡 EXP-20261219-0006 记入 status）。
- pre md5＝`1d734062fed979f49beb5420d62783b6`（7373B·本会话开工重测）→ post md5＝**`494af4e9f06acc25f916ebeb4881dd0f`**（10146B·本会话 append 后实测）。
- 机械验证（本席实跑·python -I）：①parse-back OK·schema `setci-rsi-error-registry/1`·classes=12·ids `E1..E12` 顺延零重号＝True；②**append-only 字节前缀证明＝True**：post 文件 7373B 前缀（E11 status 锚切点＋`\n  ]\n}\n` 原闭面）重构旧字节 md5 **逐字复原＝`1d734062fed979f49beb5420d62783b6`**（E1-E11 本体零字节改动·尾随 LF 一次校正后命中）；③growth_law/minted 原样未触；④E12 六字段齐·doctor_signature {type, check} 形照册。
- growth law 链条如实：new furnace red（#84/#85 两案步级失败面在卷）→ 分类在卷（ambient-red·noise doctor 块 S14 注记）→ 本席依波令授权（WAVE-ORDER-INTEG-002 使命③「新类预注册审判」）正式注册。exp_card 链照册留 `pending-link`（EXP-20261219-0006 物理账 line 1331 本席 grep 实读在卷·actor rsi-doctor-uf·链接归 doctor/main per contract memory_loop）。

## 三、留置判语（不入册·留卷）

1. **prereg-fcast-prsi.json**（`_setci-push-rsi-20261219/findings/`·1849B·md5 2b78ab4c…·schema fcast-prsi-prereg/1·judged_at 2026-12-19T02:45:20Z·grade G1 facet-split）：判 **非 E 类面·不入本册**——系 CP2 PRM 预注册（候选准入链证据件·归 packcaster/fcast/judge/apply 席），registry growth law（registry.json:4「new furnace red → S14 → new class」）不容纳 PRM prereg 工件。survey 同判（`prereg_artifacts_non_class` NEW this wave）。
2. **push-rsi 巡检 RED 两观察**（rsi-doctor.md:73,67,112）：E8 RED＝本波 WAVE-ORDER 缺 prereg-binding-moment 行——**既有类**（E8 律 2026-12-17 dated 修正块已厘清·非新类·处置归波主 GAP-[PUSHRSI]-3）；E2 md5 面 RED＝contract pin 8f7a063e… 对 main blob 4df8fbf2… 陈旧（合法修复 commit 8df0131 后）——**既有类·pin 重铸归波主 dated amendment**（GAP-[PUSHRSI]-6）。两形均无新类可立。
3. **无第三新类**：§一实扫完成（十家·E1[2-9] 全词零新命中）。

## 四、anchor 意识（任务③·波主动作项）

- 本席只写文件；anchors 重算归波主。**registry.md5 已变 `1d734062fed979f49beb5420d62783b6` → `494af4e9f06acc25f916ebeb4881dd0f`·波主须刷新 anchors**（live `anchors.json:30` registry pin＋dated amendments 行·下次 wave init 闸将 mismatch 红）。
- 本席 append 后四锚重测：contract `62c4b8d7…`／CHARTER `20dd6ee6…`／wf-template `b139c935…` 三锚未变（与 anchors.json pin 逐字合）·唯 registry 锚变。
- 连带 stale 面（本席未触碰·如实登记）：九家分册 rsi-work `errors/registry.json` 快照仍＝1d734062…（E1..E11）——分家系快照制属预期；快照刷新归波主使命⑤（外发包 v3）。

## 五、零 CPU 自查＋MCP 消费登记

- 零编译/零提取/零认证/零推送：本席全部动作＝读文件／grep/find/ls/wc/md5sum／python -I 只读解析（registry parse-back·md5·字节前缀证明·JSON 步面提取）／MCP 读面＋exp_append 记账＋Edit 单写 registry（本席点名写权面）。gh api：零调用。
- MCP 实弹（batch=SETCI-RSI-INTEG-002·actor=registry-int）：`mcp__rocqwash__skills_get`（rocqwash-mcp-calling 全文）／`mcp__rocqwash__capability_index mode=summary`／`mcp__rocqwash__exp_list`（26 卡全索引·三症状串查无）／`mcp__rocqwash__prm_ledger --state --domain SETCI-RSI-INTEG-002`（**exit 9 typed**：该域零轮次记录·如实登记·INTEG-002 收口前无准入轮）／`mcp__rocqwash__exp_append`（dedup_tag miss·正常 append·**id=EXP-20261219-0033**）。
- 【不适用登记】（契约 §3·3）：`mcp__rocqwash__prm_pack`（本席非候选席·无 claim 可封膛）／`mcp__rocqwash__prm_score`（无盲判 rows）／`mcp__rocqwash__prm_route`（无本席 verdict×grade×confidence 三元组）／`mcp__rocqwash__tree_audit`（审计对象系 registry JSON＋findings md·零 .v/.lean 树面消费；替代形＝兄弟席已落盘 receipts·如 uploadfix `data/tree_audit-rsiwork-uploadfix-doctor.json` exit 0＋g7fp init tree_audit files=0 负发现）。技能自检句三读数（mcp_server selftest/套件线）未跑＝零 CPU 律禁 CPU 功·如实登记不跑。
- CLI-face 登记：python -I 只读解析（md5/JSON parse/字节前缀证明/ledger 紧凑提取）＝解析动作非 rocqwash CLI 活调；grep/find/ls/wc/md5sum＝目录与文本普查；首动作 glob 空匹配已登记（§一）。
- PRM 反馈＝`findings/prm-feedback/registry-int-integ002.json`（prm_feedback={path, count:5}·5 面 5 调用）。

—— registry-int 落盘 2026-12-19 · 入册 1 类（E12）· 留置 2 形 · registry 1d734062…→494af4e9…·anchors 刷新归波主 ——
