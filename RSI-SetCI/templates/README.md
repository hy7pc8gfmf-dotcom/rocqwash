# SETCI-RSI 通用任务流模板族（v1·20261220·自 15 战役脚本蒸馏）

## 模板索引（一模板一任务族）

| 模板 | 任务族 | 骨架来源 | 核心相位 |
|---|---|---|---|
| `T1-repair-redfurnace.dwf.ts` | 爆红修复（定谳→入册→处方→修→推→全绿循环·轮帽3） | FIXUPLOAD/MACOFF | NET-HEAL→诊断→E13/E14入册→恰N diff→正典推送→盯守→PRM |
| `T2-push-canon.dwf.ts` | 正典推送（恰N文件·P1-P8全步·四证盯守） | PROMOTE/MACOFF-push | NET-HEAL→恰N断言→GPG→舞步六步→四证→PRM |
| `T3-observe-audit.dwf.ts` | 观测审计（零CPU·gh/api只读·兄弟炉当试跑台） | OBS-001/002 | 步剖面→进程双采样→对答案→盲判→入册 |
| `T4-integrate-merge.dwf.ts` | 分家回流整合（指纹去重·多源合并·包vN） | INTEG-001/002 | 普查→指纹去重双闸→四路回流→包重铸→PRM |
| `T5-promote-singlefile.dwf.ts` | 恰一文件晋升（sha256双读·skip实证） | PROMOTE-001 | 账面核验→NET-HEAL→双读→推送→skip 实证→PRM |

## 定装行规则（FITTING·一次定装禁改）

每模板顶部 `// [FITTING]` 块内为 **`__TOKEN__` 形占位**。派发前必换：

| Token | 含义 | 例 |
|---|---|---|
| `__RSI_HOME__` | RSI 系统家址（contract/anchors/registry 所在） | `D:/ComplexAnalysis/attn/_setci-rsi-20261216` |
| `__REPO__` | 目标仓本地路径 | `D:/ComplexAnalysis/ConstructiveWorld-Set` |
| `__DOMAIN__` | 波名（PRM ledger domain＋exp batch＋回执路径） | `SETCI-RSI-MACOFF-001` |
| `__TARGET__` | 任务靶（红炉 run id／文件清单／源家址…按模板注释） | `50559883057` |

## 派发前四闸（缺一禁 CreateWorkflow）

1. **锚复测**：宪法面（contract/CHARTER/模板/CANON）漂移＝硬停；演化面（registry/prescriptions）漂移＝lawful 登记放行（v12 两义律）。
2. **NET-HEAL**：github.com 死窗禁推（判活唯一探针＝direct ls-remote 裸 rc 连 2 过；裸 socket 假阴性已备案）。
3. **恰 N 断言**：git status --porcelain＝恰点名件数（其余零字节）。
4. **零步四道**：MCP 技能载入＋经验卡检索＋波令共读＋typed standards 申报（缺＝废单机械拒收）。

## 四嵌入（每席强制）

PRM 五点链（CP①②④⑤·--state 自证）｜PRM 反馈八字段（prm_feedback={path,count}）｜MCP 实弹＋不适用登记｜RSI 回流（exp_append batch=__DOMAIN__·GAP-[__DOMAIN__]-[n] 无链跳步显式化）。

## 纪律底座（全模板共享·违者废单）

零 CPU（push GPG 除外）｜NETRED 单飞·退避 120s｜正典律（推送走 CANON §一·修复走 §二·修法必引处方库）｜恰 N 断言｜fail-loud 禁修数｜语域令（commit 英文零黑话·尾注 `Rx: RX-xx`）｜苹果侧/守护门零触碰｜对齐先行三时点。
