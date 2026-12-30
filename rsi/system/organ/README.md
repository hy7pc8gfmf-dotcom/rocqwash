# organ/ · repo-pulse 常驻器官（v0.1 · 2026-12-27）

**消费协议（四行·CHARTER 四律的消费面）**：

1. 读 `state/latest.txt` 得最新卷路径；
2. 卷头 `stamp.head` 与当下 `git rev-parse HEAD` 比对——不等＝废卷，重跑生成器（第一律）；
3. 只取事实与指针，禁从卷读判词（只呈不判律）；
4. 在飞/卷宗细节看卷内 `flights`/`artifacts` 登记册（标记源·自行校权重）。

**刷新**：`python -I D:/CI/RSI-SetCI/organ/repo_pulse.py`（零编译·本地直读·约 10s；`--repo/--live/--organ` 可换靶）。

**文件**：`CHARTER.md`（四律＋schema＋housing 裁定＋v0.2 追加块）· `repo_pulse.py`（生成器）· `flights.json`/`artifacts.json`（标记源登记册）· `state/`（不可变卷＋latest 指针·不入 MANIFEST）· `rx-signature-index.json`（RX 签名索引·v0.2）· `rx-usage-weights.json`（Rx 引用权重账·v0.2）· `constraints.json`＋`check_organ.py`（透明定理约束层 OC-01..07·v0.2）。

**proof-receipt**：`organ/proof-receipt-<tag>.json`（`check_organ.py` 逐条 OC 验证收据）＝data face（同 `state/`·不入 MANIFEST·craft face 才入册）。

**census 普查面（SETCI-RSI-ORGAN-001 P4/P5 · 2026-12-27）**：`census_build.py`（builder·正典 §3 合同 argv `--repo/--live/--out [--incremental]`·五面一炉五件落 `census/`·终行 `CENSUS-BUILT modules=%d edges=%d terms=%d secs=%.1f`＝机械凭据）· `census_query.py`（检索·正典 §4 合同 info/deps/rdeps/impact/search/family/vector/stats·每次调用首行 `CENSUS-HEAD <sha8> fresh=<true|false>`（stale 披露不阻查询）·`--selftest` exit 0 当且仅当 fail=0）· `census/`（census-meta/census-records/census-graph/census-inverted/census-vectors 五数据件·schema `repo-census/1` 加法演化·＝data face 不入 MANIFEST·同 `state/`）。生成器消费位：`repo_pulse.py` act 区 `census_facts`（meta/modules/fresh·缺库优雅降级）。source：`SHARED-BRIEF-CENSUS-20261227.md` · updated：2026-12-27。
