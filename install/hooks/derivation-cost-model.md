# 爆炸半径成本模型——C-blast 参考实现（token-tree 席共享定义）

- 铸席: 爆炸半径成本席 (blast-radius cost-model seat), 2026-12-12
- 写域: `D:/ComplexAnalysis/rocqwash/install/hooks/derivation-cost-model.md`（ask 明令唯一写点；hooks 目录铸前为空（`ls -la` 实测 total 0），本件为新铸无 bak 对象——bak 先行律对新铸件不适用·如实登记）
- 性质: **本表 = C-blast 对 token-tree 席的参考实现**（同判据 id·共享定义；两席分歧 = 各自判据行并录·机械合并按 §2 优先级序·禁临场裁）。推导卷即裁决卷（裁决 = 推导的自然读出）。
- 关联建制票: GAP-[ROUND3]-⑧（mu-gap-verdict-20261210.md:50——「深问席·扇出席·预算字段/DEFAULT-WORKFLOW-MODE 裁决文正本=会话内·建制文落盘票开立」）。本文件是建制文落盘候选稿；凡与在会裁决文冲突，以裁决文为准（§2 P1）。

---

## §0 词元定义（formal definitions）

- **token（令牌 t）**: token 树上一个派发动作的最小单位——派一席/派一波/派一机械流各为一枚。类型族六枚：`DEEP`（深问席令）·`FAN`（扇出波令）·`MECH`（机械流令·零模型）·`JUDGE`（纯判读免费席令）·`RETRY`（修复轮令）·`PROBE`（探针级令）。[定义依据: ask 给定「per token — estimated seats fired…」＋WFM-R3-02 例外通道判据＋WFM-R3-13/14/15 席类经济三原子]
- **S(t) = estimated seats fired**: 实名席计数（u01..uN·无空席无代名——J1）。[锚: zb24 审计 `_wave-zb24-weilsurvey-20261212.md` §六.1「16 实名席（u01..u16 无空席无代名）」]
- **P(t) = concurrency peak**: 时间窗互叠扫掠峰值＝同刻在飞席数最大值（zb24 判例方法「时间窗互叠 45 对，峰值并发=7 席（扫掠法）」）。规划估计器: **P_est(t) = S_par(t) = S(t) − D(t)**（D = 依赖内序席数：审计/判定席按依赖串行不占并行带——zt22-incap 判例 D=2）。取保守上界；有窗表实测时以实测为准。
- **C_cap = 活性合法并发帽**: 默认 **8**（正典-20261206.md §1.2「并行硬帽＝8…越帽唯一合法形＝用户当轮明令」）；**16 仅当轮用户明令**（mu-gap-verdict-20261210.md:28「真16并发」＋正典 §1.2 特例 in-record 20261208「滚动 16 个并发推进」）。
- **F(t) = free-seat-family share**: 落免费池（`account:bigmodel-start-plan/GLM-5.3-Flash$max`）席数 / max(S(t),1)。约束: 在飞免费工作流 ≤4（workflow-dispatch-preference.md:45「超额（>4 免费）→新推的改走个人付费套餐」）；脚本编译/机械类不占免费名额（同 :45）；免费席 server_error 停等 ≥20min → AmendWorkflow 切付费缓存无损 standing 令（:68）。**外发 lane（曾/祖侧环境形）= 外部池 → F 记 N/A-ext，不占本地免费配额**（mu-gap-verdict-20261210.md:32/38 接收侧环境形实录）。
- **R(t) = retry/journal overhead**: R(t) = 1 + k_miss(t)，k_miss = 本轮内 ask 文本发生变化的再发射次数（缓存 miss 全价重付）。锚: settled ask 重放零费（workflow-dispatch-preference.md:135 缓存七律④⑥「world.run 全记录…amend 零费重放」）；外科式 Amend 只改未起步相·在飞席 ask 一字不动（:125）；非确定载荷落盘文件防 replay 墙（:70）；world.run 重试逐次互异参数防同参回放（:109①）；修复轮 = 新 ask = 全价（μ 接线席 8 轮修复账·mu-gap-verdict-20261210.md:20）；帽尽续命 = AmendWorkflow 轮帽放大·缓存零重付（dwf-facade-shape-law-20261129.md:47⑦）。
- **J5 全局预算律**: 全部在飞运行名义并发之和 ≤ **8–12**（dwf-facade-shape-law-20261129.md:47⑤「并发预算纪律（恒定）」）；饥饿签名 = `spent_tokens=0`（:47①·名义和 ~40 实证饿死）。**仅约束本地账号模型席；外发 lane 外部池 N/A-ext。**

## §1 判据表（先铸后判·每条附依据锚）

| 判据 id | 内容 | 依据锚 |
|---|---|---|
| **J1 席数实名律** | S(t) 只计实名席；占位席/代名席/空席一律不计入且判虚报 | 历史判例: zb24 禁硬凑空席审计（`_wave-zb24-weilsurvey-20261212.md` §六.1「无同名重复行、无占位行」）＋WFM-R3-03。误差经济学: 虚报席数→半径低估→预算穿透；高估→硬凑空席白烧。可逆性: 席数虚报可由并发行/回执时戳事后复测纠正（可逆·低危） |
| **J2 峰值实测律** | P 用时间窗扫掠实测或结构式上界（S−D），禁以注册席数冒充峰值；「禁虚报 16」 | 历史判例: zb24 扫掠法 P=7（§六.1）＋zt22-incap verdict-zt22.md:15「现测 peak=14…禁虚报 16」＋_wave-closure-lane-addendum-20261212.md:12。误差经济学: 峰值虚高→错杀可并行波；虚低→全局预算穿透（J5）。可逆性: 在飞越峰可 AmendWorkflow 仅改 max_concurrency 原位降并发（dwf:47②·:23 8→3 判例）＝可逆 |
| **J3 帽合法律** | C_cap 默认 8；16（或任何>8）仅当轮用户明令；无明令的越帽配置 = REJECT | 历史判例: 正典-20261206.md §1.2「越帽唯一合法形＝用户当轮明令…默认模板仍 8·非用户明令禁自提帽」＋WFM-R3-03「越帽唯一合法形＝用户当轮明令·裁决序用户令＞正典」＋mu-gap-verdict-20261210.md:28。误差经济学: 擅自提帽=组织级违令（零豁免力）；该窄=吞吐损失。可逆性: 违令帽不可逆（违令本身不可撤回）＝高危 |
| **J4 免费配额律** | 在飞免费工作流 ≤4；超额新推改付费；脚本/机械类豁免；停等 ≥20min 切付费 standing 令 | 历史判例: workflow-dispatch-preference.md:45（满载 4 工作流＋免费池优先纪律）＋:68（切付费 standing 令两侧行证）。误差经济学: 免费配额撞墙（code 1005）→整波停机（:43 配额墙实证）。可逆性: 切付费缓存无损（可逆·低危） |
| **J5 全局预算律** | 本地全部在飞运行名义并发之和 ≤8–12；超限 REJECT；当轮用户令覆盖其点名波（覆盖面仅限该波） | 历史判例: dwf-facade-shape-law-20261129.md:47⑤（恒定纪律·π 九线三轮实证）＋:47①（~40 名义和饿死实证）。误差经济学: 超限→饥饿（spent_tokens=0·零产出白耗轮候）。可逆性: 可 TaskStop→Resume 零成本排队（:47③）＝可逆，但已饿死轮次不可逆 |
| **J6 重试/账本记账律** | R(t) 计入半径；settled 重放=0 价；ask 变更=全价；同参回放陷阱=逐次互异参数；非确定载荷落盘文件 | 历史判例: :135 七律④⑥＋:125 外科 Amend＋:70 replay 墙＋:109①＋μ 接线席 8 轮修复账（mu-gap-verdict-20261210.md:20）。误差经济学: 修复轮全价重付=最大隐性成本项（8 轮实测）；replay 墙=整条 run 拒重放。可逆性: 缓存 miss 花费不可逆＝**最高危项** |
| **J7 结构排除律** | 依赖内序席（审计/判定席）不入并行带；D(t) 从并行带扣除 | 历史判例: zt22-incap _wave-closure-lane-addendum-20261212.md:12「u01-u13＋u14 并行·u15/u16 审计依赖内序——时戳可测面如实·禁虚报 16」＋verdict-zt22.md:15 逐席 wall 表。误差经济学: 不扣 D→峰值虚高 2 席→错杀合法波。可逆性: 记账纠正即可（可逆·低危） |

**判据优先级（机械合并序·predefined·禁临场裁）**:
P1 用户当轮令（帽 16 令·DEFAULT-WORKFLOW-MODE·深问席确认窗档位）＞ P2 组织级铁律（温控/CI 红线·本模型不重述·命中即覆盖）＞ P3 正典文档（workflow-dispatch-preference.md / dwf-facade-shape-law-20261129.md / 正典-20261206.md §1.2）＞ P4 routing 原子（WFM-R3-01..16）＞ P5 本表推导行（仅当 P1–P4 对该 token 无明文时生效）。锚: WFM-R3-03「裁决序用户令＞正典（工作流脚本设计与席位提示词正典-20261206.md:30）」。

## §2 判定函数（mechanical verdict）

```
V(t):
  1. J3: C_cap 合法性 —— 默认 8 恒合法；>8 须当轮用户明令，否则 REJECT
  2. J5: 本地名义和在飞和 ≤12 —— 超限且当轮用户令未覆盖该波 → REJECT
  3. P_est(t) > C_cap → TIER-DOWN（可切分波·判例: ZT22-pairs5k W2 定序冲突→三子波 2+12+2，EXP-20261212-0011）
  4. J4: 在飞免费工作流 >4 → TIER-DOWN（新推切付费·缓存无损）
  5. 其余 → PASS
J6 违（不可逆重复花费风险）→ 不改判·升级申报（诚实边界）
```

## §3 爆炸半径表（THE reference implementation of C-blast）

| token（令牌族） | seats S(t) | peak P_est(t) | free-share F(t) | budget-cap verdict |
|---|---|---|---|---|
| **DEEP** 深问席令（单深问席） | 1 | 1 | 0（高档模型走会话池付费面·:115 确认窗档位否决律——禁自选跨计划高档模型） | **PASS**（条件: 无 FAN-16 在飞） |
| **FAN-16** 扇出波令·用户令帽 16 | 16 实名 | 上界 14（S−D·zt22-incap 结构式）/实测带宽 7（zb24 扫掠）— P/S∈[0.44, 0.875] | 外发 lane = N/A-ext；本地发射时免费池约束照 J4 | **PASS**（仅当: 帽 16 当轮用户令在卷∧该令覆盖名义和）；默认帽 8 下 = **TIER-DOWN** |
| **FAN-8** 扇出波令·默认帽 8 | ≤8 | ≤8（扫掠实测常低于注册数·带宽见上） | ≤4 免费在飞约束 | **PASS** |
| **MECH** 机械流令（零模型） | 0（world.run 面·零 ask） | 0 | 0·不占免费名额（:45「脚本编译类工作流不占 4 免费名额」） | **PASS**（静默窗免疫·econ-silent-window-1801.md:10「窗内只跑纯机械动作」） |
| **JUDGE** 纯判读免费席令 | 1 | 1 | 1（免费池·计入 ≤4 在飞） | **PASS**（第 5 枚免费在飞时 TIER-DOWN→切付费） |
| **RETRY** 修复轮令 | 0 新席（具名席复用＝缓存键·WFM-R3-04） | ≤现波 P | 复用原席池 | **PASS**（外科 Amend 形·只改未起步相）；**REJECT-形** = 整波重发（缓存全废·违 WFM-R3-10 amend>rebuild） |
| **PROBE** 探针级令 | 0 | 0 | 0 | **PASS**（机械直承零模型·WFM-R3-02→workflow-dispatch-preference.md:99） |

**半径叠加规则（J5 全局面）**: 多枚 token 同窗在飞时，本地名义和 = Σ S_par(在飞 token)。机械读出: 一枚 FAN-16（P_est 14）在飞 → 其余模型令名义和余量 = 12 − 14 < 0 → **DEEP/JUDGE/FAN 全部 REJECT 至 FAN 波收口**（除非当轮用户令同轮覆盖多波）。FAN-8（P_est ≤8）在飞 → 余量 4 席（容 1×DEEP＋1×JUDGE 或 1×FAN-4）。

## §4 逐行判据行（每行 verdict 的逐条评估）

**DEEP → PASS**
- J1: S=1 单席实名（深问席=单席深问·ask 给定 seat-type 判例区分）✓
- J2: P=1（单席无并行带）✓
- J3: 默认帽 8 内 ✓
- J4: 高档模型非免费池 → F=0 不占免费配额 ✓
- J5: 名义和 1 ≤8–12 ✓（**条件失败面**: 同窗有 FAN-16 在飞时和 15>12 → REJECT·自检行 `DEEP next-to-FAN16`）
- J6: 深问席多轮修复 R 高（μ 接线席 8 轮实测·mu-gap-verdict-20261210.md:20）→ 预算申报带 R∈[1,8]× 基价
- J7: 无依赖尾 ·D=0 ✓

**FAN-16 → PASS（条件）/TIER-DOWN（默认帽）**
- J1: 16 实名席（zb24 u01..u16 无空席判例形）✓
- J2: P_est=S−D=14（zt22-incap 结构式·verdict-zt22.md:15）／zb24 扫掠实测 7（P/S=0.4375）——两判例并录·规划取保守上界 14 ✓
- J3: 帽 16 须当轮用户明令（mu-gap-verdict-20261210.md:28＋正典 §1.2）→ 有令 PASS 面无令 REJECT ✓
- J4: 外发 lane=N/A-ext；本地发射免费池 ≤4 ✓
- J5: 名义和 14>12 → 当轮用户令覆盖该波才放行（sum_override 判据）→ 无覆盖 REJECT ✓
- J6: FAN 波修复轮 k_miss∈[0,2] 常见 → R∈[1.0,1.3]× 基价 ✓
- J7: D=2（u15 审计/u16 判定依赖内序·_wave-closure-lane-addendum-20261212.md:12）✓
- 默认帽 8 面: P_est 14>8 → TIER-DOWN（切三子波判例 ZT22-pairs5k 2+12+2·EXP-20261212-0011）✓

**FAN-8 → PASS**: J1 ≤8 实名 ✓·J2 ≤8 ✓·J3 默认帽合法 ✓·J4 免费约束 ✓·J5 和 ≤8 留 4 余量 ✓·J6/J7 同上 ✓

**MECH → PASS**: J1 S=0 模型席（零 ask 零模型）✓·J2 P=0 ✓·J3 帽无关 ✓·J4 豁免免费名额（:45）✓·J5 名义和贡献 0 ✓·J6 world.run 全记录=amend 零费重放（:135）✓·J7 不适用 ✓

**JUDGE → PASS/第 5 枚 TIER-DOWN**: J1 S=1 ✓·J2 P=1 ✓·J3 ✓·J4 F=1 计入 ≤4·第 5 枚触发切付费（:45）✓·J5 ✓·J6 判读席 ask 稳定缓存命中（WFM-R3-04..07）✓·J7 ✓

**RETRY → PASS（外科形）/REJECT-形（整波重发）**: J1 零新席（具名席复用=缓存键·WFM-R3-04 实名席稳定律）✓·J2 峰不增 ✓·J3 ✓·J4 复用原池 ✓·J5 不增名义和 ✓·J6 **核心判据**: 只改未起步相=缓存零重付（:125）→PASS；ask 文本变更=全价 k_miss（:109① 同参回放陷阱→逐次互异参数）；整波重发=缓存全废（WFM-R3-10 amend>rebuild 律）→REJECT-形 ✓·J7 ✓

**PROBE → PASS**: J1 S=0（机械直承·WFM-R3-02 例外通道→:99 ECONOMY 机械尾正形）✓·其余同 MECH ✓

## §5 历史判例锚定表（峰值三例·全部第一手在盘核验）

| 判例 | 注册席 | 实测峰值 | 方法 | 第一手出处 |
|---|---|---|---|---|
| zb24（Weil 分量普查·外发 lane） | 16 | **7**（P/S=0.4375） | 时间窗互叠扫掠·45 对互叠 | `_wave-zb24-weilsurvey-20261212.md` §六.1（路径 `attn/10-任务包-回传/ZB24-return-20261212/ZB24-return-20261212/findings/`·md5 81aa354f 在 WFM-R3-03 原子钉） |
| zt22-incap（帽内扩面·外发 lane） | 16 | **14**（P/S=0.875·结构式 16−2） | 并行带实测＋依赖内序扣除 | `attn/10-任务包-回传/_zt22-incap_return_in_20261212/verdict-zt22.md:15`＋`_wave-closure-lane-addendum-20261212.md:12` |
| WXS-P0（PRM 升级试点·本地） | 4（实开） | **2** | 在飞实录 | `attn/10-任务包-回传/wxsp-20261212/WXS-P0-return-20261212/RECEIPT-wxs-p0-20261212.md:51`「波级帽 16·实开 4…在飞峰值 2」＋RECEIPT-wxs-prmh-20261212.md:27 同律 |

帽 16 的用户令源: mu-gap-verdict-20261210.md:28（20261211「真16并发」两门下探双侧包）＋正典-20261206.md §1.2 特例 in-record（20261208「滚动 16 个并发推进」）。两令皆当轮明令——帽 16 非常设帽。

## §6 自检记录（selftest·实跑于本席会话）

命令: `python -I`（stdin 内联·零文件写入·零网络·纯 stdlib）。输出尾行: `checks: 16 failed: 0` / `SELFTEST-OK`。
覆盖: 结构式峰值 16−2=14·三判例 P/S 比（0.4375/0.875/0.5）·判定函数全分支（J3 无令 REJECT·J5 无覆盖 REJECT·越帽 TIER-DOWN·免费第 5 枚 TIER-DOWN·DEEP 毗邻 FAN-16 REJECT）。
**自检曾逮一处判据草稿真错并当场修正**: v1 草稿把档位判定硬编码为 `P>8`，未消费活性帽参数 C_cap（用户令帽 16 后 14≤16 应 PASS）→ v2 改为对 C_cap 求值 → 16/16 全绿。此错即「禁主观跳步」的实弹：判据行先铸后判＋机械自检是抓这类跳步的唯一闸。

## §7【不适用登记】＋PRM 反馈行

- **exp_append 记账腿: 不适用**——ask 明令写域 = `install/hooks/` only，经验账 `docs/exp-ledger.jsonl` 属写域外；记账委托派发方执行（EXP 行由派发方落）。非漏报·scope 遵守优先。
- **verify_vo / numeric_probe / PRM 五点链（prm_pack/score/ledger/route）: 不适用**——本席纯推导席·零编译零数值探针零 PRM 判读面。
- **MCP/PRM 面调用: 本波 0 次** → PRM 反馈行 = 空（如实登记·PRM 反馈律「每次体验落反馈行」以零调用=零行为合规态）。
- **bak 先行: 不适用**——新铸件无被覆写对象（`ls -la` 实测 hooks 目录铸前 total 0）。

## §8 修订协议

本表为 token-tree 席的共享参考实现；修订走 append（新判例行追加＋旧行保留存照·禁静默改史——EXP-20261212-0067 补正行纪律同族）。判据 id 命名空间 = J1..J7；token 族命名空间 = DEEP/FAN/MECH/JUDGE/RETRY/PROBE。两席结论分歧时：各自判据行并录 → 按 §1 优先级序机械合并 → 同级分歧两表并录候裁。GAP-[ROUND3]-⑧ 收口（裁决文落盘）时本表随修订链并入，届时裁决文升 P1。

——铸毕 20261212·爆炸半径成本席·输入 = 判据表正典三件（workflow-dispatch-preference.md 143 行全文 / dwf-facade-shape-law-20261129.md / econ-silent-window-1801.md）＋routing 原子 16 条（WFM-R3 全量）＋点名卡 mu-gap-verdict-20261210.md 全文＋exp-ledger.jsonl 846 行内 zb24/zt22 判例行＋三判例第一手回传件·零网络·零文件写入（本件外）。
