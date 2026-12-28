# SHARED-BRIEF-XLINK-20261228 · 文档交联系统 xlink 正典（设计卷+实施合同·唯一内容源）

> 波=XLINK-20261228·脚本=attn/_rw-xlink-20261228/wf-xlink-20261228.dwf.ts·20 并发帽·共享正典单源（KPI 面向 99.9%）。
> 用户令（20261228）：先设计规划后实施·工作流执行——三文档域（PRM-发行包/RSI-SetCI/pilot 技能夹）相互关联；尾索引+总索引+向量索引交联；圈号注释+热点链接；技能目录只做一只（**pilot=rocqwash-mcp-calling**·账号级修订后其余技能夹候对齐）。

## 0 · 安全面与治法兼容（最高优先）

- **零侵入律**：一切 scoped 文档既有字节禁改——交联只允许两种落形：(a) 文末 marker 块追加（§2·append-only 正典律兼容）；(b) pilot SKILL.md 的新增修订段（用户明令授权的账号级修订）。P2 机械证明＝逐文档「剥块后前缀 md5==动前 md5」。
- append-only 正典件（CANON.md/prescriptions.md/CHARTER/版本三件套）：正文零注入·圈号热点由尾块承载。
- PRM 包完整性闭环：尾块入包后 MANIFEST 同轮刷新+zip 重铸+CHANGELOG.append 一行 [v1.9-xlink]（P2 driver 机械）。
- 沙箱数据面排除：RSI-SetCI `organ/adversary/**`、`organ/state/` 不入 scope。

## 1 · Scope（builder scope 清单·机械枚举）

- A：`D:/PRM-发行包/**/*.md`（排 dist/ lineage/ *.bak* __pycache__）≈204 件
- B：`D:/CI/RSI-SetCI/**/*.md`（排 organ/adversary/ organ/state/ *.bak*）≈12 件
- C：`C:/Users/Live/.zcode/skills/rocqwash-mcp-calling/SKILL.md`（1 件·pilot）
- 根别名（短坐标形）：`PKG:=D:/PRM-发行包`·`VLT:=D:/CI/RSI-SetCI`·`SKL:=C:/Users/Live/.zcode/skills/rocqwash-mcp-calling`

## 2 · 尾索引块（L2·格式逐字·idempotent）

每份 scoped 文档文末（无尾块则追加·有则整块置换）：

```
<!-- xlink:auto-v1 begin · builder=xlink_build/1 · 机械生成·rebuild 置换本块·既有字节零改动 -->
**关联索引（xlink）** ①`<绝对路径>`（<rel-type>·<权重量化>）②…③…（top≤5·种子边优先按 kind 序 entry-point>depends>lineage>canon-chain>source-system>inferred）
检索：`python -I D:/CI/RSI-SetCI/xlink/xlink_query.py --search "<本文档标题词>"` ｜ 总索引：`D:/CI/RSI-SetCI/xlink/INDEX.md`
<!-- xlink:auto-v1 end -->
```

- 块≤12 行；无足够关联件时保留①检索+总索引两行（块不空）；SKILL.md 的块落在修订段之后。
- 圈号=数字注释（字典形）：①②③ 对应该块内条目序·坐标=绝对路径；INDEX.md 供人类浏览版同序。

## 3 · 注册表（L0 种子边·registry.jsonl·append-only dated）

- 行形：`{"ts":"<ISO>","from":"<root-alias:relpath>","to":"<root-alias:relpath>","kind":"entry-point|depends|lineage|canon-chain|source-system","note":"<≤40字>"}`（from/to 用根别名短坐标）
- 注册表席铸 **≥30 条种子边**（hub 必连：PRM 白皮书↔faces/×4↔install/INSTALL；VERSIONING↔lineage/README；rsi/README↔VLT CHARTER/USAGE/organ/CHARTER；SKILL.md↔白皮书/USAGE/docs/mcp.md(canon·repo 面·坐标=repo 相对径+origin/main 版注)/organ census/xlink；CI_Set 类正典链 CHARTER↔CANON↔prescriptions↔anchors）。
- L1 推断边（builder 机械）：余弦 top-3·`kind=inferred`·入 index.json 不入尾块正文（尾块只放种子边+权重最高 1 条推断边）。

## 4 · builder/CLI 合同（xlink_build.py·xlink_query.py·纯 stdlib）

- `xlink_build.py`：扫 scope→解析种子 registry+L1 余弦（向量配方=**crc32 特征哈希 TF-IDF 稀疏·dim=2048·与 organ census 同源**）→发 `INDEX.md`/`index.json`/`vectors.json`→尾块注入/置换→**幂等自证（连跑两次 emitted 字节全同）**；输出终行 `XLINK-BUILT docs=%d edges=%d seed=%d inferred=%d secs=%.1f`。
- `xlink_query.py --search "<terms>" | --related <doc> | --backlinks <doc> | --hotspots <doc>`：首行 `XLINK-HEAD builder=xlink_build/1 docs=<n>`；--selftest 各命令≥1 断言·终行 `XLINK-SELFTEST pass=%d fail=%d`·exit0 ⟺ fail=0。
- 家址=`D:/CI/RSI-SetCI/xlink/`（正典本件+registry+三 py+INDEX/index/vectors·craft 面入 vault MANIFEST）。

## 5 · pilot 技能修订合同（SKILL.md·账号级）

- mcp-calling SKILL.md（95 行）文末追加 `## 关联索引（xlink·文档交联）` 修订段：①-⑥ 热点（白皮书/faces/RSI-SetCI 正典三件/organ census+query/repo canon docs/mcp.md+tools/xlink_query 命令形）+尾索引块+「其余技能夹候本账号级修订后对齐」注；既有 95 行零字节改动（追加式）。
- 镜像义务（本波 driver 机械）：knowledge 文件夹归档（章程「源修订后须重新归档」）+CI/Compile 平面件刷新；canon（rocqwash repo）lag=候 repo PR 波（如实注·不越权写 repo）。

## 6 · 验收门（P2/P3）

- 幂等：build×2 emitted 全同；零侵入：scoped 全文档剥块前缀 md5==动前；查询：--selftest fail=0+--search 白皮书词命中①条；镜像矩阵：SKILL.md 四址（zcode/knowledge/CI/Compile）全同；包闭环：PRM MANIFEST 行数+zip 件数刷新+CHANGELOG [v1.9-xlink] 行在。

## 7 · PRM/纪律

- 第零步三道（skills_get＋exp_list(batch=SETCI-RSI-RED32-001)＋exp_list(batch=XLINK-20261228)＋读本正典）缺申报=机械拒收。
- 全席收尾 exp_append(batch=XLINK-20261228)+回执 prm_feedback={path,count}+七字段链回执；遇阻如实 stop 禁硬凑。

—— SHARED-BRIEF-XLINK-20261228 落盘 2026-12-28 · 接管席铸（设计先行·用户令）· 全席唯一内容源 ——

## §8 · v2 增补（20261228 用户三令·dated append·本节为 v2 权威契约，与 §1-§7 冲突处本节胜）

1. **数据库锚=D:/knowledge**（实测在册：cards 2,617+docs 28+skills 14+MANIFEST.tsv md5 级治理+PATHMAP junction 制+检索索引.md 1.9MB 唯一权威版；`D:/ComplexAnalysis/knowledge` 已空壳——PATHMAP 时代迁址）。**DB 家址=`D:/knowledge/xlink/`**（registry.jsonl/index.json/vectors.json/INDEX.md 四数据面落此）；机械面（xlink_build.py/xlink_query.py/roots.json）留 `VLT/xlink/` 并在 VLT MANIFEST 注册。
2. **roots.json 别名坐标（禁硬地址律）**：`{"knowledge":"D:/knowledge","pkg":"D:/PRM-发行包","vlt":"D:/CI/RSI-SetCI","skl":"C:/Users/Live/.zcode/skills/rocqwash-mcp-calling","repo":"D:/ComplexAnalysis/rocqwash","attnexp":"D:/ComplexAnalysis/attn/跨线资产/分析与工单/exp"}`——registry/尾块/INDEX/index.json 一切坐标一律 `alias:relpath` 形（如 `knowledge:cards/E-CI-xxx.md`·`pkg:docs/…`）；解析唯一入口=xlink_query（读 roots.json）·尾块人读行给别名坐标+解析命令（**禁绝对路径**）。
3. **经验域入铰链（index-only 零触）**：knowledge `cards/*.md`（2,617）+`docs/*.md`（28）+`skills/*/SKILL.md`（14）＋repo `docs/exp-ledger.jsonl`（单节点·入口边）＋`attnexp:` 40 件——全部**入向量/倒排/图索引但不注尾块不触字节**（knowledge MANIFEST.tsv md5 治理保护·零侵入律升格=KNW/AEXP 域禁任何写入·P2 断言无尾块+md5 全等）。大文件（>300KB 如检索索引.md）入节点豁免向量（novec 标记）。scope 排除 knowledge 之 inbox/conflicts/archive/memory/_receipts/_tools（非正典/归档域）。
4. **知识库治理尊重**：knowledge/xlink/ 四数据面在 `knowledge/MANIFEST.tsv` 追加注册（**utf-8-sig BOM 保留**·行形沿其 `"rel" "class" "id" "md5" "bytes" "mtime" "status"` TSV·append-only dated）——driver P2b 机械执行；emitted 数据面**字节确定性**（禁 volatile 时戳入 INDEX/index.json/vectors/尾块——幂等与 TSV md5 双保）。
5. 发射态注记：本节落盘前波 dwfrun-17870ddc（v1 契约）在飞——Amend 热修切换 v2；v1 期产物（若有）由 v2 build 覆盖置换（尾块 marker 同版恒幂等）。

## §9 · v3 增补（20261228 用户令·问题树 ptree 子系统）

1. **面**：`knowledge/xlink/ptree.jsonl`（append-only·每行一节点·(id,rev) 取最新 rev 生效）。节点形：`{"id":"PT-001","rev":1,"parent":null,"family":"CI红|编译慢|网络红|organ|PRM|账本|包发布|查询","q":"<症状/问题·ASCII 判定行词面优先>","match":{"any":["<词面>","…"]},"answer":{"rx":["RX-18"],"docs":["knowledge:cards/…","vlt:docs/USAGE.md"],"cmds":["python -I …"],"note":"<≤60字>"},"children":["PT-002"],"open":false}`
2. **树材源（现成正典·禁自造）**：prescriptions.md RX-01..33 适用签名段＋errors/registry.json E1-E21＋organ constraints OC-01..14＋PRM faces selftest 症状＋curloptresolve/NETRED 律卡——**≥60 节点**（family 分支≥7·叶=预置答案≥40）＋**open 未知节点≥5**（`"open":true,"answer":null`＝未知问题扩展位·fill 形=新 rev 行补 answer+`"filled":"<ts>"`）。
3. **查询合同**：`xlink_query.py --tree "<症状文本或判定行>"`——顺树排查输出：匹配路径（根→…→叶）＋答案束（rx/docs/cmds·别名坐标）；无命中→`OPEN-REGISTERED <suggested-id>`（--register 落 open 节点行）·`--tree-selftest` ≥5 断言（family 命中/叶答案束/open 登记/rev 最新生效/坐标别名形）并入总 selftest。
4. **交联**：ptree 节点 docs 坐标复用别名系；INDEX.md 增「问题树」节（families×节点数×open 数）；尾块检索行尾追加 `｜ 排查树：python -I …xlink_query.py --tree "<症状>"`。
<!-- xlink:auto-v1 begin · builder=xlink_build/1 · 机械生成·rebuild 置换本块·既有字节零改动 -->
**关联索引（xlink）** ①`vlt:xlink/xlink_build.py`（depends·seed）②`vlt:xlink/xlink_query.py`（depends·seed）③`skl:SKILL.md`（canon-chain·seed）④`knowledge:xlink/INDEX.md`（canon-chain·seed）⑤`knowledge:xlink/ptree.jsonl`（canon-chain·seed）（top≤5·种子边优先按 kind 序 entry-point>depends>lineage>canon-chain>source-system>inferred）
检索：`python -I D:/CI/RSI-SetCI/xlink/xlink_query.py --search "<本文档标题词>"` ｜ 总索引：`knowledge:xlink/INDEX.md` ｜ 排查树：`python -I D:/CI/RSI-SetCI/xlink/xlink_query.py --tree "<症状>"`
<!-- xlink:auto-v1 end -->
