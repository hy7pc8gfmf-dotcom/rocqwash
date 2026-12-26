# organ/CHARTER.md · repo-pulse 常驻器官宪章（v0.1 · 2026-12-27 · 接管席铸）

> 本宪章＝repo-pulse 常驻器官（现势卷）的设律面。四条承重律经用户授权由接管席径行裁定（20261227 用户令「不用我拍板，直接裁定后推进」）。
> 器官定位：把 RSI 的递归杠杆点从「推送/爆红两相触发」扩展为「对代码库一切动作的常驻全局视野」——现势＋基态的机械快照，任何会话/席位在动作前消费。

## 〇 · housing 裁定记录（2026-12-27）

| 候选目录 | 裁定 | 理由 |
|---|---|---|
| `D:/CI/RSI-SetCI` | **★家址（本目录 `organ/`）** | 器官＝SETCI-RSI 系统的检索结构层演进（讨论框架 L1/L2）；20261221 架构判例＝本 vault 系库内自指护册·就地修订＋manifest 注册＝正道；处方库/锚律/模板即行动面素材 |
| `D:/PRM-发行包` | 不作家址 | 冻结发行面（v1.6-rsi-embed）；器官候未来发行包随包分发，非现居 |
| `D:/交接文档` | 不作家址·下游消费者 | 交接包 01-STATE-SNAPSHOT＝器官的手工前身（20261225 实证：手工卷铸出 2h 内即与现势分叉——「合建已死」断言 vs 实测双实例在跑）；此后交接包变薄指针（§四） |

## 一 · 四条承重律（违者卷废）

1. **新鲜度绑定 HEAD（第一律）**：每卷钉 `git rev-parse HEAD` 全串＋生成时戳；消费前必验「卷头 head == 当下 HEAD」，不等＝陈迹＝废卷重生成。卷文件不可覆写不可改——每卷唯一名 `repo_pulse-<head8>-<ts>.json`，`latest.txt` 只是指针非数据。
2. **单源机械生成·禁自报**：卷体由 `repo_pulse.py` 零编译探针机械生成（git/盘面/进程表直读）；任何席自述的现势禁入卷——人工维护面只许走 §三 登记册且必须带 `source`+`updated` 标记。
3. **paths-not-contents 分层**：卷体＝摘要＋指针（面名/路径/run id/卷宗名），≤16KB；下钻走既有链（capability_index→skills_get→exp_list→卷宗原文）。禁把大文件内容灌进卷。
4. **只呈不判**：器官零自设评判（PRM 依附律延伸）——卷体呈现状态与律/处方指针，禁出现「应推/应修/绿/红」判词；判断仍归七闸＋PRM 盲判＋验证炉。认证链独立 intact，器官不替代任何闸。

## 二 · schema v0（卷体区块）

`stamp`（head 全串+head8+ts+gen+新鲜度律）／`anchor`（CI_Set 双副本全文件 sha/run 对扫描·run id 单调取 max·v1.19 行 `**` 包裹形兼容·＋delta_commits）／`registration`（order=_CoqProject=树三方对账）／`tree`（porcelain 分类＋untracked .v 词头桶）／`flight_mechanical`（进程普查：python 驱动器×coqc×rocqworker·**PowerShell Get-CimInstance 走临时文件 utf-8-sig**——wmic 列序 alphabetical＋GBK 输出双坑避让，20261225 判例）／`flights`（登记册·标记源）／`artifacts`（登记册＋逐件在盘事实）／`ambient`（温控哨 mtime+content·net 指针默认关）／`act`（Rx 尾注引用计数＋处方库索引指针＋边权表候）／`boundaries`（只呈不判声明）。

## 三 · 输入登记册（人工维护面·唯一合法自报位）

- `flights.json`：在飞具名件登记（name/status/expect/action）——`source` 必填（交接包/波卷宗）＋`updated` 必填；驱动器落相位时更新。
- `artifacts.json`：战役卷宗路径登记——逐件由生成器补 `facts`（存在/mtime/bytes）。
- 两册＝「标记来源的登记」非「现势自述」；机械事实与登记册在卷内分区块，消费席自行校权重。

## 四 · 接线（v0.1 已定案·v0.2 落地项）

- **工作流席位**：第零步三道→**四道**（加「读 `state/latest.txt` 指针卷·先验 head 新鲜度」）——下次铸波时进 ZERO 样板（现役 B 波=他人持有不改；A/TIMEOUT7 已 completed 不溯改）。
- **交互会话**：sticky 入口模式（rocqwash-mcp-calling 同形「触碰前必载」）——独立 MCP face 属 Tier 2（需重启），候名册扩格票；过渡期＝消费席直读 latest.txt。
- **驱动器挂点**：落岸/注册 driver 推后相位顺路刷新一枪（pr105_landing_push.py 修注候下波顺路，禁动现役在飞件）。
- **交接包**：01-STATE-SNAPSHOT 手工卷由器官卷替代——未来交接包 01 区＝「latest.txt 指针＋接管合同差异行」。

## 五 · 与冻结面关系

contract.json frozen_surface 零触碰；器官文件不进 Set 仓（纯 vault 面）；`state/` 状态卷不入 MANIFEST（data face·craft face 才入册）。

## 六 · pending（行动序）

1. act v1：Rx 引用计数 × exp-ledger join → `rx-usage-weights.json`（边权表＋验证炉胜率）。
2. MCP face 注册票（名册扩格·Tier 2）。
3. ZERO 四道样板落 templates/T1 模板层（修订＋manifest 刷新）。
4. 生成器 `--net` 选通面（ls-remote 30s 帽＋NETRED 指针化）。

—— organ v0.1 落盘 2026-12-27 · 接管席铸 · 依「裁定后推进」令 ——

## 七 · v0.2 升级追加块（2026-12-27 · organ-T1 册档席铸 · SETCI-RSI-ORGAN-001 波）

> dated 追加块：上方 v0.1 正文（含 §六 pending 各行）一字未动，本块为唯一增补面；内容源＝`SHARED-BRIEF-ORGAN-20261227.md` §0/§3.1–3.3/§3.5（唯一内容源·禁自造）。source：`SHARED-BRIEF-ORGAN-20261227.md` · updated：2026-12-27（source+updated 必填遵 §三登记纪律）。

- **v0.2 三件**（JSON DB×2＋约束层）：
  - `rx-signature-index.json`（schema `rx-signature-index/1`·源 prescriptions.md 现役 RX 全量·每 RX signatures≥1＋keywords≥1·提取不能进 `missing` 禁硬凑）。
  - `rx-usage-weights.json`（schema `rx-usage-weights/1`·透明公式律：weight=citations/max_citations 两位小数·计数 regex `Rx:\s*(RX-\d+|E\d+)` 与约束层 checker 逐字同源禁变体）。
  - 约束层＝`constraints.json`（OC-01..OC-07 七条打底·实现可加禁减·schema `organ-constraints/1`）＋`check_organ.py`（argv `--organ <dir> --repo <repo> --run <tag>`·逐条 OC 验证→`proof-receipt-<tag>.json`＋stdout 终行 `CONSTRAINTS pass=%d fail=%d pend=%d`·exit 0 当且仅当 fail=0·PENDING=依赖缺席时序容忍不判 FAIL）。
- **§六 pending 1/3 划完成（追加块记认·既有行零改动）**：
  - pending 1（`rx-usage-weights.json`）＝**完成**——v0.2 JSON DB 权重账即该件（正典 §3.2 同波落岸）。
  - pending 3（ZERO 四道样板落 templates/T1 模板层）＝**完成**——2026-12-27 本席按正典 §3.5 以第四道行逐字落 `templates/T1-repair-redfurnace.dwf.ts` ZERO 末尾（既有行零改动）。
  - pending 2（MCP face 注册票）与 pending 4（生成器 `--net` 选通面）仍 pending。

## 八 · census 普查面追加块（2026-12-27 · organ普查·册档席铸 · SETCI-RSI-ORGAN-001 P4/P5）

> dated 追加块：上方正文（含 §七 v0.2 块各行）一字未动，本块为唯一增补面；内容源＝`SHARED-BRIEF-CENSUS-20261227.md` §0/§2/§6/§7（唯一内容源·schema/算法逐字禁自造）。source：`SHARED-BRIEF-CENSUS-20261227.md` · updated：2026-12-27（source+updated 必填遵 §三登记纪律）。

- **census 普查面（开放性现势普查库·五面一炉）**：普查单元＝模块（.v 文件·与注册宇宙 order.txt/_CoqProject 对齐·untracked 件同样入库 `registered:false`）；五数据件＝`census/census-meta.json`＋`census-records.json`＋`census-graph.json`＋`census-inverted.json`＋`census-vectors.json`（schema `repo-census/1` 加法演化·新维度=builder 版本进位+meta.dims 追加行·消费端忽略未知字段·embedding_kind 换制=kind 进位禁无声换）；craft 面＝`census_build.py`（正典 §3 合同·argv `--repo/--live/--out [--incremental]`·终行 `CENSUS-BUILT modules=%d edges=%d terms=%d secs=%.1f` 机械凭据）/`census_query.py`（正典 §4 合同·info/deps/rdeps/impact/search/family/vector/stats·每次调用首行 `CENSUS-HEAD <sha8> fresh=<true|false>`·`--selftest` exit 0 当且仅当 fail=0）；纵横关联＝纵（Require 直接边+闭包+Kahn 层+impact 下游闭包）×横（同族词头桶+注册行序邻接+co-change）；向量＝本地确定性稀疏 crc32-feature-hash TF-IDF（`crc32-feature-hash-tfidf/1`·dim 4096·禁 python 内建 hash）；铁律＝零编译（依赖面=纯文本正则+Kahn 自算·coqdep 裸调无 -Q 退化判例=本地正则正形）·纯 stdlib 禁 numpy 禁网络·增量重建（src_md5 未变件跳过）·判词禁入库（库=事实面）。
- **census 新鲜度律（四律① census 形）**：`meta.census_head` 钉 `git rev-parse HEAD` 全串；查询 stale 不阻但必须披露（只呈不判）；写动作依赖普查前 stale 必重建。
- **STALE 第四判词（census 类专用）**：`OC-08..11` 四条 dated 追加进 `constraints.json`+`check_organ.py`（census-head-recorded／census-coverage／census-edge-symmetry／census-vector-form·禁改 OC-01..07 现役形）；OC-08 查 `census_head`≠当下 HEAD→判 `STALE`（非 FAIL·stale=披露态非违约态·动态仓现实）·exit 0 仍 ⟺ fail=0·checker 终行 `CONSTRAINTS pass=%d fail=%d pend=%d stale=%d`。
- **册档三件落岸记认（本席交付）**：CHARTER 本块＋README census 件注记＋`repo_pulse.py` act 区增 `census_facts`（`{meta:<file_facts>, modules:<meta.modules 或 null>, fresh:<head==live head>}`·缺文件优雅降级·禁改 stamp/probe_anchor/rx_index_facts 已冻结形；本席实弹一卷自证：`state/repo_pulse-dc90356c-20261227-033750.json` act.census_facts=`{"fresh":false,"meta":{"exists":false},"modules":null}` 空库态降级成立）。
- **§六 pending 对账（追加块记认·既有行零改动）**：普查正典 §7 记「pending 4 划完成」；本席核验＝**未过**——pending 4（生成器 `--net` 选通面）经现役 `repo_pulse.py` argparse 全量实读核验未落岸（`--net` 选通面非普查波交付面·census 面禁网络·正典 §2），如实登记禁硬凑；pending 2（MCP face 注册票）本波未见落岸证据；pending 2/4 均维持 §七 块「仍 pending」记认，划完成待该面实落岸后的 dated 块补记。
