# ledger-int · SETCI-RSI-INTEG-002 · 账回流席报告（append-only·零 CPU·20261219）

席位：ledger-int（账回流席·唯一 append ledger.jsonl 权·零 CPU 律：零编译/零提取/零认证/零推送；唯一动作＝读文件/解析/append 落账）。
整合窗：2026-12-19T16:1x–16:24+08:00（兄弟沙箱可能在飞·快照制·整合时点重读各家 ledger＝INTEG-001 判例复用）。

## 判定行

**回流完成＝14 行新行 append 入活家址 ledger.jsonl（独立复算与 inventory 对账表全合：原始 92→活家址 12 行闸一 −78 聚 12 簇→批内闸二 −0→M=14→回流 M'=14），既有 12 行逐字节未动（append-only 字节前缀 6537B 断言 PASS），行数断言 12+14=26 PASS（回流后逐字首动作输出 26），14 行逐字段校验 9 键 schema 全守（missing=[] extra=[]），prov 全带＝统一两键 {source_home, integrated_at}（契约 2026-12-19 修正案 ledger_schema_frozen 面），行指纹二次自证＝九字段规范化 md5 对 inventory rows_to_integrate 14 条逐条合（fp9 序列等序零失配）。**

## 一、首动作与第零步申报

首动作逐字跑（回流前输出 `12`＝活家址 12 行·与波令一致；回流后逐字重跑输出 `26`＝12+14 断言 PASS）：

```
python -I -c "import json;rs=[json.loads(l) for l in open(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216/ledger.jsonl',encoding='utf-8') if l.strip()];print(len(rs))"
```

第零步四道：①`mcp__rocqwash__skills_get`(rocqwash-mcp-calling 全文)＋`mcp__rocqwash__capability_index`(mode=summary·92 器行)；②`mcp__rocqwash__exp_list`(tag=cross-home → count=0/total=26·『回流整合』『cross-home』『分家』症状串零命中·查无如实登记·连续第三波)；③`findings/WAVE-ORDER-INTEG-002.md` 全文＋`contract.json` amendments 段（2026-12-19 案 prov 可选字段＋baseline 1463；2026-12-19b 案 canonical law）已读；④消费卡 `ENG-report-slice-truncation-kills-pending-items` 经 exp_get 全文（决策字段全文落盘律·14 行 verdict 全文带载未截断）。

## 二、独立复算（对账表在 inventory·本席不盲抄）

- **对账基准**：`data/integ-inventory-002.json`（survey-分家普查席 105960B）`reconciliation`：92 →（gate1 −78·12 簇）→ 14 →（gate2 −0）→ M=14 → 回流 M'=14；`live_baseline.ledger` md5=9ddbcd04a1c28047a229cbf98b4c17be·fp9_index 12 条。
- **fp9 规范化自校准**：九字段（剔 prov）键排序·紧凑分隔符 `json.dumps(...,sort_keys=True,separators=(',',':'),ensure_ascii=False)` md5——先对活家址 12 行实算，得值与 `live_baseline.fp9_index` 12/12 逐行相同后方启用（CJK verdict 行在卷＝ensure_ascii=False 形证实）。
- **整合时点重读 9 家**（行数/mtime 与普查快照全同＝整合窗内零在飞增长）：inv119 6／monsterclean 3／res87 4／skirtland 17／skirtland-rsi 13／skirtprep 7／uplpatch 13／push-rsi 15／uploadfix 14＝92 行。逐家路径 `rsi-work/ledger.jsonl`。
- **独立去重复算**：gate1 活家址 12 行 fp9 集剔除 78；批内 fp9 去重后 M=14；**我方 fp9 序列与 inventory `rows_to_integrate` 逐条等序（True）**；entry 级逐字段核验（source_home／first_line／9 字段／has_prov）**零失配**；fp8（再剔 ts）对活家址反查零命中＝无 ts 移位变体；批内零互抄（cross_home_count 全=1）。
- **schema 机械核验**：14 行键集恰 9 键（+可选 prov）`violations=0`；与 `schema_9field_ok` 全合。

## 三、回流 14 行清单（顺序＝inventory 清单序·append 后 ledger 行 13–26）

| # | run_id | round | cand_id | ts | source_home（prov） |
|---|---|---|---|---|---|
| 13 | res87-data-report-20261219 | RES87-DATA-20261219 | cand-res87-301 | 2026-12-19T05:01:19+08:00 | _m2s317-res87-data-20261219 |
| 14 | skirtland-init-20261219 | SKIRTLAND-20261219 | init | 2026-12-19T05:56:13+08:00 | _m2s317-skirtland-20261219 |
| 15 | skirtland-init2-20261219 | SKIRTLAND-20261219 | init | 2026-12-19T06:04:35+08:00 | _m2s317-skirtland-20261219 |
| 16 | skirtland-init3-20261219 | SKIRTLAND-20261219 | init | 2026-12-19T08:20:30+08:00 | _m2s317-skirtland-20261219 |
| 17 | skirtland-init4-20261219 | SKIRTLAND-20261219 | init | 2026-12-19T11:25:35+08:00 | _m2s317-skirtland-20261219 |
| 18 | skirtland-init5-20261219 | SKIRTLAND-20261219 | init | 2026-12-19T14:36:00+08:00 | _m2s317-skirtland-20261219 |
| 19 | skirtland-init-20261219 | SKIRTLAND-RSI-20261219 | init | 2026-12-19T15:40:32+08:00 | _m2s317-skirtland-rsi-20261219 |
| 20 | skirtfix2-init-20261219 | SKIRTFIX2-20261219 | init | 2026-12-19T07:20:00+08:00 | _m2s317-skirtprep-20261218 |
| 21 | uplpatch-init-20261219 | UPLPATCH-20261219 | init | 2026-12-19T09:56:53+08:00 | _m2s317-uplpatch-20261219 |
| 22 | pushrsi-init-20261219 | SETCI-PUSH-RSI-20261219 | init | 2026-12-19T10:20:40+08:00 | _setci-push-rsi-20261219 |
| 23 | pushrsi-doctor-20261219 | SETCI-PUSH-RSI-20261219 | doctor | 2026-12-19T10:34:58+08:00 | _setci-push-rsi-20261219 |
| 24 | pushrsi-oj-20261219 | SETCI-PUSH-RSI-20261219 | oj | 2026-12-19T11:25:00+08:00 | _setci-push-rsi-20261219 |
| 25 | uploadfix-init-20261219 | UPLOADFIX-20261219 | init | 2026-12-19T09:50:04+08:00 | _setci-uploadfix-20261219 |
| 26 | uploadfix-doctor-20261219 | UPLOADFIX-20261219 | doctor | 2026-12-19T10:05:44+08:00 | _setci-uploadfix-20261219 |

verdict 全文随行带载（未截断·遵卡 ENG-report-slice-truncation-kills-pending-items），落账行 9 字段＝源行逐字段原文（fp9 自证合）。

## 四、prov 封装与 ask 字面偏差（fail-loud 登记）

- **统一封装**：14 行 prov=`{source_home, integrated_at}`，`integrated_at` 统一 `2026-12-19T16:23:53+08:00`（本席整合时点·INTEG-001 判例同形），`source_home`＝inventory 首见窝（＝我方重读实扫同家）。
- **判例与契约依据**：contract.json `invariants_anti_hacking.ledger_schema_frozen`（行 prov 面＝`(source_home, integrated_at)`·"any other new field requires a dated contract amendment"）；WAVE-ORDER-INTEG-002 谱系行「INTEG001 判例全链复用（prov 字段修正案在役）」；survey-integ-002.md §二「回流席 append 时补 `source_home`＋`integrated_at`」。
- **偏差登记（ask 字面 vs 契约）**：本席波令细目字面「prov 必带={source_home,cross_home_count,integrated_at}」。**本席未将 `cross_home_count` 写入行内 prov**：contract `ledger_schema_frozen` 明文越面新字段须日期修正案，而 contract.json amendments（现值 97091ac5）无 cross_home_count 案；INTEG-001 判例与 inventory 对账层均以两键在役。`cross_home_count` 全量 14 行＝1（闸二零互抄）已全带于 inventory 对账层＋本报告＋回执——账面信息零丢失。若波主裁意三键 prov，须先落 dated contract amendment，再由后续波以新行承载（本席 append-only 无改行权）。
- **源侧自带 prov 留痕（9 行）**：skirtland init–init5 五行源侧 prov 与整合面同家（integrated_at=各自落行时）；skirtland-rsi L13／uplpatch L13 同形；**pushrsi-init／uploadfix-init 两行源侧自书 `source_home="_setci-rsi-handoff-20261218/rsi-home"`（谱系自述·非首见窝）**且 integrated_at≠ts——整合面按首见窝统一，源侧原文完整保留于 inventory `rows_to_integrate[].row`（fail-loud 数据非丢弃）。

## 五、append 执行与断言（任务②③④⑤）

- **防残行（任务③）**：14 行逐行 `json.dumps`（ensure_ascii=False·键序＝9 键＋prov 尾）→ 立即 `json.loads` 回解析断言：9 字段与源行逐字段相等＋prov 恰两键＋fp9 复算合 inventory＋键序断言＝14/14 PASS 后方开写。
- **append-only（任务②）**：写前断言活家址 md5 仍=9ddbcd04（写时点无他席写入）＋文件以换行结尾（True·无拼接残行风险）；`open(live,'a')` 单次追加 20752B；写后 `raw2[:6537]==raw` 字节前缀断言 **PASS**＝既有 12 行逐字节未动。
- **行数断言（任务⑤）**：回流后逐字重跑首动作命令输出 **26**＝12+14 断言 **PASS**；26 行全 parse；appended 14 行 fp9 序列＝inventory 序（True）；prov 两键违例 0。

## 六、观察（fail-loud 登记）

- **O1** 整合窗内零在飞增长：9 家行数/mtime 与普查快照逐家全同（skirtland-rsi 最新落行 15:40:32+08 早于普查窗）＝本波回流覆盖全部现势新行；兄弟沙箱仍可能在飞，日后新行需另行快照回流。
- **O2** O10 转记（survey §二）：skirtland init4 行载 LEDGER-FACE-NOTE（r3→r4 manifest 间该家 ledger md5 漂移而行数 15 不变）——处置权在波令判席，本席照录不裁。
- **O3** 行 19（skirtland-rsi L13·run_id=skirtland-init-20261219·round=SKIRTLAND-RSI-20261219）与行 14 同 run_id 异 round＝两家各自 init 面，fp9 相异（指纹闸判异·非重复），照单回流。
- **O4** 行 24 pushrsi-oj 自报 prm_ledger admitted（id PRM-SETCI-PUSH-RSI-20261219-…-7653addc）＝行文随源带载；本席独立 `prm_ledger --state --domain SETCI-RSI-INTEG-002` exit 9（本波域无 admission 轮·typed 数据如实）——admission 簿记属 push-rsi 域，非本席写权。
- **O5** E12-c（upload-channel-etimedout）预注册仍在 findings-only（两窝 registry md5 同活家址 1d734062）＝入册归 doctor/registry-int 席，本席零触碰 errors/registry.json；noise.json 零触碰（doctor 独占写·v3 刷新裁权在 doctor/doc-int）。
- **O6** candidates/ 零触碰（新候选 cand-prsi-401 等入册属 cand-int 席写权面）。

## 七、纪律与消费登记

- **写权面**：本席唯一活家址写面＝`ledger.jsonl` append（14 行）＋本报告＋`findings/prm-feedback/ledger-int-integ002.json`（新件——INTEG-001 同名 `ledger-int.json` 在卷·append-only 不覆写·循 survey 同名先例）；candidates/／errors/registry.json／noise.json／既有 12 行＝零触碰。兄弟沙箱全程只读。
- **零 CPU 律**：零编译/零提取/零认证/零推送；gh api 零调用。
- **MCP 实弹**：`mcp__rocqwash__skills_get`（rocqwash-mcp-calling 全文）／`mcp__rocqwash__capability_index`(mode=summary)／`mcp__rocqwash__exp_list`(tag=cross-home·count=0 查无)／`mcp__rocqwash__exp_get`(ENG-report-slice-truncation-kills-pending-items 全文)／`mcp__rocqwash__exp_append`(batch=SETCI-RSI-INTEG-002·actor=ledger-int·**id=EXP-20261219-0029**)／`mcp__rocqwash__prm_ledger`(--state --domain SETCI-RSI-INTEG-002·exit 9 typed)／`mcp__rocqwash__usage_audit`(验消费腿·对本报告实弹)。
- **【不适用登记】**：
  - prm_pack——账回流席无候选主张需封膛（PRM 五点链属 candidate/judge/apply 步）；回执以 prm_feedback={path,count} 承载。
  - prm_score——无盲判 rows 可计分（零判定轮）。
  - prm_route——无 judge verdict×grade×confidence 三元组可路由。
  - prm_ledger --append——本席写权面为活家址 ledger.jsonl 非 PRM 校准账·无 admission 轮可记（读面 --state 已实弹 exit 9；push-rsi 域 admitted 状态随源行带载）。
  - tree_audit——零 .v 树面消费（回流对象为 ledger 元数据行·非 .v 源树；零 CPU 律）；各家自有 tree_audit 收据在卷（如 uploadfix data/tree_audit-rsiwork-uploadfix-doctor.json exit 0 全零）。
- **【CLI-face 登记】**：python -I 解析 9 家 ledger/活家址/inventory、fp9/fp8 指纹实测、去重复算、防残行回解析、append 落账与全套断言＝解析与账面写入（非 rocqwash 工具 CLI 活调）；ls/stat 目录清点与 mtime 快照＝同上；gh api 零调用。
- **经验检索**：『回流整合』『cross-home』『分家』经 exp_list（tag=cross-home count=0·全量 26 行索引）＝**零命中·查无如实登记**（依面提示不 variate 重查）；消费卡 ENG-report-slice-truncation-kills-pending-items（exp_get 全文·verdict 全文落盘律已守）。

—— ledger-int 落盘 2026-12-19T16:2x+08:00·append-only·快照制·指纹双闸自证 ——
