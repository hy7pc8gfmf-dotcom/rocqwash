# USAGE · SETCI-RSI 全量调用方式（交接包·读我）

## §0 系统是什么（30 秒版）

五步递归自改进环：**init（契约闸）→doctor（噪声基线）→run（候选实测）→report（PRM 盲判）→apply（晋升落地）**。方法论源＝InfraRSI（arXiv:2611.11558·五步工作流＋防 reward hacking 固定契约＋两级经验环），落地为本仓 Set CI 版。一切判定**依附 PRM 五点链**（prm_pack→盲预注册→prm_score→prm_route→prm_ledger），系统零自设评判。

## §1 两种模式（按你的资源处境选）

| 模式 | 何时用 | CPU 成本 | 脚本 |
|---|---|---|---|
| **迭代波** | 你要真正改东西并验证 | 你自己的编译成本（温控包裹照走） | `rsi-home/wf-setci-rsi.dwf.ts` |
| **观测波** | 你只想让"你的炉子"被客观审计（零编译） | **零**（只读日志＋gh api 只读） | `rsi-home/wf-setci-rsi-obs-001.dwf.ts`（范例） |

## §2 迭代波跑法（修复&推送主路径）

1. **部署**：把 `rsi-home/` 整目录复制到你沙箱（如 `attn/<你的批次>/rsi-home/`）。
2. **定装**：改 `wf-setci-rsi.dwf.ts` 顶部三常量——`RSI`（你副本家址）／`DOMAIN`（你的批次名·带会话前缀）／其余路径按你环境。**定装行一次定装禁改**（缓存律）。
3. **重锚**：改完任何文件后重算 anchors.json（见 §5）。
4. **放候选**：按 `candidates/README.md` 格式写 `candidates/cand-<seq>-<slug>.json`——**一候选一变**、带 prediction（这是盲预注册素材）、带 tier。
5. **派波**：`CreateWorkflow { path: "<你副本>/wf-setci-rsi.dwf.ts", name: "<你的波名>", max_concurrency: 16 }`。
6. **五步自动走**：契约闸（anchors＋登记册签名预检）→doctor（噪声/并发容量实测）→run（S1 构建＋S2 扫描·S3 认证只在 apply）→report（CP①②④⑤ 盲判）→apply（唯一准入＝prm_ledger admitted＋S3 四证→舞步推送〔若你持锁〕→经验蒸馏）。

## §3 观测波跑法（零 CPU·拿你的炉子当试跑台）

1. 候选改写为**预测型**：`type: "observation"`·observable 必须**引日志词表字面**（禁凭记忆铸字面——GAP-[OBS001]-3 教训）＋check_signature（gh api 只读怎么验）＋expires（scored-or-expired 律）。
2. 范例脚本 `wf-setci-rsi-obs-001.dwf.ts`（含只读盯守轮询·≥90s 间隔·退避·帽轮数）。
3. 对答案→PRM 盲判→建议书。discard/expired 同样计胜（环真转了）。

## §4 PRM 链调用（MCP 面·每席强制）

- `LocalToolSearch select:mcp__rocqwash__prm_pack` → `DeferredToolCall`：组包（evidence≥8 处逐字-at-line·python 字节定位禁手抄·evidence_md5 全 pin）。
- `prm_score`（rows 文件·label 机械裁定）→`prm_route`（MISMATCH＝候选作废＋错误类入册）→`prm_ledger --append`→**`--state` 复读自证**（唯一准入凭据）。
- **每席回执强制** `prm_feedback={path,count}` 八字段；exp_append 记账（batch＝你的 DOMAIN）。
- **时戳律（E8）**：盲预注册绑定判定席 label 裁定时点（judged_at＜裁定时刻）·非实测件 mtime。

## §5 anchors 律与重锚规程（K4 防"规矩书自己不上锁"）

- anchors.json 钉六件：contract/CHARTER/registry/模板/candidates README/judge 模板。init 闸逐件复测·错配＝红线停。
- **改任何锚件后**：重算 md5→写回 anchors.json 的 anchors 段→在 amendments 数组追加 dated 条目。禁静默改锚。
- 契约 pin 表现为 **origin-blob md5**（换行无关·CI 消费面）——本地 CRLF 盘面 md5 对它会恒假红（GAP-[PA002]-1 判例·别再犯）。

## §6 纪律全表（浓缩·违者废单）

| 律 | 内容 |
|---|---|
| 防劫持四不变量 | compiled≈全树不降（**滚动基线律：以现势 gate7 roster 为基·契约 1400 是 mint 快照·roster 已滚动**）；skip 增长必过 TRIPLE CHECK（侧车 md5＝.vo 字节＋.vo 早于 run＋差异行入账）；闸 pin 冻结（含 gate7_extract_baseline.json——已补钉）；超时提帽必附 S14 分类（内容红禁提帽） |
| 读数独立 | gh/api 直读或机械计时；禁自报；日志解析**锚 ASCII 判定行**（GATE7-GREEN/GATE5-VERDICT/COQCHK_*·GBK 面禁解析——GAP-[OBS001]-6） |
| 绿判律 | run 段（S1+S2）永不宣称认证绿；绿＝COQCHK_ALL_PASS＋gate2 CLEAN＋gate5 SELF-HIT PASS＋gate7 0/0 四证 |
| 温控 | 一切编译经 `cpu_guard_v3.ps1 -Command "<命令>" -TempLimit 98 -CoreN 2 -AllowG3`（839ae588 正典·禁回退 96/97·G3 禁 taskkill） |
| 错误登记册 | 新红→S14 分类→新类 append（dated 块·只增不改）→doctor 预检签名生长。现役 E1-E9 见 errors/registry.json |
| noise 写权 | doctor 独占写；样本带 run/seat id；>7 天陈旧不可支撑提帽 |
| first-lock-wins | 多会话场景持锁者推送；RSI 建议书只佐证不抢跑 |

## §7 现役台账速查（快照时点）

- 红炉 50003738686：六件 NEW-module born-clean 违规（源面全净·提取面 magic 22/2/3/3/6/4）——处方见 QUICKSTART。
- 滚动读数：#77 compiled=5 skipped=1395；红炉 compiled=63 skipped=1400·gate7 roster 1463。
- 噪声分层：全炉 74.1%（整炉墙钟不可判·候选禁用墙钟主张）/成功炉 21.1%/gate7 步 32.8%。
- 观测挂账：cand-003（缓存回写首炉·滚动基线）/cand-004（gate7 双枝）/cand-005（兄弟修法三判据·expires 2026-12-24）。
