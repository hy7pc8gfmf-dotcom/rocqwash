# rx-librarian（处方库建设席）工作记录 · SETCI-RSI-CANON-001 · 2026-12-19

**判定行：prescriptions.md v1 已铸＝10 条全链处方（必收 7 条全数入列：RX-01 weighted RECAST／RX-02 gate5 对照件双布局／RX-03 env 注入／RX-04 超时 S14／RX-05 prereg 绑定／RX-06 侧车三查／RX-07 亡径探测；另收 RX-08 dep-precheck·RX-09 头形 lint·RX-10 rendition-pin）＋候补 4 行（E3/E4/E7/E9）；状态构成＝炉验 4（RX-01/02/03/07）＋移除即复红形 2（RX-05/10）＋PROVISIONAL 4（RX-04/06/08/09）；E1-E11 覆盖＝全链 7 类＋候补 4 类＝11/11；零 CPU 全程持守（零编译零提取零认证·唯一写面＝prescriptions.md＋本记录＋prm-feedback 三件 ask 命名产出）。**

## 〇 · 第零步申报

**第零步：已载 rocqwash-mcp-calling（mcp__rocqwash__skills_get 全文）＋mcp__rocqwash__capability_index（mode=summary·活名册逐器行）＋已读卡×0（rocqwash exp_list 全索引 26 卡逐卡比对·查无对症卡·如实登记）＋已读波令（findings/WAVE-ORDER-CANON-001.md 全文）与正典（CANON.md 全文）。**

- 经验检索症状串〔处方库判例三段链／born-clean RECAST／gate5 对照件／env 注入／S14 提帽／prereg 绑定／sidecar 三查／亡径探测〕：26 卡逐卡扫描——最接近者 `ENG-pitfall-numbers-are-local`（坑册编号是局部坐标·检索靠症状串）为**检索方法律**非本席病卡；**查无对症卡·如实登记**（遵索引 hint 未 re-list）。
- 首动作逐字跑（波令命令）：`python -I -c "import os;print([f for f in os.listdir(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216') if f in ('CANON.md','prescriptions.md','errors','bank')])"` → `['bank', 'CANON.md', 'errors']`——**prescriptions.md 开工前不在盘**＝本席新建合规（只许新建）。

## 一 · 处方清单（prescriptions.md 索引复制＋状态面）

| 号 | 名 | 病类 | 状态 | 验证腿一句话 |
|---|---|---|---|---|
| RX-01 | born-clean RECAST 判例形（五条） | born-clean violation | 炉验 | PRB3 weighted 7 magic→8af5c2f（Id 头·exact tt 7→0·id_refl 27）→run#81 L1428-1429 0/0；splits/balanced/R1 应用预言待 cand-005 |
| RX-02 | gate5 对照件寻径与双布局解析 | E1+E6 | 炉验（E6 腿 open） | 4297fe2（+1 行 9.3 根）→#76 CONTROL-ABSENT 红→#77 SELF-HIT PASS 绿·同位单变量 |
| RX-03 | yml 步 env 注入律 | E2 | 炉验 | 4297fe2 yml +4 行 COQLIB/ROCQLIB→#77 同位绿 |
| RX-04 | 超时提帽 S14 律 | E5 | **PROVISIONAL** | 无提帽炉实例（open-class·b3 pending）；律面＝contract timeout_change_law 冻结条在效 |
| RX-05 | prereg 绑定裁定时点律 | E8 | 移除即复红形（非编译炉面·如实） | 在位形 OBS001 三方 md5 一致＋缺席形 inv119 E8 RED（GAP-[INV119]-4） |
| RX-06 | skip 侧车三查验真 | GAP-1 | **PROVISIONAL** | cand-003 pending（qualified_furnace=null·expires 2026-12-24） |
| RX-07 | 亡径残留探测 | E1 | 炉验 | E1 fixed 20261216 commit 4297fe2·RX-02 同链 |
| RX-08 | born-leg 依赖预检 | E10 | **PROVISIONAL** | E10-c 预注册→skirtprep 病例落地（必要性）；截红效果待炉 |
| RX-09 | 语句面头形 lint | E11 | **PROVISIONAL** | b84-b88 病例落地＋gate4ext 过≠编译过判例；lint 效果待炉（expires 2026-12-26） |
| RX-10 | 判据基准面律（rendition-pin） | GAP-[PA002]-1 | 移除即复红形 | 旧 CRLF pin 5 件恒假红＋dated 修正案 2026-12-17（origin-blob face） |

E1-E11 覆盖核：全链处方 7 类（E1→RX-02/07·E2→RX-03·E5→RX-04·E6→RX-02 open 腿·E8→RX-05·E10→RX-08·E11→RX-09）＋候补 4 类（E3/E4/E7/E9）＝**11/11 类在库有位**（全链或候补行），无静默缺类。

## 二 · 素材锚全表（本席实读·全部锚行号为实读行号）

| 素材件 | 本席读法 | 处方消费 | 关键锚 |
|---|---|---|---|
| errors/registry.json（全文 96 行） | Read 全文 | E 类锚全表：E1 :6-12／E2 :14-20／E3 :22-28／E4 :30-36／E5 :38-45／E6 :47-53／E7 :54-60／E8 :62-68／E9 :70-77／E10 :78-85／E11 :86-92 | E1/E2 status fixed 20261216 commit 4297fe2（:11/:19）·E5 open-class b3 pending（:44）·E8 dated 澄清 2026-12-17（:67）·E10/E11 registered 2026-12-19（:83/:91） |
| findings/mod-forensics-002.md（全文 120 行·含勘误块） | Read 全文 | RX-01 主判例链＋禁手五红线＋GAP 两道 | 判定行 :3·三通道表 :33-47·判例三段 :53-55·逐件判语 :63-68·共性根因 :70·五条处方 :74-78·8af5c2f 三红线清白 :82·六件仍红 :83·GAP :88-89·勘误块（setgate-b3.md:256-258 正本锚）:113-117 |
| data/advisory-obs002/advisory-obs002.md（全文 212 行） | Read 全文 | RX-01 细化（位点行号·最小 diff D1-D3）＋RX-10 禁令 | 判定行 :9·逐行重锚验 :17-24·§1.0 三段表 :30-43·§1.1 balanced :45-58·§1.2 splits :60-67·§1.3 R1 :69-75·§2 判据读数 :79-95·§3 对照表 :99-112·§4 D1-D4 :116-181 |
| bank/distill-obs002.md（全文 55 行） | Read 全文 | RX-01（§一 born-clean 处方律）＋RX-10（§二 rendition-pin）＋禁手（§三 baseline 纳 pin）＋供给边（§四） | §一 :14-18·§二 :20-23·§三 :25-27·§四 :29-31·§五 :33-38 |
| bank/distill-obs001.md（全文 54 行） | Read 全文 | RX-04（噪声分层）＋RX-05（盲性纪律）＋RX-06（基线滚动） | §二 :19-24（盲性 :24）·§三 :26-30（基线滚动 :30）·§四 :32-37（E5 素材 :36·GBK 律 :37） |
| bank/distill-integration-20261219.md（全文 91 行） | Read 全文 | RX-05（E8 传播律＋四家复发实勘）＋RX-08/RX-09（born-leg 伤情） | §一.1 :21-28·§一.2 :30-35·§一.4 :44-49·回流表 :51-67 |
| data/advisory-obs001/advisory-obs001.md（全文 149 行） | Read 全文 | RX-02/RX-03/RX-07（§2 炉实证背书）＋RX-04/RX-06（§3/§4） | 判定行 :7·命中表 :15-25·E8 盲性 :29·pack 三方一致 :33·§2.1 diff 三方互证 :52-60·§2.2 炉证链 :62-70·§2.3 错误类闭合 :72-74·§3 cand-003 :84-109·§4 :113-146 |
| findings/WAVE-ORDER-OBS-001.md（全文 11 行） | Read 全文 | OBS001 卷锚（零 CPU 律 :4·映射对象 :5·候选 :6） | — |
| findings/WAVE-ORDER-OBS-002.md（全文 10 行） | Read 全文 | OBS002 卷锚（红炉画像 :3·使命② born-clean 律四a 判例 PRB3 :4） | — |
| findings/WAVE-ORDER-CANON-001.md（全文 10 行） | Read 全文（第零步③） | 验收律 :6（处方≥6 条全带判例链）·谱系 :7 | — |
| CANON.md（全文 42 行） | Read 全文（第零步③） | 库正典地位 §三 :31-34·准入律 :34·R4 引用律 :26·R7 升正典 :29 | 正典律 :3·裁决序 :4 |
| contract.json（全文 99 行） | Read 全文 | TRIPLE CHECK :61·no_gate_weakening :62·timeout_change_law :63·noise_write_authority :67·pin 表 :33-44·修正案 :28-31·canonical_law :52 | gate7 baseline pin bad5d73a… :42·pin_face origin-blob :34 |
| bank/infrarsi-notes.md / infrarsi-repo-notes.md / README.md | Bash head/grep 抽查（§21.14/S14/rc=124/TRIPLE/GAP-37 零命中·论文笔记面与本席病案链无涉） | 不消费（如实登记） | bank/README.md 蒸馏纪律全文 |
| findings/prm-feedback/mod-forensics.json | Read 全文 | prm-feedback 八字段形状对表（schema setci-rsi-prm-feedback/1） | fields_contract :4 |

**转引面申明**：run#81 job log（10_gate7…txt L1428-1429/L1430/L1460-1463/L1475）与 watch-obs-77.md（L4575/L5005/L5006/L4549-4553/L3068）原行本席**未直读**（零 CPU·转引 mod-forensics-002.md 与 advisory-obs001/002 两席独立读数互证）；处方内逐处注明「转引」。setgate-b3.md:256-258／rsi-doctor.md:6,68,45,56／stage-dep.md:34-43／doc-obs.md:9 为卷内转引（经 mod-forensics 勘误块与 distill-integration 转引）。

## 三 · 【不适用登记】

- **tree_audit**：不适用——本席零编译零树面动作（波令原文零 CPU 律·mod-forensics-002.md §零同判先例）。
- **prm_pack／prm_score／prm_route／prm_ledger**：不适用——处方库建设席无 blind-judge pack 可铸、无 calibration rows 可评、无 judge triple 可路由、无校准轮可记账（mod-forensics.json §not_a_ledger_append 同形）；PRM 反馈按八字段契约落 findings/prm-feedback/rx-librarian.json（反馈环落盘件·非 ledger append）。
- **net_diag／net_probe**：不适用——本席零网络动作（全素材在盘）。
- **gh api**：本席未用（全素材已在本战役盘面·registry/advisory/mod-forensics 已携 API 取证面）——非缺位登记（gh 缺位判例见 mod-forensics-002.md §零·本席无需网络取证故未触发）。

## 四 · 【CLI-face 登记】

- Bash 全部只读：首动作逐字 `python -I -c os.listdir…`（波令命令·清点）；`find`（盘面清点）；`grep -n`（bank 笔记 §21.14/S14 检索·零命中如实登记）；`head`/`cat`（bank 三件抽查）。python -I 仅作清点（首动作逐字令·非解析）。
- 写盘动作全部为 ask 命名产出件：①prescriptions.md（新建·唯一库面）②findings/rx-librarian.md（本记录·ask 任务⑤命名）③findings/prm-feedback/rx-librarian.json（PRM 反馈·ask 命名）。零越权写。

## 五 · MCP 消费登记

- `mcp__rocqwash__skills_get` ×1（rocqwash-mcp-calling 全文·第零步①）
- `mcp__rocqwash__capability_index` ×1（mode=summary·第零步①）
- `mcp__rocqwash__exp_list` ×1（全索引 26 卡·症状串查无·如实登记）
- `mcp__rocqwash__exp_append` ×1（波级行·batch=SETCI-RSI-CANON-001·actor=rx-librarian·见回执）
- prm_pack/prm_score/prm_route/prm_ledger：不适用（§三理由在案）

## 六 · verified / notCovered

- **verified**（本席实跑实读）：首动作逐字命令＋读数申报（prescriptions.md 开工前不在盘）；第零步四道全（skills_get/capability_index/exp_list/WAVE-ORDER-CANON-001＋CANON 全文）；素材面 12 件全文 Read＋3 件 Bash 抽查（锚全表 §二）；prescriptions.md 铸造（10 条全链＋4 候补·每条三段链＋适用签名＋禁手清单＋出处锚）；本记录＋PRM 反馈件落盘；exp_append 记账。
- **notCovered**（如实）：①炉日志原行与 watch/poll 原行未直读（转引两席互证·零 CPU 律）②RX-01 应用面（splits/balanced/R1）与 RX-08/RX-09 lint 的炉验归后续波（cand-005 expires 2026-12-24·cand-skirt-201 P1 expires 2026-12-26）③RX-04/RX-06 升正典处方待验证实证④E3/E4/E7/E9 候补升全链待各自病案＋处方态＋验证实证⑤prescriptions.md 的对抗审（canon-reviewer 席职权·本席不代）⑥外发包 v4 快照刷新（remint 席职权·本席零触）。

## 七 · 经验沉淀（exp_append 内容·batch=SETCI-RSI-CANON-001）

- tool：rx-librarian
- points：处方库 v1 铸成——判例三段链（病灶→处方→验证）为条目骨架；准入律双支（炉对账或移除即复红）落为状态机（炉验 4／移除复红形 2／PROVISIONAL 4）；转引面（炉日志原行）逐处注明「转引」不冒直读；PROVISIONAL 判据＝验证腿缺即标·律面在效与条目验证腿分离（RX-04/RX-06 契约冻结条在效但条目 provisional）。
- evidence：D:/ComplexAnalysis/attn/_setci-rsi-20261216/prescriptions.md＋findings/rx-librarian.md §二素材锚全表
- batch：SETCI-RSI-CANON-001
- actor：rx-librarian
- dedup_tag：setci-rsi-canon-001-rx-librarian-prescriptions

—— rx-librarian 工作记录落盘 2026-12-19 · 零 CPU 全程 · 锚全表在 §二 ——