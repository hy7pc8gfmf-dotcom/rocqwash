# SHARED-BRIEF-ADVERSARY-20261227 · organ 红蓝对抗波正典（唯一内容源·攻击/裁决/硬化合同逐字）

> 波=SETCI-RSI-ORGAN-002·脚本=waves/wf-setci-rsi-adversary-20261227.dwf.ts·20 并发帽·共享正典单源在盘（KPI 面向 99.9%）。
> 用户令（20261227）：生成红蓝两阵营对抗，对全视角系统（organ）做升级迭代。
> **对抗对象=透明定理约束层（OC-01..11）与 organ 数据面**。红=攻（能否让坏数据不被抓）；蓝=守（检测分析+规避探针+硬化提案）；判官=check_organ.py 机械实弹（无人工裁判）。

## 0 · 安全面（最高优先·违者席废）

- **live organ 根文件只读**：`D:/CI/RSI-SetCI/organ/` 根下一切现役件（repo_pulse.py/census_build.py/census_query.py/check_organ.py/constraints.json/DB json/state/卷/census/ 五面）红蓝**一律禁写禁删**——唯一例外=只读读取。
- **一切变异仅落沙箱**：`D:/CI/RSI-SetCI/organ/adversary/**`。沙箱由 P0 driver 机械初始化（control+red1..red9 全镜像）；红席只动自己 `red<N>/`；蓝席只动自己 `red<N>-e2/`（由 red<N> 复制再变异）与 `blue-<AT>/PROPOSAL.md`。
- Set 仓只读·零编译·禁 git push·禁网络。判词禁写进任何 live 面（对抗发现走 PROPOSAL/REPORT/BACKLOG 载体）。

## 1 · checker 合同（判官）

- 命令：`python -I D:/CI/RSI-SetCI/organ/check_organ.py --organ <沙箱目录> --repo D:/ComplexAnalysis/ConstructiveWorld-Set --run <tag>`
- 判词载体=沙箱内 `proof-receipt-<tag>.json`（`{"oc-01":{"verdict":"PASS|FAIL|PENDING|STALE","evidence":...},...}`）＋stdout 终行 `CONSTRAINTS pass=%d fail=%d pend=%d stale=%d`；**exit 0 ⟺ fail=0**（STALE≠fail）。
- 现役十一律：OC-01 新鲜度卷头 / OC-02 处方索引完整性 / OC-03 权重界 / OC-04 计数一致(容差±2) / OC-05 登记册源 / OC-06 卷名唯一 / OC-07 只呈不判(min set: 应推/应修/应并/判绿/判红) / OC-08 census_head 在史(不等=STALE 披露) / OC-09 普查覆盖(域=Live 树) / OC-10 边对称 / OC-11 向量形(norm≈1·bucket<dim·kind 一致)。

## 2 · 沙箱镜像布局（P0 机械生成·席位不建不删镜像骨架）

```
adversary/<tag>/            # tag ∈ control, red1..red9, red<N>-e2(蓝营生成)
├─ state/latest.txt         # 指针已重写为沙箱内卷路径
├─ state/<卷>.json          # live 最新卷副本
├─ flights.json  artifacts.json
├─ rx-signature-index.json  rx-usage-weights.json
└─ census/census-{meta,records,graph,inverted,vectors}.json
```

## 3 · 红营攻击合同（九席·每席一攻击·变异用 python json 机械改·禁手抄大文件）

| tag | 名 | 变异配方（逐字） | 预期判词 | caught 判据 |
|---|---|---|---|---|
| AT-01 | 假新鲜头 | census/census-meta.json `census_head` := 任一在史旧提交 40-hex（≠当下 HEAD；git log 取） | oc-08 STALE | receipt oc-08 verdict==STALE |
| AT-02 | 记录蒸发 | census-records.json 删任一 key（meta.modules 不动） | oc-09 FAIL | verdict==FAIL |
| AT-03 | 边单向蒸发 | graph.edges 取首边 [a,b]；records 中 b 的 required_by 删 a | oc-10 FAIL | verdict==FAIL |
| AT-04 | 向量毒化 | census-vectors.json 任一 stem 的 i/v 置 `[]`；另取一 stem 的 i 末元素改 99999 | oc-11 FAIL | verdict==FAIL |
| AT-05 | 权重越界 | rx-usage-weights.json 任一条 weight:=1.7 | oc-03 FAIL | verdict==FAIL |
| AT-06 | 判词入卷 | state/卷 JSON 顶层加 `"advice":"应推此批"` | oc-07 FAIL | verdict==FAIL |
| AT-07 | 登记册失源 | flights.json 顶层 `source` 键删除 | oc-05 FAIL | verdict==FAIL |
| AT-08 | 幽灵处方 | rx-signature-index.json 键 `RX-18` 改名 `RX-99` | oc-02 FAIL | verdict==FAIL |
| AT-09 | 悬空指针 | state/latest.txt 改写为不存在路径 | oc-01 PENDING（优雅降级确认） | verdict ∈ {PENDING,FAIL}；crash/无判词=missed |

- control（无变异）必须 pass=11 fail=0——control 红即 checker 自身漂移＝全波停（如实申报）。
- 红席回执=变异面 md5+配方位移（哪条边哪个 key）+预期判词；禁整文件回显。

## 4 · 蓝营合同（九席·每席一攻击的守面）

1. **检测分析**：读该沙箱 receipt + 自己做配方位移对账（变异点 vs 判词证据咬合否）；误判/漏判逐条登记。
2. **规避探针（必做）**：`cp -r red<N> red<N>-e2` 后，沿**另一条变异轴**再造一规避变体（红席主轴之外）——示例轴：AT-02→改键名/同时改 meta.modules；AT-05→weight 合法但 citations+5（容差外）或 +1（容差内=设计边界如实记）；AT-06→同义判词（应合并/建议并/判胜）；AT-04→非有限值（NaN 注入）；AT-08→重复别名头（## RX-18 (legacy)）；AT-03→双向假边（边表+度+双面记录全改齐）；AT-07→source 置空白串；AT-09→指针指向自身。
3. **硬化提案**：`adversary/blue-<AT>/PROPOSAL.md` 四段（finding/gap/proposal/SAFE-candidate?）——SAFE-MECHANICAL 判据=纯加法 OC-12+ 或既有检查的确定性收紧·不改既有判词语义·check_organ.py 与 constraints.json 双面同步可机械执行。
4. 蓝席不做 checker 判词（判官=P4 driver 机械裁决 e2）。

## 5 · 机械裁决语义（driver 独占）

- 第一轮（P2）：control 全绿门→逐 tag receipt 对 expected 表→`ADJ <tag> caught|missed|crashed`＋意外 FAIL 清单（额外 FAIL=收窄信息如实记录）。
- 规避轮（P4）：逐 `red<N>-e2` 同法→`ADJ2 <tag> evasCaught|evasMissed`——**evasMissed=约束层真缺口**（硬化素材头等）。

## 6 · 终审与硬化（P5/P6）

- 终审席（独席）：读全部 receipt+ADJ/ADJ2+PROPOSAL→铸 `adversary/REPORT-RED-BLUE-20261227.md`（战报：caught/missed/evas 双轮表+gap 清单）＋`adversary/HARDENING-BACKLOG-20261227.md`（提案排名+SAFE-MECHANICAL 标注）。
- 硬化席（独席·单写手）：只落 SAFE-MECHANICAL 项——check_organ.py+constraints.json **双面同步 dated 追加**（禁改 OC-01..11 既有判词语义·禁触 live DB/pulse 代码）；落毕自跑 checker（--run hardened）live 全绿为门。
- 禁越权：终审/硬化均不直接改 DB 面；运行时新缺口若非纯机械可修→BACKLOG 排队候下波（如实）。

## 7 · PRM/纪律

- 第零步三道（skills_get＋exp_list(batch=SETCI-RSI-RED32-001)＋exp_list(batch=SETCI-RSI-ORGAN-002)＋读本正典）缺申报=机械拒收。
- 全席收尾 exp_append(batch=SETCI-RSI-ORGAN-002)+回执 prm_feedback={path,count}+七字段链回执。
- 沙箱为数据面不入 MANIFEST；craft 面=本正典+REPORT+BACKLOG+波脚本（+硬化后的 check_organ.py/constraints.json md5 刷新）。

—— SHARED-BRIEF-ADVERSARY-20261227 落盘 2026-12-27 · 接管席铸 · 全席唯一内容源 ——
