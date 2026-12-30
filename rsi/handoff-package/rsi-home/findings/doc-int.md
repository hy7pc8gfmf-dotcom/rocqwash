# doc-int（noise 刷新席·noise.json 独占写）回执 — SETCI-RSI-INTEG-001

**第零步：已载 rocqwash-mcp-calling（skills_get 全文）＋capability_index mode=summary＋已读卡×1 类（exp_list 全索引 26 条逐题扫描·症状串『回流整合』『cross-home』『分家』查无命中·batch=SETCI-RSI-INTEG-001 亦 0 条＝如实登记）＋已读波令 WAVE-ORDER-INTEG-001.md 全文＋contract.json amendments 段（2026-12-17 钉面修＋2026-12-19 跨家修正案 prov 字段＋baseline 1463）。**

读窗时点：**2026-12-18T20:59:26Z**（date -u 实测；本地 2026-12-19 04:59+0800）。全程零 CPU（零编译/零提取/零认证）；唯一动作＝文件只读＋解析＋API 只读 GET。

---

## 判定行

**判定：噪声地板刷新（全炉 r/m=95.7% n=9·成功炉 21.1% n=4 无新员·gate7 步 r/m=49.6%/CV=16.7% n=8）；8 炉读数拉近＝4 完成（#84 failure 403.2min 基础设施红＋3 绿皆维护快过族）＋2 在飞如实（#85 in_progress·#249 queued）；分家四 noise 面＝逐字节同活家（md5 690ac5e5…）零增量；新鲜度双读 2.0d/0.12d 均 <7d fresh。**

---

## ① 8 炉读数拉近（runs+jobs API 只读·gh 缺席 CLI-face 登记）

gh CLI 本机缺席（`command -v gh` 空·PATH 全查无·`C:\Program Files\GitHub CLI` 等常见址查无·GH_TOKEN/GITHUB_TOKEN 未设）→ 按【CLI-face 登记】走 `curl -s "https://api.github.com/repos/hy7pc8gfmf-dotcom/ConstructiveWorld-Set/actions/runs?branch=main&per_page=8"` 匿名只读 GET（noise.json 内 doc-obs 判例同形·total_count=720）。与波令点名逐炉对齐：

| run id | num | 工作流族 | sha | 结论 | 墙钟（jobs 面） | 备注 |
|---|---|---|---|---|---|---|
| 50371398704 | 249 | Set self-heal | 51c0fce | **queued（在飞·排队）** | — | 波令点名在飞炉 ✓ |
| 50368629723 | 85 | Set CI (main) | 51c0fce | **in_progress（在飞·执行中）** | — | job 19:11:47Z 起·波令点名在飞炉 ✓ |
| 50357997385 | 248 | Set self-heal | 51c0fce | success | 0.5min | 维护快过（30s） |
| 50340931307 | 131 | rocqwash triage | 51c0fce | success | 2.3min | 维护快过（138s） |
| 50317290367 | 247 | Set self-heal | 51c0fce | success | 0.6min | 维护快过（37s） |
| **50286088272** | 84 | Set CI (main) | 51c0fce | **failure** | **403.2min** | 波令点名红炉 ✓（红口详见下） |
| 50281078600 | 130 | rocqwash triage | 15dc863 | success | 1.0min | 补满 8 窗 |
| 50260211892 | 246 | Set self-heal | 15dc863 | success | 0.3min | 补满 8 窗 |

**#84 红口形状（jobs API 逐步·job 155104319815 11:30:05→18:13:16Z）**：build 5583s→harvest 655s→**gate7 9801.0s（step success·史最长 gate7 步）**→gate5 110s→**coqchk 7557s（success）**→gate2 0s（success）→ **step16 Upload vo trust cache FAILURE(64s) ＋ step18 upload coqchk logs FAILURE(22s)**。即：认证步全绿后**上传基础设施红**——doc-obs 池内红口形状（gate7/gate2/gate5 闸红）之外的新形，属信号非噪声，入池如实。

**如实纠正**：波令「近期 5 炉 3 绿」的 3 绿经 jobs 面核实皆 self-heal/triage **维护快过族**（0.3–2.3min），非炉烧波——地板按 doc-obs ≥100min 全烧判据排除，墙钟逐字登记不入池。

## ② 分家 noise 面读数并采（兄弟沙箱只读·快照制）

四分家 `rsi-work/noise.json`（inv119-prep/skirtprep/monsterclean/res87-data）**逐字节同活家**：md5 全=`690ac5e5a3a884677d8235dd30a5e675`·bytes 全=13723（diff 全 IDENTICAL）＝分叉时点副本，**零分家本地噪声增量**；res87 mtime 较新（2026-12-19 03:38+0800）系 fork 落盘时点非内容增量——快照制如实登记读窗 2026-12-18T20:59:26Z。

**fresh 1.24d 出处采信**：`_m2s317-inv119-prep-20261218/findings/prm-feedback/rsi-doctor.json:14`（`noise_floor_age_days: 1.24`·doctor 席读于 2026-12-18T02:47Z）＋`findings/rsi-doctor.md:23,50`（stale-after 2026-12-23T20:55Z）——采信入块（`sibling_doctor_freshness_reading.adopted=true`）。

## ③ 样本入 noise.json（append-only·带 furnace id·带来源）

`noise.json` 追加 dated 块 `integ_wave_20261219`（schema setci-rsi-noise-integ/1·seat=doc-int·wave=SETCI-RSI-INTEG-001·source=observation）：8 炉样本全带 `furnace_run_id`＋`data_source`（observation:runs-api/jobs-api）·4 分家面样本带 `source=sibling-home`＋md5＋读窗时点。**append-only 纪律**：上文 doc-obs 面与 `noise_floor_pct: 74.1` 字节未动，刷新读数以新块 `floor_refresh` 为当前读数（corrections carry dated blocks）。追加后 `python json.load` 验证 PASS（13 顶层键·旧值 74.1 原样·furnace_window n=8）。

## ④ 分层地板重算（doc-obs 同法定义·方法校验过）

方法＝现行炉形 completed 全烧波（wall≥100min）墙钟 r/m＋success-only r/m＋gate7 步 r/m/CV。**方法校验**：用同法复算 doc-obs 原池——n=8 得 mean=249.7/r/m=74.1、gate7 n=7 得 r/m=32.8，与 noise.json 原值逐位吻合（定义忠实）。

| 层 | n | 新员 | 读数 |
|---|---|---|---|
| **全炉（全烧波墙钟 r/m）** | 9（doc-obs 8＋#84） | 50286088272·403.2min | min 148.0·max 403.2·mean 266.733→ **r/m=95.7%** |
| **成功炉（success-only r/m）** | 4（#68/#69/#73/#77） | 无（#85 在飞） | **21.1%**（维持原值·如实登记无新员） |
| **gate7 步（r/m/CV）** | 8（doc-obs 7＋#84·9801s） | 50286088272 | min 6232·max 9801·mean 7201.55s→ **r/m=49.6%·CV=16.7%** |

排除如实：维护快过族 5 波（0.5/2.3/0.6/1.0/0.3min）按 ≥100min 判据排除；在飞 2 炉（50368629723/50371398704）右删失。

**新鲜度**：doc-obs 面 age=2.0d（stale-after 2026-12-23T20:55Z）；刷新池最新底层读数=#84 job end 2026-12-18T18:13:16Z·age=0.12d（stale-after 2026-12-25T18:13:16Z）——双读均 <7d＝fresh（contract noise_write_authority 7d 线）。

## ⑤ 登记（fail-loud·不适用登记）

- **【CLI-face 登记】** gh CLI 本机缺席（exit 127＋全址查无）→ curl 匿名 GET api.github.com（runs/jobs 只读）＋python 解析；与 doc-obs 先例同形。
- **【不适用登记】tree_audit**：本席零 .v 树审计任务（读窗＋解析席）。
- **【不适用登记】prm_pack/prm_score/prm_route/prm_ledger**：本席无候选判定链（noise 刷新非 judging）；PRM 反馈按八字段落盘 `findings/prm-feedback/doc-int.json`。
- **漂移登记（观侧不诊断）**：live API 工作流面 `.github/workflows/set-ci-main.yml` vs `contract.json:23` 冻结钉面 `set-ci-core.yml`——本席对 contract/registry 零写权，仅登记。
- **写权面**：本波实写仅 `noise.json`（独占）＋`findings/doc-int.md`＋`findings/prm-feedback/doc-int.json`；兄弟沙箱全程只读；活家其余面零写（ledger 现势 12 行＝只读旁观）。

## MCP 消费登记

实弹 MCP 面：`mcp__rocqwash__skills_get`（rocqwash-mcp-calling 全文）·`mcp__rocqwash__capability_index`(mode=summary)·`mcp__rocqwash__exp_list`（全索引＋batch 过滤）·`mcp__rocqwash__exp_append`（本波记账）。不适用：prm_pack/prm_score/prm_route/prm_ledger/tree_audit（见⑤）。

—— doc-int 落盘 2026-12-19（UTC 读窗 2026-12-18T20:59:26Z）·零 CPU·append-only ——
