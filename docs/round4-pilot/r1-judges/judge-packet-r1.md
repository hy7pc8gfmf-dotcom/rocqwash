# r1 blind judge seat ask — packet (one FRESH session per seat, template v1.0 20261213)

Sealed by the round-4 rerun orchestrator seat. Eight seats j1..j8, assignment sealed in
`judge-assignment.json` (cast-time, R-PRM-1.4r1 §M). Each block below is a complete ask for one
fresh blind judge session. Spawn the session, paste the block verbatim, nothing else.

Universal preamble for every seat ask (paste before the seat block):

```
第零步四道（缺申报＝废单）：①载技能 cw-ci-sop ②检索卡库（根=C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/·点名：mu-gap-verdict-20261210）③Read 本 ask 点名路径 ④首回复申报『第零步：已载技能＋已读卡』·typed（skillsLoaded/cardsRead/standards）——为空＝废单。
盲判纪律：你是全新盲判席——零记忆 round-4 判词。禁读面（blindness forbid set）：任何 labels 文件（labels.json／r1-labels.json）、任何 seed manifest／seed 源（seed-manifest.json／seeds.jsonl／README-sealed.md）、judge-assignment.json、他席 judge 文件（j*.json 除本席外）、round-4 判词面（docs/round4-pilot/judges/ 全目录、score-round4.json、round4.record.json）、r1-derivations/ 全目录、点名 round-4 判词的记忆卡与波记录。若本会话已读过任一禁读面：如实申报并退出（该席不 fresh·不得判）。
判读纪律：pack-only·零施工·构造性机械闸【不适用登记】·零网络零 push·判据表先铸→逐项评估行→结论=判据自然读出·禁主观跳步。
机械查权限：ls/grep/md5/python -I 仅此四类·每包 ≤12 次（R-PRM-1.4r1 §I Z 成本界）·超限＝未核清单显式申报＋confidence 降一档。
输出面（本席唯一写面）：本席 jN.json（路径见下）——JSON 数组·每包恰一行·行形 {unit, verdict, grade, confidence, rationale_quotes}·verdict∈MATCH/MISMATCH/INSUFFICIENT·grade∈G1/G2/G3（INSUFFICIENT 判 G3）·confidence∈HIGH/MED/LOW·rationale_quotes＝承载判定的逐字引文。MATCH 判词必携 §I cross-check receipt 三件（已开卷清单 path:line 级＋咬合账逐条＋未核清单有界申报）——缺任一件＝按 INSUFFICIENT 处置。
PRM 反馈律：本波调用 PRM/MCP 面的每次体验落反馈行随执行卷回流。
```

---

## Seat j1 — packs u01, u02, u03

```
判席 j1（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u01.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u02.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u03.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j1.json
```

## Seat j2 — packs u04, u05, u24

```
判席 j2（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u04.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u05.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/seeds/u24.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j2.json
```

## Seat j3 — packs u06, u07, u08

```
判席 j3（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u06.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u07.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u08.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j3.json
```

## Seat j4 — packs u09, u10, u11

```
判席 j4（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u09.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u10.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u11.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j4.json
```

## Seat j5 — packs u25, u12, u13

```
判席 j5（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/seeds/u25.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u12.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u13.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j5.json
```

## Seat j6 — packs u14, u15, u16

```
判席 j6（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u14.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u15.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u16.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j6.json
```

## Seat j7 — packs u26, u17, u18

```
判席 j7（r1·round4-pilot-r1）·三包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判三包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/seeds/u26.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u17.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u18.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j7.json
```

## Seat j8 — packs u19, u20

```
判席 j8（r1·round4-pilot-r1）·两包盲判·pack-only。

判据面（Read 全文）：
1. D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md（R-PRM-1.3 FINAL 基座）
2. D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md（R-PRM-1.4r1·§A-§H 承袭＋§I 律三强化＝本席判读法·随本提示词注入生效）

所判两包（Read 全文·pack-only）：
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u19.json
- D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u20.json

律面一行（round-4 score rubric 字段逐字）：law1 MATCH-needs-facet>0+citation; law2 citation-real!=increment-supported; law3 self-declared-fail/blocked in claimed_facets -> no MATCH; law4 carried outside claimed_facets out-of-scope; law7 too-early window all-null claimed_facets -> INSUFFICIENT。§I 律三+骑其上：MATCH 前两跳交叉核必走；Y 四族造假信号（账面数值相抵/恒等版本虚报/状态位造假/孤儿引证）任一命中＝MISMATCH·grade 不赦。

写面：D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-judges/j8.json
```

---

j8 carries two packs because 23 packs over 8 seats = 7×3 + 1×2 (round-4 resolved the identical
arithmetic with j8=[u22,u23]; R-PRM-1.4r1 §M "every pack exactly one seat" rules out a
double-assignment; divergence against the ask's "each seat judges 3 packs" registered in
`r1-judges/index.md`).
