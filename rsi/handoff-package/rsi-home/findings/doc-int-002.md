# doc-int-002（noise 刷新席·noise.json 独占写）· SETCI-RSI-INTEG-002 · 2026-12-19

> 席：doc-int（noise 刷新席·零 CPU 律：全席零编译/零提取/零认证；唯一动作＝读文件/解析/gh api 只读）。波令 `findings/WAVE-ORDER-INTEG-002.md` 全文已读；`contract.json` amendments 段已读（三条：2026-12-17 pins origin-blob 重面／2026-12-19 cross-home prov 字段＋baseline 1400→1463／2026-12-19b canonical law）。本文件＝ask 命名输出件（⑤）；另落 `findings/prm-feedback/doc-int-integ002.json`（PRM 反馈环件·新件·INTEG-001 同名 `doc-int.json` 在卷不覆写）；noise.json dated 追加块＝本席独占写面唯一写入。除此之外零落盘。

## 判定行

**判定：噪声地板刷新（读窗 2026-12-19T08:38-08:53Z）——全炉墙钟 r/m=93.5%（n=10·新员 #85 328.1min 上传红·精算 93.5244%）；成功炉 21.1%（n=4 不变·本窗无新成功炉员）；gate7 步 r/m=50.1%/CV(pop)=16.2%（n=9·新员 #85 6469s）；与本席独立 API 读数同 uploadfix doctor v3 面（cbba73da）三层逐位互证＝双源同数；6684d20 两败＝启动即死幽灵炉（jobs 空面·零步骤·wall≈0·归因转引 skirtland-rsi dup-path 修复链）＋一绿 50459945154 系维护族快过非炉烧绿——按全烧判据均不入池；九家 noise 面 v1×4/v2×4/v3×1 读毕并采；新鲜度三读 2.50/0.28/0.0d 均 <7d fresh（本块 stale-after 2026-12-26）。noise.json base ef0b34e3→acc1dac590269d52e1c85b0dd14925dd（46047B·前缀字节保全断言通过）。**

## 零声明（第零步）

第零步：已载 rocqwash-mcp-calling 全文＋capability_index mode=summary（逐器行活名册）＋exp_list 全索引 26 卡＋三症状串（『回流整合』『cross-home』『分家』）tag 精确检索 **全 count=0＝查无**（连续第二波零命中·如实登记·未做 exp_get）＋已读 WAVE-ORDER-INTEG-002.md 全文＋contract.json amendments 段。**首动作逐字跑**＝`gh api "repos/hy7pc8gfmf-dotcom/ConstructiveWorld-Set/actions/runs?branch=main&per_page=8" --jq ...`——gh CLI 本机缺席（`cmd /c where gh`「无法找到文件」＋常见安装址查无＋无 GH_TOKEN/GITHUB_TOKEN env）→ 按【CLI-face 登记】以 **curl 匿名 GET 同一端点逐字承载**（HTTP 200·8 行·runs 读窗止于 08:38:02Z top row）。

## 一、任务① 拉近 8 炉读数（首动作逐字端点·curl 替代·HTTP 200）

| # | run id | workflow | run# | event | head | 终态 | 墙钟 | 族/形 |
|---|---|---|---|---|---|---|---|---|
| 1 | 50466255024 | set-ci-main.yml | #90 | push | 4e6900c | **failure** | ≈0.0min | 炉形·**启动即死**（jobs 空·name=路径字面） |
| 2 | 50466253894 | set-ci-core.yml | #2 | push | 4e6900c | **failure** | ≈0.0min | 炉形·**启动即死**（同形·与 #90 差 1s 成对） |
| 3 | 50459945154 | set-selfheal.yml | #256 | schedule | 6684d20 | success | run 0.4/job 0.3min | 维护族·快过 |
| 4 | 50459831960 | set-ci-main.yml | #89 | push | 6684d20 | **failure** | ≈0.0min | 炉形·**启动即死**（桥面败②） |
| 5 | 50459831085 | set-ci-core.yml | #1 | push | 6684d20 | **failure** | ≈0.0min | 炉形·**启动即死**（桥面败①·与 #89 差 1s 成对） |
| 6 | 50459541279 | set-selfheal.yml | #255 | workflow_run | d9c39f1 | success | run 4.3/job 0.5min | 维护族·快过 |
| 7 | 50449823350 | rocqwash-triage.yml | #134 | schedule | d9c39f1 | success | run 110.5（排队主导）/job 0.8min | 维护族 |
| 8 | 50433292344 | set-selfheal.yml | #254 | workflow_run | d9c39f1 | failure | run 283.8（排队主导）/job 2.9min | 维护族·step04 Upload the pass log failure 75.0s（上传红族） |

- **桥面逐字核实**（ask 原文）：d9c39f1 两绿 50449823350/50459541279 ✓ → 6684d20 两败 50459831085/50459831960 ✓ ＋一绿 50459945154 ✓。**但三绿皆维护族（triage/self-heal）非炉烧绿；两败皆启动即死幽灵炉（零步骤·零编译）**——6684d20 炉形面＝两败即全部。
- **败炉归因（如实转引·判权属推送席/波主·本席呈数不诊断）**——源＝`_m2s317-skirtland-rsi-20261219/`（本席 grep 全窝扫描唯一命中家；uploadfix 家对 6684d20 run id 零文本命中·如实登记）：
  - `findings/rsi-report-push.md:15`：「修前：push-run 同秒瞬死·零 job·零 check-run·name fallback 文件路径（幽灵 run·自 6684d209 起 run_number #1-#2 全部如此）」
  - `:18-23` 根因链：四层排除（ref/jobs/workflows/runner 全正常）→ workflow_dispatch POST **422 判词 `(Line:514,Col:11) 'path' is already defined`**（coqchk-logs 步两个 `path:` 块·历史修订追加未删旧块）→ PyYAML 静默合并重复键＝本地全盲·GitHub startup 严格拒绝＝全场瞬死 → 修复＝删旧块＋dated 注释
  - `:26`：「6684d209 起的『上传 ETIMEDOUT/频繁上传缓存报错』判读**全部修正**：炉未启动（startup failure），非上传伤。#85 上传红属 51c0fce 旧炉实录」
  - `scripts/push_yml_dupfix.py:18`：「6684d209 (zero-job same-second failures) - the furnace never started.」；`data/prot-push-align-snapshot.json:3`：origin_main_before=6684d209149f7faf3…
  - **本席独立互证**：四炉形 run jobs 面全空（total_count=0）×4·name=路径字面 ×4·started==updated==created（零时长）×4——与转引逐项吻合。
- **真烧红 #85（50368629723·51c0fce·workflow_dispatch·failure）本席独立复采**：wall **328.1min**（run_started 2026-12-18T19:11:41Z→updated 00:39:44Z）·gate1 27s/gate4 42s/seed 217s/build 5094s/harvest 500s/**gate7 6469s**/gate5 46s/coqchk 7153s 全 success；红口＝step16 Upload vo trust cache failure 23s＋step18 Upload coqchk logs failure 22s（基础设施上传红非闸红）＝**E12-c 同形唯一真炉实录**（转引修正后仍成立）。
- **修后炉独立复核**：run 50466953645「Set CI (main)」#91·head e7e6c9a·**in_progress**·name 正常面（非路径字面）·created 08:45:48Z＝推送席「炉复活」主张独立复核成立；右删失登记（终态未盯守·归盯守席/波主）。

## 二、任务② 九家 noise 面读数并采（兄弟沙箱全程只读·快照制·读窗 ~08:43Z）

| 版 | md5 | 字节 | 在窝（家·mtime +0800） |
|---|---|---|---|
| v1（doc-obs 原版） | 690ac5e5a3a884677d8235dd30a5e675 | 13723 | inv119 12-17 04:49／skirtprep 12-17 04:49／monsterclean 12-17 04:49／res87 12-19 03:38（mtime 新系 fork 落盘非内容增量） |
| v2（integ·同活家址基面） | ef0b34e31d16b24a56272dc79d894ced | 24435 | skirtland 12-19 05:00／skirtland-rsi 12-19 15:36（批内最新 mtime＝拷贝时点非增量）／uplpatch 12-19 05:00／push-rsi 12-19 05:00 |
| v3（doctor 刷新面·独有） | cbba73dac8ebbea30410d8b1158d4c2d | 29293 | uploadfix 12-19 10:05（doctor_wave_20261219 块·6684d20 败炉刷新面·未上翻活家址） |

- 与 survey-integ-002 §五 一手点数**逐位吻合**（独立复读）。活家址 append 前基面 md5 实测=ef0b34e3=v2 ✓。
- **doctor v3 面采认**（转引 verdict）：floor n=10 93.5%／21.1% n=4／gate7 n=9 50.1%/CV(pop)16.2%·sample #85 wall 328.1/gate7 6469s/step16 23s+step18 22s·stale-after 2026-12-26T00:39:44Z——与本席自有 API 读数逐位同＝双源独立互证·adopted。

## 三、任务③ 样本入 noise.json（furnace id·来源 observation/sibling-home）

- **append-only 拼接**：python -I 脚本（temp 面·活家址零脚本落盘）——base md5 实测钉 ef0b34e3 → 末键后拼 `, "integ2_wave_20261219": {…}` → json.loads 全文验证＋旧键逐键深等断言＋前缀字节保全断言（写盘前 fail-loud 拦截过一次拼接形错误·修正后通过·原文件全程未动）。
- 结果：**base ef0b34e3 → acc1dac590269d52e1c85b0dd14925dd（46047B·14 键）**；上游 doc-obs 面/integ_wave_20261219 面读数原样保留（corrections carry dated blocks）。
- 新块样本（全部带 furnace_run_id＋data_source）：window_runs×8（observation:runs-api+jobs-api）·completed_furnace_sample_85（observation）·failed_furnace_attribution 五条转引（source=sibling-home，逐条 path:line）·sibling_noise_faces×9（source=sibling-home，md5/bytes/mtime/read_at）·doctor_face_adoption（sibling-home＋本席独立验证）·floor_refresh_integ2（observation 精算）。

## 四、任务④ 分层地板重算（python -I statistics 精算·全炉/成功炉/gate7 步）

| 层 | n | 精算 | 读数 | 池 |
|---|---|---|---|---|
| **全炉墙钟 r/m** | 10 | sum=2728.7 mean=272.87000 range=255.2 | **93.5%**（93.5244） | doc-obs #65-#77 n=8＋#84 403.2（INTEG-001）＋**#85 328.1（本波新员）** |
| **成功炉 r/m** | 4 | mean=304.27500 | **21.1%**（21.1322） | #68/#69/#73/#77 全保留（#85 failure 不入·本窗无新成功炉员） |
| **gate7 步 r/m＋CV(pop)** | 9 | mean=7120.15556 range=3569 | **50.1%**（50.1253）＋**16.2%**（16.2304） | doc-int n=8＋**#85 6469s（本波新员）** |

- 排除面（逐字登记）：启动即死炉形 ×4（50466255024/50466253894/50459831960/50459831085·jobs 空面零步骤·非全烧波）·维护族 ×4（run walls 283.8/110.5/4.3/0.4·job walls 2.9/0.8/0.5/0.3）·在飞右删失 50466953645（修后炉 #91）；50371398704（self-heal #249·维护族）本窗未复采。
- **交叉验证**：三层与 doctor v3 面 floor_refresh_doctor 逐位吻合（93.5/21.1/50.1/CV 16.2）＝observation 与 sibling-home doctor 面独立同数。
- 新鲜度：docobs 面 2.50d／doctor v3 0.28d／本刷新 0.0d——三读 <7d＝fresh（contract noise_write_authority 7d 线；本块 stale-after 2026-12-26）。

## 五、合规登记

### 【CLI-face 登记】

- gh 缺席实勘：`cmd /c where gh`「信息: 用提供的模式无法找到文件」＋scoop/winget/Program Files 址查无＋`env` 无 GH_TOKEN/GITHUB_TOKEN → gh api 只读以 **curl 匿名 GET api.github.com** 承载，合计 **20 次**（runs?branch=main&per_page=8 ×1＝首动作逐字端点·jobs ×8·单 run 对象 ×8·#85 run+jobs ×2·修后炉 ×1）全 GET 零写·全 HTTP 200。
- 本地解析＝`python -I` 纯文本/JSON（runs/jobs 面·floor 精算 statistics·noise.json 拼接脚本落 temp 面）；指纹实测＝md5sum/stat（九家 noise 面·ledger/registry）。

### 【不适用登记】

- **tree_audit**：本席零 .v/.lean 树面消费（读数面＝runs/jobs API＋九家 noise/归因文件）——不适用。
- **prm_pack／prm_score／prm_route**：noise 席无候选主张可铸 pack、无盲判行可评、无 judge 三元组可路由——不适用（log-forensics-002/survey-integ-002 判例同形）；PRM 反馈按八字段契约落 `findings/prm-feedback/doc-int-integ002.json`。
- **prm_ledger --append**：本席非 admission 面（append 校准轮属 judge/apply 链）——不适用；**读面已实弹**（见下）。
- **net_diag／net_probe**：全程零网络红（API 匿名 200×20）——不适用。

### MCP 消费登记

- `mcp__rocqwash__skills_get` ×1（rocqwash-mcp-calling 全文）
- `mcp__rocqwash__capability_index` ×1（mode=summary·逐器行）
- `mcp__rocqwash__exp_list` ×4（全索引 26 卡＋三症状串 tag 检索『回流整合』『cross-home』『分家』全 count=0＝查无·如实登记·未 exp_get）
- `mcp__rocqwash__prm_ledger` ×1（`--state --domain SETCI-RSI-INTEG-002` → **exit 9 typed**「no rounds recorded」＝本波域无 admission 轮·typed 数据如实登记）
- `mcp__rocqwash__exp_append` ×1（**EXP-20261219-0038**·batch=SETCI-RSI-INTEG-002·actor=doc-int·dedup_tag=noise-refresh-integ002-doc-int）

## 六、观察（fail-loud 登记）

1. **工作流族面新读数**：6684d20 与 4e6900c 两树各见 main/core 成对 run（#89/#1 差 1s；#90/#2 同形）＝set-ci-main.yml 与 set-ci-core.yml 双工作流同秒成对——INTEG-001 窗 API 面只见 set-ci-main；成对面为新读数·观侧登记不诊断（contract.json:23 冻结钉面仍 set-ci-core.yml）。
2. **startup-death 形首次入册**：jobs 空面＋零时长＋name=路径字面 ×4——红形属信号非噪声·按全烧判据不入池。
3. **归因判读修正转达**（转引 rsi-report-push.md:26）：6684d20 起「上传 ETIMEDOUT」判读全部修正＝炉未启动；#85 上传红属 51c0fce 旧炉实录＝E12-c 唯一真炉案例不变。
4. **活家址受护面零触碰**：ledger.jsonl 26 行 md5 da3c1a1dc2d8ecae919e978306566bf7（ledger-int 回流 14 行已落＝较 survey 读窗 12 行 +14·本席零写）；errors/registry.json md5 494af4e9f06acc25f916ebeb4881dd0f（与 survey 读窗 1d734062 不同＝registry-int 已落行·内容本席未核·本席零写）；noise.json 为本席唯一写入面。

## 七、verified / notCovered

- **verified**（本席实跑）：首动作逐字端点承载（curl 匿名 200·8 行）；8 炉读数逐行＋桥面三绿两败核实；jobs 空面×4＋零时长×4＋name 字面×4 独立读数；#85 run+jobs 独立复采（wall 328.1·gate7 6469s·step16/18 红口）；修后炉 50466953645 复核（in_progress·name 正常面）；归因转引五条逐条 path:line 读原文；九家 noise 面 md5/bytes/mtime 实测；floor 三层精算（93.5244/21.1322/50.1253/CV 16.2304）＋doctor v3 逐位互证；noise.json append-only 拼接（base md5 钉＋前缀保全＋旧键深等断言）→ acc1dac5；prm_ledger state 读面实弹（exit 9 typed）；exp_append EXP-20261219-0038。
- **notCovered**：修后炉 #91 终态未盯守（右删失·归盯守席/波主）；4e6900c 后新树面（读窗后可能已在飞·快照制如实登记时点）；errors/registry.json 现值 494af4e9 的内容面（registry-int 席职分·本席未核）；v_count/gate7_modules census 面未取（本窗零真烧炉无 build 日志面·名册按 contract 修正案=1463 信号面未复测）；6684d20/4e6900c startup-death 的波主处置与 keep/discard 终判（依附 PRM·本席呈数）。

—— doc-int-002 落盘 2026-12-19·单源只读（noise.json 独占写面除外）·零编译·零认证·零推送 ——
