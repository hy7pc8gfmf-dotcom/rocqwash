# cand-int · 候选回流席工作记录（WAVE · SETCI-RSI-INTEG-001 · 20261219）

> **判定行：回流 2 件全数落盘**——cand-101（source 字段精确按令插入·四重验证过）＋cand-skirt-201（逐字节原样回流·md5 与原分家件相同 0b05ad5e…；「加 source 字段」与该件既有 source 键冲突·fail-loud 登记 blocker 不毁数）；实扫四家零额外新面；剔重 8 件共享拷贝 md5 全同＝正确剔除；活家址 candidates/ 终态 5→7 件，README 与既有 5 件未动一字。

——

## 一、第零步四道申报（开工前强制）

1. **技能已载（MCP 实弹）**：`mcp__rocqwash__skills_get(name=rocqwash-mcp-calling)` 全文回读＋`mcp__rocqwash__capability_index(mode=summary)`（92 器行·exit 0）。
2. **经验检索**：`mcp__rocqwash__exp_list`（无过滤·26 行全量索引逐行核读 titles/tags）——症状串『回流整合』『cross-home』『分家』**零命中＝查无·如实登记**（与 survey 清单 exp_search 节独立复核一致）；关联消费 `ENG-report-slice-truncation-kills-pending-items` 决策字段全文落盘律（本记录 verdict/字段全文带载即遵此卡）。
3. **波令已读**：`findings/WAVE-ORDER-INTEG-001.md` 全文（11 行）——回流使命①／零 CPU 律／验收 7 项／谱系（第五回流环）。
4. **合同已读**：`contract.json` 全文——**amendments 段两案**：2026-12-17（pins 改 origin-blob md5＋gate7_extract_baseline.json 入钉表）＋**2026-12-19（cross-home 整合：ledger schema 加可选 prov 字段 {source_home, integrated_at}；baseline_compiled_count 1400→1463）**。candidates 回流的 source 字段依据＝本波令①（非 ledger prov 字段；两者并存）。

## 二、实扫（快照制·时点申报）

- **扫描时点**：2026-12-19T04:44:00+08:00 前后（inventory 生成于 04:32:02，其明言在飞·回流席必须重读）；本席落盘时点 04:47:06（stat 实测）。
- **命令**：`find <home>/rsi-work/candidates -type f -printf '%T@ %s %p\n' | sort`＋`md5sum`（全只读）逐四家执行。
- **结果**（四家 rsi-work/candidates/ 全清单 md5 实测）：
  - `_m2s317-inv119-prep-20261218`：README＋cand-001..005（共享拷贝）＋**cand-101-inv119-wound-prescriptions.json（eafa25c199c944449d4e14b7f2aab20d·11015B·mtime 2026-12-18T11:27:17）＝新面**。
  - `_m2s317-skirtprep-20261218`：README＋cand-001..005（共享拷贝）＋**cand-skirt-201.json（0b05ad5e1548c5ab746ca1a37eddfc30·9561B·mtime 2026-12-19T04:07:12）＝新面**。
  - `_m2s317-monsterclean-20261219`：README＋cand-001..005 共 6 件，**零新面**（与 inventory『仅共享 5 cand 拷贝』一致）。
  - `_m2s317-res87-data-20261219`：同上 6 件（03:38:46 集中拷贝），**零新面**。
  - **实扫新面合计＝恰 inventory 两件，无在飞新增**（inventory `new_candidates` 2 件与实扫一致）。

## 三、剔重（md5 对比·任务②）

活家址 `candidates/` 现存 6 件 md5 实测：README a2a7dcf9…／cand-001 ef1cbf24…／cand-002 ad11b281…／cand-003 dce71679…／cand-004 75ce0651…／cand-005 5c6490a4…。
- 四家分家的 cand-001..005＋README 共享拷贝 **md5 与活家址逐件全同**＝copy 非新件，正确剔除（不回流）。
- 新 2 件 md5（eafa25c1…／0b05ad5e…）**均不在活家址既有 md5 集**＝剔重通过，双双入选回流。
- 拷入前**指纹重测**（ENG-verify-fingerprint-before-citing-canonical 律）：两件原分家件 md5 重测值＝inventory 登记值（eafa25c1…／0b05ad5e…）＝零漂移，脚本内 `FAIL-PIN` 闸实测未触发。

## 四、整合执行（任务①·append-only·只新增件）

活家址 `candidates/` **5→7 件**；README 与既有 5 件未改一字（md5 终态复测同值）。写入方式＝python -I 二进制读写（CLI-face 登记：解析＋复制＋验证面，非 rocqwash 工具 CLI 活调）。

### 4.1 cand-101-inv119-wound-prescriptions.json —— source 字段精确按令
- **mode＝source-inserted**：在首行 `{` 之后插入一行 `  "source": "D:/ComplexAnalysis/attn/_m2s317-inv119-prep-20261218",`（原分家家址·全角正斜杠形与 contract paths 风格一致），其余字节零改动。
- **四重验证全过**（脚本内 assert 实测）：
  1. 字节级：插入行剥除后与原件逐字节相等（`nb[:2]+nb[2+len(line):] == b` PASS）＝**其余字段逐字保留**（11015B 原文全数保留，落盘 11083B＝+68B 插入行）。
  2. JSON 语义级：`json.loads` 深比对——落盘件去掉 source 后与原件对象全等（jo==jn PASS）。
  3. 键序：source 为第一键（object_pairs_hook 实测 PASS）。
  4. 无冲突：原件经 grep＋二进制检测**无既有 source 键**（`has_source_key=False`）。
- 落盘 md5＝`2f6c8f4c267713f35b406bd425245433`（11083B·mtime 2026-12-19T04:47:06+08:00）。

### 4.2 cand-skirt-201.json —— 逐字节原样回流＋blocker（fail-loud 不毁数）
- **冲突实测**：原件 :189 已有键 `"source": "SKIRTPREP-20261218 report step (rsi-cand-skirt)"`——语义＝铸造步溯源（report 步），**非原分家家址**。此为该件铸造席自加字段，非本席可 presumption 覆盖之物。
- **互斥判定**：对本案「加 source 字段＝家址」与「其余字段逐字保留」不可两全——覆盖既有值＝毁原字段（违逐字保留）；并存双 `source` 键＝RFC 重复键坏 JSON（标准解析器静默吞前值＝数据毁损）。兄弟沙箱全程只读＝原文件不可改名腾位。
- **处置（三禁内择优）**：**逐字节原样复制落盘**（不覆盖·不重复键·不造名）——`nb == b` assert PASS，落盘 md5＝`0b05ad5e1548c5ab746ca1a37eddfc30`＝**与原分家件逐字节相同**（11015B 原文全数回流）；`json.loads` 解析过，source 值保持原件步溯源字面。
- **blocker（typed 回执同步登记）**：cand-skirt-201 件 source 字段未按令新增（家址标注暂缺位）。家址溯源现由三面承载：①ledger-int 已回流行 prov={source_home:"_m2s317-skirtprep-20261218"}（contract 2026-12-19 修正案）②本记录 §二映射③survey inventory new_candidates 节。
- **待波主裁决二选一**（本席无权代择）：
  - (a) 维持现状：家址溯源由 ledger prov＋inventory＋本记录承载，candidates 件保持逐字节原件；
  - (b) 波主 dated 令下：原件（skirtprep 家）步溯源键改名（如 minted_by）后由回流席补插 source＝家址；或授权活家址件用别名键（如 source_home）标注——两者均须波主命名，本席禁自造键名。
- 说明：候选**数据面**（伤情 7 行／处方 P1-P4／prediction expires 2026-12-26／judge_pack_md5 b286ad99…）已全数入册，波令验收「新候选入册」成立；缺的仅是该件家址标注一个键。

## 五、MCP 消费登记（回执件⑤）

**实弹消费（MCP 面）**：`skills_get(rocqwash-mcp-calling 全文)`·`capability_index(mode=summary·92 行)`·`exp_list(全量 26 行)`·`exp_append(batch=SETCI-RSI-INTEG-001·actor=cand-int·本席经验行)`。黏性验消费＝`usage_audit`（scan=findings/cand-int.md·verdict=CONSUMED·3 面命中·红行 0·未知面 0）。

**【不适用登记】**（契约 §3·3·律 2——逐面理由＋替代形）：
- `prm_pack`：本席为整合席，无候选主张需封膛（PRM 五点链属 candidate/judge/apply 步）；替代形＝回执 prm_feedback={path,count} 承载。
- `prm_score`：零盲判 rows 可计分（零判定轮）；替代形同上。
- `prm_route`：无 verdict×grade×confidence 三元组可路由；替代形同上。
- `prm_ledger`：本席写面为 candidates/ 新件，非 PRM 校准账，无自持 admission 轮；替代形＝admission 记账归 apply 席 prm_ledger append（reflow 的 applygate 行已带 not-admitted 态）。
- `tree_audit`：零 .v 树面消费（回流对象＝candidates JSON 元数据件；零 CPU 律）；替代形＝各家自有 tree_audit 收据已在卷（inv119 findings/treeaudit-*.json 等）。

**CLI-face 登记**：python -I 二进制复制＋四重验证＋md5（解析/复制面·非 rocqwash 工具 CLI 活调）；find/stat/md5sum/ls 目录清点·时戳·指纹对表（同上）；**gh api 零调用**（本席无网络面需求）。

## 六、观察与移交

1. skirtprep 家 skirtfix 波在飞（04:24 wf 落盘·04:28:38 ledger 行），本席 04:44 重扫时其 candidates/ 无新增件——若 skirtfix 后续 mint 新候选，需下一快照回流。
2. monsterclean/res87 家零新候选（仅共享 5 拷贝），与 inventory 结论一致；无新增面可回流。
3. 分家 contract.json 均为修正前旧版（ef2fb1ea…）；本席 source 字段依据＝活家址修正版（97091ac5…）所载波令①，非 ledger prov 机制——两机制并存不冲突。
4. cand-101 件内 prm_pack.md5=7b1cd4e8…／claimed_outcome=no-advance-claimed（机械 L0 路由）与 cand-skirt-201 件 judge_pack_md5=b286ad99…**逐字带载未动**；keep/discard 主张仍按 attach-to-PRM 律归盲判/波主（本席只回流不审判）。
5. E10-c/E11-c 仍 findings-only（五家 registry.json md5 同 d73f9a56… 未动＝纪律正确）；正式入册归 doctor+main 按 growth law，非本席职权。

—— cand-int 落盘 2026-12-19T04:47+08:00 · append-only · 零 CPU（零编译/零提取/零认证/零推送）——
