# verified/score README · score 叶族卷（波 coq-p1bc-20261215 · P1b W1 · 2026-12-15）

- 上游判据正本：`attn/跨线资产/分析与工单/SHARED-coq-p1bc-20261215.md`（§0 P1b score 叶族 T-S1..T-S4 全文）＋排程卷 P1b 章（`attn/work/coq-meta-schedule-20261215/schedule/wave-schedule.md` §3.3）＋s09 工单模板（`findings/s09-templates.md` §4.10 score-leaf 票面）＋用户常令卷十二条（`attn/跨线资产/用户常令卷-20261214.md`）。
- 分支：`feat/coq-p1bc`（自活 tip 73ce12f·2026-12-15 13:26 +0800·与 backoff/route/main 件零交）。9.3 宪：本地编译腿一律显式二进制 `D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe`（coqchk 同根）；裸 coqc 禁用；push 后 CI 双证（推岸腿归落席）。
- 本卷为 score 叶族四件之一（模型＋定理＋差分桥＋README·本席单写者·写前 `ls` 实勘 create-only 成立）。

## 1. Position

本叶把 `tools/prm_score.py` 分母段＋零容忍段镜像为 Rocq 定理面：四值 verdict 枚举、逐行布尔谓词、分母 record（metrics）、per-label 映射、零容忍谓词、null 诚实双率面。构造性红线全量硬约束：零公理 · 零 Admitted · 零 Abort · 零 Unset Checking；一切具名构造 Set 承载；Definition/Fixpoint 一律透明（零 Opaque）；命题面 Prop 仅作证明桥；每定理 Print Assumptions 注记 Closed；.v 全英文。

### 1.1 源锚（一手复钉·GAP-[SCHED]-T1 清偿）

施工席第零步③逐行实读 `tools/prm_score.py`，s09 票面转引锚 :327/:377 已一手复钉同值，并新钉全分母段锚：

| Anchor | Source line | Mirrored unit (score_model.v) |
|---|---|---|
| decided predicate | `tools/prm_score.py:327` `decided = verdict not in (REFUSAL, SEAT_FAILED)` | `row_decided` |
| agree predicate | `tools/prm_score.py:337-341` | `row_agree` |
| false_green | `tools/prm_score.py:342` | `row_false_green` |
| false_cut | `tools/prm_score.py:343` | `row_false_cut` |
| build_score / _score_from_records | `tools/prm_score.py:351` / `:357` | `metrics`（record `score_counts`） |
| counter block | `tools/prm_score.py:362-375` | `cnt_*` 七字段 |
| agreement null face | `tools/prm_score.py:376` | `agreement_rate`（零分母 → None） |
| refusal_rate null face | `tools/prm_score.py:377` | `refusal_rate`（零分母 → None） |
| label_true / label_false | `tools/prm_score.py:387-388` | `per_label_true` / `per_label_false` |
| per_label map | `tools/prm_score.py:390-395` | 同上两 record |
| zero_tolerance_ok | `tools/prm_score.py:401` `counts["false_green"] == 0` | `zero_tolerance_ok`（Nat.eqb，Set 面） |
| constants | `tools/prm_score.py:182-189`（REFUSAL="INSUFFICIENT"·SEAT_FAILED="SEAT-FAILED"·LABEL_KEYS） | `Inductive verdict` 四构造子 |

## 2. 四证电池读数（Four-cert battery readings，本席一手 2026-12-15 13:26-13:42）

| Cert | Name | Mechanical criterion | First-hand reading |
|---|---|---|---|
| 证1 | compile-clean | 显式 9.3 二进制 rc=0＋版本解析 9.3.0＋.vo 魔数 `436f7121000160bc` | `The Rocq Prover, version 9.3.0`；MODEL_RC=0·THM_RC=0·BRIDGE_RC=0；三 .vo 逐件 436f7121000160bc（11312/11204/6300 B 非 stub） |
| 证2 | assumptions | 每定理 Print Assumptions `Closed under the global context`＋五禁词 grep 零命中＋零非 ASCII | 19/19 Closed（定理面 7＋证书面 12）；五禁词 grep rc=1（零命中）；`grep -nP "[^\x00-\x7F]" *.v` rc=1（零命中） |
| 证3 | coqchk | 同根 9.3 coqchk 全模块 rc=0 | `COQCHK_RC=0`（score_model＋score_theorems＋score_bridge） |
| 证4 | differential | Python 面（MCP prm_score 判读面）× Coq vm_compute 证书逐值相等 | 四冻结向量 rc0×4；逐值咬合（§4 表） |

注：证 0（代际钉）以版本闸＋魔数闸前置承载于证1（排程卷 §11 C-5 双形登记同形）；push 后 CI 双证归落席。

## 3. 定理清单（Theorem list）

| Theorem | Statement (shape) | Proof shape | GRADE | PA |
|---|---|---|---|---|
| T-S1 `T_S1_denominator_conservation` | `decided + refused + seat_failed = cnt_rows (metrics rows)` | structural induction over rows · 4-verdict case split · IH consumption | T | Closed |
| T-S2 `T_S2_zero_tolerance_implication` | `Nat.ltb 0 (cnt_false_green c) = true -> zero_tolerance_ok c = false` | unfold → eqb_neq iff → 双支 case elimination（0 支矛盾 · S 支构造子互斥） | T | Closed |
| T-S3 `T_S3_per_label_sum` | `per_label_true + per_label_false = metrics`（decided 与 rows 双合取） | induction-carried label-split lemmas ×2 | T | Closed |
| T-S4 `T_S4_null_honesty` | `decided = 0 -> agreement_rate = None` ∧ `rows = 0 -> refusal_rate = None` | 双分母各自 case elimination·S 支构造子矛盾 | T | Closed |
| 辅 `row_partition_unit` | 每行 decided+refused+seat_failed 指示和 = 1 | 4 支定义性收口（判别语义·不可化类 2） | C | Closed |
| 辅 `count_rows_pred_label_split` / `length_label_split` | 通用 label 分拆可加性 | structural induction | T | Closed |
| 证书 `bridge_sb1..sb4` ×12 | 冻结向量计算见证 | vm_compute + reflexivity | C | Closed |

KPI 申报：T 级定理 4（T-S1..T-S3=分拆求和族＋T-S4=null 诚实）·辅 T 2·C 级 13（辅助判别 1＋向量证书 12）——C/M/T 比例如实申报，T 级计数＝4，无拔高。实质律自检：定理面证明体均为多步推导链（induction/destruct/discriminate/iff 链），单发 exact/reflexivity 空壳仅存在于 C 级证书面（vm_compute 见证·如实标注非 KPI）。

## 4. 差分桥（Differential bridge，MCP 判读面消费）

四冻结向量经 `mcp__rocqwash__prm_score`（schema rocqwash-prm-score/1·rubric R-PRM-1.0）实弹判读，Python 面读数与 Coq `vm_compute` 证书逐值咬合：

| Vector | Rows (verdict/label) | Python counts (rows/decided/insufficient/seat_failed/agree/fg/fc) | Python summary | Coq certificate |
|---|---|---|---|---|
| SB-1 | MATCH/T · MISMATCH/F · INSUFFICIENT/T · SEAT-FAILED/T | 4/2/1/1/2/0/0 · label_true 3＋label_false 1 | zero_tolerance_ok=true·agreement 1.0·refusal_rate 0.25 | `bridge_sb1_counts`＝mk 4 2 1 1 2 0 0 · `bridge_sb1_per_label`＝3+1 行 · `bridge_sb1_zero_tolerance_ok`=true · `bridge_sb1_rates`=Some(2/2)∧Some(1/4) |
| SB-2 | MATCH/F · MISMATCH/T | 2/2/0/0/0/1/1 | zero_tolerance_ok=false·agreement 0.0·refusal_rate 0.0 | `bridge_sb2_counts` · `bridge_sb2_zero_tolerance_trips`=false · `bridge_sb2_rates`＝Some(0/2)∧Some(0/2) |
| SB-3 | （空批） | 全零 | agreement=null·refusal_rate=null·zero_tolerance_ok=true | `bridge_sb3_counts`＝全零 · `bridge_sb3_empty_batch_null`＝None∧None · `bridge_sb3_zero_tolerance_ok`=true |
| SB-4 | INSUFFICIENT/T | 1/0/1/0/0/0/0 | agreement=null·refusal_rate=1.0 | `bridge_sb4_counts` · `bridge_sb4_split_denominators`＝None∧Some(1/1) |

率值映射注记：Python 返回六位舍入浮点（1.0/0.25/0.0/1.0）或 null；Coq 面钉同分子同分母精确有理（Qmake agree decided·Qmake refused rows）与 null 面——舍入面为声明的模型边界（score_model.v 卷头），差分在 (分子,分母,null) 三元组层全等。

## 5. 边界注记（Boundary notes，如实披露）

1. **SPEC-NOT-CODE**：`refusal_rate` 保持现役单分母语义（总行数·prm_score.py:377 转正形）。rubric R-PRM-1.4r1 §L 双记录目标律（:116-123）未入模型——面修复前禁做分母语义定理（s09 §4.10 红线·t12 F2），本叶无一 `denominator-semantics` 定理冒充现役面已改。
2. **舍入面界外**：Python round(,6) 浮点面未镜像（模型携带精确有理）——声明分歧非静默。
3. **记录列界外**：grade/route/run_id 列不在分母面（per_route 通道分拆、GRADE 台账不属本叶票面）。
4. **前奏缺席**：sh-prelude D0（json 值模型＋Q 阈值面）未在盘，本叶自包含铸造（仅依赖 9.3 stdlib QArith/List/Arith）——零前奏消费，G2 前置件闸缺席如实登记，未消费任何 _prelude 件。
5. **skip 形登记**：无 skip。提取梯（4b）与 CI 腿不在本席票面（归落席/后波）——如实 notApplicable，非跳过。

## 6. 复验命令（Re-verification commands）

```
COQC=D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe
COQCHK=D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqchk.exe
cd D:/ComplexAnalysis/rocqwash
"$COQC" -Q verified/score "" verified/score/score_model.v       # rc0
"$COQC" -Q verified/score "" verified/score/score_theorems.v    # rc0 + 7x Closed
"$COQC" -Q verified/score "" verified/score/score_bridge.v      # rc0 + 12x Closed
"$COQCHK" -silent -Q verified/score "" score_model score_theorems score_bridge  # rc0
```

## 7. PRM 反馈九字段行（nine-field PRM feedback row）

```
call_point: P1b score leaf differential-bridge vector pinning (mcp__rocqwash__prm_score x4, verified/score/score_bridge.v frozen vectors SB-1..SB-4)
rubric_ver: R-PRM-1.0 (schema rocqwash-prm-score/1; wave rubric line R-PRM-1.4r1, section-L target face declared out of scope)
kind: positive
what: four frozen vectors scored live through the MCP judgement face; all four rc 0 with counts/per_label/summary byte-faithful; null denominators returned honest nulls and the zero-tolerance trip returned summary.zero_tolerance_ok=false at rc 0 per rubric (bad result is data, never an error)
evidence: temp rows files rows_sb1..4.json (run dir C:/Users/Live/AppData/Local/Temp/score_bridge.lmbT); payloads pinned verbatim in verified/score/score_bridge.v bridge_sb1_counts..bridge_sb4_split_denominators (12 C-grade certificates, all PA Closed)
suggestion: keep the null-honesty and rc0-zero-tolerance behaviour exactly as is when the section-L dual-record face lands; the score leaf pins today's face and will need a deliberate re-pin on that change
seat: build-score
actor: coq-p1bc
batch: 20261215
```

同轮 exp_append 台账行已落（sticky loop 用→记账·tool=prm_score·actor=coq-p1bc·batch=20261215）。

## 8. 【不适用登记】

1. **skill_query 面逐字取卡不适用**：`mcp__rocqwash__skill_query` 实弹 query 一发返回 `MANIFEST-MISSING`（cw-tail-supply 源文件在其 home 树缺位），list 读数 13/13 manifest 可解析（171 节）但全部 source 文件在其 home 树报 not found；而主树 `D:/ComplexAnalysis/rocqwash/docs/skill-sources/*/SKILL.md` 实际在盘——该面 home 树与主树漂移，逐字取卡不可达。替代形＝第零步②道卡库双勘照走（mu-gap 族＋red-line-law-path-a＋toyr-transplant-doctrine 命中精读，P2 Skill 注册表层执行）·「活读数治理」按带日期勘误登记，不静默。
2. **PRM 五点链其余四件（pack/盲预注册/GT 回填/route/ledger）不适用**：本席为施工席非判读席，实弹仅消费 prm_score 判读面；九字段行已落（§7），链全跑归组包/收口席。
3. **推岸→PR→CI 不适用**：本席 typed=GroupResult 仅承担叶族铸造＋本地电池；PR-3 推岸链归 p1b-land-seat（SHARED §1）。

——score 叶族卷铸毕 2026-12-15 13:42 +0800·build-score 席·四证全绿·LF——
