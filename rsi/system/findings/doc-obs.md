# doc-obs（历史噪声席）· SETCI-RSI-OBS-001 · 观测回执 20261217

零声明：第零步已载 rocqwash-mcp-calling＋rocqwash-net-ops 两全文＋capability_index mode=summary＋exp_list 全索引 26 卡（症状串 tag=noise 检索 count=0 查无如实登记）＋已读 WAVE-ORDER-OBS-001.md 全文。全席零 CPU：零编译·零提取·零认证；唯一本机动作＝读文件/逐字解析/md5/gh api 只读（curl 匿名 GET·CLI-face 登记）。依附 PRM 零自设评判。

## 一、任务①解析 #76 红炉落盘日志（gate 分步时长/编译读数）

日志源：`D:/ComplexAnalysis/attn/_furnace49742630566/`（run 49742630566·run_number 76·head e508a6e·failure·wall 148.0min=10:50:34Z→13:18:35Z）。解析＝python -I 逐字时间戳（`^20..-..-..T..Z` 首末行差）＋jobs API 交叉核对（一致）。

**#76 红因链（观侧只录不诊）**：gate1 PASS（.v=1400·毒=0）→ gate4 **YELLOW**（review-only·artifact 收集·非红）→ gate6 GREEN（files=1400）→ build `CACHE-BUILD-SUMMARY compiled=3 skipped=1397 fail=0`（写回 1400 .vo）→ gate7 **GREEN**（1400/1400·全行 rc=0·magic=0/0·missing=0）→ **gate5 红**：`[gate5] FATAL: …ClassicalDekindReals.vo 未在 SELF-HIT 校准位` → `GATE5-VERDICT: CONTROL-ABSENT exit 2` → `GATE5-NOSCANNABLE`（13:15:36.904Z·步长 0.2s）→ step14 coqchk skipped → gate2 `GATE-BANNER-ABSENT`（连带红·13:16:40Z）。观侧疑点如实登记：fetch 步 `source fetched via tarball chain at e508a6e…`（与 run head 一致），而 step11 tree-stats `head_note: 4d51176|2026-12-16 10:31:53 +0800` 与 run head 不一致——转红因席复核，本席不诊断。

**#76 分步时长（秒·jobs API 分步边界）**：

| 步 | 时长 | 步 | 时长 |
|---|---|---|---|
| 1 Set up job | 4 | 10 gate7 提取执行 | **6274.0（104.6min·主导）** |
| 2 ref 静默闸 | 22.8 | 11 tree-stats 生成 | 3 |
| 3 fetch 源树 | 42.3 | 12 upload tree-stats | 4.7 |
| 4 gate1 毒卫 | 22.6 | 13 gate5 检疫 | **0.2（红点）** |
| 5 gate4 注卫 | 38.4 | 14 coqchk | skipped |
| 6 gate6 普查 | 19.2 | 15 harvest manifest | 19.3 |
| 7 seed trust cache | 281 | 16 upload vo cache | 44.2 |
| 8 build Live tree | 1547.2（25.8min） | 17 gate2 公理哨 | 0.04（红点） |
| 9 harvest 编译品 | 519.9 | 18 upload coqchk logs | 8.0 |

## 二、任务①续＋②历史 main 炉清单与噪声地板

数据面：runs API 全 77 炉（`workflows/434167760/runs?per_page=100`·匿名 GET 全数返回）；#77 timing `run_duration_ms=19836000`＝330.6min；logs API 匿名 **403「Must have admin rights」**＝他波逐行日志不可达（fail-loud 登记，非推测）。本地实料三炉：#65＝`_furnace4_logs/gate7logs/`（sha 72d9c38）、#67＝`_furnace7_logs/g7logs/`（sha 38b90d2）、#76。jobs API 四炉：#68/#69/#73/#77。

**波间映射表（全烧代·现行 19 步炉形）**：

| 炉# | run id | head | 终态 | 墙钟min | .v | gate7 面 | 红出口 | gate7步s | build步s | coqchk步s |
|---|---|---|---|---|---|---|---|---|---|---|
| 65 | 48764743587 | 72d9c38 | failure | 166.2 | 1376 | 1376 行·**RED 8 回归** | gate7 | 7091.0 | 1737.7 | — |
| 66 | 48805461437 | 173bbcc | failure | 176.2 | —（403） | —（403） | 未观测 | — | — | — |
| 67 | 48863484557 | 38b90d2 | failure | 289.9 | 1376 | 1376 行 GREEN | gate2 BANNER-ABSENT | 6470.4 | 2273.0 | 6754.7 |
| 68 | 48909423361 | 88c7837 | success | 268.6 | —（403） | —（403） | — | 6950 | 1626 | 6505 |
| 69 | 48961190884 | 814349d | success | 285.0 | —（403） | —（403） | — | 6232 | 1751 | 7957 |
| 73 | 49064485420 | 0914145 | success | 332.9 | —（403） | —（403） | — | 6325 | 3781 | 8667 |
| 76 | 49742630566 | e508a6e | failure | 148.0 | 1400 | 1400 行 GREEN | gate5 CONTROL-ABSENT | 6274.0 | 1547.2 | skipped |
| 77 | 49815017981 | 4297fe2 | **success** | **330.6** | —（403） | —（403） | — | 8469 | 1557 | 8188 |

**#77 终态读数（对答案面·本席只呈事实）**：completed **success**·head 4297fe2·14:04:55Z→19:35:31Z·烧 330.6min（官方 timing 19,836,000ms）；分步全绿 19 步（gate5 88s·coqchk 8188s·gate7 8469s＝全样本最长 gate7 步）。cand-002 预测之「success」半边与终态相符；gate5 SELF-HIT PASS/gate7 5/0 两读数因 logs 403 本席未直证（jobs API 全步 success 为旁证）——判 keep/discard 属波主，零自设评判。

**噪声地板计算（出自真实历史数据）**：
- 可重复计数面（gate7 读数/编译件数）：同树代内（#65,#67＝1376/1376）离散 **0.0%**；跨代裸 CV（1376,1376,1400）＝1.0%——24 件系 #76 落五新模块真增长＝信号非噪声。gate7 步内离散＝0（#76 全行 rc=0 magic=0/0 missing=0）。
- 墙钟波间极差比均值（completed·wall≥100min·现行炉形 n=8）：range 184.9min／mean 249.7min＝**74.1%**（CV 30.1%）。
- **噪声地板 pct＝0.0＋74.1＝74.1%**。
- 子地板（如实并列）：success-only（n=4：268.6/285.0/330.6/332.9）r/m＝**21.1%**；gate7 步 r/m 32.8%（CV 11.7%·n=7）；build 步 r/m 109.6%（CV 39.6%·#73 冷缓存离群 3781s·n=7）；全史 25 波（runs 4–77）包络 r/m 141.1%——含工作流演进漂移·非纯噪声·仅作上包络。
- 删失与排除如实：cancelled≥100min 五波（#50 337.1/#45 266.8/#43 111.3/#23 292.1/#11 444.1）右删失不入地板；<100min 早亡 47 炉属 supersede/快败族另族排除。

## 三、判定行

**判定：噪声地板＝74.1%（现行炉形 8 全烧波墙钟极差比均值 74.1%＋可重复计数面代内离散 0.0%）；离散主源＝红绿出口差（failure 148–290min vs success 269–333min）；RSI 墙钟预测可用子地板：success-only 21.1%·gate7 步 32.8%。**

## 四、verified / notCovered / findings / conclusion

- **verified**（本席实跑）：首动作 listdir 逐字跑；#76 十七件落盘日志逐字解析＋md5 台账（noise.json 新 md5=690ac5e5a3a884677d8235dd30a5e675）；API 匿名只读 GET 共 18 次（runs 全清单/单 run/jobs×6/timing＋logs×5 全 403 拒答＝权限面如实登记）；#65/#67 本地存档日志逐字解析；exp_list tag=noise count=0。
- **notCovered**：他波 gate7/gate5 逐行读数（logs API 403 匿名不可达——需认证面或落盘件才能补）；#66 红出口；#77 逐行 gate5 SELF-HIT/gate7 5/0 直证；K=8 并发档（医生席面）；tree_audit（零编译树面无新增·不适用）。
- **findings**：①地板主项在墙钟不在计数面——计数面（.v 数/gate7 行数）代内零离散，是稳定锚；②红绿出口差是墙钟离散主源：failure 波死在 gate2/5/7 处则墙钟被截，success 波必付 coqchk 6505–8667s＋gate7 6232–8469s；③gate7 步 6232→8469s（+36%）随树增长呈漂移趋势，n=7 不足以分漂移/噪声；④#76 tree-stats head_note 4d51176 与 run head e508a6e 不一致（fetch 却精确落 e508a6e）＝红因席复核线索；⑤#73 build 3781s 离群（6 波均值 ~1700s）＝缓存代际噪声样本。
- **conclusion**：噪声地板 74.1% 已定案入 noise.json（observation 面·带 furnace run id）；RSI 建议书取用时按条件分层：预测 success 炉用 21.1% 子地板，未定出口炉用 74.1% 全地板；建议下一波以认证面补他波逐行读数（需认证上下文，本波零 CPU 不可达）。

## 【不适用登记】（rocqwash-mcp-calling §三·②律）

- **tree_audit**：本波零编译·零树面新增——不适用，理由如上。
- **prm_pack／prm_score／prm_route／prm_ledger**：本席＝纯观测席，零自设评判（波令「依附 PRM」），无 blind-judge pack 可铸、无 calibration rows 可评、无 judge triple 可路由、无校准轮可记账——四面对本席职责不适用（bank1 判例同形：检索-观测无评分对象）；PRM 反馈按八字段契约落 `findings/prm-feedback/doc-obs-历史噪声.json`（反馈环落盘件·非 ledger append）。
- **net_diag/net_probe**：全程网络面零红（api.github.com 匿名 GET 全通·logs 403 属权限非网络红）——不适用。
- **【CLI-face 登记】**：gh 不在 PATH（`gh: command not found`）→ gh api 只读改 curl 匿名 GET 承载（runs/jobs/timing 三面·共 9+4 次只读·零写零认证）；本地解析＝python -I 纯文本解析＋md5sum；无编译无提取。
