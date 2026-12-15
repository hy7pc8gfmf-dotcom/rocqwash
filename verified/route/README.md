# verified/route README · route 表叶族卷（波 coq-p1a-route-20261215 · P1a · 2026-12-15）

- 上游判据正本：`attn/跨线资产/分析与工单/SHARED-coq-p1a-route-20261215.md`（全文）＋排程卷 P1a 章（`work/coq-meta-schedule-20261215/schedule/wave-schedule.md` §3.2）＋常令卷十二条（`attn/跨线资产/用户常令卷-20261214.md`）。
- 分支：`feat/coq-p1a-route`（自活 tip eff8080，与 backoff 件零交）。9.3 宪：本地编译腿一律显式二进制 `D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe`（coqchk 同根）；裸 coqc 禁用；push 后 CI 双证。
- 本卷为叶族公共说明面（leaf-readme 席单写者）：四证电池定义 · 定理清单 · 差分锚 · F-1 关系 · 复验命令行。席级过程记录（第零步取证 · PRM 行 · 登记）在本波 findings 卷 `work/coq-p1a-route-20261215/findings/leaf-readme-20261215.md`。

## 1. 定位（Position）

本叶族把 PRM 路由冻结表面（`tools/prm_route.py`：verdict × grade × confidence 三元组 27 格到 route 四值）镜像为 Rocq 定理面。四枚举为 Inductive Set（`route_prelude.v` 已落），27 格决策表、单调律、仲裁族由同波四席并行铸造（票面见 §3.2）。构造性红线全量硬约束：零公理 · 零 Admitted · 零 Abort · 零 Unset Checking（语义四禁）；一切具名构造 Set 承载；Definition/Fixpoint 一律 Defined 透明；命题面 Prop 仅作证明桥；每定理 Print Assumptions 注记必须 Closed。

## 2. 四证电池定义（Four-cert battery）

判据正本 §2 验收＝本地 9.3 显式编译 rc0 ＋ PA 全 Closed ＋ coqchk ＋ 差分 27/27（CI 绿为推岸后第五证，归落席）。电池逐证机械判据与本席 2026-12-15 一手复验读数：

| Cert | Name | Mechanical criterion | First-hand reading (2026-12-15 10:11-10:12, leaf-readme seat) |
|---|---|---|---|
| 证1 | 编译净 compile-clean | 显式 9.3 二进制 rc=0 且零 Error/Anomaly；前置宪闸两件：版本解析 major.minor=9.3 ＋ .vo 魔数 `436f7121000160bc`（0x160BC=90300） | `version 9.3.0` GREEN；`COMPILE_RC=0`；error/anomaly grep 0 命中；magic 逐字节 GREEN；.vo 27456 B 非 stub |
| 证2 | 假设核 assumptions | 每定理 Print Assumptions 报 `Closed under the global context`；五禁词（Axiom/Admitted/Abort/Unset Checking/Parameter/Conjecture）grep 零命中 | 28/28 Closed；禁词 grep rc=1（零命中）；Qed/Defined 计数 28 守恒；零非 ASCII 字节 · 纯 LF |
| 证3 | 全检 coqchk | 同根 9.3 coqchk 对全部 .vo rc=0 | `Modules were successfully checked`，`COQCHK_RC=0` |
| 证4 | 桥差分 differential | Coq Compute 全 27 格输出 × Python 27 格实测，逐格相等（精确枚举/表值 · 零浮点） | Python 面：`--selftest` PASS rc0；route_of × GRID27 直调枚举 27/27 OK 零失配；分布 1/5/12/9 与 GRID27_DIST 咬合。Coq 面随 grid 叶落岸（§4） |

映射注记（排程卷 §11 C-5 双形登记）：排程审计腿名五证（证0 代际钉 · 证1 编译净 · 证2 PA · 证3 coqchk · 证4 桥差分）；本电池四证形中代际钉（版本闸＋魔数闸）作为证1 的宪闸前置件承载（BLOCK-93 三件套），无一项删除。红叶不落：任一证红即叶闸红停波发卷。

## 3. 定理清单（Theorem list）

状态时戳＝本卷时戳；同波席位并行铸造中，逐叶权威判定以叶闸电池行与 typed 回执为准，本卷为索引面非验收面。

### 3.1 已落（landed）：`route_prelude.v`（commit 6c4f03e · 28 定理 · PA 28 Closed）

| Group | Units | Proof shape | Grade |
|---|---|---|---|
| 四枚举 Set 面 | verdict / grade / confidence / route（3/3/3/4 构造子，零 Prop 字段）＋ verdict_eqb / grade_eqb / confidence_eqb / route_eqb | Inductive Set ＋ bool 判定等 | model face |
| 枚举反射 | 4 × *_eqb_refl | destruct ＋ reflexivity | C（定义性） |
| 冻结枚举表长度 | verdicts_length / grades_length / confidences_length / routes_length | reflexivity | C（定义性） |
| 枚举覆盖 | 4 × *_cover（member_eqb 全真） | destruct ＋ reflexivity | C（定义性） |
| 笛卡尔积记账 | map_length_gen / app_length_gen / cross_length | 单次结构归纳 | T-light |
| 27 格形状辅助 | grid27_length / grid27_complete / grid27_nodup | 定义性收口（内核计算 3×(3×3)=27；27 格成员证；~350 次布尔比较查重） | C（定义性） |
| scrutiny 严重度序 | scrutiny_rank 四钉（0/1/2/3）＋ scrutiny_le_refl / _total（orb 形）/ _escalate_top / _release_bottom | destruct ＋ reflexivity | C（定义性） |
| scrutiny 序代数 | scrutiny_le_antisym（16 格）/ scrutiny_le_trans（64 格） | 全格 destruct ＋ reflexivity/discriminate | 判别证书 |

合计：C 定义性 23 ＋ 判别证书 2 ＋ T-light 3 ＝ 28；零 T 级计入 KPI（排程 §6.1 铁律如实）；`Print Assumptions` 28 命令在文件尾（:303-330）。

### 3.2 票面在途（ticketed，排程 §3.2.2 定格 · 同波并行铸造中）

| Ticket | Theorems | Python anchor | SHARED §1 目标映射 |
|---|---|---|---|
| p1a-enum-prelude 扩展腿 | route_input（Judged \| SeatFailed）＋ decide 纯映射 ＋ 降档索引 ＋ dec_eq；Set 路径 A 骨架位 S1/S2 | SEAT-FAILED 行语义（docstring :25-27） | T1/T2 承载域 |
| p1a-grid-cert | decide_total（TG3 不计 KPI）＋ release_iff（27 格 discriminate 链）＋ grid27_length/nodup/complete/agrees/distribution（1/5/12/9 对 GRID27_DIST 咬合）；GRID27 字面向量进 .v 禁派生 | GRID27 :275-303 · GRID27_DIST :304 · route_of :313-328 | T1 route_total · T3 反放行 · T7 覆盖完备 |
| p1a-monotone | scrutinize_monotone 单定理：三降档轴 × 27 格＝81 向量字面证书 ＋ lia 收口 | 降档语义（docstring :71-78） | T4 单调 |
| p1a-arbitrate | arbitrate_none_iff/in/maximal/is_first_max/tie_earliest（list 归纳；tie＝单点序事实如实）＋ envelope_irrelevant（C 不计）＋ batch_single_core_agreement（限定形）＋ seat_failed_lift_ceiling（B2c 咬合）＋ release_summary_needs_all_judged；全量定义域＝route_input | arbitrate_routes :523-541 · B2c lift docstring :232-233 | T5 arbitrate · T6 envelope 无关 |

语句面正本＝各票 mint 块（排程卷 §4.2 索引：s02 §4.1-4.5，s09 §4.5-4.9 铸形）；本表为目标到票面的映射索引。

## 4. 差分锚（Differential anchor）

锚文件＝`tools/prm_route.py`（本席 2026-12-15 一手通读，行号一手）：

| Coq face | Python anchor（tools/prm_route.py） | line |
|---|---|---|
| verdict MATCH/MISMATCH/INSUFFICIENT | VERDICTS | :250 |
| grade G1/G2/G3 | GRADES | :251 |
| confidence HIGH/MED/LOW | CONFIDENCES | :252 |
| route Release/Spot_check/Full_audit/Escalate | ROUTE_ORDER | :257 |
| scrutiny_rank 0/1/2/3 | SCRUTINY_RANK | :258 |
| 27 格冻结期望表（字面） | GRID27 | :275-303 |
| 分布 release 1 / spot-check 5 / full-audit 12 / escalate 9 | GRID27_DIST | :304 |
| route_of 六支纯映射 | def route_of | :313-328 |
| 仲裁左折（严格大于保最早行） | def arbitrate_routes | :523-541 |
| SEAT-FAILED 升格 full-audit 严重度（B2c） | docstring | :232-233 |

桥契约（SHARED §0.4）：Coq Compute 全 27 格输出 × Python 27 格实测，逐格相等，精确枚举/表值，零浮点。GRID27 在 Python 侧本身即字面期望表而非函数派生（:267-270 自述同律：由被测函数算出的表断言不了任何事）；Coq 侧同律钉死：字面向量逐格进 .v，禁派生。叶闸三重消费带模式标注（排程 §3.2.2 p1a-leaf-gate）。

构造子拼写注记：Python id `spot-check`/`full-audit` 含连字符，非 Coq 构造子合法字符；Coq 侧拼 `Spot_check`/`Full_audit`（route_prelude.v 头 Benchmark 字段 :15-19 ＋ D0 findings §2 在案）。

本席一手 Python 面取证（2026-12-15 10:12）：

```
$ python -I tools/prm_route.py --selftest
prm_route selftest: PASS        (rc=0)
$ route_of 直调 27 格 × GRID27 对表
cell_count = 27; mismatches = 0  (27/27 OK)
computed_dist = {'release': 1, 'spot-check': 5, 'full-audit': 12, 'escalate': 9}
frozen_dist   = {'release': 1, 'spot-check': 5, 'full-audit': 12, 'escalate': 9}
```

Coq 面（27 格 Compute 块）随 p1a-grid-cert 叶落岸，本卷时戳尚未落（如实）；其落岸后由 §6 命令行复验逐格咬合。

## 5. F-1 关系（F-1 relationship）

F-1 本体在 P0 登记钉死（全账＝排程卷 §2 S0-1..S0-8）：`tools/_http_backoff.py` parse_retry_after（:69-84）现役码 `float()`（:79）后仅 `f < 0` 拒负（:82），docstring（:20）自称「float >= 0」被自身实现违反；T6 读法钉死默认形 (b) digits invariant（追认位开放）。本叶族与 F-1 的关系＝零接触，三条事实：

1. route 域无数值文法镜像面：被镜像表面＝三个有限枚举＋一张字面表＋一个纯映射；无 float()、无解析、无数值语义读法分叉面。
2. 差分桥逐格比精确枚举/表值，F-1 类「向量与桥双盲区」语义分叉在本域无承载面。
3. F-1 状态只以入场闸位进入 P1a：P1a-E2 上游闸＝P0 退出绿＋F-1 登记钉死完成（排程 §3.2.1），继承不重议。

读法钉纪律（P0-E1 泛化纪律 · 每叶起草前钉一行）：route 叶族读法钉＝route_prelude.v 头 Benchmark 字段（:15-19）一手锚＋§4 锚表；若后续镜像定义需作语义读法选择，钉行（所选读法＋Python 锚 file:line＋被弃读法与弃因）由铸造席 findings 先于落刀在卷。

## 6. 复验命令行（Re-verification commands）

全部命令本席 2026-12-15 10:11-10:12 一手实跑过；裸 coqc 禁用（PATH 9.1 已除名）。

```
# 宪闸前置：版本解析（≠9.3 即 RED 不符合审计）
"D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe" --version
#   expected: The Rocq Prover, version 9.3.0

# 证1 编译净（repo 根内 verified/route/ 下）
cd verified/route
"D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe" route_prelude.v > pa.log 2>&1
echo "COMPILE_RC=$?"                                # expected 0
grep -ciE "error|anomaly" pa.log                    # expected 0
head -c 8 route_prelude.vo | od -An -tx1            # expected 43 6f 71 21 00 01 60 bc

# 证2 假设核＋禁词
grep -c "Closed under the global context" pa.log    # expected 28
grep -nE "^[[:space:]]*(Axiom|Parameter|Conjecture)[[:space:]]|^[[:space:]]*Admitted|^[[:space:]]*Abort|^[[:space:]]*Unset" route_prelude.v
                                                    # expected zero hits (rc=1)

# 证3 全检
"D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqchk.exe" route_prelude.vo
                                                    # expected: Modules were successfully checked, rc=0

# 证4 桥差分 Python 面（repo 根）
cd ../.. ; python -I tools/prm_route.py --selftest  # expected: prm_route selftest: PASS
```

推岸后第五证＝CI 双证（`.github/workflows/coq-verify.yml` route 编译步），归 p1a-land-seat PR-2 三段序链。

## 7. 落岸记录（Landing record）

| item | value |
|---|---|
| branch | feat/coq-p1a-route（自活 tip eff8080，纯新增目录，零碰 main 线与 backoff 件） |
| landed | 6c4f03e：route_prelude.v（D0 sh-prelude 席·单 commit 纯新增 330 行） |
| 本卷 | verified/route/README.md（leaf-readme 席单写者 · 单 commit 纯新增） |
| rollback | 删本卷与对应 commit（纯新增 · append-only · 零 history rewrite） |
| CI | 双证候推（PR-2 链，p1a-land-seat 承载） |

route leaf README · leaf-readme seat · 2026-12-15 10:15 +0800 · LF
