# ledger-int · SETCI-RSI-INTEG-001 · 账回流席报告（append-only·零 CPU·20261219）

席位：ledger-int（账回流席·唯一 append ledger.jsonl 权·零 CPU 律：零编译/零提取/零认证/零推送；唯一动作＝读文件/解析/append 落账）。
整合窗：2026-12-19T04:37–04:40+08:00（兄弟席在飞·快照制如实登记时点）。

## 判定行

**回流完成＝10 行新行 append 入活家址 ledger.jsonl（剔重后实测 10 条＝波令首快照 9 条＋在飞追加 skirtfix-init 1 条），活家址 2 行既有内容逐字节未动（append-only 字节前缀证明），行数断言 2+N=12 PASS，全部 10 行恰 9 键 schema＋prov={source_home,integrated_at}（契约 2026-12-19 修正案），inventory 10 行与源 ledger 逐字段等值核验零失配。**

## 一、首动作与第零步

首动作逐字跑（输出 `2`＝活家址 2 行·与波令一致）：

```
python -I -c "import json;rs=[json.loads(l) for l in open(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216/ledger.jsonl',encoding='utf-8') if l.strip()];print(len(rs))"
```

第零步四道：①skills_get(rocqwash-mcp-calling 全文)＋capability_index(mode=summary·92 器行)；②exp_list 全量 26 行索引核读＝『回流整合』『cross-home』『分家』症状串**零命中·查无如实登记**；③WAVE-ORDER-INTEG-001.md 全文＋contract.json amendments 段（2026-12-19 案：prov 可选字段＋baseline 1463 滚动）已读。

## 二、回流执行（任务①②③④）

**源行读取（整合时点重读·遵 inventory in_flight_note「回流席整合时必须重读各家 ledger」）**：

| 家 | 源文件 | 行数（dup/new） | mtime |
|---|---|---|---|
| _m2s317-inv119-prep-20261218 | rsi-work/ledger.jsonl | 6（2/4） | 2026-12-18 11:56:40.750736 |
| _m2s317-skirtprep-20261218 | rsi-work/ledger.jsonl | 6（2/4） | 2026-12-19 04:28:38.408144 |
| _m2s317-monsterclean-20261219 | rsi-work/ledger.jsonl | 3（2/1） | 2026-12-19 03:53:42.465488 |
| _m2s317-res87-data-20261219 | rsi-work/ledger.jsonl | 3（2/1） | 2026-12-19 03:41:10.526162 |

剔重判定＝对活家址 2 行（furnace-49815017981/furnace-50003738686）按 9 键逐字段相等性核验，各家前 2 行命中剔除（合计 8 行剔·OBS001/002 复制），新行合计 **10**。

**schema 逐字段校验（9 键＝run_id/cand_id/round/wall_ms/compiled/keep/judge_pack_md5/verdict/ts）**：10 新行 missing=[]·extra=[]＝无缺键无越权新字段；prov 源行全未带（符合修正案·由本席整合时统一补）。inventory（`../data/integ-inventory-001.json` rows_to_integrate）10 行与源 ledger 行逐字段等值核验＝**零失配**；`_census_note` 仅存在于 inventory 包装层（skirtfix-init 行），源行无杂键。

**回流 10 行清单**（顺序＝inventory 清单序）：

| # | run_id | round | cand_id | ts | source_home |
|---|---|---|---|---|---|
| 3 | rsi-init-local-20261218 | INV119-PREP-20261218 | null | 2026-12-18T10:32:30+08:00 | inv119-prep-20261218 |
| 4 | rsi-doctor-local-20261218 | INV119-PREP-20261218 | null | 2026-12-18T10:51:24+08:00 | inv119-prep-20261218 |
| 5 | rsi-cand-local-20261218 | INV119-PREP-20261218 | cand-101 | 2026-12-18T11:27:42+08:00 | inv119-prep-20261218 |
| 6 | rsi-applygate-local-20261218 | INV119-PREP-20261218 | cand-101 | 2026-12-18T11:56:40+08:00 | inv119-prep-20261218 |
| 7 | skirtprep-init-20261218 | SKIRTPREP-20261218 | init | 2026-12-18T18:36:07+08:00 | skirtprep-20261218 |
| 8 | skirtprep-doctor-20261218 | SKIRTPREP-20261218 | doctor | 2026-12-18T19:23:43+08:00 | skirtprep-20261218 |
| 9 | skirtprep-report-20261219 | SKIRTPREP-20261218 | cand-skirt-201 | 2026-12-19T04:07:12+08:00 | skirtprep-20261218 |
| 10 | skirtfix-init-20261218 | SKIRTFIX-20261218 | init | 2026-12-19T04:28:38+08:00 | skirtprep-20261218 |
| 11 | mclean-init-20261219 | MCLEAN-20261219 | init | 2026-12-19T03:53:42+08:00 | monsterclean-20261219 |
| 12 | res87-data-init-20261219 | RES87-DATA-20261219 | init | 2026-12-19T03:41:10+08:00 | res87-data-20261219 |

verdict 全文随行带载（未截断·遵卡 ENG-report-slice-truncation-kills-pending-items），落账行即源行原文＋prov 封装。

**prov 统一封装**（契约 2026-12-19 修正案 ledger_schema_frozen：`prov?={source_home, integrated_at}`）：10 行统一 `integrated_at=2026-12-19T04:39:39+08:00`，`source_home`＝各分家家名（`_m2s317-*` 全名，见上行表）。

**append 前防残行（任务③）**：10 行逐行 `json.dumps` → 立即 `json.loads` 回解析断言（键序＝9 键＋prov 尾、逐字段与源行相等、prov 两键恰源家名＋integrated_at）＝10/10 PASS 后方开写。

**append-only（任务②）**：`open(live,'a')` 追加写，写后 `raw2[:526]==raw` 字节前缀断言 PASS＝既有 2 行逐字节未动；写前检测文件以换行结尾（`ends_with_newline: True`）＝无拼接残行风险。

**行数断言（任务④）**：回流后逐字跑首动作命令输出 **12**＝2+N(=10) 断言 PASS；独立复核 12 行全 parse、行 3–12 各带 prov 两键。

## 三、9→10 偏差与在飞观察（fail-loud 登记）

- **波令『新行 9 条』vs 实际回流 10 条**：9 条＝波令首快照（04:24–04:26）；第 10 条 skirtfix-init-20261218（round SKIRTFIX-20261218·04:28:38）系普查进行中在飞追加，inventory 已收编并标 `_census_note`，本席整合时重读实测该家 6 行不变、以实扫为准回流 10 条。
- **整合时点在飞态**：整合完成（04:40）后 drift-check 复测四家＝行数/mtime 与读取时点全同（6/6/3/3）＝整合窗内无新增长，本次回流覆盖家账全部现势新行。
- **inv119 家落行缺位**（承 survey O2·如实转记）：该家存 INV120 波面（WAVE-ORDER-INV120.md/prereg-fcast-inv120.json/pack-inv120.json/wf-inv120-land-20261218.dwf.ts）而无对应 ledger 行；日后若补落需另行快照回流。
- **E10-c/E11-c 不属回流席写权**：两新类为 inv119 家 findings-only 预注册（rsi-doctor.md），五家 errors/registry.json 同 md5＝册未动；正式入册须 doctor+main 会话按 growth law（born S14 后），本席未触碰 errors/registry.json（registry-int 席写权面）。
- **noise 分层地板刷新不属本席**：五家 noise.json 同 md5＝分家零新样本，且刷新属 doctor 独占写（contract noise_write_authority），本席未触碰 noise.json。
- **分家 contract.json 均为修正前旧版（ef2fb1ea）**：prov 字段语义依活家址修正版（97091ac5·amendments 2026-12-19 案）执行＝本次 prov 封装依据。

## 四、纪律与消费登记

- **写权面**：本席唯一写面＝活家址 `ledger.jsonl` append（本报告落盘）＋本 PRM 反馈件；candidates/／errors/registry.json／noise.json／既有 2 行＝零触碰。兄弟沙箱全程只读。
- **零 CPU 律**：零编译/零提取/零认证/零推送；gh api 零调用。
- **MCP 实弹**：mcp__rocqwash__skills_get（rocqwash-mcp-calling 全文）／mcp__rocqwash__capability_index(mode=summary·92 器行)／mcp__rocqwash__exp_list(全量 26 行·症状串查无)／mcp__rocqwash__exp_append(batch=SETCI-RSI-INTEG-001·actor=ledger-int·id=EXP-20261218-0112)／mcp__rocqwash__usage_audit(验消费腿·对本报告 md 实弹)。
- **【不适用登记】**（usage_audit 实测 sections=1·verdict REGISTERED-NOT-APPLICABLE）：
  - prm_pack——本席为账回流席·无候选主张需封膛（PRM 五点链属 candidate/judge/apply 步）；回执以 prm_feedback={path,count} 承载。
  - prm_score——无盲判 rows 可计分（零判定轮）。
  - prm_route——无 judge verdict×grade×confidence 三元组可路由。
  - prm_ledger——本席写权面为活家址 ledger.jsonl 非 PRM 校准账·无 admission 轮可记（applygate 行已随源回流·admission 状态如实带载 not-admitted）。
  - tree_audit——零 .v 树面消费（回流对象为 ledger 元数据行·非 .v 源树；零 CPU 律下无树审计需求）；各家自有 tree_audit 收据在卷。
- **【CLI-face 登记】**：python -I 解析/等值核验/append 落账 ledger.jsonl＝解析与账面写入（非 rocqwash 工具 CLI 活调）；find/stat/ls 目录清点时戳＝同上；gh api 零调用。
- **经验检索**：『回流整合』『cross-home』『分家』症状串经 exp_list 全量 26 行索引核读＝**零命中·查无如实登记**；关联消费卡 ENG-report-slice-truncation-kills-pending-items（inventory/survey 已 exp_get·本席沿用其「决策字段全文落盘」律执行 verdict 全文带载）。

—— ledger-int 落盘 2026-12-19T04:40+08:00·append-only·快照制 ——
