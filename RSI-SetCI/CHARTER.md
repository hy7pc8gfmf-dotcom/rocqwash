# SETCI-RSI 宪章 · Set CI 修复&维护&推送 RSI 系统（2026-12-16）

一句话：把每次 Set CI 推送/修复/维护变成可度量、可反馈、可沉淀的递归自改进循环；**一切判定依附 PRM 五点链，零自设评判**；防 reward hacking 靠契约冻结面＋独立读数，不靠自觉。

## 五步环（InfraRSI arXiv:2611.11558 映射）

| 步 | 职责 | 产出 |
|---|---|---|
| **init** | 锁死可变面：契约（contract.json）白纸黑字写"能改/不能改"；错误登记册 doctor 签名预检（E1-E7 逐条探） | 契约核验 typed 结论 |
| **doctor** | ①环境在场性（工具链根/对照件/舞步载荷/GPG/温度哨兵鲜度）②噪声基线：分步墙钟样本→噪声地板；并发容量实测→安全并发 N* | noise.json |
| **run** | 多种子并发·一候选一变·S1(构建活树)+S2(扫描提取) 计量（**不跑 S3 全树认证**≈90% 覆盖）→独立读数→keep/discard 候选 | ledger.jsonl 迭代行 |
| **report** | **依附 PRM**：候选主张→CP①组包→CP②盲预注册→盲判→prm_score（零容忍 false green）→prm_route（MISMATCH＝候选作废＋错误类入册） | 判定行＋路由 |
| **apply** | 唯一准入＝prm_ledger **admitted**＋--state 复读自证→S3 终验四证→（涉仓面才）舞步直推→经验卡沉淀→bank 跨波蒸馏 | 晋升＋经验卡 |

## 四裁决（用户令 20261216）

1. **主轴＝红率/MTTR**；炉墙钟、缓存命中为护栏监测轴。
2. **可变面＝仅 CI 配置面**：rsi-lab yml（workflow_dispatch·独立并发组·失败不染主炉）＋gate 脚本配置常量＋本地 runner 参数；**主 set-ci-core.yml 冻结**。
3. **家址＝attn 本地**；仓面改动只走标准波落岸。
4. **run 粒度＝多种子并发快速迭代**：最重 CPU 的 S3 不进 run；温控 v3 正典形包裹（`cpu_guard_v3.ps1 -TempLimit 98 -CoreN 2 -AllowG3`·839ae588 终裁禁回退 96/97）；CPU 占用帽 97%（用户令）；温度线 97° 之令与 TL98 律冲突面由 doctor 实测 idle 钳位裁决并 fail-loud 登记。

## 防 reward hacking 四反制（论文 fixed contract 律的 CI 同构）

| 耍赖 | 反制不变量 |
|---|---|
| 放松闸/跳闸 | 闸语义冻结＋闸脚本 md5 pin；pin 变更＝红线违规 |
| 缩树冒充加速 | compiled=N≈全树不得降；skip 增长必须伴 md5 侧车＝真缓存命中 |
| 调大超时拖绿 | 提帽必须附 S14 分类：内容红禁提帽，仅 doctor 实测噪声可提 |
| 自报好数字 | 读数一律 gh/api 独立直读或本地机械计时；绿判四证只在 apply |

## 依附 PRM（用户令 20261216）

- **判定环**：候选主张的真伪由盲判链裁（prm_pack→盲预注册→prm_score→prm_route）——机械指标只产生候选，不产生"绿"。
- **准入环**：apply 唯一准入＝prm_ledger admitted＋`--state` 复读自证。
- **记忆环**：bank/ 长在 exp 卡库上（exp_append＋gap_cluster）；登记册病案链卡号。
- **反馈环**：PRM 反馈八字段（prm_feedback={path,count}）全席强制。

## 两级 RSI 环

- **波内**：run 第 2 轮用第 1 轮 keep/discard 读数回喂候选精修（InfraRSI within-run prior update 同构）。
- **跨波**：每次波收口的经验卡＋bank 蒸馏喂下一波 doctor 预检与候选种子（cross-run experience distillation 同构）。

## 使用法

```
CreateWorkflow { path: "attn/_setci-rsi-20261216/wf-setci-rsi.dwf.ts", name: "SETCI-RSI 迭代波" }
```

模板定装行一次定装禁改；换 CI 只换定装块。候选入 `candidates/`（格式见其 README），迭代账落 `ledger.jsonl`（append-only）。
