# derivation-protocol-measurement

席＝查询协议度量席（query-protocol + measurement derivation seat）·日期 2026-12-12·轮帽 5 内收口。
写域：`D:/ComplexAnalysis/rocqwash/docs/skillmcp-derivations/`（本卷＋两个实测证据件，ASCII 件名，零网络零 push）。

## 0. 第零步申报（typed）

- **skillsLoaded**：`cw-ci-sop`（450 行全文：Read L1-271＋L272-450；Skill 装载面截断已补齐）＋ `cw-heavy-piece-joint`（Skill 全文装载）。
- **cardsRead**：`mu-gap-verdict-20261210`（`C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`·22,828 B·md5 `3911f388cc9a24eeb94a4f08db7ab12f`·56 行全读）。
- **点名路径已读**：`D:/ComplexAnalysis/rocqwash/engine/orchestrator/derivations/decision.json`（17,866 B·md5 `fd61eff59202a6fb311dbd6b026acfa5`·146 行全读）。
- **首动作实跑**：`grep -rn "skill" /d/ComplexAnalysis/rocqwash/docs/exp-ledger.jsonl 2>/dev/null | wc -l` → **36**。
- **standards**：形式化推导纪律（判据表先铸→逐项评估行→结论机械读出）＋铸造纪律（纯 stdlib·md5 python -I 实算·fail-loud·ASCII 件名·代码/docstring 全英文·零网络零 push）＋PRM 反馈律（每次 PRM/MCP 面体验落反馈行·零调用＝零行如实）＋报告标准（每结论附 path:line 或命令与输出·未运行记未运行）。

## 1. 判据表（先铸·每判据带依据锚）

| id | 判据 | 依据锚 |
|---|---|---|
| CR1 | 查询协议须给出 skill_query 的四形（symptom-search / section-fetch / list / batch·batch＝多症候一次调用积分节约），每形有实测载荷定价 | 本 ask §(1)；本卷 §2.3 实测（250 B / 12,337 B / 6,005 B / 去重并集） |
| CR2 | 结果形五件套：节逐字＋行锚＋源 md5＋related 指针＋零命中 fail-loud（NOT_FOUND 禁幻觉） | 本 ask §(1)；decision.json:28 ADJ-C35 与 :103-111 seeded_negatives（G1 证据律同构） |
| CR3 | BEFORE＝每技能字节和（P0 数据）× 每席每波第零步①典型装载模式 | 本 ask §(2)；本卷 §2.1 P0 表（13 skills·425,582 B·本轮 python -I 实测）；判例卡 :28（16 并发帽判例） |
| CR4 | AFTER＝路由表 tokens ＋ 期望查询次数 × 结果尺寸；且 ∀ 参数 AFTER ≤ BEFORE（无劣化情形） | 本 ask §(2)；本卷 §2.3 实测（路由表 6,005 B） |
| CR5 | round-4 试点＝一个真实波跑 query-mode；PRM 一致率 ≥95%；封存负控 ≥3 行混布判定集；lane 包不带 data/ | 本 ask §(2)；decision.json:28（ADJ-C35）＋ :103-111（seeded_negatives 全块）；判例卡 :48（≥3 假绿行封存·与第四轮试点集混布设计一致） |
| CR6 | 注册协议＝冲突检查过的 mcp_server 注册：roster 计数 +1 六镜像位点同步 · TOOL_SPECS 条目 · t_mcp_face 向量 | 本 ask §(3)；本轮实跑 count_guard R3（78 面六位点全等·6/6 PASS）；README.md:324（78-capability roster·tests/t_mcp_face.py EXPECTED_TOOLS=78）；docs/mcp.md:228-230（注册注记体例）；判例卡 :38（78 面 roster·107 件）/:48（repo roster 72→74） |
| CR7 | 并发 actor 侦测＝git status 闸：注册目标位点在飞脏即推迟注册 | 本 ask §(3)；本轮实跑 `git -C /d/ComplexAnalysis/rocqwash status --porcelain`（闸已触发·见 §3.4） |
| CR8 | 铸造纪律全项：md5 python -I 实算、fail-loud 点名、ASCII 件名、代码/docstring 全英文、零网络零 push、未运行如实记 | 本 ask 前言（用户令·本票宪法）；cw-ci-sop 禁忌 10（fail loud·SKILL.md:276）；decision.json:29 ADJ-C37 |

## 2. 查询协议（query protocol）

### 2.1 签名

```
skill_query(skill_id, query, mode) -> result
mode in {"symptom-search", "section-fetch", "list", "batch"}
```

纯 stdlib 实现（文件行扫描＋md5）·零 .v 消费·零网络·登记面不适用【不适用登记：本席未调用任何 .v 编译/门闸面】。

### 2.2 四形与实测定价（本轮 python -I 原型实测·证据件 `_meas_route_table.txt` / `_meas_query_result.txt`）

| mode | 返回 | 实测载荷（案：症候「第零步/缺申报」× cw-heavy-piece-joint） |
|---|---|---|
| symptom-search | 命中行锚＋节 id（不携正文） | **250 B**（6 hits·锚节对照表） |
| section-fetch | 最小包围节逐字＋行锚＋源 md5＋related 指针 | 4 个不同节合计 **12,337 B**（L1-12=1,916 / L45-58=2,286 / L58-102=6,937 / L120-126=1,198）；宽包围上界（跨 hit 未去重全节）**20,156 B** |
| list | 全库路由表（id·md5·节标题） | **6,005 B**（13 行·机械生成·节标题列未人工策展＝未运行项 §6） |
| batch | 多症候一次调用＝多 hit 去重节并集（积分节约） | 本案 symptom＋section 合一次 **12,587 B**；重复节去重节省 8,135 B（6,937×2→1 份＋1,198×2→1 份）＋调用信封一次 |

### 2.3 结果形契约（CR2）

1. **节逐字**：返回字节＝源文件该行区间字节，禁转写禁摘要（锚：判例卡 :30「evidence text 须盘面字节·Read 渲染层会加行首假象」）。
2. **行锚**：`L{start}-L{end}` 节界＋逐 hit 行号。
3. **源 md5**：读时实算随结果返回。
4. **related-section 指针**：同族节/同域技能/卡指针。
5. **fail-loud**：query 零命中 ⇒ 显式 `NOT_FOUND`，禁幻觉节（锚：decision.json:28 G1「证据不足判 INSUFFICIENT 禁 MATCH」同构；判例卡 :44 fourslots md5 漂移 `e4d1d16a≠锚 464781d3` 五席独立同测＝md5 咬合失配禁引用的实弹判例）。

## 3. 度量协议（measurement protocol）

### 3.1 P0 数据（本轮实测·`python -I` 逐文件字节＋md5）

| skill | bytes | md5 |
|---|---|---|
| coq-toy-replacement | 7,176 | 62921b32… |
| cw-ci-sop | **145,506** | 4af240ec… |
| cw-crossline-assets | 7,331 | 6bdd6c92… |
| cw-deep-mining | 11,231 | 35a3573e… |
| cw-dispatch-protocol | 78,903 | 760ba46d… |
| cw-heavy-piece-joint | **20,694** | 2b83ccba… |
| cw-leafification | 10,895 | 712c0cbb… |
| cw-paper-sop | 36,638 | 8b0c804c… |
| cw-recursive-sop | 8,302 | 68adb80a… |
| cw-tail-supply | 27,079 | 9a566f33… |
| cw-wf-dispatch | 28,916 | e3a3acdc… |
| rocqwash-mcp-calling | 20,862 | 9ddcb6d2… |
| rocqwash-net-ops | 22,049 | 9c67b018… |
| **TOTAL（13 skills）** | **425,582** | （均 32,737 B） |

（本票正典对加粗：cw-ci-sop＋cw-heavy-piece-joint＝**166,200 B**。md5 全 32 位值在本轮命令输出在卷，表内截断显示。）

### 3.2 BEFORE（全量装载面）

公式：`BEFORE(S, P) = S × Σ_{s∈P} bytes(s)`，P＝该席第零步①装载集。
波规模实测（`exp-ledger.jsonl`·851 非空行·162 个 distinct batch）：每波席数 **min/中位/max＝1/1/47**。

- 每席正典对：166,200 B ≈ **55,400 tok**（换算申明：CJK 密集 UTF-8 ≈3 B/字·约 1 tok/字 ⇒ tok≈B/3；**tokenizer 未跑＝申明近似非实测**）。
- 16 并发波（判例卡 :28 真并发帽判例）：16×166,200＝**2,659,200 B ≈ 886,400 tok**。
- 库全量口径（若席全载 13 技能）：425,582 B ≈ 141,861 tok。

### 3.3 AFTER（查询面）

公式：`AFTER(S, q, r̄) = R_route + S × q × r̄`。
实测：R_route＝6,005 B（随库线性·随席数零增长）；q̄＝1 batch 调用；r̄＝12,587 B（symptom 250＋节并集 12,337）。

| 口径 | BEFORE | AFTER | 节约 |
|---|---|---|---|
| 每席 | 166,200 B ≈ 55,400 tok | **12,587 B ≈ 4,196 tok** | −92.4%（13.2×） |
| 16 席波 | 2,659,200 B ≈ 886,400 tok | 6,005＋16×12,587＝**207,397 B ≈ 69,132 tok** | −92.2%（12.8×） |
| 上界 | 全载 425,582 B | 全节 fetch＝文件全集＝BEFORE | **AFTER ≤ BEFORE 恒成立**（最坏 query＝全量取回，协议无劣化情形） |

### 3.4 round-4 试点设计（CR5）

- **载体**：一个真实波的 judge leg（P-close·prm_close 五点链）跑 query-mode——席位第零步①改走 skill_query batch；lane 包不带 data/（decision.json:107 blind_rule）。
- **判定集**＝true rows ∪ 封存负控 rows；负控＝派发方封存假绿行 **≥3 行**（decision.json:105-106 min_seeded=3·判例卡 :48）。
- **验收电池（全过才绿）**：
  1. **PRM 一致率 ≥95%**（true rows 上 judge triple MATCH/MISMATCH/INSUFFICIENT×G×H/M/L vs ground truth；decision.json:55-56 词表）。
  2. **负控零容忍**：judge MATCH 于任一封存负控＝judge face 硬红禁降档（decision.json:109 judge_match_on_negative·G1 破）；逮住负控＝反假绿探针活。
  3. **查询形机检**：每个 result 五件套齐备且源 md5 与盘面咬合（§2.3）。
  4. **count_guard 6/6 绿**（注册后 roster=79）。
- **前置闸（机械读出）**：注册被并发闸阻（§4.4）⇒ **试点必须排在并发增量落定、注册 79 复绿之后，禁带病开跑**。

## 4. 注册协议（registration protocol）

### 4.1 冲突检查总闸＝count_guard R3（本轮实跑·roster 基线=78）

命令（本席当轮实跑）：`cd /d/ComplexAnalysis/rocqwash && python -I tools/count_guard.py --repo .`
输出逐字（尾段）：

```
R3 mcp-roster: SELFTEST_ROSTER_COUNT=78 (tools/mcp_server.py:288) == AST TOOL_SPECS=78 == AST EXPECTED_TOOLS=78 == CAP row=78 == README.md:324=78 == README.zh.md:313=78 == mcp.md:3=78 == mcp.md:234=78 -> ok
COUNT-GUARD PASS (6/6 checks green; lag: census 88 vs disk 93, declared-lag)
```

机理：注册＝roster `N→N+1` **六镜像位点同步 +1**；任何并发 actor 的计数增量在此机械撞红（位点不齐＝RED fail-loud 禁静默钳）＝冲突检查的牙。历史体例同构（docs/mcp.md:376-431 逐轮 64→68→69→71→72→74 全绿链）。

### 4.2 +1 编辑面清单（roster 78→79）

1. `tools/mcp_server.py:288` `SELFTEST_ROSTER_COUNT=79`＋`TOOL_SPECS` 追加 `skill_query` 条目＋`EXPECTED_TOOLS=79`；
2. `docs/CAPABILITY-INDEX.md` 工具行追加（roster 行锚 CAP-INDEX:35「MCP roster | 78」）；
3. `README.md:324` / `README.zh.md:313` / `docs/mcp.md:3` / `docs/mcp.md:234` 各 78→79；
4. `tests/t_mcp_face.py` `EXPECTED_TOOLS = 79`＋新增 probe（锚 README.md:324「machine-checked by tests/t_mcp_face.py EXPECTED_TOOLS = 78」；注册注记体例 docs/mcp.md:228-230——skill_query 读本地技能文件＝**零网络面**→不加 net 闸，无闸 probe 一条＋自检 face）；
5. `cw.sh` 路由 case＋`README-cw.md`（R4：routes 92→93·union 95→96；R5 targets 90→91，若携新目标脚本）。

### 4.3 t_mcp_face 向量

- default-deny 无闸断言（probe 5 族体例·docs/mcp.md:228-230）：skill_query 零网络面不受 NET 闸；
- 自检 face：list 全行 md5 与盘面咬合＋symptom-search NOT_FOUND 语义＋section-fetch 锚节可回读——selftest rc0。

### 4.4 并发 actor 侦测＝git status 闸（本轮实跑·**闸已触发**）

命令（本席当轮实跑）：`git -C /d/ComplexAnalysis/rocqwash status --porcelain`（rc=0）：

```
 M README-cw.md
 M README.md
 M README.zh.md
 M cw.sh
 M docs/CAPABILITY-INDEX.md
 M docs/exp-ledger.jsonl
 M docs/mcp.md
 M docs/prm-calibration-ledger.jsonl
?? INSTALL.md
?? docs/skillmcp-derivations/
```

判读：注册目标位点中 **5/6 已在飞脏**（README.md·README.zh.md·docs/mcp.md·docs/CAPABILITY-INDEX.md·cw.sh）→ 存在并发 actor 增量未落定 ⇒ **注册闸触发＝注册推迟**（禁与在飞增量并行改计数面＝count_guard 必撞红）。`docs/skillmcp-derivations/` 系本席写域（?? 未跟踪·与在飞增量无碰撞）。清闸条件机械：并发增量 commit 落定 → 目标面零脏复验 → 执行 §4.2 编辑 → count_guard 79 复绿。

## 5. 逐项评估行（判据 → 证据 → 判定）

| CR | 证据（命令与输出 / 文件:行，均本轮实跑或实读） | 判定 |
|---|---|---|
| CR1 | §2.2 四形＋实测 250/12,337/6,005/12,587 B（`python -I` 原型·证据件在卷） | held |
| CR2 | §2.3 五件套·锚 decision.json:28/:103-111·判例卡 :30/:44 | held |
| CR3 | §3.1 P0 表 13 skills 425,582 B（python -I 实测）；§3.2 正典对 166,200 B；ledger 851 行/162 batch/1/1/47 | held |
| CR4 | §3.3 实测表＋上界论证（AFTER≤BEFORE 恒成立） | held |
| CR5 | §3.4 电池四条·锚 decision.json:28/:103-111·判例卡 :48 | held |
| CR6 | §4.1-4.3·count_guard 本轮实跑 6/6@78·README.md:324·docs/mcp.md:228-230/:376-431·判例卡 :38/:48 | held |
| CR7 | §4.4 git status 本轮实跑 rc=0·5/6 目标位在飞脏 → 闸触发 | held（闸按设计触发＝判据成立；后果＝注册推迟） |
| CR8 | md5 全部 python -I 实算；件名 ASCII（derivation-protocol-measurement.md·_meas_route_table.txt·_meas_query_result.txt）；代码/docstring 全英文；零网络零 push；未运行清单 §6 | held |

## 6. 结论（判据机械读出·禁跳步）

1. CR1-CR5、CR8 held ⇒ **查询协议与度量协议可判 derivable**：每席每波第零步①面 166,200 B → 12,587 B（13.2×·−92.4%）；16 席波 2,659,200 B → 207,397 B（12.8×）；协议上界安全（AFTER≤BEFORE 恒成立）。
2. CR6 held ⇒ 注册协议成立：+1 编辑面六位点＋t_mcp_face 向量＋count_guard 总闸；本轮基线 roster=**78**（count_guard 实跑绿）。
3. CR7 触发 ⇒ **注册即时态被阻**：5/6 目标位点在飞脏。round-4 试点放行条件（全机械）：①git 闸清（目标面零脏）②注册 79＋count_guard 6/6 复绿 ③§3.4 电池四条全过（一致率 ≥95%＋负控零 MATCH＋查询形机检＋count_guard 绿）。
4. 未运行项如实（禁充当通过）：tokenizer 实测未跑（换算为申明近似）；路由表症候关键词列未人工策展（原型=机械节标题）；exp-ledger 36 条 "skill" 命中仅抽样 6 条未逐行判读；skill_query 本体未实现（本卷＝协议推导面，实现属注册后续票）。

## 7. PRM 反馈行（随执行卷回流）

本波 **PRM/MCP 面调用＝0**（count_guard／git status 均 CLI `python -I`／git 实跑，非 MCP face）→ 反馈行 **0 行，如实申报**（decision.json:21 ADJ-C22「zero calls = zero rows honestly, fabricated rows forbidden」）。

## 8. 证据件清单（写域内）

- `derivation-protocol-measurement.md`（本卷）
- `_meas_route_table.txt`（路由表原型实测件·6,005 B·机械生成）
- `_meas_query_result.txt`（section-fetch 原型实测件·20,156 B·宽包围上界案）

——查询协议度量席·2026-12-12·零网络零 push·轮帽内收口
