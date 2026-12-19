# tmpl1 · 模板静态校验席 · SETCI-RSI-MINT-20261216

对象＝`wf-setci-rsi.dwf.ts`（14120 字节·175 行·本席指命唯一目标）。只读校验席：本席零改模板，产出仅本件＋`data/template-verify.json`＋`findings/prm-feedback/tmpl1.json`＋dryrun 头尾三件（`findings/tmpl1-dryrun-head.ts`／`tmpl1-dryrun-tail.ts`／拼接件 `tmpl1-dryrun.ts`·245 行）。行号锚均指 `wf-setci-rsi.dwf.ts`。

**判定行：模板本体解析过（§五先包裹后剥离正形＝PARSE-OK·exit 0）＋五查全绿（禁词八词面全 0·phase 6 相名唯一·席名唯一·world.run 3 处全字面量 python·引号 odd=0·bash 展开全 0·grep＋python -I 双证）＋dryrun 成对桩双路径全绿（成功正控 ok:true·init 闸红负控 ok:false asks=0）——L 级阶梯停于 L2（可用级·桩面）；指命逐字解析命令＝红（new Function 无类型剥离×interface 词面 SyntaxError·裸文件剥离拒顶层 return·命令形红非模板体红·逐字 stderr 存档）。**

## 〇、第零步申报

- 已载技能全文：rocqwash-mcp-calling、rocqwash-net-ops（mcp__rocqwash__skills_get×2）；mcp__rocqwash__capability_index mode=summary（93 器行）活名册已读。
- 经验检索：mcp__rocqwash__exp_list 全索引 26 条逐条扫——四症状串『RSI』『冻结面 pin』『温控探测』『模板校验』零直接命中（如实登记查无）；adjacent 命中 1 卡 ENG-report-slice-truncation-kills-pending-items（related-skill=cw-wf-dispatch）已 exp_get 全文——其「决策字段全文写盘、切幅只服务展示」律已落本席产出（template-verify.json 全量在盘·报告只发摘要＋坐标）。
- 波令 WAVE-ORDER.md 全文已读（34 行·本席行 :23）；点名件 cw-wf-dispatch SKILL.md 全文已读（§五铸包自检四查正表在 :170-189）。

## 一、首动作与解析三形（①解析过＝L1）

本机 Git Bash 缺省 PATH 无 node（首动作逐字跑 exit 127·`node: command not found`）。勘位实测：`/d/actions-runner-set/externals/node24/bin/node.exe`＝**v24.22.1**（GitHub Actions runner externals·tmpl2 亦证 node 不可达见其 E4 碎面——本席勘位补上此缺口）。CLI-face 登记：node 经显式 PATH 前挂调用。

| 形 | 命令 | 结果 |
|---|---|---|
| A 指命命令（逐字） | ask 原文逐字（new Function 包裹·`--input-type=module`） | **FAIL exit 1**·`SyntaxError: Unexpected identifier 'Standards'`（包裹后 :15＝模板 :13 interface 词面） |
| B 裸文件剥离 | `node wf-setci-rsi.dwf.ts` | **FAIL exit 1**·`SyntaxError [ERR_INVALID_TYPESCRIPT_SYNTAX]: Return statement is not allowed here`（:78 顶层 return） |
| C §五正形 | `stripTypeScriptTypes('(async()=>{'+s+'\n})',{mode:'strip'})` → `new Function('return '+j)()` | **PARSE-OK exit 0**（node:module stripTypeScriptTypes·ExperimentalWarning 旁证在案） |

裁读：模板是依赖宿主 async 包裹的片段（顶层 return×3 在 :78/:100/:165）——§五原文即令「包进 async function 体（允许顶层 return）后再类型剥离」。A 形两处命令形缺陷（new Function 编译纯 JS 无剥离；裸剥离拒顶层 return）皆为**命令形红**，模板本体在 §五正形下解析干净。三形逐字记录与 stderr 全文已入 `data/template-verify.json` parse 节。

## 二、五查（②·cw-wf-dispatch §五正表·全部实跑）

1. **禁词普查全 0**：§五①原表逐字（`command grep -cE "^import |^export |Date\.now|Math\.random|require\(|[^.a-zA-Z]fetch\(|process\.|\bfs\.|world\.run\(\"test\""`）＝0（rc1=零命中）；八词面逐面全 0（import/export/Date.now/Math.random/require(/fetch(/process./fs.）；world-run-test 命令字面双引号形 0＋单引号形（本席加测）0；`python -I` 正则全零复证——**command grep 与 python -I 双证一致**（§三.12 两正形并用·ugrep shim 免疫）。
2. **phase 计数与席名唯一**：phase 计数＝6（:63/:87/:103/:126/:144/:159·相名列表见 template-verify.json）；实名席 6 席逐席唯一（init-charter/doctor-baseline/packcaster-rsi/fcast-rsi/oj-rsi/apply-rsi·grep -oE|sort|uniq -c 各计 1）；候选席 `候选席-r<round>-<i>`（:111）动态名一候选一席（r1×2＋r2×2）构造唯一·实名席=缓存键（§二.4①）。**偏差 D1**：§五②括注「每个 phase 含 ≥1 ask/world.run」——交付相（:159）仅 artifact.file（:161）＋终态 return，非空相有实质工作，登记为偏差不判红。
3. **world.run 命令名全字面量**：3 处（:65/:88/:148）首参全为字面量 `"python"`；`world.run("test")` 0（禁词面①已盖）。dryrun 侧证 worldRunCmds=[python,python,python]。
4. **引号平衡**：§五③ awk 逐字＝**odd=0**。
5. **bash 式参数展开**：§五⑦原表逐字＝0；三变体逐变体全 0（`%%`/`#`/`:-`·外加 `:[0-9]` 变体 0）；反引号模板串（加测）0——全文件零 `${` 词面。

## 三、dryrun（③·§五头尾件法·成对桩）

§五点名范例脚手架 `attn/_rqw_iter4_20261122/rsi_dryrun_head.txt`＋`rsi_dryrun_tail.txt` **不在场**（实测该目录仅 `_rqw_issues.json`/`_rqw_repo.json`/`_tmp_rqw_push_20261119`——如实登记）——按 §五文本自建：头件（facade 七件桩：phase/log/report/artifact/files/world/agent 全替假应答·零 spawn 零写盘零网络·argv 传模式）＋模板本体＋尾件（`.then` 判定器）拼为 `findings/tmpl1-dryrun.ts`（245 行全文在盘·ENG-report-slice 律：全量写盘报告只发坐标）。

- **成功路径（正控）** exit 0 pass=true：6 相全走·worldRun=3 全 python·asks=10（6 实名＋4 候选·序见 template-verify.json）·reports=4·artifactFile=1·终态 `{ok:true, nStar:2, kept:2, admitted:1, applied:1}`。
- **失败路径（负控·init 首闸红）** exit 0 pass=true：桩应答 gate exitCode=1 → 分支逐字 return `ok:false·"init 契约闸未过（冻结面 pin 漂移或登记册签名失灵——fail-loud 零动作）"`·asks=0 零席发动·零副作用——**fail-loud 分支实证**。

## 四、L 级阶梯如实申报（④·§〇·九）

**停于 L2（可用级·桩面）**：L1＝§五正形解析过（A 形命令面红如实分报）；L2＝五查全绿＋dryrun 成对桩全绿（自样本正控＋失败路径负控）。L3/L4 未申报（负控全量语料/幂等/性能帽/Acceptance 复现非本席帽内）。caveat：L2 为 §五定义的 stub facade 空跑形，非真实 CreateWorkflow 宿主执行。

## 五、MCP 实弹与消费登记（〇·五铁律）

- 实弹：`capability_index(mode=summary)`·`skills_get`×2·`exp_list`·`exp_get`·`net_probe`（波前闸·api.github.com 1 轮 **all-up 200**·rc0）·`tree_audit`（wave 根·rc0：.lean/.v 树仅 work/ 探针 .v×4·全零可疑面——.dwf.ts 不在其扫描面·如实注记）。
- 【不适用登记】`prm_pack`/`prm_score`/`prm_route`/`prm_ledger`：本席无候选主张、无 rows、无判定三元——CP①②④⑤ 专席＝pack1/fcast1/oj1（WAVE-ORDER.md:26-28）；本席 PRM 义务仅反馈环八字段落盘（findings/prm-feedback/tmpl1.json·非 ledger append）。`gap_cluster`：本席无缺口票素材（D1/D2 为校验读数·入 template-verify.json deviations 节随波令流转）。
- CLI-face 登记：node＝显式 PATH 前挂 runner externals node24（本席 dryrun/解析唯一承载·勘位记录在 §一）；grep 经 `command grep`（§三.12）；awk/python -I 只读工作区操作；gh=0·git=0·curl=0。
- 温控 v3：本席零编译零重计算（解析/五查/dryrun 均纯文本级·无 .v 编译·无 GUARD 触点）——不适用如实登记。

## 六、发现清单（本席读数·禁改·仅供波级裁决）

- **D1（偏差）** 交付相无 ask/world.run（§五②括注）——见 §二·2。
- **D2（命令形红）** 指命解析命令与 TS 片段不兼容（两因并列）——见 §一；建议波级以 §五正形为模板校验正典命令形登记勘误。
- **E4 补证（环境）** node 不在 PATH 已由 runner externals node24 v24.22.1 补上（tmpl2 E4 碎面「解析环节跑不了」自本席起有承载）。
- **缺件（如实）** §五范例脚手架 rsi_dryrun_head/tail.txt 不在场——本席自建头尾件可作后续波replacement 范例。
- **范围注记** 同目录 `wf-setci-rsi-mint-20261216.dwf.ts`（外波模板）非本席指命目标·未查。

—— tmpl1 落盘 20261216·模板静态校验席·只读禁改 ——
