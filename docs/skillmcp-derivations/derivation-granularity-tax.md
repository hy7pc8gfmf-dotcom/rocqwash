# derivation-granularity-tax — 清单粒度与税额推导卷（manifest-granularity + tax derivation seat）

> 铸卷 20261212·席位=粒度税额推导席·写域仅 `D:/ComplexAnalysis/rocqwash/docs/skillmcp-derivations/`·零网络零 push。
> 纪律：判据表先铸（每判据带依据锚）→逐项评估→结论=判据自然读出·禁主观跳步；每结论附 path:line 或命令＋输出；未跑记未跑。

## §0 第零步申报（typed）

- **skillsLoaded**：`cw-ci-sop`＋`cw-heavy-piece-joint`（Skill 面装载）。本席纯文档推导·不涉 .v/编译·温控包裹与绿判四件套【不适用登记】。
- **cardsRead**：`memory/mu-gap-verdict-20261210.md`（全文 57 行）＋`MEMORY.md`（grep 命中件）＋`engine/orchestrator/derivations/decision.json`（全文 146 行）＋`docs/CAPABILITY-INDEX.md`（:33-:35 三行锚）。
- **首动作**：按 ask 原样执行（命令与输出逐字在 §1·A）。

## §1 实测账（本席第一手·全部当轮实跑）

### A. P0 首动作（ask 点名命令·逐字执行）

命令：`for s in cw-ci-sop cw-crossline-assets cw-deep-mining cw-dispatch-protocol cw-heavy-piece-joint cw-leafification cw-paper-sop cw-recursive-sop cw-tail-supply cw-wf-dispatch coq-toy-replacement rocqwash-mcp-calling rocqwash-net-ops; do f="C:/Users/Live/.zcode/skills/$s/SKILL.md"; [ -f "$f" ] && echo "$s $(wc -c < "$f") $(grep -c "^## " "$f")"; done`

输出（13 部全在盘·零缺席）：

```
cw-ci-sop 145506 34
cw-crossline-assets 7331 7
cw-deep-mining 11231 6
cw-dispatch-protocol 78903 34
cw-heavy-piece-joint 20694 9
cw-leafification 10895 9
cw-paper-sop 36638 16
cw-recursive-sop 8302 10
cw-tail-supply 27079 14
cw-wf-dispatch 28916 15
coq-toy-replacement 7176 8
rocqwash-mcp-calling 20862 6
rocqwash-net-ops 22049 7
```

**文件总量 = 425,582 字节·`##` 节总数 = 175**（上表求和·wc -c 口径）。

### B. 175 节切面表（python -I 机械抽取·`^## ` 切分）

逐节 start/end 行·节体字节数·交叉引用标记（节体含 `§`/`详卡`/`references/`）·镜像节标记（标题以 `EN ` 起 or `修订日志`）：

| 技能 | 字节 | 节数 | 均字节/节 | 交叉引用节 | 镜像节 |
|---|---|---|---|---|---|
| cw-ci-sop | 145506 | 34 | 4279 | 32 | 1 |
| cw-crossline-assets | 7331 | 7 | 1047 | 5 | 2 |
| cw-deep-mining | 11231 | 6 | 1871 | 5 | 1 |
| cw-dispatch-protocol | 78581 | 34 | 2311 | 17 | 1 |
| cw-heavy-piece-joint | 20694 | 9 | 2299 | 9 | 0 |
| cw-leafification | 10895 | 9 | 1210 | 3 | 0 |
| cw-paper-sop | 36638 | 16 | 2289 | 15 | 1 |
| cw-recursive-sop | 8302 | 10 | 830 | 0 | 1 |
| cw-tail-supply | 27079 | 14 | 1934 | 13 | 1 |
| cw-wf-dispatch | 28916 | 15 | 1927 | 5 | 1 |
| coq-toy-replacement | 7176 | 8 | 897 | 0 | 0 |
| rocqwash-mcp-calling | 20862 | 6 | 3477 | 6 | 1 |
| rocqwash-net-ops | 22049 | 7 | 3149 | 2 | 1 |
| **合计** | **425260†** | **175** | **2430** | **112/175（64.0%）** | **11** |

†LF-join 抽取口径；与 wc -c 总量 425,582 差 322 字节，**逐文件对账全差归属 cw-dispatch-protocol 一件**（抽取 78,581 vs wc 78,903＝差 322·其余 12 件逐字节吻合）→ 该件为唯一 CRLF 文件（322 个 `\r`）。节级 min=113B / median=1,273B / max=14,913B（同脚本口径）。

### C. G-precision 探针（三词命中收缩实测·同脚本）

查询词 → 技能级命中（必读=命中技能全文字节和）vs 节级命中（必读=命中节体字节和）：

| 查询词 | 技能级命中 | 技能级必读 | 节级命中 | 节级必读 | 收缩率 |
|---|---|---|---|---|---|
| `首编` | 4 部 | 273,697 B | 8 节 | 34,769 B | **12.7%（7.9×）** |
| `-silent` | 1 部 | 145,506 B | 1 节 | 5,133 B | **3.5%（28.3×）** |
| `cancel-in-progress` | 2 部 | 224,087 B | 6 节 | 30,925 B | **13.8%（7.2×）** |

技能级词表重叠实存（`首编` 同词命中 4/13 部）→ 13 行技能级触发面不足以路由，175 行节级面把必读量收缩 6-28×。

### D. 78 面 description 税额（ast 遍历 `TOOL_SPECS`·python -I·零网络）

- 锚：`tools/mcp_server.py:1568`（`TOOL_SPECS = [`）·`tools/mcp_server.py:288`（`SELFTEST_ROSTER_COUNT = 78`）·`tests/t_mcp_face.py:372`（`EXPECTED_TOOLS = [`）·`docs/CAPABILITY-INDEX.md:35`（roster 78＝62 cli+1 file+6 builtin+5 task·三方集合相等）·卡 mu-gap-verdict-20261210.md:38（tools/ 107 件·78 面 roster 安装包）·本会话 deferred 面清单逐名点数 = 78（三源吻合）。
- 实测输出：**faces=78·名字合计 996 字符·description 合计 54,927 字节·均 704.2 字节/面·零计算形（全字面）**。最大五面：axiom_sweep 2,969B / net_diag 2,100B / repo_sync_apply 1,817B / capability_ratchet 1,440B / rocq_build 1,419B；最小：baselinediff 144B。
- **现役工具表税额 = 55,923 字节（54,927＋996）**。token 折算按英文 ≈4 字符/token 估 ≈ **14.0K token**（字节为实测·token 为估计值·换算率已申报）。
- 每面增册簿记成本实证：`CAPABILITY-INDEX.md:33-35` 三行各携逐增量记账链（57→78 逐面 advance 注·INDEX 条目/树 .py 文件/roster 三账同步）→ **+1 面 = INDEX 条目＋EXPECTED_TOOLS＋SELFTEST_ROSTER_COUNT＋count_guard 四处同步**。

### E. md5 实算（python -I·13 部全钉）

```
cw-ci-sop 145506 4af240ec660e502b516f755f75770150
cw-crossline-assets 7331 6bdd6c92a65933a25b7d6da7c8df9458
cw-deep-mining 11231 35a3573e6bc45e493efc159f0be66787
cw-dispatch-protocol 78903 760ba46dcbe23ad0eefa21fa3c4e0545
cw-heavy-piece-joint 20694 2b83ccba7d9e1a05f55d5f6a445b6ee3
cw-leafification 10895 712c0cbb937ee9ada24fec2ac5d67ce2
cw-paper-sop 36638 8b0c804c8c3088adbb42acaf8dd0d052
cw-recursive-sop 8302 68adb80a93526c18d07d1aaeb6ba99ee
cw-tail-supply 27079 9a566f337758e53740d4ba8765f12510
cw-wf-dispatch 28916 e3a3acdc8d9a7df38c64b7a165475687
coq-toy-replacement 7176 62921b32899289306e38fbd559d4ca7d
rocqwash-mcp-calling 20862 9ddcb6d28baef20edc2f84721cb730c0
rocqwash-net-ops 22049 9c67b018879cf7e52168c808acd78c45
```

### F. 上位锚（引用面）

- `decision.json:4` ADJ-C01（routing.jsonl=8 行·mcp_routing=14·total_docs=272）·`:13` ADJ-C14＋`:48` candidate_cap（**cap=8 hard ceiling·超帽=usage fault 禁静默钳**）·`:21` ADJ-C22（每次 PRM/MCP 面调用落一行反馈·零调用=零行如实）。
- `cw-ci-sop` 头注：版本链 v1.1→v2.17·全史外置 `references/version-lineage.md`（按需读）·现行仅录最新增量——**版本法正例**；且 34 节中 11 节标题自带「v2.x 新立」＝**节级 append 式修订**（新法立新节·旧节少改）。
- `cw-dispatch-protocol` 条款 C「请求合并（一次请求多步）」——批查询形式的上位锚。
- `cw-heavy-piece-joint` §五 阈值表 face_audit 800 字符窗口——**有界渲染窗**先例；§五 轮帽=3/尺度四档等经验值表。
- 卡 `mu-gap-verdict-20261210.md:50`（272 原子八源·双形索引·技能13 为其中一类）——本席 175 节面是技能 13 原子的下一层细分。

## §2 判据表（先铸·每判据带依据锚）

| 判据 | 规则（可机械判定） | 依据锚 | 度量 |
|---|---|---|---|
| **G-precision** | 命中→必读收缩率：节级必读 ÷ 技能级必读，越低越优 | §1·C 三词探针（12.7%/3.5%/13.8%）＋`rocqwash-mcp-calling` §二 五场景路由表（技能级路由已存在=更细路由是实需） | 收缩 % |
| **G-selfcontained** | 行级可判定性：读 manifest 行（指针＋症状＋一句旨）即可决定开不开节，不要求节体独立可读 | §1·B 交叉引用 112/175=64.0%（节间互指是既成事实·切面造不出隔离）＋ask 铸造纪律「原子=指针＋症状＋一句旨（禁灌内容）」 | xref 率＋行字段完备性 |
| **G-maintenance** | 技能修订时的清单同步成本：手工改行数越少越优；再生可机械则成本=1 命令＋受触节重铸 | §1·F 版本法（cw-ci-sop 版本链外置＋append 式立节）＋`mcp__rocqwash__registry_regen` 面（衍生册机械再生先例）＋§1·D 每面增册四处簿记 | 手工同步行数/次修订 |
| **G-count** | 清单总行数=13 部全 `##` 节=175；税额归属：清单**永不全量进模型上下文**（服务端被查）→模型侧税=0 行·服务侧税≈50-60KB 册文件＋维护 | §1·B 合计行＋本卷 §6 caps 架构（查询结果≤64 行帽） | 行数（175）＋模型侧可见行数（0） |

## §3 逐项评估（三切面选项 × 四判据）

选项 **A=每 `##` 节一行（175 行）**；**B=症状簇聚合（行数更少·簇边界靠人裁）**；**C=混合（节为主＋簇标签）**。

| 判据 | A 每 ## 节 | B 症状簇 | C 混合 |
|---|---|---|---|
| G-precision | 命中=节·收缩 3.5-13.8%（实测） | 簇≥节 → 必读≥A·收缩劣化 | =A（簇标签只加排 HELP·不减必读） |
| G-selfcontained | 行级一句旨可判定（64.0% xref 由行字段承载） | 簇内跨节拼接·行更长更难一句旨 | =A |
| G-maintenance | **再生完全机械**（标题=稳定键·lines[] 再生重算·curated 字段行移位免疫·受触节才重铸） | 簇边界随内容漂移·**无机械再生**（每次修订人裁簇） | 簇标签层同 B 病 |
| G-count | 175 行·模型侧 0（服务端被查） | 行数少但不可再生=隐性税 | 175＋标签 |

另判据（纪律面·ask 宪法「禁主观跳步·机械闸优先」）：B/C 的簇边界=主观裁量，违机械铸造纪律；A 全程 `^## ` 机械切分·md5 可验·再生可重放。

## §4 结论一：切面规则（统一·机械）

**统一采用选项 A：每 `##` 节一行，13 部一律。** 配三条机械处理规则（非豁免·无裁量）：

1. **镜像/日志节降权**：11 个镜像节（`EN summary`×8/`EN mirror`×2/`修订日志`×1）照铸行·`symptoms[]=[]`·查询面按「空 symptoms 不得入命中」排序规则挤出（不删行·不改 schema）。
2. **节前头块→behavioral_lines**：首 `##` 之前的头块（标题/frontmatter/权威链等常在法条）不铸节行·改铸 `behavioral_lines[]`（常在生效行·逐行带行号锚）——切面永不遮蔽常在法。
3. **清单=衍生件（版本法）**：`lines[]` 由再生脚本按节标题锚机械重算；`symptoms/keywords/summary/behavioral_lines/query_examples` 为一次铸造的 curated 字段·行移位免疫·仅受触节重铸；每技能 md5 钉册（§1·E）·**md5 失配=清单陈旧=fail-loud 禁服务**。再生先例=`registry_regen` 面。

判据自然读出：A 在 G-precision 持平最优（实测收缩数据独有）·G-maintenance 唯一可再生·G-count 税被「服务端被查＋模型侧 0 行」架构吸收·纪律面唯一无裁量 → A 胜出非偏好是判据读出。

## §5 结论二：meta-face 形与工具表税额算术

| 形 | 面数 | description 增量 | 工具表总量 | token 增量（est @4c/t） | 簿记增量 |
|---|---|---|---|---|---|
| 现役（基线） | 78 | 55,923 B（实测·§1·D） | 55,923 B | ≈14.0K | — |
| **+1 meta-face** | 79 | +≤1,500 B（新面 description 预算帽） | ≈57.4 KB | ≈+0.4K | 1×（INDEX+EXPECTED_TOOLS+SELFTEST_ROSTER_COUNT+count_guard） |
| **+13 family** | 91 | +13×≈1,200B≈15.6 KB | ≈71.5 KB | ≈+3.9K | 13× |

- family 相对 meta-face **多付 12 面 ≈ +14.1 KB ≈ +3.5K token 常驻/会话**，lookup 能力零增益（`skill_id` 本可作参数）。
- meta-face 另一重收益：把 13 部正文（425,582 B）变为**可查**——`首编` 类查询必读从 273,697 B 收缩到 ≤34,769 B（§1·C 实测）；对照「无清单·整载 SKILL.md」路径（cw-ci-sop 单部即 145,506 B）。
- **判定：单一 meta-face** `skill_query(skill_id?, query | queries[]≤8)`。`skill_id` 省略=13 部族内全域查；**未知 skill_id=typed 错 `SKILL-ID-UNKNOWN`·fail-loud·禁静默回落全域查**（零静默律·decision.json:48 同族语义）。

## §6 结论三：caps 三件（全部继承 8-族先例·组合不钳）

1. **路由表帽（token）**：模型可见路由表面 **≤8 行 × ≤80 token/行 = 640 token 硬顶**。锚：`decision.json:4`（routing.jsonl=8 行）＋`decision.json:13/:48`（candidate_cap=8·hard ceiling·超=usage fault 禁静默钳）。超帽追加=typed `CAP-EXCEEDED`·**禁静默钳**。
2. **查询结果帽（行）**：每查询 **top-8 命中 × 每命中 ≤8 行 = ≤64 行**（≈≤4KB≈≈1K token est）。命中行=指针＋症状＋一句旨（§4 规则 2 同纪律）·非内容灌载。有界窗先例=face_audit 800 字符窗（cw-heavy-piece-joint §五）。**组合不变量：8 查询×8 命中=64 行恰=全局帽·帽以乘法组合·永不钳**（满批无裁剪·零静默）。
3. **批查询形式**：`queries[] ≤8/调用`·每项 `{skill_id?: str|null, q: str}`。锚：cw-dispatch-protocol 条款 C「请求合并（一次请求多步）」；帽值继承 8-族（ADJ-C14＋routing-8）。

## §7 manifest 铸造格式判定（正形=同目录 `manifest-format.json`）

字段按 ask 钉死：`sections[]{section_id,title,lines[],symptoms[],keywords[],summary}`＋`behavioral_lines[]`＋`query_examples`。约定：

- `section_id`=`<skill_id>::sNN`（01 起·机械编号）；`lines`=[起,末]·1-based 含端；`symptoms[]`≤8 条·用用户症候词表原词（CJK 合法）；`keywords[]`≤8；`summary`=一句旨 ≤60 token·禁内容灌载；镜像节 `symptoms[]=[]`（§4 规则 1）。
- `behavioral_lines[]`=每行 `{line,text}`（行号锚+原句缩写）；`query_examples[]`=每项 `{q,expect[],note}`·**expect=铸造意图·建册时引擎须验 ≥1 命中·零命中=红**。
- 铸造状态：cw-heavy-piece-joint 9 节**全 cast（curated 完整·样例部）**；其余 12 部机械字段（section_id/title/lines/md5）已全量在册·curated 字段留待续波机械+人工铸造（**本卷未伪造**·`casting` 字段如实标 `mechanical-only`）。

## §8 PRM/MCP 反馈行（ADJ-C22：每调用一行·零调用=零行如实）

本波 MCP 面调用共 **1 次**：`exp_append`（本卷记账·actor=granularity-tax-seat·batch=skillmcp-derivations）——**回执：rc=0·appended id=EXP-20261212-0090·ledger=docs/exp-ledger.jsonl**。调用体验：schema 五键（tool/points/evidence/batch/actor）·dedup_tag 服务端消费不落 argv·返回携 entry id。〔透明注记：该面按自身契约把账行落其正典位 `docs/exp-ledger.jsonl`（域外一处）——此为 ask「PRM 反馈律·随执行卷回流」与 cw-heavy-piece-joint §六「审计记账腿强制」所命名的面行为，非本席域外铸件；本席交付物严格限于写域两件。〕其余 PRM/MCP 面 **零调用=零行**（无体验不伪造）。反馈行随执行卷（本卷＋result）回流。

## §9 诚实边界（未跑/未做·禁填placeholder充数）

1. **13 部全文逐字 Read 未全做**：cw-heavy-piece-joint 全文在卷（Skill 装载·完整）；cw-ci-sop 经 Skill 装载（装载体截断·非全文）；其余 11 部=标题面＋机械切面级。本卷承重证据全部来自**当轮实跑的机械抽取与探针**（§1·A-E·对 13 部全量执行）；175 行 curated 全铸=续波工序（§7 如实标注）。
2. **token 数为估计**（换算率已申报）；字节为实测。
3. **清单服务端构建未实现**：本波只铸格式卷＋推导卷（ask 写域两件）·skill_query 面本体=候令后续工程票。
4. **无自编可执行件**：本波零代码铸件·selftest rc0 项以 **JSON 机械校验替代**（字段完备/175 节/id 唯一/样例 curated 四断言·rc 见提交卷）。
5. 写域核验：本波仅写 `docs/skillmcp-derivations/` 下两件·域外零写。

——铸毕 20261212·粒度税额推导席
