# 波收口卷 · oj-mint（CP④⑤判定席）· SETCI-RSI-MINT-20261216

> 落盘 2026-12-17 00:2x +08:00。本席＝判定收口（score→route→ledger→--state 自证→本卷）。判定零自设评判——全部读数出自 MCP PRM 面实弹与本席盘面复测；红发现是数据，如实入账。

**判定行：绿判成立（WAVE-ORDER §3 六要件全过）＋偏差全量如实登记——模板五查全绿（本席独立复跑）／pin 实测全对（本席 9 点重测符 pin）／登记册签名 7/7 符合预期／noise.json nStar=4≥1 有据（8 炮账＋.vo 实物）／PRM 链 admitted（score rc0·agreement=1.0·false_green=0·zero_tolerance_ok=true→route release→ledger append id=…9300bf92→--state 复读 admission_state=admitted）／收口卷即本件。红面登记在案：CP②盲预注册时戳核＝红（GAP-37）＋GAP-[RSI-MINT]-[1..40]＋_THERMAL_HARDFAULT 环境旗在挂（G3 持续≥3h·决定权在用户）。**

---

## 0 第零步申报（工单四道）

**第零步：已载 rocqwash-mcp-calling＋rocqwash-net-ops（skills_get 全文×2）＋capability_index(mode=summary 活名册)；已读卡×26（exp_list 无滤全量索引；工单症状串『RSI』『冻结面pin』『温控探测』『模板校验』tag 过滤 4 调＝全 0 命中·absence_confirmed·查无如实登记·零 exp_get）；已读波令 findings/WAVE-ORDER.md 全文（34 行）。** 点名件全读：prereg-mint.json＋prereg-mint.route.json＋data/ 四实测件（pins-live／registry-verify／template-verify／net-probe）＋noise.json＋findings/（doc1／doc2／tmpl2／contract-critique）＋bank/infrarsi-notes.md（工单列于 findings/ 名下，实物在 bank/——路径注记如实）＋contract.json＋errors/registry.json＋CHARTER.md＋bank/registry-card-links.json＋data/pack-mint.json＋tmpl1.md（模板面旁证）＋prm-feedback 13 件样形。

## 1 判定总表（工单验收逐项）

| # | 验收项 | 读数 | 本席实证 | 判 |
|---|---|---|---|---|
| 1 | pin 全对 | pins-live.json overall_verdict=PASS·mismatch_count=0·8 项 P1-P8 | 本席重测 9 点：gate5 md5=`de29352b…`＝pin／yml md5=`0de98f10…`＝pin／HEAD=`4297fe2d3c23…`（前缀 4297fe2）＝pin／对照 vo 105484B `81b77eaa…` 双布局同字节（E6 同证）／两舞步载荷 487B 在场（md5 对 pins-live 符）／温度哨兵在场／coqc.exe 在场 | **过** |
| 2 | 登记册签名符合预期 | registry-verify.json 7/7 not-fire·expectation_verdict 全 consistent·verdict_line 全录 | 逐类核读 E1-E7（fire=false＋预期比对）；盘面重证 E1/E6（vo 双布局同 md5）／E7（载荷对·两模板字面 push=0 由 reg1 记录）／scan_basis 双 md5 本席重测符 pin | **过** |
| 3 | nStar≥1 有据 | noise.json n_star=4·n_star_probe_log 8 行·n_star_note 判据全文 | work/ 实物在盘（probe1-4.v＋.vo 591B×4＋炮日志＋采样日志）；红炮 2 发＝波令逐字探针内容缺陷（`:= 1.` 在 -noinit 无数定界符）fail-loud 登记后改核语法零依赖形重跑——判据（占用≤97%＋温度不破 TL98）全窗满足（max 53%／97C） | **过** |
| 4 | 模板五查全绿 | template-verify.json：禁词全 0／phase=6＋席名唯一／world.run 字面／引号 odd=0／bash 展开 0；dryrun 成对桩全绿；L2 如实申报 | 本席独立复跑：禁词组合 grep=0／awk 引号 odd=0／bash 展开 grep=0／phase 计数=6／world.run 3 站全 `python` 字面量——五查全数独立复证（target=contract.paths.template=wf-setci-rsi.dwf.ts） | **过** |
| 5 | PRM 链 admitted（或如实 non-admitted 无红） | 本席 CP④⑤ 实弹 | prm_score rc0→route release→ledger append→--state 复读 admitted（§5 读数全录） | **过** |
| 6 | 收口卷落盘 | 本件 | findings/_wave-mint.md | **过** |
| ★ | 工单加检：CP②盲预注册时戳先于各实测件 mtime | prereg-mint.json judged_at=2026-12-17T00:06:11+08:00；文件 mtime 00:10:18.844 | stat 实测五实测件 mtime 全在 12-16 23:19:53–23:53:07——prereg **晚于全部五件** | **红→GAP-37** |

## 2 四实测件读数（逐件）

1. **data/net-probe.json（net0 波前闸）**：MCP net_probe 第 3 发 rc0（前两发 typed 拒答如实录）——2/2 轮×3/3 端点全 200（github.com/api/raw）@15:18:03Z/15:18:09Z·verdict all-up→**wavefront OPEN**；stable_window schema/CLI 两形皆不可用漂移已产票（EXP-20261216-0029）。
2. **data/pins-live.json（pin1）**：8 项 P1-P8 全 MATCH/PRESENT/WIRED-PRESENT/GREEN-ZERO；P7 GPG 签名验证 Good signature（trustdb 警告登记为数据）；P8 tree_audit gates 树 GREEN-ZERO（报告 data/tree-audit-gates.json）；scope_register 两项如实划界（语义面/可变面非本席）。
3. **data/registry-verify.json（reg1）**：E1-E7 逐类 fire=false·预期全符；扫描字节＝冻结字节（双 md5 本席重测符）；E1/E2 fixed 态获盘面证实（HEAD 4297fe2 提交主题即 gate5 对照件修复）；lessons 三条（扫描器正则缺陷修工具重测不修数／node 全机缺席→tmpl1 勘位解决／E6 布局 B 仅 os.walk 可达观察项）。
4. **data/template-verify.json（tmpl1）**：§五正形 wrap→strip→Function=PARSE-OK（node v24.22.1 勘位于 actions-runner externals）；五查全 0 全绿（grep＋python 双证；本席第三证复跑全符）；dryrun 成对桩（success 正控 6 相 10 ask／fail-init 负控硬 return）全绿；L2 stub-facade 如实申报（非真实宿主执行）；偏差 D1（交付相无 ask）D2（指命命令形红·非模板体红）登记。
5. **noise.json（doc1＋doc2）**：写手活（全窗 age 1.3–9s＜120s·PID 11848 唯一）；idle 钳位 3/3=97C≥97→温度线=98（contract.json:54 机械规则·839ae588 终裁）·用户令 97° 偏差 fail-loud 登记；n_star=4（8/8 炮界：2 红内容缺陷＋2 绿 K=2＋4 绿 K=4·K=8 未测＝有界安全地板非上界）；`_THERMAL_HARDFAULT` 在挂（20:49:05·G3 持续·散热硬件退化建议保养）如实转报。

## 3 CP② 盲预注册核（工单点名·红面）

- prereg-mint.json：FC-FORECAST·forecast=MATCH·grade=G2·confidence=MED·pack_md5=`736f33a396703c91834fcdd2e02e947a`·ground_truth=null·predicted_route=spot-check。本席 md5sum 实测 data/pack-mint.json＝`736f33a3…` **逐字相等**——prereg 所判即此包，包锚成立。
- **时戳核＝红**：judged_at（00:06:11）与文件 mtime（00:10:18.844 +0800）均晚于五实测件 mtime（23:19:53.454／23:28:41.659／23:35:06.833／23:49:11.891／23:53:07.607 +0800）——工单定义的核验不成立。性质：对**实测件**的盲性已失（prereg rationale 直引四件判定行）；对 **ground-truth label** 的盲性保留（label 由本席工单④机械裁定，晚于 prereg 00:06→本席 00:1x）→ 盲预注册在「label-blind」意义上成立、在工单「先于实测件」意义上不成立；两义并存如实入账＝GAP-37（波序编排面：CP② 实际居 CP① 之后、判定席之前，非「先于实测」位）。
- 盲判分歧（校准数据·不作掩盖）：预测 G2/MED/spot-check vs 本席盲判 G1/HIGH/release——预测方向（MATCH）一致；分级分歧源于证据基差（预测仅见包 16 行·本席另有逐项独立重测＋nStar 实物佐证）。divergence=1×2 已入轮记录 metrics。

## 4 GAP 入账（工单任务②终审·真问题全数入账）

终审口径：每条对正本文件重锚（本席实读/实跑），confirmed＝真问题。contract-critique 23 条全数 confirmed（0 条驳回）；tmpl2 毛病条 13 条全数 confirmed（锚点本席 sed/grep 逐条实证）；本席自发现 4 条。共 **40** 条。

### 甲·契约面（contract-critique K1-K6·全 confirmed）

| GAP | 源 | 一句话 | 终审锚 |
|---|---|---|---|
| GAP-1 | K1 | skip 侧车只查在场不查真（echo 任意串即满足·compiled=N 无基线钉） | contract.json:40 |
| GAP-2 | K2 | noise.json 写权未冻给 doctor·timeout_change_law 开关无人守门（现势 nStar 已由 doctor 席填·结构洞仍在） | contract.json:42/68·noise.json |
| GAP-3 | K3 | pin 覆盖缺口：gate1/4ext/6/7 脚本＋舞步载荷＋模板＋候选 README 均无 pin | contract.json:27-29（仅钉 gate5） |
| GAP-4 | K4 | 契约/宪章/登记册自身无 pin（冻结面不冻自身） | contract.json 全文无自摘要 |
| GAP-5 | K5 | keep/discard 环先于 claim 无仲裁＋ledger schema 未冻 | contract.json:60·ledger.jsonl 0 字节（本席 ls 实证） |
| GAP-6 | K6 | progress_law「携带」≠「被核」（无人复点） | contract.json:45 |

### 乙·契约面（O1-O9·全 confirmed）

| GAP | 源 | 一句话 | 终审锚 |
|---|---|---|---|
| GAP-7 | O1 | 主轴 red-rate/MTTR 全文无公式（指标定义即评判面） | contract.json:5 |
| GAP-8 | O2 | 七条不变量五条无入册错误类（skip 伪造/noise 篡改/假进度/哨兵死/盲性泄露/违式） | errors/registry.json 仅 E1-E7 |
| GAP-9 | O3 | S14 未定义原语（三处引用零定义·本席 grep：registry×2/CHARTER×1/contract×1 全为引用） | 同锚 |
| GAP-10 | O4 | 记忆环 7/7 exp_card=pending-link（bank1 已交 ZERO-HIT 链面＝缺卡是缺席数据非 falsification；卡须铸造） | errors/registry.json 全行＋bank/registry-card-links.json |
| GAP-11 | O5 | ledger 行 schema 未冻（0 字节无实例·首行前必须冻） | contract.json:67 |
| GAP-12 | O6 | registry status 三种自由文本并存无冻枚举 | registry.json:11/27/43 |
| GAP-13 | O7 | 绿判四证埋在操作串内不可机检 | contract.json:49 |
| GAP-14 | O8 | CHARTER 四反制 vs contract 六不变量漂移·progress_law 于 CHARTER 缺席（本席读 CHARTER 全文证实 4 行表） | CHARTER.md:26-29 |
| GAP-15 | O9 | judge/ candidates/ 读写权未冻·CP② 盲性仅 words（本波 GAP-37 即其实例） | contract.json:70/72 |

### 丙·歧义面（A1-A8·全 confirmed）

| GAP | 源 | 一句话 |
|---|---|---|
| GAP-16 | A1 | skip 列表双读（可变面授权 vs 缩树禁令）无 precedence 句 |
| GAP-17 | A2 | 钳位<97 分支未裁（现势钳位=97 走了已裁支·未来暴露） |
| GAP-18 | A3 | STALE 确定性重编触发条件未定义 |
| GAP-19 | A4 | MISMATCH 入册 vs furnace-red 入册写权撞车 |
| GAP-20 | A5 | S2 gate5 扫描面 vs SELF-HIT 证据混用无定义句 |
| GAP-21 | A6 | E5「ambient+margin」margin 无公式（registry.json:42 本席重锚） |
| GAP-22 | A7 | 「≈90% 覆盖」描述 vs 阈值两读（CHARTER.md:11 本席重锚） |
| GAP-23 | A8 | push_law「GET reverify」比对目标未指·HEAD 上进后复钉无律 |

### 丁·模板面（tmpl2 M1-M12＋E4 残余·全 confirmed·锚点本席 sed/grep 实证）

| GAP | 源 | 一句话 | 本席实证 |
|---|---|---|---|
| GAP-24 | M1 | 候选缺席＝波静默绿（无硬闸）——**现势成立** | :104/:109＋candidates/ 零 cand-*.json（本席 ls） |
| GAP-25 | M2 | 防劫持四不变量 3/4 仅 prompt 层 | :115/:122 对照 CHARTER:27-29 |
| GAP-26 | M3 | 噪声地板缺席静默回落 5%（违 fail-loud 禁修数） | :115 `doctor.noiseFloorPct ?? 5`（本席 grep） |
| GAP-27 | M4 | agentsOk≥4 容 PRM 链断裂而波绿 | :164/:166（本席 sed） |
| GAP-28 | M5 | init 闸注释承诺 E1-E7 实现只 pin 两件＋定装路径不在闸 | :64 vs :75-77（本席 sed） |
| GAP-29 | M6 | 哨兵死只 log 不挡（逆 contract.json:56 freshness_law） | :93（本席 sed） |
| GAP-30 | M7 | round2 只回喂 keep（CHARTER:40 言 keep/discard）＋精修语义未定义 | :107-109（本席 sed） |
| GAP-31 | M8 | 看板六列只喂三态·失败席记 discard·三列死列 | :58/:120（本席 sed） |
| GAP-32 | M9 | OjOut.ledgerState 声明后全脚本零消费 | :38/:145（本席 grep/sed） |
| GAP-33 | M10 | S3 certify=placeholder·applied 单比特·applySeat.ok 不进波 ok | :150/:156/:166（本席 sed） |
| GAP-34 | M11 | PRM 反馈八字段 schema 模板/契约双缺定义（实义仅存 prm_ledger 工具契约） | :49·contract.json:63 |
| GAP-35 | M12 | 零 admit 波蒸馏与波级 exp 断供（在 if(admittedIds) 块内） | :147/:153（本席 sed） |
| GAP-36 | E4 残余 | 缺省 PATH 无 node＝五查解析面环境脆弱（本波内已由 tmpl1 勘位 node24 解决·残余为可复现性） | registry-verify lessons＋template-verify parse 节 |

### 戊·判定席自发现（4 条）

| GAP | 一句话 | 证据 |
|---|---|---|
| GAP-37 | CP② prereg 时戳晚于全部五实测件＝工单核验红（证据盲性失·label 盲性存） | §3 stat 实测全录 |
| GAP-38 | mint 运行模板 wf-setci-rsi-mint-20261216.dwf.ts（17,541B·本波实际 runner）未过五查（tmpl1 指命目标=契约模板；mint 模板仅 E3 内联块 ast＋reg1 push 字面=0 两面覆盖） | template-verify.json not_run 明录＋root ls |
| GAP-39 | rubric 版本链不一致：score=R-PRM-1.0（工具戳）／pack=R-PRM-1.2（默认戳）／fcast 受令 R-PRM-1.4——三面三值（fcast/pack1 均已登记·本席终审 confirmed 并按工具戳 R-PRM-1.0 入账） | pack-mint.json:3·FC-FORECAST.json:3·score 输出 metric_rubric |
| GAP-40 | census 漂移：prm_* 四面会话在册且**本席实弹三面全部 rc0**，而 census-tools.json 88 器零 prm 行——面为真·census 陈旧（xref pin1 DRIFT-CENSUS-PRM-FACES＋EXP-20261216-0029/0032；本席实弹即该票的决定性新证） | 本席 prm_score/route/ledger 三调 rc0 全录 §5 |

## 5 PRM 五点链自证（全 verbatim）

| 步 | 面 | 读数 |
|---|---|---|
| CP① 组包 | prm_pack（pack1 席实弹） | data/pack-mint.json rc0·16/16 证据 verify=ok·8 源卷 md5 pin·claimed_outcome=no-advance-claimed（机械 L0 路）；本席重测 pack md5=`736f33a3…`＝prereg pin 符 |
| CP② 盲预注册 | fcast1 | prereg-mint.json MATCH/G2/MED·ground_truth=null·route 件 spot-check；时戳红见 §3 |
| CP③④ 盲判＋score | **prm_score（本席实弹 rc0）** | `{schema: rocqwash-prm-score/1, metric_rubric: R-PRM-1.0, counts:{rows:1, decided:1, agree:1, match:1, false_green:0, false_cut:0, agreement:1.0, refusal_rate:0.0}, summary:{agreement:1.0, false_green:0, false_cut:0, refusal_rate:0.0, zero_tolerance_ok:true}, per_route seat-path: agree 1/1}`；rows=data/score-rows-mint.json（单行 MATCH/G1/HIGH/label=true/seat-path·label 机械裁定＝四件全过）→data/score-mint.json |
| CP⑤ 路由 | **prm_route（本席实弹 rc0）** | `{verdict: MATCH, grade: G1, confidence: HIGH, route: release, basis: "clean MATCH at HIGH confidence", ref:{chain_id: SETCI-RSI-MINT-20261216, step_no: "4", pack_md5: 736f33a3…, pack_ref: data/pack-mint.json}}`→data/route-mint.json（四信封全 stamp·无 MISMATCH/INSUFFICIENT 故无升格） |
| 准入环 | **prm_ledger（本席实弹 rc0×2）** | --append：`appended id=PRM-SETCI-RSI-MINT-20261216-SETCI-RSI-MINT-2-9300bf92 ledger=D:\ComplexAnalysis\rocqwash\docs\prm-calibration-ledger.jsonl`（轮记录=data/ledger-round-mint.json·八字段·pilot_n=13·verdict=admitted 按 score 如实）；--state 复读自证：`{"admission_state":"admitted","domain":"SETCI-RSI-MINT-20261216","last_round":"SETCI-RSI-MINT-20261216-ojmint-cp4cp5"}` |

## 6 诚实边界（非 GAP 的如实登记）

1. **登记册扫描面未全量重跑**：本席复核＝判定行级＋spot 重测（E1/E6 vo、E7 载荷、scan_basis 双 md5、载荷语义）；E2 yml 全步扫描／E3-E4 ast/py_compile／E5 timeout 审计的执行者为 reg1（其 executed 字段逐字在案），判定席不重复全量扫描——如需第三证可由后续席按其法重跑。
2. **nStar=4 是有界安全地板**：K=8 在 ≤8 炮帽内不可测（8/8 已满）；CoreN=2 固定绑核下 K 并发实际近串行（doc2 §四）——nStar 语义＝温控 v3 正典形下实测安全并发，非多核满载。
3. **_THERMAL_HARDFAULT 在挂**：G3 持续≥3h·散热硬件退化建议关机保养（旗文 20:49:05）——本席零编译未受制，但**下一波任何编译席开工前须知情**；处置权在用户/波主。
4. **noise.json status 字段仍为 awaiting-doctor**：doc1/doc2 两席读数均已落（n_star=4＋thermal 三字段）而 status 未翻——翻态权在 doc2/波主（doc1 明言不越权）；纯残面不碍验收。
5. **tmpl1 校验对象＝契约模板（contract.paths.template）**：mint 运行模板未过五查（GAP-38）——波序 tmpl1/tmpl2 行文义即契约模板面，工单验收项按此判绿；mint 模板缺口已入账待补。
6. **infrarsi-notes 路径**：工单机器卷列于 findings/ 名下，实物＝bank/infrarsi-notes.md（lit1·24,811B·NETRED 指纹表§0/§6 在件）＋bank/infrarsi-repo-notes.md——路径注记如实，内容面本席已读（五步机制/16 不变量/两级环/Tobit censored/NETRED 表）。
7. **pack 证据行单行 ±1 行漂移一处**：template_verify:28 引文实际在 :29（PARSE-OK 行）——prm_pack ±3 行漂移窗内·工具记 verify=ok；本席对照 Read 行号证实，如实注记。
8. **doc2 的 net_probe 两发 30s 超时**与 net0 rc0 并存＝不同时点/参数两探针（NETRED 各自如实登记）；波前闸以 net0 in-order reading 为准。
9. **本波零候选零 apply**：candidates/ 零 cand-*.json·ledger.jsonl 0 字节——绿判不含认证绿（green_claim_law 四证只在 apply·本波无）；校准 admitted 亦非候选准入。
10. **契约模板 L2=dryrun stub 面**：五查绿＋桩跑绿≠真实 CreateWorkflow runtime 执行（tmpl1 not_run 如实）——下一波实跑前 GAP-24/27/33 为必补项。

## 7【不适用登记】（rocqwash-mcp-calling §三·②律）

| 面 | 登记 |
|---|---|
| mcp__rocqwash__net_probe | 不适用：波前闸已由 net0 实弹（data/net-probe.json rc0 all-up·wavefront OPEN）；本席判定席零网络工作，无再发理由。未实弹。 |
| mcp__rocqwash__tree_audit | 不适用：审计对象＝.v/.lean 源树；判定席无树对象；pin1（gates 树）与 doc2（探针树）已实弹在案。未实弹。 |
| mcp__rocqwash__prm_pack | 不适用：CP① 已由 pack1 落岸（data/pack-mint.json·本席 md5 重测对 prereg pin 符）；判定席消费组包件，禁重铸覆盖。未实弹。 |
| mcp__rocqwash__gap_cluster | 不适用（非本席工单 MCP 清单）：GAP 入账按工单任务②以本卷 §4 GAP-[RSI-MINT]-[n] 表＋exp 账承载；gap_cluster 聚合留 rocqwash 仓面后续。未实弹。 |
| mcp__rocqwash__net_diag | 不适用：本席无网络红（零网络工作）。未实弹。 |
| 温控 v3（cpu_guard_v3.ps1 包裹） | 不适用：本席零编译零重算（纯文件读＋md5＋MCP 调用＋grep/awk/sed 只读）——温控律对象不存在。 |
| NETRED 25s×N | 不适用：本席零网络取件。 |

## 8 MCP 消费登记（黏性环）＋CLI-face 登记

**MCP 面（全实弹）**：skills_get×2（第零步①）｜capability_index×1（mode=summary 活名册）｜exp_list×5（全索引＋四症状串 tag·全 0 命中）｜prm_score×1（rc0·score 行＋data/score-mint.json）｜prm_route×1（rc0·release·四信封）｜prm_ledger×2（--append id=PRM-SETCI-RSI-MINT-20261216-SETCI-RSI-MINT-2-9300bf92＋--state 复读 admitted）｜exp_append×1（波级收口行·见回执）。

**CLI-face 登记**：git×1（rev-parse HEAD 重测·ask 点名项）｜python -I×3（md5 批测 pins/pack/在场性）｜grep/awk/sed/ls/stat＝只读工作区操作｜gh=0·curl=0·node=0·网络 CLI=0。

## 9 产出清单

- data/score-rows-mint.json（CP④ 盲判单行）｜data/score-mint.json（score 行·工具写）｜data/route-mint.json（CP⑤ 路由·四信封·工具写）｜data/ledger-round-mint.json（八字段轮记录）
- 校准账：D:/ComplexAnalysis/rocqwash/docs/prm-calibration-ledger.jsonl 新行 id=PRM-SETCI-RSI-MINT-20261216-SETCI-RSI-MINT-2-9300bf92（MCP 面唯一写通道）
- findings/prm-feedback/oj-mint.json（八字段反馈环）｜findings/_wave-mint.md（本卷）
- exp 账：batch=SETCI-RSI-MINT-20261216·actor=oj-mint 波级收口行（MCP exp_append）

—— oj-mint 落盘 2026-12-17·零自设评判·依附 PRM·fail-loud ——
