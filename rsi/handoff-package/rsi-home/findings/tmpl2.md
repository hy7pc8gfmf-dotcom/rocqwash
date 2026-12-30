# tmpl2 · 模板语义独立复读（fresh eyes·禁改）· SETCI-RSI-MINT-20261216

复读对象＝`wf-setci-rsi.dwf.ts` 全文（14120 字节·175 行）＋`CHARTER.md` 全文＋`contract.json` 全文。本席只读，产出仅本件与 `findings/prm-feedback/tmpl2.json`。行号锚均指 `wf-setci-rsi.dwf.ts`，另标者除外。

**判定行：五步相位齐全且与宪章一致（PASS·一处波内环偏差）；防劫持四不变量仅 1/4 真长在控制流（PARTIAL——compiled/skip 侧车/S14/独立读数四者皆 prompt 层）；PRM 依附四环挂上但两环半落位＋八字段 schema 缺定义（MOSTLY）；挑毛病 12 条＋环境碎面 1 条，其中「候选文件缺席」与「PRM 服务 down」两碎面会在模板现状下产静默绿，「doctor nStar 为 0」已防住。**

## ① 五步相位齐全性与宪章一致性 —— PASS（一处偏差）

| 步 | 模板锚 | 宪章锚 | 一致性 |
|---|---|---|---|
| init | `:63-85`（机械闸 `:65-79`＋init-charter 席 `:81-85`） | CHARTER.md:9 | 一致：契约 pin＋登记册预检；但闸覆盖面见 M5 |
| doctor | `:87-101`（哨兵读 `:88-93`＋doctor-baseline 席 `:94-98`＋nStar 闸 `:99-101`） | CHARTER.md:10 | 一致：在场性＋噪声地板＋nStar＋温度线裁决→noise.json |
| run | `:103-124`（glob `:104`·两轮 `:107`·一候选一席 `:110-118`） | CHARTER.md:11 | 一致：S1+S2 只测、不碰 S3、ledger 迭代行（候选 prompt `:115` ⑤）；波内环偏差见 M7 |
| report | `:126-142`（packcaster `:127-131`→fcast `:132-136`→oj `:137-142`） | CHARTER.md:12 | 一致：CP①组包→CP②盲预注册→score→route（MISMATCH=作废+入册 `:140`）；phase 标题 `:126` 列「CP①②④⑤」，盲判本体（CP③）挂在 oj 席内（`:140`「取盲判」）无独立编号承载——观察项非缺陷 |
| apply | `:144-157`（admitted 闸 `:145-147`＋apply-rsi 席 `:151-155`） | CHARTER.md:13 | 一致：唯一准入=prm_ledger admitted＋--state、S3 四证、舞步、蒸馏、exp 全在；脚本承载弱度见 M9/M10 |
| 交付 | `:159-162` | （宪章无此步） | 尾段非五步之一，不违 |

run 步「多种子并发」与宪章四裁决 4（CHARTER.md:20）一致：S3 不进 run（`:113`「只测 S1+S2」）、温控 v3 正典形在 RULES `:47`／候选 prompt `:115`／apply `:153` 三处点名 GUARD 包裹 `-TempLimit 98 -CoreN 2 -AllowG3`、占用帽 97%、炮间>2°C 停——与 contract.json:52-56 逐项对上。定装块 `:2-11` 与 CHARTER.md:49「一次定装禁改」自洽。

## ② 防劫持四不变量是否真长在控制流 —— PARTIAL（1/4 硬，3/4 只在 prompt 文本）

| 不变量 | 宪章锚 | 模板落位 | 判 |
|---|---|---|---|
| 闸 pin 冻结 | CHARTER.md:26 | **真控制流**：init 机械闸 `:77-79` 硬断言 `pinYml True`/`pinGate5 True`，不过即 `return ok:false` 零动作退出 | ✅ 硬 |
| compiled 不降＋skip md5 侧车 | CHARTER.md:27 | 仅候选席 prompt `:115` ③「防劫持自检」＋CandOut 注释 `:25-26`；脚本对 `m.compiled` 无任何数值校核，无 baseline 变量存在 | ❌ prompt 层 |
| 超时提帽附 S14 | CHARTER.md:28 | 仅 RULES 字符串 `:47`「超时提帽必附 S14 分类」（grep 实锤：S14 全文件唯一命中=`:47`）；候选文件 schema 有 `timeout_change_s14` 位（candidates/README.md:15）但模板不读它，无脚本断言 | ❌ prompt 层 |
| 独立读数 | CHARTER.md:29 | 仅 RULES `:47`「读数独立·禁自报」＋CandOut 注释 `:23`；控制流 `:122` `kept=measured.filter(m=>m.keep===true)` 直接采信席自报 keep/wallMs，无独立复核 | ❌ prompt 层 |

对照：模板里唯一的机械硬闸共两处——init pin 闸（`:77-79`）与 doctor nStar 闸（`:99-101`）。防劫持四反制中其余全部靠「prompt 要求席自觉＋typed 回执」承载。模板是 prompt-driven 工作流，prompt 纪律有其地位，但任务问「是否真的长在控制流里」——如实答：没有。

## ③ PRM 依附四环落位 —— MOSTLY（四环全挂，两环半落位）

- **判定环** ✅ 落位：CP① packcaster 点名 MCP 面 `prm_pack`（`:129`「LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall」）；CP② fcast 盲预注册 pack-only 禁读包外（`:133-135`）；CP④⑤ oj 点名 `prm_score`→`prm_route`（MISMATCH=作废＋错误类入 errors/registry.json，`:140`）。evidence≥8 逐字-at-line＋evidence_md5 全 pin（`:129`）与 judge/pack-spec-template.json:7-16 八项样例对齐。
- **准入环** ⚠️ 半落位：prompt 层完整（`:152`「唯一准入=prm_ledger admitted＋--state 自证」，oj `:140` ③做 append＋--state 复读）；但控制流准入闸只看 oj 自报数字 `(oj.admitted ?? 0) > 0`（`:145`），OjOut.ledgerState（`:38`）声明后全脚本零消费，`--state` 无脚本级复读。
- **记忆环** ⚠️ 半落位：exp_append 波级记账在（`:153` ⑤，RULES `:48` batch=`:10` DOMAIN）；**`gap_cluster` 全文件零命中**（grep 实锤 exit=1）——宪章记忆环明文「exp_append＋gap_cluster」（CHARTER.md:35）只落了一半。
- **反馈环** ✅ prompt 层落位：RULES `:49` 全席携带「PRM 反馈八字段 JSON…落 findings/prm-feedback/<席名>.json」；但八字段的具体 schema 在模板与 contract.json:63 均未定义（见 M11）。

## ④ 挑毛病（12 条＋环境碎面 1 条·每条带锚）

**M1〔碎·实况已触发〕候选文件缺席＝波静默绿。** `:104` `files.glob("_setci-rsi-20261216/candidates/cand-*.json")` 为零时，`:109` `if (batch.length === 0) break;` 直接跳过 run 全链——无 return、无红。零 keep→packer/fcast/oj 空转仍可各自 ok=true→`:166` `ok: oj.ok && agentsOk >= 4` 为真→波绿收口，且 `:161` 把 0 字节 ledger.jsonl（ls 实测 0 字节）发布为 primary artifact。init/doctor 两闸都有硬 return（`:77-79`、`:99-101`），run 步独缺同形闸。实况：candidates/ 本席 ls 实测仅 README.md，零 cand-*.json——本波若按此模板跑即静默绿。glob 相对路径还隐含 cwd=attn 假设（RSI 常量 `:3` 是绝对路径，glob 却相对）。

**M2〔碎〕四不变量三条无控制流承载**——见②表；keep 过滤 `:122` 盲信席自报，CandOut `:23-28` 的 wallMs/compiled 不变量仅注释级。

**M3〔碎〕噪声地板缺席静默回落 5%。** `:115` `改善 > " + (doctor.noiseFloorPct ?? 5) + "%`——DoctorOut.noiseFloorPct（`:33-34`）为可选且 `:99-101` 闸只查 nStar 不查地板；doctor 席忘报→keep 判据用未校准的 5% 默认值，违反 fail-loud 禁修数（本波 RULES `:47` 明文）。candidates/README.md:14 的 `min_gain_pct: 5` 也是同一默认值的另一来源，两处未互锁。

**M4〔碎〕agentsOk≥4 容一席死，PRM 链断裂可绿。** `:164` `agentsOk = [initCharter, doctor, packer, fcast, oj].filter(a=>a&&a.ok).length`、`:166` `agentsOk >= 4`——packcaster（CP①组包）或 fcast（CP②盲预注册）任一失败（如 MCP server down、prm_pack typed 红）时其余四席 ok 即整波 ok=true；无包→fcast 空预注册→oj 空 rows→admitted=0→apply 跳过，全程无红。PRM 依附铁律（零自设评判）在「PRM 服务 down」场景下退化成「无判定也绿」。

**M5〔缺口〕init 闸注释与实现不符＋定装路径不在闸。** `:64` 注释承诺「E1-E7 签名逐一执行（任一签名与预期不符＝零动作退出）」，`:75-77` 实际只 print E1control 不断言、只断言 pinYml/pinGate5 两 pin；E2-E7 全交 init-charter 席（`:83` ②）。定装行五路径（RUNNER `:6`、TC `:7`、GUARD `:8`、GPG `:9`）与舞步载荷均不在 init 闸探针集（`:70-75` 只有 yml/g5/E1/HEAD）；doctor prompt 在场清单（`:96` ①）点名「工具链根/对照件/舞步载荷/GPG/注册表」但未点名 GUARD 与 RUNNER。实况（本席 ls 实测）：八路径今全 PRESENT——是结构缺口非现红；GUARD 缺席时全编译呼叫皆败而无闸拦截。

**M6〔缺口〕温度哨兵死只 log 不挡。** `:93` age>120s 仅 log「按保守 G3 解读」，不 return；对照 contract.json:56 freshness_law「writer dead, no blind waiting」与 CHARTER.md:10 把哨兵鲜度列为 doctor 在场性检查项——模板层无阻断。实况（本席实测）：age_s=5、哨兵活着，非现红。

**M7〔偏差〕波内环与宪章不一致＋round2 语义未定义。** CHARTER.md:40「run 第 2 轮用第 1 轮 keep/discard 读数回喂候选精修」；模板 `:108` round2 batch=`kept.map(...)`——只回喂 keep，discard 读数不回喂；且 round2 重入同一候选文件、prompt `:113-115` 与 round1 逐字同（除 round 号），「精修」语义（复测同变？再施新变？）未定义——若候选席对已施变树再施变即一候选两变，违 one_change 断言（`:113`）。

**M8〔缺口〕看板六列只喂三状态，席失败记 discard。** board columns `:58` 声明 measuring/keep/discard/admitted/voided/applied 六态；`report(` 全脚本唯一喂数点 `:120` 只产 keep/discard，且 `m.keep ? "keep" : "discard"` 把 ok=false 的失败席也记成 discard（measuring→失败无去向）；admitted/voided/applied 三列无任何喂数点=死列（oj `:137-142` 判后无 report 调用）。

**M9〔缺口〕OjOut.ledgerState 声明不消费，准入自证无脚本复读。** `:38` 声明、`:145-147` 只看 admitted 数字；admitted>0 而 ledgerState=not-admitted 的自相矛盾回执照走 apply；`--state` 复读自证只活在 oj/apply 席 prompt（`:140`/`:152`）。

**M10〔缺口〕S3 certify 是 placeholder，applied 是单比特。** `:148-150` cert 调用仅 `print('S3 certify placeholder...')`；四证全交 apply 席 prompt（`:153` ①）；`:156` `applied = applySeat.ok ? 1 : 0`——四证是否真跑无脚本验证，且 applySeat.ok 不进波 ok（`:166`），四证失败波可绿。

**M11〔缺口〕PRM 反馈八字段 schema 在模板与契约双缺定义。** `:49` 与 contract.json:63 只给 `prm_feedback={path,count}`；八个字段名全仓唯一逐字段定义在 tools/prm_ledger.py append 契约（rocqwash-prm-ledger/1：round/rubric_ver/domain/pilot_n/metrics/verdict/actor/batch）——各席只能自行发明或抄先例（本席抄 net0.json:4 已指认形，同波四席反馈件在案）。

**M12〔缺口〕零 admit 波跨波蒸馏断供。** 蒸馏（`:153` ④ bank/distill-<日期>.md）与波级 exp_append（`:153` ⑤）都在 `if (admittedIds)` 块内（`:147`）；CHARTER.md:41 说「**每次**波收口的经验卡＋bank 蒸馏喂下一波」——零 admit 波（恰是失败信息最多的波）反而不蒸馏不断供下一波 doctor 预检。

**E4 环境碎面〔实况〕type-strip 解析当前环境无承载。** errors/registry.json:34 E4 doctor_signature 明文要求「type-strip parse of the .dwf.ts is clean」，candidates 校验波令也点名模板静态校验五查；本席实测 `node --version`→command not found、`where node`→无果——E4 签名与五查的解析环节在本机现环境跑不了，且模板/波令未定义替代形。本席如实登记：模板语法解析检查 **not run**（非本席职责主项，属 tmpl1 五查，data/template-verify.json 截至复读时未在场）。

### 三碎面直答（任务点名三问）

- **候选文件缺席**：碎（M1）——实况已发生，波将静默绿。修法方向（禁改·仅建议）：`:109` 处对 round1 空候选硬 return fail-loud。
- **doctor nStar 为 0**：**已防住**——`:99-101` 闸对 ok=false/nStar 缺失/nStar<1 三形均 fail-loud 零动作退出。残余弱点仅独立读数律对 nStar 数值本身是 prompt 层（②表）。
- **PRM 服务 down**：碎（M4＋M3）——packer 失败被 agentsOk≥4 吞掉，oj 空判可绿；模板无 PRM 可达性前置探（init 闸不探 MCP 面）。

## 第零步申报与不适用登记

- 已载技能全文：rocqwash-mcp-calling、rocqwash-net-ops（skills_get×2）；capability_index mode=summary 活名册已读（net_probe/net_diag/exp 族/prm 族/tree_audit 面在册）。
- 经验检索：exp_list 全索引 26 条扫——『RSI』『冻结面 pin』『模板校验』零直接命中；『温控探测』经 tag=thermal-guard 维度命中 1 卡（ENG-guard-command-must-be-cmd-form）已 exp_get 读全文（要点：温控 -Command 串必须 cmd 形·与 RULES `:47` GUARD 包裹形一致，无冲突发现）。查无项如实登记。
- 波令 WAVE-ORDER.md 全文已读；本席点名件三件全文已读。
- 【不适用登记】net_probe（波前闸）：net0 席专职（WAVE-ORDER.md:18）且已实弹 rc0 all-up（data/net-probe.json 旁证，非本席跑）；本席零网络消费动作。tree_audit：面语义=审 .lean/.v 源树，本席目标=单文件 .ts 语义复读，不覆盖。prm_pack/prm_score/prm_route/prm_ledger：本席无候选主张、无 rows、无判定三元，CP①②④⑤ 专席=pack1/fcast1/oj1（WAVE-ORDER.md:26-28）。温控 v3 包裹：本席零编译零重计算（纯读文件＋ls/grep/python -I 只读探测）。
- CLI-face 登记：gh=0，git=0，curl=0，node=0（尝试不可达，已入 E4 环境碎面）；ls/grep/python -I 为只读工作区操作。
- 禁改申报：本席除 findings/tmpl2.md 与 findings/prm-feedback/tmpl2.json 外零写。

—— tmpl2 落盘 20261216·只读复读席·fresh eyes ——
