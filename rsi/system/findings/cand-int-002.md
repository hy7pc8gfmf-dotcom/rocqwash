# cand-int-002 · SETCI-RSI-INTEG-002 · 候选回流席报告（零 CPU·快照制·add-only）

席位：cand-int（活家址写权面＝仅限新增 `candidates/` 件；全席零编译/零提取/零认证/零推送）。
快照时点：分家源面本席实读 2026-12-19 16:24–16:29+08（inventory 普查窗 08:12:05Z 之后约 8h＝履行 O1「回流席整合时必须重读各家」纪律，全部指纹重测非转抄）。

## 判定行

**新候选回流成立——回流 3 件逐字节落盘活家址 candidates/（cand-prsi-401.json／cand-prsi-draft.json／cand-res87-301.json·落盘 md5＝源 md5＝inventory 钉值三重一致·JSON 可解析·既有 8 面零触碰）；剔重执行＝56 份跨窝拷贝同名同 md5 全剔＋inv119 cand-101 陈旧变体（eafa25c1≠活面 2f6c8f4c）不回流；source 家址字段 0/3 未插＝三源件顶层均已带步溯源 `source` 键（401:81／draft:61／res87-301:95）＝GAP-[INTEG001]-[2] 同款冲突复发，按判例逐字节落盘＋blocker 在案（禁覆写禁重复键禁自造键名），家址溯源三面承载（本报告 §三映射＋prm-feedback 件＋ledger-int 席 prov 面）。**

## 一、第零步四道（开工申报）

1. **技能载**：`skills_get(rocqwash-mcp-calling)` 全文＋`capability_index(mode=summary)`（94 器活名册）。
2. **经验检索**：`exp_list` 全量 26 卡——症状串『回流整合』『cross-home』『分家』**零命中＝查无如实登记**（连续第三席零命中）；邻卡实读 2 张：`ENG-certificate-inheritance-on-byte-identity`（字节同一先继承——本席剔重工序依据）＋`ENG-verify-fingerprint-before-citing-canonical`（引用前实测指纹——源 md5 重测依据）。
3. **波令**：`findings/WAVE-ORDER-INTEG-002.md` 全文（使命②新候选入册；谱系＝INTEG001 判例全链复用）。
4. **契约**：`contract.json` 全文——**amendments 三案**：2026-12-17（pins 改 origin-blob md5）／2026-12-19（cross-home：ledger 加可选 prov {source_home,integrated_at}·baseline 1400→1463）／2026-12-19b（canonical law：CANON.md 程序法在役）。**无任何一案授权候选件别名键**（source_home 仅限 ledger prov 面）。

## 二、新候选清单（inventory×本席实扫双重确认）

inventory `data/integ-inventory-002.json` `new_candidates`＝恰 3 件；本席回流时点 9 窝全重扫（`ls` rsi-work/candidates/＋home 级 data/ 面）＝**零增量、零减量、恰符**：

| # | 件 | 原分家家址（source 语义值） | 源落点 | md5（本席重测＝inventory 钉值） | 字节 | 状态 |
|---|---|---|---|---|---|---|
| 1 | cand-prsi-401.json | `D:/ComplexAnalysis/attn/_setci-push-rsi-20261219` | rsi-work/candidates/ | 42b8af05ff995f5b7c464440cf929c60 | 9570 | finalized（oj-prsi 2026-12-19）＝波令已知新面 |
| 2 | cand-prsi-draft.json | `D:/ComplexAnalysis/attn/_setci-push-rsi-20261219` | **家根 data/**（rsi-work 之外） | be9ce9ea986a878ca87a56a2a162a9cc | 6093 | draft＝401 前身（byte-spine 同·status 互证）＝波令已知新面 |
| 3 | cand-res87-301.json | `D:/ComplexAnalysis/attn/_m2s317-res87-data-20261219` | rsi-work/candidates/ | 0767f170d0fd9f805d0b2e33309dbace | 9995 | report 件（L4 行 verdict=no-advance-claimed·judge_pack 9a84bb0a…）＝实扫新面 |

## 三、剔重执行（与活家址现存件 md5 对比）

命令：`python -I` 全窝 glob（rsi-work/candidates/cand-*.json＋data/cand-*.json）逐件 md5 对活家址同名件表（活面 7 件 md5 本席独立重测＝inventory `live_baseline.candidates_md5` 逐字一致）：

- **同名同 md5＝56 份跨窝拷贝全剔**（cand-001..005 全 9 窝＋cand-101 六窝 5 份＋cand-skirt-201 六窝 5 份）——零回流。
- **同名异 md5＝1**：inv119 `cand-101-inv119-wound-prescriptions.json`（eafa25c1…/11015B）≠活面（2f6c8f4c…/11083B）＝**陈旧变体，不回流**（inventory `cand_variant_notes`：inv119 载 pre-finalization 面·活家址＋skirtland 系五窝载 finalized 面·回流以活面为准）。
- **名不在活家址＝3**＝上表三件→全量回流。
- 对账：活家址 cand 件 7→**10**（＋README 共 11 面）。

## 四、落盘与四重验证（16:29:14+08）

方式：`python -I` 二进制读源→写活家址（无文本变换）。验证实测：

1. **落盘 md5＝源 md5＝inventory 钉值**：三件全 True（cand-prsi-401 42b8af05…／cand-prsi-draft be9ce9ea…／cand-res87-301 0767f170…）。
2. **字节数等**：三件 len_match True（9570/6093/9995）。
3. **JSON 可解析**：三件 `json.loads` 过；id 实读＝cand-prsi-401-upload-channel-retry×2（401 与 draft 同 id·status 面互证）＋cand-res87-301。
4. **既有面零触碰**：落盘前 8 面（README＋7 cand）md5 表与落盘后逐件相等＝add-only 律成立；目标名预检不存在（零覆写）。

## 五、source 字段冲突＝GAP-[INTEG001]-[2] 复发（blocker·fail-loud）

三源件**顶层均既有 `source` 键**（步溯源语义·非家址）：

- cand-prsi-401.json:81＝`"source": "SETCI-PUSH-RSI-20261219 packcaster seat (CP1 draft) + oj-prsi judgment seat (CP4/CP5 finalization); PRM pack spec writer data/_writer-pack-spec-prsi.py"`（另 :44 嵌套 evidence.source）
- cand-prsi-draft.json:61＝`"source": "SETCI-PUSH-RSI-20261219 packcaster seat (CP1 diagnosis-closeout, PRM pack spec writer data/_writer-pack-spec-prsi.py)"`
- cand-res87-301.json:95＝`"source": "RES87-DATA-20261219 report step (rsi-cand-res87)"`

按令插 `source`＝家址须**覆写既有键**（违「其余字段逐字保留」）或产**重复 JSON 键**（坏形）；别名键（source_home）无 dated 授权自造＝违 INTEG-001 判例「本席禁自造键名」。**INTEG-001 同款冲突**（cand-skirt-201）已立 GAP-[INTEG001]-[2]＝判定席 _oj-integ001.md 确认「fail-loud 不毁数处置正确·待波主二选一（a 维持现状/b dated 令改键或授权别名键）」——**裁定至今未落**（本席开工重查 contract amendments＋INTEG-002 波令均无）。故本席沿用判例：三件逐字节落盘·source 家址标注暂缺位·家址溯源三面承载：①本报告 §二映射表（含源落点精确到 data/ vs rsi-work/）②`findings/prm-feedback/cand-int-integ002.json` ③ledger-int 席已回流行 prov={source_home} 面。**blocker＝GAP-[INTEG001]-[2] 由 1 件扩为 4 件（＋本波 3 件）·仍待波主二选一。**

## 六、MCP 消费登记

- **实弹（MCP 面）**：`mcp__rocqwash__skills_get`／`mcp__rocqwash__capability_index`(summary)／`mcp__rocqwash__exp_list`／`mcp__rocqwash__exp_get`×2／`mcp__rocqwash__exp_append`（batch=SETCI-RSI-INTEG-002·actor=cand-int·id=EXP-20261219-0031）／`mcp__rocqwash__prm_ledger`（读面：`--state --domain SETCI-PUSH-RSI-20261219`＝admitted·last_round=SETCI-PUSH-RSI-20261219-oj-prsi-cp4cp5——cand-prsi-401 上游判定独立复读成立；`--state --domain SETCI-RSI-INTEG-002`＝exit 9 本波域无 admission 轮·typed 数据）／`mcp__rocqwash__usage_audit`（本报告粘性四命题扫描）。
- **【不适用登记】**：`prm_pack`（本席无自有候选主张可打包——PRM 五点链属 candidate/judge/apply 步；回流件内嵌 PRM 面逐字节携带）；`prm_score`（无盲判行可评）；`prm_route`（无 verdict×grade×confidence 三元组）；`prm_ledger --append`（本席写权面＝candidates/ 件·非 admission 面）；`tree_audit`（零 .v 树面消费·零 CPU 律）。
- **【CLI-face 登记】**：`python -I`（inventory 解析＋md5 全表＋二进制拷贝＋四重验证＝解析/拷贝面·非 rocqwash 工具 CLI 活调）；`ls/md5sum/stat/grep`（清点·指纹·mtime·键冲突实测）；gh api 零调用。

## 七、观察（fail-loud）

- **O1'** 在飞纪律：回流时点全 9 窝重扫与 inventory 普查窗恰符（候选面零漂移）；落盘 pre/post 计数疑云一次（pre=8 乃 README 计入）已当场澄清＝无并发写入。
- **O2'** cand-prsi-draft（6093B）与 cand-prsi-401（9570B）同 id 双面落盘＝波令点名两件均入册；**admission face＝finalized 401**（survey §三·inventory note 同），draft 为前身存档面——评审消费以 401 为准。
- **O3'** cand-res87-301 内嵌 PRM 面（judge_pack_md5 9a84bb0a…·no-advance-claimed→机械 L0 路由语义）逐字节携带；keep/discard 归盲判/波主——本席只整合不评判（依附 PRM 律）。
- **O4'** 活家址受护面（ledger.jsonl/errors/noise/既有候选件）零写入零触碰＝写权面纪律成立。

—— cand-int-002 落盘 2026-12-19 16:3x+08·add-only·快照制·零 CPU ——
