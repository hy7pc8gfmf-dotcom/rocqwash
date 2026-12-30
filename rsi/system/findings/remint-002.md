# remint-002 · SETCI-RSI-INTEG-002 · 外发包修订席报告（零 CPU·20261219b）

席位：remint（外发包 v3 修订席·波令指定写面＝`_setci-rsi-handoff-20261218/` 本包＋本报告＋`findings/prm-feedback/remint-外发包v3.json`；活家址受护面〔ledger/candidates/errors-registry/noise/既有件〕零触碰·兄弟沙箱全程只读·快照制）。
零 CPU 律：全席禁编译/提取/认证/推送；唯一动作＝读文件/解析/curl 匿名 API 只读＋本包写。gh 本机缺席实勘（`command -v gh` 空输出·doc-int-002 `cmd /c where gh` 判例同形）→ API 读数全走 **curl 匿名 GET**＝【CLI-face 登记】。

## 判定行

**外发包 v5 修订成立（波令名 v3·实落 v5＝版本链判定：实勘 README 已 v4〔CANON-001 16:49〕·v3 直改即毁 v4 正典块＝违零毁纪律 → 依 v4 越序判例续编 v5·v3 不虚记·v4 全文逐字保留）。快照刷新＝先删旧 rsi-home 再 copytree 活家址现势（剔 work/__pycache__）＝191 件·整树逐文件 md5 等值核 PASS（0 失配/0 残件/0 缺失·对 v4 差集 +19/0 删/4 改）；锚件断言＝**8 锚 8/8 全 PASS**（波令「六锚件」系 v4 前旧框·现势 8 锚；v4 所记 registry 锚漂移＋prescriptions 未入锚两项波主动作项已由波主 2026-12-19d/e/f 三修正案兑现闭合）；INTEG-002 回流面全数入包（对账 N=92→闸一 −78 聚 12 簇→14→闸二 −0→M=14→回流 M'=14·ledger 26 行 prov 全带·候选 10 件·E1-E12·noise acc1dac5·bank 蒸馏件）；QUICKSTART v5 状态头＝6684d20 两败一绿桥面核实（幽灵炉归因如实转引 skirtland-rsi push 报告）＋现势主树 cd47eac #93 在飞·修后炉 #91 build/gate2 内容面红如实呈数；MANIFEST v5 重算 194 件；exp_append=EXP-20261219-0045·PRM 反馈件落盘——工作可收。**

## 〇、首动作与第零步申报（存档）

- **首动作逐字跑**（波令原文）：
  ```
  python -I -c "import os;print(len([r,d,f for r,d,f in os.walk(r'D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/rsi-home') for x in f]))"
  ```
  **结果＝SyntaxError（fail-loud 如实登记·禁修数）**：`SyntaxError: did you forget parentheses around the comprehension target?`——波令原文 `[r,d,f for ...]` 缺括号，非环境故障。**修正式重跑（明示非逐字）**＝等义剪枝遍历（剔 work/__pycache__）快照后计数＝**191**（脚本 `refresh_verify.py` 末段·refresh 前旧快照未重跑计数·无伪值回填）。
- **第零步四道**：①`LocalToolSearch select:mcp__rocqwash__skills_get` → `mcp__rocqwash__skills_get(rocqwash-mcp-calling)` 全文＋`mcp__rocqwash__capability_index(mode=summary)` 逐器行活名册；②`mcp__rocqwash__exp_list()`（无过滤）全量索引 **26 卡**逐行扫——症状串『回流整合』『cross-home』『分家』titles/tags **零命中＝查无如实登记**（连续第五席零命中·依面 hint 不 variate 重查·未产 exp_get）；③`findings/WAVE-ORDER-INTEG-002.md` 全文＋`contract.json` amendments 段（2026-12-17 pins 重面／2026-12-19 prov 字段＋baseline 1463／2026-12-19b canonical law）；④消费卡＝`ENG-certificate-inheritance-on-byte-identity`（快照等值核工序依据·exp_list 索引行自证）＋本席先例 v2/v4 两卷（`findings/remint.md`·`findings/remint-canon.md` 全文）。
- **in-flight 实勘（快照制如实登记时点）**：本席开工读活家址 `anchors.json`（17:1x）＝7 锚·registry pin 1d734062（v4 漂移态）；随實測再读＝**8 锚**（修正案至 **2026-12-19f**）——**活家址在本席会话窗内被波主重锚**（d：registry 494af4e9 入锚／e：CANON v1.1 重钉 164d48ef／f：prescriptions corrected e8c4bf69 入第 8 锚＋anchors 现势重照 891bc480）。快照以重锚后现势为基（17:16:38）。

## 一、任务① 快照刷新（先删旧·防残件）

- 命令面＝`python -I refresh_verify.py`（scratch 面·`shutil.rmtree(DST)`→`shutil.copytree(LIVE, DST, ignore=work/__pycache__)`）。
- **执行证据**：`OLD rsi-home DELETED`／`COPYTREE DONE`／`LIVE files: 191 | SNAPSHOT files: 191`／`RESIDUE: []`／`MISSING: []`／`MD5 MISMATCHES: []`／**`TREE_EQUALITY: PASS`**。
- **对 v4 快照差集**（172 件基线）：**+19 新件**＝canon001 data 面×6（pack/pack-spec/route/score/score-rows/ledger-round/`_writer-pack-spec-canon001.py`）＋findings×4（`_oj-canon001.md`／`bank-int-002.md`／`doc-int-002.md`／`prereg-canon001.json`）＋prm-feedback×6（bank-int-integ002／doc-int-integ002／fcast1-canon001／oj1-canon001／pack1-canon001／remint-外发包v4）＋`bank/distill-integration-20261219b.md`；**0 删**；**4 改件**＝`CANON.md` 4d850039→164d48ef（v1.1 对抗审 31 条勘）／`anchors.json` 536bf9fa→891bc480（8 锚）／`noise.json` ef0b34e3→acc1dac5（INTEG-002 刷新面）／`prescriptions.md` 3966fce9→e8c4bf69（corrected 重写）。
- **受护面指纹复核**（活家址·刷新时点）：ledger.jsonl md5 da3c1a1dc2d8ecae919e978306566bf7·**26 行**（行 13-26 prov={source_home,integrated_at} 14/14 全带）；noise.json acc1dac590269d52e1c85b0dd14925dd·46047B·14 键·含 integ2_wave_20261219；errors/registry.json 494af4e9f06acc25f916ebeb4881dd0f·classes=12·ids E1..E12 顺延；candidates/ 11 面（README＋10 件）；bank/ 8 面含 distill-integration-20261219b.md。

## 二、任务② 字节核（锚件逐件断言）

对活家址 `anchors.json` anchors 段逐件 md5 断言（`measure_live.py` 实跑输出逐行在卷）：

| 锚 | 实测 | 断言 |
|---|---|---|
| contract.json | 62c4b8d754fff0927cee7acabdd9d444 | PASS |
| CHARTER.md | 20dd6ee613e0e412b8249b7169d3e538 | PASS |
| errors/registry.json | 494af4e9f06acc25f916ebeb4881dd0f | PASS（v4 漂移已闭合·现值入锚） |
| wf-setci-rsi.dwf.ts | b139c9352bfc625911e580e36a6dbf24 | PASS |
| candidates/README.md | a2a7dcf91b53eebc78f1abac7c81eb4c | PASS |
| judge/pack-spec-template.json | 1e817b0e9b30985560fe4c5545ec0d7a | PASS |
| CANON.md | 164d48ef0a9e47fbded352df731e162a | PASS（v1.1 重钉现值） |
| prescriptions.md | e8c4bf69b74ddd641e29df4a285485c0 | PASS（第 8 锚·v4 待办已兑现） |

**8/8 全 PASS＝本波零已知锚漂移**（v4 块两项波主动作项——registry 重锚／prescriptions 入锚——均已兑现；v4 块文字保留为历史登记）。波令「六锚件」框面系 v4 前旧数·按活读数治理如实升级为八锚框。

## 三、任务③ README-HANDOFF.md 重写（v5·v4 全文保留）

- **版本链判定**（fail-loud·详见顶块）：波令（铸 16:02）令「重写 v3（v2→v3 修订块·历史链 v1→v2 保留）」；实勘 README 已 v4（CANON-001·其块自记「v3 包件未落盘·版本越序直上 v4·不虚记 v3 存在」）。v3 直改＝删 v4 正典块＝毁 CANON-001 波产物＋毁「不虚记 v3」登记 → **越序续编 v5**：顶块＝「v4→v5（INTEG-002 补落·波令名 v3）」·v4/v2 块与四家/九家 provenance 历史节逐字保留。
- **v5 顶块兑付波令实质使命**：①指纹去重对账表（92→−78→14→−0→M=14→M'=14·逐簇形）②九家 provenance 表（92 行→14 回流逐家映射·合计行核 14 ✓）③刷新清单（候选 7→10 三件＋56 拷贝剔除＋GAP-[INTEG001]-[2] 扩 4 件；E12 入册；noise acc1dac5 三层地板；蒸馏②件；canon 面升版）④快照字节（191 件·PASS·8 锚）⑤QUICKSTART 状态面摘要。
- **勿扰线与三条使用路径**：保留并校订（勿扰线全部红线保留·标题记 v5 照会；路径 1 增现势红面指针＋R1 三值定谳 v1.1 形＋Rx 引用号机检载体；路径 2 重锚行更新为「8 锚全绿现势」；路径 3 不变；USAGE.md 仍 v1·未授权不改）。

## 四、任务④ QUICKSTART 状态头（API 现势核）

- **命令面**：gh 缺席→curl 匿名 GET 三发（runs?branch=main&per_page=15／branches/main／runs/50466953645/jobs）＝【CLI-face 登记】·全 HTTP 200·零写。
- **本席实读（读窗 2026-12-19T09:08Z 前后·runs listed=15·total_count=742）**：
  - **6684d20 桥面核实＝两败一绿** ✓：50459831085（set-ci-core #1）failure＋50459831960（set-ci-main #89）failure＋50459945154（self-heal #256）success。
  - **败炉归因（如实转引·判权归推送席/波主）**＝两败皆启动即死幽灵炉（doc-int-002 独立读数：jobs total_count=0×4·零时长×4·name=路径字面×4）；源＝`_m2s317-skirtland-rsi-20261219/findings/rsi-report-push.md:15-26`：workflow_dispatch POST **422 `(Line:514,Col:11) 'path' is already defined`**（coqchk-logs 步重复 `path:` 块·PyYAML 静默合并本地全盲·GitHub startup 严格拒绝）；`scripts/push_yml_dupfix.py:18`「the furnace never started」；**判读修正**：6684d20 起「上传 ETIMEDOUT」判读全部作废·#85 上传红属 51c0fce 旧炉＝E12 唯一真炉案例不变。
  - **d9c39f1 绿面现读更宽（如实）**：50432869648 Set CI (main) #88 push **success＝真烧炉绿**＋triage #134／self-heal #255/#253 三维护族绿（#254 failure＝上传红族）——波令「两绿」所指两炉（50449823350/50459541279）核实在内。
  - **主树前移链（现势）**：4e6900c 成对瞬死（50466255024 #90＋50466253894 core #2）→ 25f6d8c #92 cancelled（self-heal #257/#258 两绿）→ **现头 cd47eac＝50468934167 #93 in_progress**（commit「ci: default skip_mac to true」）；**修后炉 e7e6c9a #91（50466953645）已完结 failure——jobs API 本席步面实读＝step8 Build Live tree failure＋step17 gate2 axioms sentinel failure（真启动·wall 21.6min＝内容面红；归因细节判权归盯守席/波主·QUICKSTART 已指向 CANON §二）**。
  - 在飞右删失登记：#93 终态未盯守（右删失·归盯守席/波主）。
- **QUICKSTART 落盘形**：v5 状态头置顶（桥面核实＋归因转引＋d9c39f1 更宽绿面＋前移链＋基线 1463/噪声地板现势）·v4 正典行保留（加 v1.1/corrected 注记）·v2 状态头降历史档案逐字保留。

## 五、任务⑤ MANIFEST.md 重算

- `python -I gen_manifest.py`（scratch 面）→ **MANIFEST v5＝194 件**（根 3＋rsi-home 191·MANIFEST 自身不列·v1 判例）。头部如实载明：版本链 v3→v5 判定／快照刷新工序／回流面与 canon 面清单／**零已知锚漂移**／remint-002 报告与 prm-feedback 系快照后落活家址（v4 席判例·不在本快照·下波携带）。

## 六、任务⑥ 本报告＋PRM 反馈

- 本件＝`findings/remint-002.md`（波令点名路径）；PRM 反馈件＝`findings/prm-feedback/remint-外发包v3.json`（八字段反馈环·`<席名>` 判例遵 `remint-外发包v2.json`/`remint-外发包v4.json` 同名形·该名查无占用＝零冲突）。两件均写活家址 findings/（历席同面·本波波令点名路径授权）。

## 七、纪律与消费登记

- **写权面**：本包 `_setci-rsi-handoff-20261218/`（README/QUICKSTART/MANIFEST/rsi-home 快照）＝波令指定本席写面；活家址仅 findings 两新件（上节）·**受护面零触碰**（ledger/registry/noise/candidates/既有件全零写·本席全程只读活家址其余部分）。
- **MCP 实弹**（黏性环）：`mcp__rocqwash__skills_get`（rocqwash-mcp-calling 全文）／`mcp__rocqwash__capability_index`（mode=summary 逐器行）／`mcp__rocqwash__exp_list`（26 卡全索引·三症状串查无）／`mcp__rocqwash__prm_ledger`（读面 `--state --domain SETCI-RSI-INTEG-002`＝**exit 9 typed**「no rounds recorded」＝本波域无 admission 轮·六席同数如实）／`mcp__rocqwash__exp_append`（batch=SETCI-RSI-INTEG-002·actor=remint-外发包v3·dedup_tag miss 正常 append·**id=EXP-20261219-0045** rc=0）。
- **【不适用登记】**：`prm_pack`（修订席无候选主张可封膛·PRM 五点链属 candidate/judge/apply 步）／`prm_score`（无盲判 rows 可计分）／`prm_route`（无 verdict×grade×confidence 三元组）／`prm_ledger --append`（写权面为外发包非校准账·读面已实弹 exit 9）／`tree_audit`（零 .v/.lean 树面消费·快照对象＝md/json/jsonl/yml 文档与数据面；替代形＝各家收据在卷如 uploadfix `data/tree_audit-rsiwork-uploadfix-doctor.json` exit 0）／技能自检句三读数（mcp_server --selftest／套件线）＝零 CPU 律禁 CPU 功·如实登记不跑。
- **【CLI-face 登记】**：`python -I`（anchors/ledger/noise/registry 解析·md5 全树实测·rmtree+copytree 快照·MANIFEST 直出＝解析与包写面·非 rocqwash 工具 CLI 活调）；`curl` 匿名 GET api.github.com×3（gh 缺席判例·全 GET 零写）；`ls/head/tail/wc/grep`（清点检索）；`cmd /c where gh`＋`command -v gh`（缺席实勘）。
- **PRM 反馈**＝`prm_feedback={path: D:/ComplexAnalysis/attn/_setci-rsi-20261216/findings/prm-feedback/remint-外发包v3.json, count: 5}`（5 面 5 调用·count_basis 在件）。

## 八、观察（fail-loud 登记）

- **O1** 波令两处与现势 stale（均如实登记不擅改）：首动作命令语法残缺（SyntaxError）；「六锚件/README v3」框面系 v4 落盘前旧态——分别以修正式重跑（明示）与越序续编 v5（零毁）处置。
- **O2** 活家址在飞实据：anchors.json 本席两次读间隔内 7 锚→8 锚（波主 2026-12-19d/e/f 重锚落盘）——快照制时点登记 17:16:38·此后活家址任何演进不随本快照。
- **O3** 主会话/API 面新事实：修后炉 #91 e7e6c9a 现为 build＋gate2 内容面红（v4/doc-int 时点 in_progress 右删失已落终态）；4e6900c 成对瞬死为 startup-death 新形态（观侧登记）；#93 cd47eac 在飞。**均呈数不诊断·判权归波主/盯守席。**
- **O4** GAP 在案未裁（本席零裁权）：GAP-[INTEG001]-[2]（候选 source 家址键·已扩 4 件）／GAP-[PUSHRSI]-3/-4/-6/-7／CANON §五 CONF-1（直推 vs PR 主道·待用户裁）——照录。
- **O5** exp 账索引 desync 族（bank-int-002 O3 同族在途）：exp_append 返 id=EXP-20261219-0045 rc=0；索引复读未另行追（多席先例·如实登记）。
- **O6** usage_audit（黏性验消费面）本席未调＝波令五面清单外交付面·不冒称已验；验消费判读归后续审计席。

## 九、verified / notCovered

- **verified**（本席实跑）：首动作逐字跑＋SyntaxError 登记＋修正式重跑 191；快照刷新全链（删旧/copytree/191=191/等值 PASS/差集 +19-0-4）；8 锚逐件 md5 断言 8/8 PASS；受护面五指纹复核（ledger 26 行/registry E1-E12/noise acc1dac5/candidates 11 面/bank 8 面）；curl API 三发（runs 15 行＋branch head＋#91 jobs 步面）；README v5 五块落盘＋v4 逐字保留；QUICKSTART v5 状态头；MANIFEST 194 件直出；MCP 五面（skills_get/capability_index/exp_list/prm_ledger exit 9/exp_append EXP-20261219-0045）。
- **notCovered**：#93 cd47eac 终态未盯守（右删失）；#91 build/gate2 红的根因（判权归波主/盯守席·本席呈数）；4e6900c 成对瞬死归因（观侧登记）；USAGE.md 改版（波令未授权）；usage_audit 验消费腿；活家址 17:16 后演进（快照制）。

—— remint-002 落盘 2026-12-19T17:2x+08·零 CPU·快照制·越序续编 v5 零毁 v4 ——
