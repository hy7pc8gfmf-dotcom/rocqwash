# distill-obs001 · 观测模式首圈蒸馏（SETCI-RSI-OBS-001 · 2026-12-17）

> 蒸馏纪律（bank/README.md）：只收**改变后续决策的事实**；每条链 exp 卡号与 ledger 行号；卫生动作不入 bank。本篇＝观测映射模式首圈：**映射律／对答案律／候选降级律**三条正形律＋doctor 预检增量＋欠账转达。

## 〇、本轮 keep/discard 矩阵

| 候选 | tier | 判 | 链 |
|---|---|---|---|
| cand-002-gate5-selfhit-77 | primary-refine | **keep 方向**（对答案 4/4＝3 逐字＋1 语义变体·label=true·PRM 五点链 admitted id=PRM-SETCI-RSI-OBS-001-SETCI-RSI-OBS-00-80afa87b）·终裁权波主 | ledger.jsonl:1（verdict=pending 待波主回填）·findings/prereg-obs001.json·data/score-obs001.json·data/route-obs001.json |
| cand-003-cache-skip-78 | seed-explore | **pending**（合格炉未现·expires 2026-12-24 scored-or-expired） | data/obs-map-001.json:84-87·candidates/cand-003-cache-skip-78.json |
| cand-001-s1-parallel-3 | primary-refine | **deferred**（需真编译·观测波零 CPU 不可供·留痕不硬跑） | data/obs-map-001.json:89-97·candidates/cand-001-s1-parallel-3.json:14 |

## 一、映射律（观测波零 CPU 的正形）

1. **观测波不占 CPU＝把兄弟会话炉子当测试台**。映射对象由波令点名（#77 终态读数＋#76 红炉落盘日志＋历史 main 炉清单·WAVE-ORDER-OBS-001.md:5），候选以**预测型**挂上已存在（或在飞的）炉「对答案」；本波自己不烧炉、不 shadow、不 rerun——cand-002 的实测环（预测→#77 终态→4/4 命中）即本律首圈实证。
2. **模式选择先问「谁出 CPU」**：shadow 方案撤回判例——影子执行仍烧第二份 CPU，与兄弟会话成双 CPU 消费者，违零 CPU 最高律；用户令 20261217 改观测映射模式（WAVE-ORDER-OBS-001.md:8 谱系行）。〔链：EXP-20261216-0082〕
3. **后续决策改变**：凡波面涉模式选择，先盘点谁出 CPU；需真执行的候选一律走律三降级，不硬跑、不造影子替身。

## 二、对答案律（预测型候选判定纪律）

1. **签名引日志词表字面**：候选 `observable` 必须引既有炉日志的实际词形，或预登记字面→语义变体表；禁凭记忆铸字面。首圈实证：cand-002 字面 `CONTROL-SELF-HIT-PASS` 逐字 0 命中，靠语义三行（`SELF-HIT PASS`／`GATE5-VERDICT: CLEAN exit 0`／`control SELF-HIT pass`·watch-obs-77.md:36 L4575/L5005/L5006）兜住＝语义变体命中——侥幸成分在，下轮候选一律按词表字面铸（GAP-[OBS001]-3）。〔链：EXP-20261216-0081〕
2. **三态分记不合并**：逐字命中／语义变体命中／零命中逐项分记（watch-obs-77.md:33-40 表形＝模板）；合计行必须写明「N 逐字＋M 语义变体」。
3. **keep/discard 权依附 PRM**：对答案席只呈命中表零自设评判（watch-obs-77.md:40）；判定走 CP 链 pack→prereg（pack-only 盲）→score（zero_tolerance）→route（冻结表）→ledger admitted＋--state 自证（findings/_oj-obs001.md §三）；**discard 同样计胜**（环真转了·WAVE-ORDER-OBS-001.md:7）。
4. **盲性纪律**：prereg 时点绑定「判定席 label 裁定前」而非实测件 mtime（E8 律·errors/registry.json:62-68 澄清块）；pack md5 绑定核＝prereg↔回读↔引用席重测三方一致（首圈三方同值 14305479da94d0eaf950c79272d795a6）。

## 三、候选降级律（如实降级留痕）

1. **需真编译/真执行候选在观测波如实降级 deferred 留痕**（cand-001·obs-map-001.json:89-97）：不硬跑、不降标验证、不造替身数据；复访条件写进卡 note（低热窗／搭兄弟会话参数决策便车）。
2. **预测型候选 scored-or-expired**：expires 前无合格炉即如实 expired，过期同计胜（cand-003 note＋obs-map-001.json:87）。
3. **基线随观测序列滚动**：固定基线数字随树代漂移——skip 基线 #76=1397→#77=1395（我方 5 件真编落岸·watch-obs-77.md:72 L3068）；触发判读以触发时刻最近炉为基，禁用过期固定数（advisory-obs001.md §3.3）。

## 四、doctor 预检增量（下一波取用）

1. **噪声分层取用**：预测 success 炉用 success-only 子地板 **21.1%**；未定出口炉用全地板 **74.1%**；gate7 步 **32.8%**；build 步 109.6%（#73 冷缓存离群）仅作上限。（noise.json:341-344＋noise_floor_definition 行·判定行 findings/doc-obs.md:53）
2. **噪声新鲜律**：noise >7 天陈旧不可支撑 timeout 提高；noise.json doctor 独占写。（contract.json:58）
3. **转办面**：#77 gate7 两旧件 `rc=-9`＋`driver TIMEOUT 1800s`（LW3FamScale/LW3JointFill）＝#77 新现样本（对照 #76 全行 rc=0），E5 timeout-audit 类素材（errors/registry.json:40-43）——红因席/医生席处置；建议下轮铸 cand-004 对答案形跟踪（advisory-obs001.md §4.1）。
4. **解析锚**：gate5/gate1 中文判定行以 GBK 乱码字节入 CI 日志——解析一律锚 ASCII 判定行（GATE5-GREEN/GATE5-VERDICT/COQCHK_*·GAP-[OBS001]-6）。

## 五、新错误类与欠账转达

- **E9 unguarded-read-of-live-written-file** 已入 registry（OBS001 gate 撞 sentinel 写窗·2026-12-17 fixed·errors/registry.json:70-77）——bank 不另立卡，链登记即可。
- 欠账（登记非修复·各归其主）：①noise.json:339 归因面修正（doctor 面·GAP-[OBS001]-2）②census-tools.json 缺 prm_*.py 行（rocqwash 仓面·GAP-[OBS001]-1）③wf 脚本 rows 铸造责任明书（GAP-[OBS001]-4）④ledger.jsonl:1 九字段回填＋cand-002 终裁（波主·素材 advisory-obs001.md §1.3/§4.5）。

## 链登记（exp 卡 × ledger 行）

- EXP-20261216-0073（watch-obs·终态四读数与对答案表）
- EXP-20261216-0076（pack1·组包＋census 勘票）
- EXP-20261216-0081（oj·观测首圈工法全链＋词表字面教训）
- EXP-20261216-0082（oj·shadow 撤回判例＋模式选择先问谁出 CPU）
- EXP-20261216-0084（apply1·本席波级行·batch=SETCI-RSI-OBS-001·actor=apply1——建议书/蒸馏落地行）
- ledger.jsonl:1（furnace-49815017981·cand-002·verdict=pending 待回填）

—— distill-obs001 落盘 2026-12-17·apply1 席蒸馏·链全登记 ——
