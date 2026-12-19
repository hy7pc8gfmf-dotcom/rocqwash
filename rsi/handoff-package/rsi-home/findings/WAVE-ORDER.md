# WAVE-ORDER · SETCI-RSI-MINT-20261216（Set CI RSI 系统铸造校验波·16 帽）

> **使命**：对已落盘的 RSI 系统资产（`D:/ComplexAnalysis/attn/_setci-rsi-20261216/`）做全链实弹校验并收口——①冻结面 pin 实测②错误登记册 E1-E7 签名实测③doctor 实弹（温度哨兵鲜度＋并发容量探测→noise.json nStar）④模板静态校验（node type-strip 解析＋五查）⑤InfraRSI（arXiv:2611.11558）论文/仓库深读入 bank⑥契约对抗审读⑦PRM 五点链（CP①组包→CP②盲预注册→score→route→ledger append→--state 自证）收口。
> **四裁决（用户令 20261216·已入契约）**：主轴红率/MTTR；可变面仅 CI 配置面（主 yml 冻结·md5 `0de98f10e67486b1820c4527adba8ff8`）；家址 attn 本地；多种子并发拆段（run=S1+S2·S3 只在 apply·温控 v3 正典 `-TempLimit 98 -CoreN 2 -AllowG3`·占用帽 97%·温度线 97°之令与 TL98 律冲突由 doctor 实测 idle 钳位裁决并登记）。
> **依附 PRM 铁律（用户令 20261216）**：RSI 零自设评判——判定环/准入环/记忆环/反馈环四环全挂 PRM 五点链＋exp＋gap_cluster；PRM 反馈八字段全席强制。
> **修复谱系**：FIXG5 判例（4297fe2 修 gate5 对照组）＋cw-wf-dispatch §五自检＋〇·五 MCP 审计链优先＋〇·八 首动作铁律。

## §1 首闸锚值（mint 时实测·pin 席复核）

- Set HEAD＝`4297fe2`；gate5 脚本 md5＝`de29352bd9755299d4c8f8beeeae90e0`；set-ci-core.yml md5＝`0de98f10e67486b1820c4527adba8ff8`。
- 对照件在场：`opam-root/default/lib/coq/user-contrib/Stdlib/Reals/ClassicalDedekindReals.vo`；coqc＝9.3.0。
- 舞步载荷在场：`attn/_prot_v3c_{relaxed,restore}_20261210.json`；温度哨兵：`新算法实践/attn/_THERMAL_LEVEL`。

## §2 席位（13 席·16 帽）

| 席 | 职责 |
|---|---|
| net0 | MCP net_probe 波前闸（〇·五·开局必发） |
| pin1 | 冻结面 pin 实测（§1 逐项 md5/在场性→data/pins-live.json） |
| reg1 | 登记册 E2-E7 签名实测（E1 机械闸已跑→data/registry-verify.json） |
| bank1 | 经验卡检索→登记册病案链卡号（bank/registry-card-links.json） |
| doc1/doc2 | doctor 实弹：温度哨兵＋并发容量探测（有界 ≤8 炮微型探针·guard 包裹·低优先让路）→noise.json |
| tmpl1/tmpl2 | 模板静态校验（type-strip 解析＋phase 覆盖/席名唯一/world.run 字面量/引号平衡/bash 展开五查→data/template-verify.json） |
| lit1/lit2 | InfraRSI 深读（论文 HTML＋仓库 README/关键面→bank/infrarsi-notes.md·NETRED 登记） |
| contr1 | 契约对抗审读（fresh eyes·禁改→findings/contract-critique.md） |
| pack1 | CP①组包（evidence≥8 逐字-at-line＋md5 pin→data/pack-mint.json） |
| fcast1 | CP②盲预注册（→findings/prereg-mint.json） |
| oj1 | CP④⑤判定收口（score→route→ledger→--state→findings/_wave-mint.md） |

## §3 验收

绿判＝模板静态校验全绿＋pin 实测全对＋登记册签名全符合预期＋noise.json nStar≥1 有据＋PRM 链 admitted（或如实操 non-admitted 而无红）＋收口卷落盘。产出：bank/infrarsi-notes.md、noise.json 实测面、data/ 四实测件、findings/_wave-mint.md。

—— WAVE-ORDER 落盘 20261216·主会话铸·单源只读 ——
