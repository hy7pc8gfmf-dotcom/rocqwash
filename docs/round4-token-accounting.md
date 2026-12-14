# round4-token-accounting (20261212)

席＝token 实测席（measurement seat·round4 试点波前置账）·pack＝`docs/skillmcp-derivations/derivation-protocol-measurement.md`（§2 查询协议＋§3 度量协议·全卷 186 行实读）＋ `docs/route-table-v2.md`（28 行全读）＋ `docs/frozen-head-v2.md`（字节实测）＋ `tools/skill_query.py` 实跑。写域仅本件。零网络零 push·零 .v 编译/门闸面【不适用登记：本席未调用任何 .v 编译/门闸 face·skill_query 走 CLI `python -I` 非 MCP face（roster=78 未注册·判例卡 :56 注册 DEFERRED 一致）→ PRM 反馈行 0 行如实】。

## 1. BEFORE（全量装载面·本席首动作实测）

命令（逐字·任务书指定式）：

```
python -I -c 'import os,glob; t=sum(os.path.getsize(f) for f in glob.glob(r"C:/Users/Live/.zcode/skills/*/SKILL.md"));print("BEFORE bytes:",t,"~tokens@3B:",t//3)'
```

输出（逐字）：

```
BEFORE bytes: 425582 ~tokens@3B: 141860
```

**BEFORE＝425,582 B ≈ 141,860 tok**（@3 B/char 申明 CJK 率·tokenizer 未跑＝申明近似）。与度量协议 §3.1 P0 表 TOTAL=425,582 B 逐字节一致（两独立实测互证）；与 `skill_query list` 输出内 source_md5 互证（coq-toy-replacement `62921b32…`/cw-ci-sop `4af240ec…`＝§3.1 表同值；cw-heavy-piece-joint `2b83ccba…`＝§3.1 表同值）＝查询面所服 13 源与 BEFORE 所量 13 源同物。

## 2. AFTER 组件（本席逐项实跑实测）

| 组件 | 命令/来源 | 字节 |
|---|---|---|
| route-table-v2 | `python -I -c "import os; …getsize…"` | **1,706** |
| frozen-head-v2 | 同上 | **14,762** |
| skill_query `list` | `python -I tools/skill_query.py list` → 13/13 skills·175 sections·md5_match=true | **4,220** |
| query ①（symptom-search·正典案） | `python -I tools/skill_query.py query --skill cw-heavy-piece-joint --q 缺申报` → 2 hits（s04 L45-57＋s07 L120-125·逐字切片＋source_md5＋related 五件套齐·not_found=null） | **3,843** |
| query ②（section-fetch·route 表 :13 锚节） | `python -I tools/skill_query.py query --skill cw-heavy-piece-joint --q s03` → 1 hit（s03 L33-L44 逐字＋md5 咬合） | **4,465** |

字节计量法：各输出经 `tee >(wc -c >&2)` 管道实取（零落盘·写域守恒）；两 v2 件经 `os.path.getsize`。

## 3. 会计表（BEFORE / AFTER / 节省倍率 / ×16 席波）

| 口径 | BEFORE | AFTER | 节省倍率 | 降幅 |
|---|---|---|---|---|
| 每席（任务书公式：route-v2＋head-v2＋3 sample） | 425,582 B ≈ 141,860 tok | 1,706＋14,762＋(4,220＋3,843＋4,465)＝**28,996 B ≈ 9,665 tok** | **14.7×** | **−93.2%** |
| ×16 席波（机械乘数：每席 head＋list＋2 query＋route） | 16×425,582＝**6,809,312 B ≈ 2,269,770 tok** | 16×28,996＝**463,936 B ≈ 154,645 tok** | **14.7×** | −93.2% |
| ×16 席波（route 表共享变体·度量协议 §3.3「随席数零增长」先例） | 6,809,312 B ≈ 2,269,770 tok | 1,706＋16×27,290＝**438,346 B ≈ 146,115 tok** | **15.5×** | −93.6% |

对照度量协议 §3.3 v1 实测（路由表 6,005 B·batch 12,587 B·每席 −92.4%）：v2 路由表收窄至 1,706 B（top-symptom-per-skill 路由制），3 sample 合 12,528 B 与 v1 batch 12,587 B 同量级——v2 账与 v1 账方向一致、倍率略升（14.7× vs 13.2×）。

## 4. 诚实注记（未运行项·禁充当通过）

1. **tokenizer 未跑**：全表 token 数＝申明率换算（@3 B/char·≈1 tok/字 CJK 密集假设·DIV-2 双率先例承度量协议 §3.2），非 tokenizer 实测。
2. **frozen-head-v2 双率并陈**：盘面 14,762 B（`os.path.getsize` 实测）；判例卡 `mu-gap-verdict-20261210.md:56` 申明「6,995 chars ≤7,000 ≈1,999 tokens」——chars 口径与盘面相容（14,762 B ÷ 6,995 chars ≈ 2.11 B/char·CJK/ASCII 混排），token 换算随率假设而异（申明 ≈1,999 tok vs 全表统一 3 B 率 4,920 tok）·两值并陈禁择优。本表 AFTER 主行按全表统一 3 B 率（与 BEFORE 同率·同率可比）。
3. **3 sample 非全谱**：list＋symptom-search＋section-fetch 三形各一实跑；batch 形与 NOT_FOUND/零命中路径本席未跑（fail-loud 语义未实测）——payload 计量仅代表已跑三形。
4. **query ①② 为正典案单点**（缺申报×cw-heavy-piece-joint·route 表 :13 锚节 s03）；他 skill 路由未逐条实跑。
5. route-table-v2.md:3 自述「NOT registered yet (roster=78)」＝skill_query 尚非 MCP face·本席 CLI 实跑与之咬合；AFTER 账为查询面 payload 账，非 MCP 信封账（注册后信封开销另计）。

——token 实测席·2026-12-12·python -I 全程·零落盘零网络零 push