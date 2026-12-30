# survey-integ · SETCI-RSI-INTEG-001 · 分家普查席报告（全只读·快照制）

席位：survey-分家普查（零 CPU 律：全席零编译/零提取/零认证；唯一动作＝读文件/解析/指纹实测）。
普查窗：2026-12-19T04:24–04:32+08:00（兄弟席在飞·见观察 O3）。

## 判定行

**4 家分家实扫确认（inv119-prep-20261218 / skirtprep-20261218 / monsterclean-20261219 / res87-data-20261219）；回流清单 10 行（剔 OBS001/002 复制 8 行后·含普查中在飞追加的 skirtfix-init 1 行）；新候选 2 件（cand-101·cand-skirt-201）；新类预注册 2 件（E10-c/E11-c·inv119 findings-only·registry 五家同 md5 未动）；新蒸馏 0 件；分家 noise 零新样本（五家 noise.json 同 md5）。**

## 一、首动作与实勘

逐字跑（首动作令）：

```
python -I -c "import os;[print(p) for p in [os.path.join(r,'rsi-work') for r,d,f in os.walk(r'D:/ComplexAnalysis/attn') if 'rsi-work' in d][:8]]"
```

输出恰 4 行（帽 `[:8]` 未触顶＝全 attn 无第 5 家）：

```
D:/ComplexAnalysis/attn\_m2s317-inv119-prep-20261218\rsi-work
D:/ComplexAnalysis/attn\_m2s317-monsterclean-20261219\rsi-work
D:/ComplexAnalysis/attn\_m2s317-res87-data-20261219\rsi-work
D:/ComplexAnalysis/attn\_m2s317-skirtprep-20261218\rsi-work
```

与波令已知 4 家一致，**以实扫为准＝4 家**。

## 二、ledger 回流清单（任务②）

活家址 `_setci-rsi-20261216/ledger.jsonl` 实读恰 2 行（furnace-49815017981·furnace-50003738686）＝零污染，与波令一致。机械核验（`python -I` 逐字段相等性）：

| 家 | 总行 | 与活家址重复 | 新行 |
|---|---|---|---|
| inv119 | 6 | 2（furnace 复制·剔） | 4（init/doctor/cand-101 report/cand-101 applygate·10:32:30→11:56:40） |
| skirtprep | 6 | 2 | 4（init/doctor/cand-skirt-201 report/`skirtfix-init`·末行 04:28:38＝普查中在飞追加） |
| monsterclean | 3 | 2 | 1（mclean-init 03:53:42） |
| res87 | 3 | 2 | 1（res87-data-init 03:41:10） |

**回流 10 行全文**（9 字段 schema 机械核验全守·`schema_bad []`；prov 字段按契约 2026-12-19 修正案由 ledger-int 整合时补）落盘于 `../data/integ-inventory-001.json` 的 `rows_to_integrate`（verdict 全文带载·遵卡 ENG-report-slice-truncation-kills-pending-items：决策字段全文先写盘）。波令『新行 9 条』对应首快照；复检增第 10 行＝在飞实证，以实扫为准并标 `_census_note`。**回流席整合时必须重读各家 ledger**（在飞家随时增长）。

## 三、新候选（任务③）

| cand | 家 | md5 | 要点 |
|---|---|---|---|
| cand-101-inv119-wound-prescriptions | inv119（活家址无此件） | eafa25c199c944449d4e14b7f2aab20d | 伤情 3 面（W1 Require 缺口 4 件 11 边／W2 量表 mismatch 128 行·T_on_compute 111 canon-red／W3 born 在途）＋处方 P1-P5；pack 7b1cd4e8b427832f3096286bf4e42ba9·no-advance-claimed；applygate 行判 not-admitted（prm_ledger id=PRM-INV119-PREP-20261218-INV119-PREP-2026-b2a21e6b） |
| cand-skirt-201 | skirtprep（活家址无此件） | 0b05ad5e1548c5ab746ca1a37eddfc30 | 出生腿 114/137 vo_ok·伤情 7 行（b84-b88 重复头尾 content injury 等）＋处方 P1-P4（114→136·expires 2026-12-26）；pack b286ad997aefa65e5e4ddf17712437c9 |

monsterclean／res87 candidates/ 仅共享 cand-001..005 拷贝（md5 与活家址同）＝零新候选。共享 5 cand 与 README 在五家逐字节相同（cand-005 md5 5c6490a4 实测）＝非新件。

## 四、新类预注册与蒸馏（任务④）

- **E10-c** `batch-missing-dependency`／**E11-c** `v-statement-face-compile-error`：唯一落点＝inv119 **家根层** `findings/rsi-doctor.md` §1.1（:20/:21）＋§6（:96/:97）；findings-only，registry 未动——实测 `errors/registry.json` 五家 md5 同为 `d73f9a5633274fc121a4a8b0f22ac75f`。正式入册须 doctor+main 会话按 growth law（born S14 后），回流席不得直抄入册。
- skirtprep/monsterclean/res87 findings 的 E1x-c 词面**零命中**（skirtprep/res87 宽 grep 命中全部为 `GAP-[SKIRTPREP]-n`／`GAP-[RES87]-6` 引用）＝无新类预注册。
- 非 E 类 PRM 预注册 2 件（普查登记，非回流对象）：inv119 `prereg-fcast-inv120.json`（fc-prereg/1·HOLD·pack a3ff2a56...）；monsterclean `prereg-fcast-mclean.json`（rocqwash-prereg-fcast/1·pending·pack 5a175619...·待 #87 炉回填）。
- 蒸馏：`bank/distill-obs001.md`（8d5efedd）／`distill-obs002.md`（e61ef86e）五家逐字节相同＝分家零新蒸馏件，活家址 bank 已含同两件。

## 五、快照时戳逐家登记（任务⑤）

| 家 | ledger.jsonl mtime | 行数（dup/new） | 最新根层面 |
|---|---|---|---|
| inv119 | 2026-12-18 11:56:40.7507362+08 | 6（2/4） | wf-inv120-land-20261218.dwf.ts 12-18 17:52 |
| skirtprep | 首读 04:07:12.6059952（5 行）→复检 04:28:38.408144（6 行） | 6（2/4） | wf-skirtfix-20261218.dwf.ts 04:24:01 |
| monsterclean | 2026-12-19 03:53:42.4654877+08 | 3（2/1） | prereg-fcast-mclean.json 04:16:21 |
| res87 | 2026-12-19 03:41:10.5261621+08 | 3（2/1） | wf-res87-data-20261219.dwf.ts 04:09:42 |
| 活家址 | 2026-12-17 23:55:35.4362125+08 | 2（0/0） | WAVE-ORDER-INTEG-001.md 04:20:32 |

noise：五家 `noise.json` 同 md5 `690ac5e5a3a884677d8235dd30a5e675`＝分家零新样本；刷新属 doctor 独占写（contract noise_write_authority），**回流席不得以分家 noise 件刷新**。

## 六、观察（fail-loud 登记）

- **O1** 在飞：skirtprep 家普查中追加 skirtfix-init 行（04:28:38）＋wf-skirtfix 波令 04:24 落盘——本清单具时效。
- **O2** inv119 家有 INV120 波面（WAVE-ORDER-INV120.md 16:54／prereg-fcast-inv120.json 17:11／pack-inv120.json／wf-inv120-land 17:52）而该家 ledger 无对应行＝落行缺位，如实登记。
- **O3** 分家 contract.json 全为修正前旧版（ef2fb1ea）——回流 prov/baseline 依据以活家址修正版（97091ac5）为准。
- **O4** E10-c/E11-c 与两件 fcast 预注册均 findings-only，五家 registry/anchor 保护面实测未动（分家 anchors.json 7ae1ae55 为旧版，活家址 ec674b47 已更 04:20）。

## 七、纪律与消费登记

- 零编译/零提取/零认证/零推送；写面仅波令点名三件（data/integ-inventory-001.json＋findings/survey-integ.md＋findings/prm-feedback/survey-分家普查.json）；活家址受护面（ledger/candidates/errors-registry/noise）零触碰。
- MCP 实弹：skills_get／capability_index(summary)／exp_list／exp_get／exp_append（batch=SETCI-RSI-INTEG-001·id=EXP-20261218-0103）。【不适用登记】：prm_pack/prm_score/prm_route/prm_ledger（普查席无候选主张·无盲判轮·理由与替代形见 inventory `mcp_faces.not_applicable`）；tree_audit 不适用（零 .v 树面消费；各家自有收据在卷）。
- 【CLI-face 登记】：python -I 解析 ledger／find·stat·grep·md5sum 清点检索指纹＝解析面（非 rocqwash 工具 CLI 活调）；gh api 零调用。
- 经验检索：『回流整合』『cross-home』『分家』症状串经 exp_list 全量 26 行索引核读＝**零命中·查无如实登记**；消费关联卡 ENG-report-slice-truncation-kills-pending-items（exp_get 全文）。

—— survey-integ 落盘 2026-12-19T04:32+08:00·单源只读·快照制 ——
