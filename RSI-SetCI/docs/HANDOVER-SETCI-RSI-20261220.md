# 交接正本 · SETCI-RSI 会话（20261216-20）· Set CI 推送&修复工艺＋RSI/PRM 系统全案

> **接管入口**：新会话先读本文件 §零 接管速览 → §二 RSI 系统全图 → §六/§七（信任缓存与两种跳过·本会话核心工艺）→ §九 在飞与待办。系统家址＝`D:/ComplexAnalysis/attn/_setci-rsi-20261216/`（下称 RSI 家址）。

## §零 · 接管速览（30 秒版）

- **本会话建成**：SETCI-RSI 系统（Set CI 推送&修复的规范化/正典化/RSI 递归系统·依附 PRM 五点链·零自设评判）＋四面信任缓存拓扑打通＋fp-skip 激活链全部接线落地。
- **当前一刻**：注册炉 50559883057（0acb5b9）**全绿收官**·已铸 `extraction/gate7_extract_baseline.next.json`（**1599/1599 件全带 closure_fp**·在真提取面）；**Rx-C 晋升未执行**（PROMOTE-001 首发遇深窗候窗·已重发 dwfrun-711d600f 在飞·结果未知）——**晋升＝下炉三捷径的最后一开关**。
- **接管第一动作**：读 §六·3 晋升规程 → 查窗（github.com:443 探活）→ 窗开即执行晋升 → 下一炉＝全 skip 证明炉。

## §一 · 会话成果总账（20261216-20）

| 战果 | 实锚 |
|---|---|
| RSI 系统建成＋铸造校验波全绿（7 席） | dwfrun-3c41596f·契约/登记册/处方库/模板四实测 |
| 观测模式两轮实战（零 CPU） | OBS001（dwfrun-… 对答案 4/4·PRM admitted）/OBS002（红炉定谳＋兄弟修法审计） |
| 修复四连推岸 | 62d29f8（上传硬化＋baseline-out 接线）→48af0a8（mac 门 opt-in·**skipped 实证**）→0acb5b9（提取面种子/回灌）→（PROMOTE 晋升在飞） |
| 注册炉全绿＋指纹账铸出 | 50559883057 success·baseline.next 1599/1599 closure_fp |
| 排队数据 | QUEUE001：更强界闭合 29 件→**25 件 QUEUED-v2**＋4 件隔离（构造性违规·GAP 票）·KPI 98.003% |
| 经验登记册生长 | E1-E14（含本会话新立 E13 artifact 首跳端点窗／E14 push 事件 opt-out 门形空转） |
| 消防记录 | mac 永等族 3 炉＋同 head 重复 schedule 炉 2 炉＋僵尸炉 1 炉全清（杀点证据在卷） |

## §二 · RSI 系统全图（家址 `D:/ComplexAnalysis/attn/_setci-rsi-20261216/`）

```
contract.json        契约正本（冻结面/可变面/防劫持四不变量/PRM 依附四环/amendments 链）
anchors.json         锚值 v12+（宪法面硬停/演化面 registry·prescriptions 放行——v12 修正案）
CANON.md             程序法：§一推送正典八步（P1-P8）·§二修复正典七步（R1-R7）·§三处方库律·§四偏离处置
prescriptions.md     处方库（RX-01..13·判例三段链·provisional 律）
errors/registry.json 错误登记册 E1-E14（append-only·每类带 doctor 机械签名）
noise.json           噪声分层（全炉 74.1%/成功炉 21.1%/gate7 步 32.8%·doctor 独占写·7 天新鲜律）
ledger.jsonl         迭代账（setci-rsi-ledger-row/1·9+prov 字段·26 行）
candidates/          候选格式＋cand-001..005 实录
judge/               PRM 组包 spec 模板
wf-setci-rsi.dwf.ts  五步迭代波模板（init→doctor→run→report→apply·定装行一次定装禁改）
wf-setci-rsi-obs-001/002.dwf.ts  观测波范例（零 CPU·兄弟炉当试跑台）
wf-*-fixupload/queue/integ/macoff/promote…  各修复/整合/排队/晋升波正本（判例库）
bank/ findings/ data/  蒸馏/波卷/实测读数
```

**锚法（v12 修正案·20261220b）**：宪法面（contract/CHARTER/模板/候选README/judge模板/CANON）漂移＝红线硬停；**演化面（registry/prescriptions）漂移＝lawful·登记放行**——生长件天生该变，钉死＝把学习当篡改（血训：K4 闸两次拦下合法 RX 入库·已正名）。

**RSI 五环判据（〇·七·全过）**：度量环（noise 分层+KPI）／反馈环（ledger 回喂）／行动环（E13/E14 机械签名准入）／消费环（fp-skip 由处方驱动真实消费）／回流环（INTEG001/002 分家回流·本会话新补第五回流环）。

## §三 · PRM 依附工艺（Set CI 判定的唯一合法通道）

- **五点链**：CP① prm_pack（evidence≥8 逐字-at-line·python 字节定位禁手抄·evidence_md5 全 pin）→ CP② 盲预注册（pack-only·**E8 律：judged_at 先于判定席 label 裁定·非实测件 mtime**）→ 盲判 → prm_score（零容忍 false green）→ prm_route（MISMATCH=候选作废+错误类入册）→ prm_ledger --append → **--state 复读自证**（唯一准入凭据）。
- **PRM 反馈**：每席 typed 回执强制 `prm_feedback={path,count}` 八字段→findings/prm-feedback/<席名>.json。
- **零自设评判**：机械指标只产候选；绿只来自盲判链＋apply 四证。INSUFFICIENT/pending 如实降格＝诚实链（SEEDX label=false 即范本）。
- MCP 面：`prm_pack/prm_score/prm_route/prm_ledger`（LocalToolSearch select 载入→DeferredToolCall）；exp_append 记账 batch=波名。

## §四 · 推送正典（CANON §一·P1-P8）与修复正典（§二·R1-R7）

**推送八步**：P1 对齐先行（fetch·non-fast-forward=重对齐禁盲推）→P2 born-clean 前检（绿判四件套 EXIT/日志 Closed/魔数 436f7121000160bc/vo 新于 v＋gate1/4ext/6 前闸）→P3 点名提交（staged 数断言·GPG·commit 尾注 `Rx: RX-xx`）→P4 保护舞步六步（GET→PUT relax→push→PUT restore→GET 复验·**单飞+重试≤3**）→P5 缓存回写→P6 推后双验→P7 盯炉四证（**gh/api 直读禁自报**＋baseline pin 同验）→P8 进展申报（VERIFIED not declared）＋观测哨。

**修复七步**：R1 首红定谳（基建红/内容红/UNCLASSIFIED 三值·父 run 同位对照）→R2 §14 分类＋**无登记不修**（入册带 R3-R7 完成状态字段）→R3 根因定谳（逐件通道·行号锚）→R4 **处方引用**（库无此病→先铸 provisional 处方再修）→R5 沙箱修复（绿盘冻结·首动作铁律·温控包裹）→R6 复验→推送走 §一全八步→R7 PRM 收口＋经验回灌。

## §五 · 信任缓存四面拓扑＋种子/收割机制（本会话核心工艺）

| # | 面 | 地址 | 性质 |
|---|---|---|---|
| 1 | 真信任缓存 vo 面 | `D:\ComplexAnalysis\ConstructiveWorld-Set\ConstructiveWorld_Live` | **持久**·vo 1599＋侧车 1599（每炉种子源） |
| 2 | 真提取面（fp-skip 继承态） | `D:\ComplexAnalysis\ConstructiveWorld-Set\extraction\` | **持久**·modules/＋rounds/＋MANIFEST-md5.txt（6323 件注册）＋gate7_extract_baseline.next.json |
| 3 | runner 沙箱面 | `D:\actions-runner-set\_work\ConstructiveWorld-Set\ConstructiveWorld-Set\{ConstructiveWorld_Live,_gate7_work,extraction}` | 每炉重建（checkout 重置·**轮账会被清＝fp-skip 不种子就不触发的根因**） |
| 4 | 云端 artifact 面 | tree-stats／vo-trust-cache-set-windows／gate7-extraction-windows／coqchk-logs | 跨机同步 |

**流动机制（yml set-ci-core.yml 步号·0acb5b9 面 19 步）**：step7 Seed＝rm+cp **真面→沙箱**（mirror rm+cp 保证集合一致·sidecar 必播·ghost purge·registry purge·era guard 9.3 魔数守卫 fail-open）→step8 Build（skip 判据=vo-newer+digest sidecar match）→**step9 Harvest＝沙箱→真面（四门逐件准入：G1 own-md5 对 INTO .v／G2 9.3 魔数头／G3 order.txt 注册行／G4 sidecar 在场；拒绝＝fail-open 诚实冷编）**→step10 gate7 提取（**--extraction-dir extraction/ --baseline-out extraction/gate7_extract_baseline.next.json 已接线**·fp-skip 读 committed baseline）→step15 coqchk→step16/18 上传（RX-12 env：RETRY 8/60s·CONCURRENCY 10）。

**坑卡（§20 判例族）**：镜像 rm+cp 保证集合非代际（stale-generation shadowing 判例）／withdrawn 件 ghost purge／out-of-registry purge／era 换基守卫／**upload CreateArtifact 首跳 ETIMEDOUT＝端点轮换窗（压缩减件数不治·净面重钉＋RX-12 官方旋钮才是根）／源炉死透再收**。

## §六 · 文件指纹跳过（fp-skip）激活链——**当前卡在最后一开关**

**机制**：gate7 驱动逐件算 closure_fp（.v 源＋依赖闭包·不花编译时间）→ 比对 **committed baseline**（scripts/gates/gate7_extract_baseline.json）之 closure_fp → 一致＝整件 SKIP（不编译驱动不跑 Separate Extraction）→ 不一致＝提取并写新 fp。

**激活链现状（20261220 交接时刻）**：
1. ✅ `--baseline-out` 接线（62d29f8 落岸）——绿炉铸账；
2. ✅ 注册炉 50559883057 全绿·**baseline.next 已在真提取面（1599/1599 closure_fp·gate_ver 在卷）**；
3. ⏳ **Rx-C 晋升未执行**（PROMOTE-001 首发遇深窗候窗·重发 dwfrun-711d600f 在飞·结果未知）；
4. ⏳ 晋升后下一炉＝全 skip 证明炉（提取 1599 件 3 小时→分钟级）。

**晋升规程（接管者照抄）**：
1. 探窗：`python -I -c "import socket;s=socket.create_connection(('github.com',443),timeout=8);print('OPEN')"`（死窗禁推·net-ops 律；判活唯一探针＝direct ls-remote 裸 rc 连 2 过）；
2. sha256 双读核 `extraction/gate7_extract_baseline.next.json`；
3. 字节同一复制 → `scripts/gates/gate7_extract_baseline.json`；
4. 恰一文件断言（git status --porcelain＝恰此件）；
5. 正典推送 P1-P8（commit 尾注 `Rx: RX-C-fp-skip-activation`）；
6. 波主波后：contract.json `gate_script_pins["gate7_extract_baseline.json"]` 重钉（dated amendment）＋anchors 终刷。
（现成波正本：`wf-setci-rsi-promote-001.dwf.ts`——重发即用·窗开判定已内嵌 NET-HEAL 前置。）

**诚实边界**：8 件提取重件（LW3FamScale/LW3JointFill＋cwb_skirt_b27/b32/b33/b34/b40/b42·1800s 帽杀 rc=-9）**从未成功产出提取物→跳过前提（产物在场）不成立→仍会各烧 30 分钟**。正解＝叶化处方（修复票在 QUEUE 队列）。

## §七 · 提取产物跳过（不重复提取）——注册面已建成

- **注册面**：`extraction/MANIFEST-md5.txt`（**6323 件全量 md5 注册**·SETCI-RSI-SEEDX 2026-12-20）＋`extraction/modules/`（逐件 .ml/.mli）＋`extraction/rounds/`（逐炉轮账·最新 gate7-20261220T060527Z.json）＋`modules/gate7-work-archive-20261220/`（3202 件归档）。
- **跳过判据链**：rounds 轮账（skip/cold 清单）＋committed baseline closure_fp 比对＋产物在场核——**三者齐才 SKIP**（缺一保守全提取＝文档化设计非 bug）。
- **`_gate7_work` 判读**：.ml/.mli＝提取产物本体（**已移植归档 3202 件**）；driver .vo/.glob/.aux＝可再生瞬态件（**不搬**·1-2 秒重编·搬了是噪声）。
- **结构性根因（已修）**：沙箱 checkout 重置清轮账→每炉当首轮→fp-skip 铸而不触发——SEEDX（0acb5b9）种子/回灌块闭此环。
- **in-flight 注意**：5155…炉（50559883057 successor 批次）与 schedule 定时炉会持续入队——同 head 重复炉＝S#9 节约取消对象（已清 2 例·再现照办）；**schedule 门形修正（E15/E16：未变头即跳/激活期撤定时器）候 CANON v1.2 提裁**。

## §八 · 教训与避坑（本会话新增·全带锚）

| 坑 | 一句话 | 判例 |
|---|---|---|
| E13 | artifact CreateArtifact 首跳 ETIMEDOUT＝端点轮换窗·**压缩减件数不治**（未到传输面）·净面重钉＋官方旋钮（RETRY 8/60·CONCURRENCY 10）才是根 | run 50468934167 attempt1 |
| E14 | workflow_dispatch input **opt-out 门形在 push 事件空转**（inputs 空→!=true 恒真→mac 面每次 push 激活）——门形必须 opt-in＋default 落字 | 48af0a8 前 mac 面反复激活 |
| E15/E16 | **schedule 触发器在未变头点炉＝浪费发生器**（fp-skip 激活前每发数小时）——门形加未变头即跳或激活期撤定时器 | 50568960596/50574723718 |
| E8 | 盲预注册绑定**判定席 label 裁定时点**（非实测件 mtime） | GAP-37 |
| 锚法两义 | registry/prescriptions＝演化面（漂移 lawful）·契约/宪章/模板＝宪法面（漂移硬停）——**gate 必须分两义**（K4 两次拦合法 RX-12 的教训） | anchors v12 修正案 |
| TS r 前缀 | `r'...'` Python 习惯混入 TypeScript＝编译诊断（三次同犯） | KB 判例 |
| GBK 控制台 | 中文面 head/打印乱码≠文件伤——**唯一凭证＝python 字节级复核**；落盘 UTF-8 侧文件再读 | cat 乱码判例 |
| bash 反引号 | 双引号串内嵌反引号＝命令替换灾难（路径被吃）——**补丁一律走脚本文件** | RX-03 重打判例 |
| return 正则伤 | 波 ok=false 可能系 return 面抽取正则/席回执格式伤——**实质以判定席 REST 独立复核为准** | MACOFF ok=false 实质全过 |
| 深窗律 | 死窗禁一切 push/rerun；判活唯一探针＝direct ls-remote 裸 rc 连 2 过；裸 socket 探针假阴性已备案 | PROMOTE 候窗 |

## §九 · 在飞与待办（接管者行动序）

| # | 项 | 状态 | 接管动作 |
|---|---|---|---|
| 1 | **PROMOTE-001 重发**（dwfrun-711d600f） | 在飞·结果未知 | 回传后：落岸→新炉 skip 实证→契约 pin 重钉（dated）→anchors 终刷；深窗未解→候窗哨续 |
| 2 | QUEUE001 25 件推送执行 | QUEUED-v2·ORDER 表在包 | 车道空＋统一约束模板波执行（纯构造性 4 件隔离票先清） |
| 3 | 4 件隔离件修复 | GAP 票在案 | 处方库 born-clean RECAST 引用 |
| 4 | CONF-1 推送主道 | **待用户裁**（PR 道 vs 舞步直推） | CANON v1.2 头号 |
| 5 | E15/E16 schedule 门形 | 候裁 | 同 v1.2 |
| 6 | HARDFAULT 旗 | 机器 97°C/G3 持续 | **待用户裁**（保养与否） |
| 7 | SaveWorkflow 固化（setci-rsi-integrate） | 建议在桌 | 用户点头即存 |

## §十 · 链接与路径全图

- RSI 家址：`D:/ComplexAnalysis/attn/_setci-rsi-20261216/`（本文件副本亦在家址）
- 外发包 v5（兄弟会话交接版·含 CANON＋处方库）：`D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/README-HANDOFF.md`
- 排队包：`D:/SET-CI-推送队列-更强界闭合-20261219/`（＋BADGE-MINT-ADDENDUM.json）
- Set 仓：`D:/ComplexAnalysis/ConstructiveWorld-Set/`（main=a0b6309…·基线晋升候推）
- 论文引用锚：arXiv 2611.11558（InfraRSI）·github TokenRhythm/InfraRSI
- 经验卡：exp_append batch=SETCI-RSI-*/…（EXP-0081/0082 等在库）
- 白皮书链：CANON.md＞contract.json＞WAVE-ORDER＞席位 ask（冲突裁决序）

—— 交接正本落盘 20261220·SETCI-RSI 主会话铸·单源只读 ——
