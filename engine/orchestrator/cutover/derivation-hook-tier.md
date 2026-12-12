# 钩子注册档位推导卷（hook registration tier seat · 20261212）

> 推导卷即档位裁决卷。判据表先铸后判；每判据带依据锚（法律条文/历史判例/误差经济学）；逐项评估行；
> 结论＝判据自然读出，禁主观跳步；分歧判据两行并录按预定义优先级序机械合并，禁临场裁。
> 写域：`D:/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/` —— 本席**未触碰任何宿主设置文件**（注册 apply 属下游席，bak 先行律随卷下达）。

## §0 第零步申报（四道全走）

- **技能已载**：cw-heavy-piece-joint（v1.0 全文）＋ cw-ci-sop（v2.17 现行增量在卷）；追加载 zcode-guide:zcode-configuration-guide ＋ zcode-guide:diagnosing-hooks（宿主钩子配置权威法条——ask 未点名，但 H-scope 判据必需，属判据驱动的必要装载）。
- **卡已读**：`mu-gap-verdict-20261210.md` 全文 58 行（根=`C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/`）；本波相关行＝:52（rwf v0.1）/ :54（rwf v0.2 触发层·钩子强度裁决链）/ :56（skill_query 面与冻结头）。
- **ask 点名路径已读**：`D:/ComplexAnalysis/rocqwash/install/hooks/rwf_live_hook.py` 全文 339 行；`D:/ComplexAnalysis/rocqwash/install/hooks/derivation-hook-strength.md` 全文 115 行（adjudicated 谱系正本）；`D:/ComplexAnalysis/rocqwash/install/hooks/README-hooks.md` 全文 121 行。
- **首查实跑（ask 点名·逐字）**：
  ```
  ls "C:/Users/Live/.zcode/settings.json" && python -I -c 'import json;...' 2>&1 | head -5
  ```
  → **exit 2·`ls: cannot access 'C:/Users/Live/.zcode/settings.json': No such file or directory`**——settings.json 本机不存在，`&&` 链后段未执行。追问实测：4 候选路径（`~/.zcode/settings.json`、`~/.zcode/settings.local.json`、`~/.claude/settings.json`、`~/.zcode/cli/settings.json`）四发 ls 全 exit 2 不存在。

## §1 输入面（全部本轮实测或逐字在卷）

| 证据 | 来源（path:line 或命令） | 要点 |
|---|---|---|
| 宿主真实用户域配置 | `C:/Users/Live/.zcode/cli/config.json:1-24` 全文读 | 现有键＝`plugins`＋`mcp.servers`（rocqwash MCP 已在用户域注册，解释器钉 `C:\Program Files\Python313\python.exe`＋`-I`）；**无 `hooks` 键** |
| 同文件 bak 惯例先例 | `ls C:/Users/Live/.zcode/cli/` 实录 `config.json.bak-rocqwash-toolchain-reg-20261122` | 同文件已有一次「改前 bak＋日期戳」注册先例＝回滚惯例成文 |
| 钩子无词元路径 | `rwf_live_hook.py:241-256`（`run()`：token None → `return 0`，:246-248 注释「registry is not even read on this path」）＋ :11-13（「The hook never blocks a prompt (never exits 2)」）＋ :252-253 与 :332-334（内部错误 fail-open rc0 双层） | 无词元＝零 stdout·rc0·零读注册表；内错＝WARN 降级 rc0；永不 exit 2 |
| 零网络纪律 | `rwf_live_hook.py:13`（「Zero network, pure stdlib. ASCII filename.」）＋ import 面 :16-20（difflib/json/os/re/sys 全 stdlib） | 脚本体零网络在卷 |
| selftest 电池 | 本轮实跑 `python -I rwf_live_hook.py --selftest` → 10/10 PASS＋`HOOK-SELFTEST-OK`·rc=0（断言含 block=2 warn=3 强度分账） | 全向量绿 |
| 无词元实弹探针 | 本轮实跑 `printf '{"prompt":"just a plain prompt with no token"}' \| python -I rwf_live_hook.py` → **rc=0·stdout=0 字节·stderr=0 字节**；第二轮夹 md5 探针：tokens.json md5 探针前后均 `4212e9a842e8a0a5e36bebfc4fc0b42a`（零变异夹证） | 透传缺省＝实测 |
| 注册表强度分账 | `tokens.json`（`python -I` dump）schema=`rwf-live-tokens-1`；hook_points＝block 2（task-without-intake／prm-zero-tolerance-seed-hit）＋ warn 3（index-staleness／token-unknown／escalation-unstamped）；tokens=9（8 unit＋1 route_face）；basis.derivations 含 `derivation-hook-strength.md` | adjudicated 分账在注册表 |
| adjudicated 谱系 | `derivation-hook-strength.md:39`（决策规则 block iff C1∧C2∧C3∧C4）＋ :40（合并优先级 C2>C3>C4>C1）＋ §4 档位总表 :97-105（block 2 点＝b/e·warn 3 点＝a/c/d） | 软/硬钩裁决正本 |
| 钩子配置法条 | zcode-guide:diagnosing-hooks §1-§2（本轮载入）：配置文件钩子形＝`hooks: { enabled?, timeoutMs?, maxOutputBytes?, events: { <Event>: [ { matcher?, hooks: [...] } ] } }`；**配置钩子缺省禁用，必须 `hooks.enabled: true`**；事件名恰七个、`UserPromptSubmit` 在列；`type:"process"`＝command＋args[] 免 shell 最便携（坑 10：Windows 上 command 走 shell·POSIX 语法会碎）；省略 matcher＝全匹配；stdout 按 JSON 严格 schema 解析·`additionalContext` 注入·exit 0 通过 | 注册形正典 |
| 作用域法条 | zcode-guide:zcode-configuration-guide（本轮载入）：用户域配置文件＝`~/.zcode/cli/config.json`（含 MCP/hooks/插件态）；工作域＝`<repo>/.zcode/config.json` | H-scope 判据法源 |
| 生效时点法条 | 同上两技能：配置文件会话起点读入；README-hooks.md:113-115（「Live-wire check after registration: fire one token prompt and read the hook record in the ZCode log」） | H-restart 判据法源＋验证配方 |
| v0.2 裁决链 | mu-gap-verdict-20261210.md:54 | 「软/硬钩档位（block 仅零容忍类四判据全过·其余 warn）；实现＝rwf_live_hook.py（live/unknown-warn+suggest/none-rc0 透传三形电池）」 |

## §2 判据表（先铸后判·每判据三锚）

| # | 判据 | 机械判定形 | 法条/判例锚 | 误差经济学 |
|---|---|---|---|---|
| H-rollback | 宿主设置改前 bak 在位→可逆 | 目标文件存在＋bak 先行指令随卷＋单键恢复＝`cp bak→现文件` 一步回滚；patch 纯 JSON 合并（只增 `hooks` 键·不动 `plugins`/`mcp`） | 注册纪律（本 ask 宪法块「宿主设置改前必 bak」）；同文件先例 `config.json.bak-rocqwash-toolchain-reg-20261122`；mu-gap:44 发行目录清移→自回传套件复原 selftest rc0＝可逆恢复实录 | 误写单价＝一次 `cp` 回滚（分钟级）；不 bak 单价＝配置损毁级（不可计）——bak 是结构性保险非可选 |
| H-blast | UserPromptSubmit 钩子失效面＝透传 vs 阻断 | 脚本无词元路径实测 rc0+零 stdout（本轮探针）；永不 exit 2（代码 :11-13）；内错 fail-open rc0（:252-253/:332-334）；注册表零变异（夹 md5 同值） | 代码即法：`rwf_live_hook.py:10`「no token -> passthrough untouched」；mu-gap:54（none-rc0 透传三形电池在卷）；cw-ci-sop 禁忌 12 对照——硬闸红保持律管认证闸，本钩非认证闸·fail-open 不构成假绿（闸面未承载绿判） | 钩子自身 bug 期望损失＝P(误触发)×停摆面；fail-open 使停摆面→0（最坏＝上下文块缺失·warn 级）；若 exit 2 阻断缺省＝全会话入口停摆面（最大档·derivation-hook-strength.md:51 反锚 C4） |
| H-scope | 全局设置 vs 项目设置 | ask 点名 `~/.zcode/settings.json` 实测不存在→以法条正典作用域裁：用户域 `~/.zcode/cli/config.json`（钩子服务全工作域·与已注册的 rocqwash MCP 同域同文件=同档先例） | 法条：zcode-configuration-guide（用户域钩子=`~/.zcode/cli/config.json`→`hooks`）；先例：`config.json:7-22` rocqwash MCP 用户域注册体 | 注册错域单价：项目域=`<repo>/.zcode/config.json` 只在单仓生效——#live 协调系统跨仓服务（attn 主域＋rocqwash 引擎域两用）·域选窄＝钩子静默失效面（触发不了＝白注册）；域选宽（用户域）误伤面＝0（钩子无词元时纯透传·H-blast 已证） |
| H-strength | 软钩告警 vs 硬钩阻断 | 按 adjudicated 谱系裁：block 类恰两点（缺第零步申报／PRM 零容忍 seed）＝**受理面机械拒**，非会话入口 exit-2；UserPromptSubmit 入口注册档＝上下文注入道（rc0·never-2·强度表随上下文块 in-band 携带） | adjudicated 正本：derivation-hook-strength.md:39/:40/:97-105；mu-gap:54「block 仅零容忍类四判据全过·其余 warn」；脚本契约 :7-13（known→additionalContext·unknown→warn·none→透传·永不 exit 2）；cw-ci-sop L13 假绿第三形态（虚报收工）由 typed 申报机械拒承接＝block 类落点在申报验收不在进程退出码 | 入口 exit-2 误单价＝全会话停摆（不可计）；in-band 机械拒单价＝单任务废单重派（分钟级·幂等可重申报，谱系 C1 行）——block 强度由注册表+上下文块承载，与入口透传共存＝谱系原判形 |
| H-restart | 设置改动新会话生效→注册＋验证指令 | 生效面＝新会话（配置会话起点读入）；验证配方随卷＝注册后发一条带词元提示词→读 ZCode 日志钩子记录（fired/outcome/duration） | 法条：diagnosing-hooks §5 工作流步 6（observe live in log）；README-hooks.md:113-115 现役 live-wire check 配方 | 无验证指令单价＝静默白注册（配置读了但钩子没跑＝坑 1 enabled 缺失型·不可见失效）；验证单价＝一条探针提示词（秒级） |

## §3 逐判据评估行

### H-rollback → **PASS（附 bak 先行执行条件）**

| 评估项 | 行 |
|---|---|
| 目标文件在盘 | ✔ `C:/Users/Live/.zcode/cli/config.json` 本轮 Read 全文（24 行有效 JSON） |
| bak 先例 | ✔ 同文件 `config.json.bak-rocqwash-toolchain-reg-20261122` 在盘（ls 实录）——惯例非首创 |
| patch 可逆形 | ✔ 纯合并：现文件无 `hooks` 键→恢复＝整键删除或整文件 cp 回 bak，一步、无字段级残留 |
| 执行条件 | 本席写域限 cutover/ 未触碰宿主设置；**bak 先行为 apply 席硬义务**（指令随卷 §5）：`cp config.json config.json.bak-pre-hook-20261212` 先于一切写入 |

### H-blast → **PASS（透传缺省实测）**

| 评估项 | 行 |
|---|---|
| 无词元路径 | ✔ 实测 `printf '{"prompt":"just a plain prompt with no token"}' | python -I rwf_live_hook.py` → rc=0·stdout 0 字节·stderr 0 字节 |
| 零变异 | ✔ 夹 md5：tokens.json 探针前后 `4212e9a842e8a0a5e36bebfc4fc0b42a`＝同值 |
| 永不阻断 | ✔ 代码 :11-13「never exits 2」＋内错 fail-open 双层（:252-253 异常捕 WARN·:332-334 main 末道 return 0）＋selftest 10/10 rc0 |
| selftest | ✔ `python -I rwf_live_hook.py --selftest` → 10/10 PASS·rc=0（本轮实跑） |

### H-scope → **PASS（用户域·ask 点名路径不存在如实并录）**

| 评估项 | 行 |
|---|---|
| ask 点名路径 | ✘ 不存在——`settings.json` 四候选全 ls exit 2（§0 首查实录）。**分歧并录行 A**：ask 命名 `settings.json`；**分歧并录行 B**：本机正典用户域配置＝`~/.zcode/cli/config.json`（法条＋实测双证）。机械合并：注册目标取 B（存在的、法条权威的文件），A 行如实记 not-found 不虚转 |
| 同域先例 | ✔ rocqwash MCP 已在用户域 config.json 注册（:7-22）——协调系统 MCP 腿与钩子腿同域同文件＝档位一致先例 |
| 服务面核 | ✔ #live 协调系统跨工作域服务（引擎域 rocqwash＋主域 attn 两用）→ 用户域正确档；项目域会窄化成静默失效（误差经济学行） |

### H-strength → **PASS（上下文注入道·block 两点由注册表 in-band 承载）**

| 评估项 | 行 |
|---|---|
| adjudicated 分账 | ✔ block=2/warn=3（tokens.json dump＋selftest 断言＋谱系 §4 三证一致） |
| block 类落点 | ✔ 两 block 点（task-without-intake／prm-zero-tolerance-seed-hit）＝受理面机械拒（缺 typed 申报＝废单重派·幂等；seed 命中＝拒该入账行），非入口 exit-2——谱系 C1/C3 行＋mu-gap:54 原判形 |
| 入口注册档 | ✔ 脚本契约 never-2（:11-13）＝入口道天然软钩；硬钩强度活在上下文块内 `[ZEROTH STEP - FOUR GATES]`（:116-121）＋`[HOOK STRENGTHS]`（:132-140）随 known 词元注入＝in-band 承载 |
| 禁止事项 | apply 席**禁加任何 exit-2 包装层**——那会同时违谱系 C4 反锚（会话入口停摆面）与脚本契约行 |

### H-restart → **PASS（新会话生效·验证指令随卷）**

| 评估项 | 行 |
|---|---|
| 生效时点 | ✔ 法条：配置文件会话起点读入→本 patch 写盘后**当前在飞会话不热载**，下一新会话起效 |
| 验证配方 | ✔ 随卷 §5 步 4：新会话发一条带 `#` 词元提示词→ZCode 日志读钩子记录（source/matcher/outcome/duration）→outcome=非 timeout 非 failure 即真注册 |
| enabled 前置 | ✔ patch 含 `"enabled": true`（配置钩子缺省禁用＝坑 1·漏掉＝静默白注册） |

## §4 档位结论（判据自然读出）

五判据全 PASS → **注册档位＝用户域 fail-open 上下文注入道**：

1. **注册文件**：`C:/Users/Live/.zcode/cli/config.json`（ask 点名 settings.json 不存在·并录 §3）——顶层增 `hooks` 键，`plugins`/`mcp` 零触碰。
2. **入口强度**：`type:"process"` 免 shell·`-I` 孤立解释器·rc0 透传缺省·永不 exit-2（H-blast/H-strength 读出）。
3. **block 两点**（缺第零步申报／PRM 零容忍 seed）由注册表＋上下文块 in-band 承载（H-strength 读出），入口禁加阻断包装。
4. **生效**：新会话；**验证**：live-wire 探针＋日志判读（H-restart 读出）。
5. **回滚**：bak 先行＋整键/整文件一步恢复（H-rollback 读出）。

## §5 apply 席操作序（随卷下达·非本席执行）

1. `cp "C:/Users/Live/.zcode/cli/config.json" "C:/Users/Live/.zcode/cli/config.json.bak-pre-hook-20261212"`（bak 先行·先例形同 `config.json.bak-rocqwash-toolchain-reg-20261122`）。
2. 以 `hooks-patch.json`（同目录·本席已铸）内 `hooks` 键合并入 config.json——只增顶层 `hooks` 键，`plugins`/`mcp` 字节不动；合并后 `python -I -c "import json;json.load(open(...))"` 判 JSON 活性。
3. 新会话验证：发 `#live` 起头提示词→日志钩子记录 outcome 正常；再发一条无词元提示词→会话体感零扰动（透传）。
4. 回滚指令（随卷）：`cp "C:/Users/Live/.zcode/cli/config.json.bak-pre-hook-20261212" "C:/Users/Live/.zcode/cli/config.json"`——一步整文件恢复；或等价地删除顶层 `hooks` 键。

## §6 不适用登记与诚实边界

- **未运行项（如实）**：①live-wire 日志验证未跑（本席写域限 cutover/·未触碰宿主设置·无新会话面）——判据 H-restart 的「注册后验证」以指令随卷交付，非本席已验；②`hooks-patch.json` 未实际合入（同写域因）；③config.json 现 bak（`config.json.bak-pre-hook-20261212`）未铸（apply 席义务·本席不越域铸）。
- **PRM/MCP 反馈律**：本轮零 MCP/PRM 面调用（全程 Bash/Read/Skill/Write 本地工具）→ 反馈行零条，如实登记。
- **推岸纪律**：不适用（本波零 git 操作·零 PR·零推送）。
- **注册纪律钩子零网络**：✔ 脚本 import 面 stdlib-only（:16-20）＋头注 :13 零网络声明＋纯本地探针实测——不适用项为零。
- **分歧并录总表**：settings.json（ask 命名）vs config.json（本机正典）——按「实测存在＋法条权威」机械合并取 config.json；入口 exit-2 阻断 vs in-band 机械拒——按 adjudicated 谱系（C2>C3>C4>C1）取 in-band，exit-2 行禁入 patch。

——铸毕 20261212·hook registration tier seat·输入＝ask 点名件三文全读＋config.json 全读＋selftest/双探针实跑＋两法条技能载入＋mu-gap-verdict-20261210 全文——
