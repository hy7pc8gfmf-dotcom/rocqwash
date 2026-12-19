# advisory-obs002（apply1 建议书席·零推送·交用户裁决转达）· SETCI-RSI-OBS-002 · 2026-12-17

> **定位**：本建议书在判定席 admitted 前提下产出（工单门 `wf-setci-rsi-obs-002.dwf.ts:104` `oj.admitted===true` 已过·判定行见 `findings/_oj-obs002.md:3`：PRM 五点链 admitted id=PRM-SETCI-RSI-OBS-002-SETCI-RSI-OBS-00-699af338）。四节：§1 六件逐件 RECAST 处方（判例形·位点行号）／§2 正解/偏航/假绿审计结论／§3 与兄弟修法对照表／§4 若偏航时的 diff 级正解建议。**本席零推送零仓写零 mid-flight 干预**（条款 O·兄弟会话持修复锁 first-lock-wins）：一切修法仅以建议书形态供波主裁决是否转达兄弟；keep/终判/转达权全在波主（依附 PRM·零自设评判）。
>
> **证据面申明**：六件源字节＝mod-forensics 席 API 拉取件 `work/mod-forensics-002-api/`（main HEAD 6908b47 现行态）；本席逐件位点位点已**逐行重锚验**（`sed -n`/`grep -n` 直读拉取字节·见 §0），非转抄。行号一律指该拉取字节面。

## 判定行

**判定：六件 born-clean 违规正解处方全数给出（判例形＝PRB3 rs_weighted 三段全链·本席字节级重锚：病灶 AT5593717 case 承载＋7 exact tt ↔ 处方态 Id 头＋27 id_refl ↔ 成功态 run#81 0/0）；兄弟已落岸修法（8af5c2f＋6908b47）三红线清白（闸/baseline/order.txt 零触碰·零删件·roster 六件全在）＝无假绿，weighted 本体＝正解形炉证，但 cand-005 observable 未满足（splits/R1 未触·balanced 残 22）＝fixVerdict 维持 pending；balanced 现「改词项不换承载」偏航形态（8af5c2f 只 plumbing 词项·承载三族 case-Fixpoint 未换），§4 交 diff 级正解建议供波主裁决转达·禁直干预。**

---

## §0 第零步申报＋本席独立重锚验

- **第零步**：已载 rocqwash-mcp-calling＋rocqwash-net-ops 两全文（`mcp__rocqwash__skills_get`×2）＋`mcp__rocqwash__capability_index`（mode=summary·91 器行活名册）＋`mcp__rocqwash__exp_list`（全索引 26 卡·症状串〔born-clean 违规／magic 清零 RECAST／leaf_splits／vm_cast〕扫描＝查无对症卡·如实登记遵索引 hint 未 re-list）＋已读 WAVE-ORDER-OBS-002.md 全文。全程零编译·零提取·零认证。
- **盘面证据全读**：`findings/log-forensics-002.md`／`findings/mod-forensics-002.md`（含勘误块）／`findings/pin-audit-002.md`／`findings/_oj-obs002.md`／`findings/apply-obs001.md`（前波同席形态先例）／`data/advisory-obs001/advisory-obs001.md`／`bank/distill-obs001.md`＋`bank/README.md`（蒸馏纪律）／`candidates/cand-005-sibling-fix-shape.json`／`findings/prm-feedback/watch-sib.json`／`findings/prm-feedback/oj1-obs002.json`／`CHARTER.md`／`contract.json`（frozen_surface :12·gate_script_pins :27·no_gate_weakening :53）。
- **本席逐行重锚验**（`sed -n`/`grep -n`/`grep -c` 直读 `work/mod-forensics-002-api/` 拉取字节·CLI-face 登记）：
  - splits 四件语句行与 `exact tt` 计数逐行符：a L843/L846-847＋proof L844/L848（=2）·b L838/L841/L849＋L839/L843/L850（=3）·c L839/L842/L850＋L840/L844/L851（=3）·d L840/L844/L851/L868/L874/L877＋L841/L845/L852/L869/L875/L879（=6）——**14 语句＝`exact tt` 2/3/3/6＝gate7 magic 2/3/3/6 全精确**（与 mod-forensics §四·log-forensics §一 L1460-1463 互证）。
  - balanced 十条承载型语句行逐字符（L57/L64/L104/L125/L180/L254/L786/L900/L981/L1071）＋残 `exact tt` 唯一命中 **L789**＋`id_refl` 计数 **393**＋`exact tt` 计数 **1**（与 mod-forensics §四「393 处改 id_refl·残 1」互证）。
  - R1 块锚验符：头注 L31-32·BoolEq L35-36·ZeqS..QleS L38-42·prodS L47-48·桥词项 L186/L201/L212/L227·cert_T_1..7 L1922/1934/1946/1958/1970/1982/1994·R1_cert_clocks_T L2008-2015（proof L2016-2024）。
  - **判例病人两态字节级实证**（本席 md5sum/wc 直测）：病灶态 `cwb_rs_weighted_AT5593717.v`（194,379B·md5 `29825d171141d77909bfb11ce2300cb5`）L38-50 case 承载＋`exact tt` 恰 7（L58/L64/L72/L79/L344/L1583/L1764）＝7 magic；处方态＝现行 weighted（198,854B·md5 `c017f4a90c6d2497c6a61da482059505`）L35-36 `Inductive Id`＋L46-47 `rsTnatEqT := Id (Nat.eqb n m) true`·`exact tt`=0·`id_refl`=27。**命名勘正如实**：`cwb_rs_weighted_PRERECAST.v` 文件名有误导——其字节与现行 weighted **md5 相同**（实为处方态非病灶态）；病灶态以 `_AT5593717.v` 为准。
  - **兄弟正典供给边实测**（本席单发 GET·见 §四重测）：6908b47 patch＝7 文件各 +1/-0·行＝`Require Export cwb_rs_weighted.`（leaf_events_a..e＋leaf_wb_a/b）——Id 跨件供给正典形。
  - require 拓扑：splits_a L11 `Require Export leaf_pp113`·b L11-12（pp113＋a）·c L11-13·d L11-14（链式）·leaf_pp113 L11 `Require Export leaf_lnkit`——**链上无 Id**（splits_a 全文 Id 用法 grep=0）；R1 L25 仅 Stdlib requires·**零 kit 引入**。
- **兄弟炉现势单发核对**（本席 2026-12-17 只读·非轮询）：`command -v gh`＝缺位（exit 1·mod-forensics/pin-audit 判例同形）→ 等形 `curl` 匿名 GET ×2（12,310B＋5,405B 落 `work/apply1-obs002-api/`）：`branches/main` → **HEAD 仍 6908b474**＝红炉 head·兄弟下一 shot 未落岸；`poll_rounds.log` 尾读（本席 `tail`）round 10–14 全 **NONE**（至 2026-12-17T15:40:20Z·60 轮帽在途）＝watch-sib 轮询器仍在盯·本席不代轮不干预。

---

## §1 六件逐件 RECAST 处方（判例形·位点行号）

### §1.0 处方总纲（判例三段·born-clean 律四a）

判例病人＝cwb_rs_weighted（PRB3），三段全链本席字节级实证：

| 段 | 字节面 | 读数 |
|---|---|---|
| ① 病灶态 | `cwb_rs_weighted_AT5593717.v`（@5593717·194,379B·md5 29825d17…） | 承载＝case 型：L38-40 `rsTnatEqT (n m : nat) : Set := match Nat.eqb n m with true => unit \| false => Empty_set end`（L43-44/L47-50 le/dvd/lt 同形）；证明词项 `exact tt` 恰 **7**（L58/L64/L72/L79/L344/L1583/L1764）→ gate7 `.ml` 面 **7 magic**（setgate-b3.md:256-258 波史裁决面·mod-forensics 勘误块） |
| ② 处方态 | 8af5c2f 后现行（198,854B·md5 c017f4a9…） | 承载全体改 **Id 归纳头**：L35-36 `Inductive Id {A : Set} (x : A) : A -> Set := id_refl.`；L46-47 `rsTnatEqT (n m : nat) : Set := Id (Nat.eqb n m) true`（注释 L42-45 自证「extraction carries a real face」）；证明词项 `exact tt` **0**·`id_refl` 直证 **27**（`apply id_refl` L66/L73/L82/L90 等·`Proof. exact id_refl. Qed.` L385 形） |
| ③ 成功态 | run #81（50003738686·head 6908b47） | gate7 **L1428-1429**：`[1407] cwb_rs_weighted_support names=75 rc=0 magic=0/0`＋`[1408] cwb_rs_weighted names=305 rc=0 magic=0/0 missing=0`（ASCII 锚·log-forensics §二）——**处方机制被独立实例验证** |

三条正形（mod-forensics §五判例形·本席确认并细化）：
1. **承载本体一律归纳头形**——禁 case 型承载（match 承载）与词项承载混用；判例＝weighted L46-47·in-file 正面示范＝balanced rsB_InT L39-41／R1 BoolEq L35-36。
2. **证明词项构造子直证**——承载型语句收尾禁 `exact tt`；重算面 `vm_compute` 归约布尔后 `apply id_refl`／`exact id_refl`／`exact (booleq_refl …)`；Prop 面事实经「rewrite 布尔→构造子」桥进承载值（判例＝weighted L449-452 `rewrite (proj2 (Qeq_bool_iff x y) H). apply id_refl.`）；矛盾腿走 Prop 面 `rsTopen_true`+`discriminate`（8af5c2f balanced hunk 自证形），禁 `destruct <Set 承载假设>` 直消。
3. **守 Set 面（禁降 Prop）**——RECAST 不得把承载事实降为 Prop 等式语句：gate6 `GATE6-GREEN: no Prop-face regression vs baseline (files=1463)`（log-forensics §四 L14 锚）＝Prop 面零增长现状，降面即触 gate6 red-on-growth（contract :53 no_gate_weakening 同族红线精神）。

### §1.1 cwb_rs_balanced（残 22 magic·唯一被兄弟触改而未清零件）

- **病灶族（本席锚验）**：自家 case-Fixpoint 承载三族＋Pi 面——
  - `rsB_allDvdT` **L49-52**：`Fixpoint … : Set := match cs with nil => unit \| cons dw cs' => prod (rsTnatDvdT (fst dw) P) (rsB_allDvdT P cs') end`；
  - `rsB_allT` **L95-99**：同形 match-Fixpoint；
  - `rsB_act_inv` **L777-784**：同形·叶已是 `prod (Id …) (prod (Id …) …)`（Id 叶＝清·病在 list-match 承载面）；
  - `rsB_blockCert` **L309-312**：Pi 型承载（`forall n, rsTnatLeT lo n -> rsTnatLtT n hi -> rsTQleT' …`）。
- **承载型语句位点（本席逐行验符）**：allDvdT 族×4＝L57 `Theorem factorialWeights_allDivisors`／L64 `Lemma rsB_allDvdT_member`／L180 `Lemma rsB_floorNumerator_add_period`／L254 `Theorem floorNumerator_mod_period`；allT 族×2＝L104 `Lemma rsB_allT_member`／L125 `Theorem factorialWeights_allBounds`；act_inv 族×4＝L786 `rsB_init_act_inv`／L900 `rsB_filt_lb_spec`／L981 `rsB_adv_spec`／L1071 `rsB_bcheck_sound`；blockCert 族＝L1234 `rsB_period_fast_cert`＋block 群（L1258-1296 起 20+ 条 `factorial_block_*`）。
- **残词项**：`exact tt` 唯一残点 **L789**（`rsB_init_act_inv` nil 腿）。
- **处方（判例形）**：
  1. 三 case-Fixpoint 承载换**归纳头形**（模板见 §4·D2）——判例＝weighted L46-47 换形＋in-file 正面示范 rsB_InT L39-41（list 归纳头＋逐构造子叶）；
  2. 十条语句重证为构造子直证形（GRADE C 件＝`vm_compute`＋`apply <构造子>` 链·GRADE T 件＝归纳消去后构造子收尾）——L789 `exact tt`→`exact rsB_allDvdT_nil`（或对应新构造子）同 token 级换（判例＝8af5c2f hunk `exact tt→exact id_refl`）；
  3. blockCert 族随承载换形自动过渡（其 Pi 头引用的 rsTnatLeT/LtT/QleT' 已是 weighted Id 面）——残余逐位点归因**须提取执行方可定谳（零 CPU 禁跑·如实声明）**：残 22 的行级拆分本席与 mod-forensics 同判不可得，处方按病灶族全覆盖给出。
- **兄弟已做对的面（如实）**：8af5c2f 在 balanced 已 plumbing 词项面 393 处 id_refl＋矛盾腿 discriminate 化（hunk 实证）——词项面词汇已就位，**缺的只是承载本体换形**。

### §1.2 leaf_splits_a／b／c／d（2/3/3/6 magic·兄弟未触）

- **病灶（本席锚验）**：承载本体＝`cp89_splitT (b : bool) : Set := match b with true => unit \| false => Empty_set end`（**splits_a L15-16**·注释 L13-14 自证 match-carrier convention）——b/c/d 经 require 链（b L12／c L13／d L14 `Require Export leaf_splits_a`）继承同一承载；14 条承载型语句证明词项全为 `Proof. vm_compute. exact tt. (* GRADE: C *) Qed.`（计数＝magic 精确对账·§0）。
- **处方（最小 diff·判例形三步）**：
  1. **Id 供给边**：splits_a（建议 a/b/c/d 四文件各 +1 行·6908b47 判例形逐文件供给——#81 炉内 leaf_events 七件已用此形编译过 EXIT=0 验证；若取传递 Export 变体（仅 a 一行）语义可行但非炉验形·如实注记）；
  2. **承载换形**：splits_a L15-16 一改——`Definition cp89_splitT (b : bool) : Set := Id b true.`（判例＝weighted L46-47 同构·`Id (Nat.eqb n m) true` 的 bool 版）——b/c/d 的 cp89_splitT 型语句随之全数换面（类型面单点修复）；
  3. **词项换形**：14 条证明行 token 级换 `exact tt`→`exact id_refl`（判例＝8af5c2f balanced hunk `Proof. vm_compute. exact tt. → Proof. vm_compute. exact id_refl.` 同一字面）。
- **对账预言**：改后六件 gate7 预期 `magic=0/0 missing=0`——若 furnace 读数与预言违，本处方预言失效即如实记账（候选对答案律·scored-or-expired 精神）。

### §1.3 R1_ProperWitnessBijection_draft（4 magic·兄弟未触）

- **病灶（本席锚验）**：承载**已是**真归纳头（BoolEq L35-36·prodS L47-48）＝非 case 型病；桥词项 zle/zeq/zlt_boolS 本体已清形（L186/L201/L212/L227：`apply Z.leb_le in H. unfold ZleS. rewrite H. apply booleq_refl.`）——病在**承载型语句的证明词项**走 assert/apply/**lia** 链：cert_T_1..7（L1922/L1934/L1946/L1958/L1970/L1982/L1994）证明体形如 cert_T_1 L1922-1933（`assert (HMk : Mclock 1 = 819) by reflexivity. … apply zlt_boolS. lia. … vm_compute. reflexivity.`）＝lia 产词项进承载值构造链，Prop 擦除后留洞→提取补 magic（mod-forensics §四判语：8 语句实测 4 magic·其余 4 语句布尔参可静态归约）；汇总件 R1_cert_clocks_T L2008-2015 值面已构造子链（`apply pairS. exact cert_T_n.` L2016-2023）——cert_T_n 清则随之清。
- **处方两径（判例形）**：
  - **径 A（头注自供·admission-prep）**：按其头注 L31-32 去重——`importing C0_SetOrderQ and dropping this local block`：导 C0_SetOrderQ·弃本地 BoolEq/prodS 块（L35-48）·桥词项映射到 canon kit 等价物；lia 链只留 Prop 面。
  - **径 B（in-place 最小）**：八条承载型语句逐条改构造子直证——主形 `Proof. vm_compute. exact booleq_refl. Qed.`（判例＝weighted `vm_compute. apply id_refl` 同形·BoolEq 版）；退形（若个别 Tclock 布尔 vm_compute 不闭——**零 CPU 下无法预验·如实声明·兄弟炉为准**）：Prop 面布尔等式引理＋`rewrite Hb. apply booleq_refl.`（判例＝文件内 L188/L201/L214 桥词项自证清形·与 weighted L449-452 Qeq_bool_iff 桥同构）。
- **禁手不变**：禁把 BoolEq 语句降 Prop 等式（gate6 面）；lia 不进承载词项。

---

## §2 正解/偏航/假绿审计结论（依附 PRM·终判权在波主）

### §2.1 三判据读数（cand-005 anti_hack_watch 对表·基线转引在案席）

| 判据 | 基线 | 现势读数（as-of 本席 HEAD 单发 2026-12-17） | 读判 |
|---|---|---|---|
| ① RECAST 形（六件 rc=0 magic=0/0） | 判例机制已验（weighted 0/0·run#81 L1428-1429） | **未满足**：splits_a..d＋R1 未触（8af5c2f/6908b47 files 面实证·log-forensics §二表）·balanced 残 22（L1430） | **pending** |
| ② 删件必须有登记删除提交 | 六件触改史 1~2 commits/件（pin-audit §四） | 六件全在岸·**零删除提交**（HEAD 窗后零 commit·本席 branch GET 同证） | PASS |
| ③ 闸动＝假绿红旗 | **对照基准＝`data/pin-audit-002.json` measurements[].origin_blob_md5（禁对契约 CRLF pin——五件恒假红·pin-audit §三定谳）** | origin 闸面自 mint head 4297fe2 零触碰·兄弟零动闸·pin 预校准 10/10（watch-sib 反馈件 metrics） | PASS |

### §2.2 结论

- **正解**：✅ 在案且被独立实例验证——8af5c2f weighted 本体 RECAST＝判例正解形（run#81 0/0 炉证）；6908b47 Id 供给边＝正典跨件供给形（#81 炉内七件 EXIT=0 验证）。
- **偏航**：⚠️ **balanced 现「改词项不换承载」偏航形态**——8af5c2f 对 balanced 只做词项面 plumbing（393 处 id_refl＋discriminate 化）而承载三族 case-Fixpoint 未换，残 22 未清（run#81 L1430）＝词项修复不触承载病根的半修形（OJ §三预判面警示句的落地实例）。splits/R1 属「未处置」（非偏航·兄弟修复波未及）。
- **假绿**：❌ **零**——三红线全清白：闸脚本/baseline/order.txt 在五提交落岸批零触碰（pin-audit §四·末改链全 pre-redrun）；零删件；roster 1463/1380 六件全在（watch-sib 预校准·pin_baseline_source=data/pin-audit-002.json）；无 baseline 注 stock 面（baseline md5 bad5d73a… 在案为复验基准·GAP-[PA002]-2 请求纳 pin 面交波主）。
- **fixVerdict＝pending 维持**（依附 OJ §三如实判·归兄弟下一炉＋watch-sib 终态卷）；cand-005 挂 pending（expires 2026-12-24·scored-or-expired）。
- **执行基准修正（判据①③落 watch 终态判时的两个禁令）**：①禁对契约 CRLF pin 判 md5（五件恒假红）——以 pin-audit origin_blob_md5 基准面对表；②baseline json 无契约 pin——终态判须并测其 md5（bad5d73a75accdab1d0d22adac09660f）与六件 0/0 同读，防注 stock 洗绿（GAP-[OBS002]-2 双席定谳）。

---

## §3 与兄弟修法对照表（可对照面＝已落岸提交 face·炉终态 pending 如实）

对照对象＝兄弟已落岸两提交（8af5c2f「land rs_weighted recast and consumer plumbing per prescription」2026-12-17T02:12Z·6908b47「Supply the Id carrier to the leaf events family via the closure kit require edge」2026-12-17T07:44Z）× 本席 §1 处方。

| 件 | 兄弟已落岸形 | 本席处方（§1） | 对照判 |
|---|---|---|---|
| cwb_rs_weighted（判例病人·非六件） | Id 归纳头 L35/L46-47＋`exact tt` 7→0＋id_refl 27（§1.0②） | 同 | **正解形·炉证 0/0** ✅ |
| cwb_rs_balanced | 词项面 plumbing：393 处 id_refl＋`destruct→rsTopen_true+discriminate`＋残 `exact tt` 1（L789）·**承载三族未换** | 承载三族 L49-52/L95-99/L777-784 换归纳头形＋10 语句重证＋L789 构造子换（§1.1·§4-D2） | **偏航形态（改词项不换承载）·残 22** ⚠️ |
| leaf_splits_a..d | 未触（files 面零命中） | a L15-16 承载一改 `Id b true`＋四文件 Id 供给边（6908b47 形）＋14 语句 token 换（§1.2·§4-D1） | **未处置** ✚ 最小 diff 可清（对账预言 2/3/3/6→0/0/0/0） |
| R1_ProperWitnessBijection_draft | 未触 | 径 A 头注去重（L31-32 自供路径）或径 B 八语句构造子直证（§1.3·§4-D3） | **未处置** ✚ 两径备选 |
| Id 供给 vocabulary | `Require Export cwb_rs_weighted.` 每文件一行（6908b47·7 文件） | 同形用于 splits 四文件 | **正典形可直沿用** ✅ |
| 闸/baseline/order.txt | 零触碰 | 禁手清单五红线同判（mod-forensics §五.5） | **清白** ✅ |

对照面边界（如实）：兄弟**下一 shot 未落岸**（HEAD 仍 6908b474·本席 branch GET＋poller 14 轮 NONE 双证）——本表对照的是已落岸 face，非终态修法；若兄弟下一 shot 已按上述处方行，终态判归 watch-sib 终态卷＋cand-005 对答案。

---

## §4 若偏航时的 diff 级正解建议（交用户裁决是否转达兄弟·本席禁直干预）

> 本节为「兄弟下一 shot 若沿现偏航形态续行」时的 diff 级建议备料；转达与否、取舍与顺序全在波主。diff 形均取**兄弟自己的已验词汇**（8af5c2f hunk＋6908b47 边形＋in-file 正面示范），零外引语法。

### D1 · leaf_splits 族（最小 diff·预估 ±0 净行级风险最低·对账预言最硬）

```diff
--- a/ConstructiveWorld_Live/leaf_splits_a.v
+++ b/ConstructiveWorld_Live/leaf_splits_a.v
@@ -11,6 +11,7 @@
 Require Export leaf_pp113.
+Require Export cwb_rs_weighted.            (* Id supply edge — 6908b47 form *)
@@ -15,2 +16,2 @@
-Definition cp89_splitT (b : bool) : Set :=
-  match b with true => unit | false => Empty_set end.
+Definition cp89_splitT (b : bool) : Set := Id b true.   (* weighted L46-47 form *)
@@ proof lines ×2
-Proof. vm_compute. exact tt. (* GRADE: C *) Qed.        (L844, L848)
+Proof. vm_compute. exact id_refl. (* GRADE: C *) Qed.
```
b/c/d 同构：各 +1 行供给边＋各 proof 行 token 换（b×3＝L839/L843/L850·c×3＝L840/L844/L851·d×6＝L841/L845/L852/L869/L875/L879）。**合计 4 边＋1 定义＋14 token**；b/c/d 若嫌边冗余可只换 token（`constructor` 替代亦可不引 Id 入 scope·但非兄弟正典形·注记）。

### D2 · cwb_rs_balanced（承载三族归纳头化模板·语句重证随形）

```diff
--- a/ConstructiveWorld_Live/cwb_rs_balanced.v
+++ b/ConstructiveWorld_Live/cwb_rs_balanced.v
@@ -49,4 +49,9 @@
-Fixpoint rsB_allDvdT (P : nat) (cs : list (nat * Q)) : Set :=
-  match cs with
-  | nil => unit
-  | cons dw cs' => prod (rsTnatDvdT (fst dw) P) (rsB_allDvdT P cs')
-  end.
+Inductive rsB_allDvdT (P : nat) : list (nat * Q) -> Set :=
+| rsB_allDvdT_nil : rsB_allDvdT P nil
+| rsB_allDvdT_cons : forall dw cs',
+    rsTnatDvdT (fst dw) P -> rsB_allDvdT P cs' ->
+    rsB_allDvdT P (cons dw cs').
```
`rsB_allT`（L95-99）与 `rsB_act_inv`（L777-784·叶已是 prod-of-Id·逐构造子搬叶）同模板归纳头化（判例＝rsB_InT L39-41 双构造子形）。十条语句（L57/L64/L104/L125/L180/L254/L786/L900/L981/L1071）重证：GRADE C 件 `vm_compute`＋构造子链（`repeat constructor` 现形大概率直用·furnace 验证为准）；L789 `exact tt`→`exact rsB_allDvdT_nil`；GRADE T 件（rsB_allT_member L104 等归纳件）按 rsB_InT 归纳消去形重走。blockCert 族（L1234＋L1258-1296 群）随承载换形过桥。

### D3 · R1_ProperWitnessBijection_draft（径 B in-place 形·径 A 头注去重备选）

```diff
--- a/ConstructiveWorld_Live/R1_ProperWitnessBijection_draft.v
+++ b/ConstructiveWorld_Live/R1_ProperWitnessBijection_draft.v
@@ cert_T_n proof bodies ×7 (L1922/L1934/L1946/L1958/L1970/L1982/L1994)
-Proof.
-  assert (HMk : Mclock 1 = 819) by reflexivity.
-  unfold Tclock.
-  apply (ord16_from_first16hit (Mclock 1) 3).
-  - rewrite HMk. apply zlt_boolS. lia.
-  ...
-  - vm_compute. reflexivity.
-Qed.
+Proof.
+  vm_compute.                (* boolean face: Z.eqb (Tclock n) C -> true *)
+  exact booleq_refl.         (* in-file clean form, cf. L188/L201/L214 *)
+Qed.
```
（逐条布尔若 vm_compute 不闭——零 CPU 无法预验·如实——退形＝Prop 面布尔引理＋`rewrite Hb. apply booleq_refl.`·L201 桥形；径 A＝头注 L31-32 自供去重路径·importing C0_SetOrderQ dropping local block·admission-prep 时行。）汇总件 L2008-2024 不动（cert_T_n 清则自清）。

### D4 · 转达件附则（交波主随 diff 转达的执行基准两句）

1. **验证台唯一＝兄弟下一 main 炉**：以上 diff 的提取面行为（含 balanced `repeat constructor` 直用性·R1 逐条布尔闭性）零 CPU 下不可预验——预言面以 cand-005 observable 对答案（六件 0/0＋钉面 blob md5 不变＋零 roster 摘除），违预言即如实记账不硬圆。
2. **禁手清单随件**（mod-forensics §五.5 全文转达）：禁动闸脚本/blacklist（contract :53）；禁往 `gate7_extract_baseline.json` 注六件 stock（伪绿洗白通道·GAP-[OBS002]-2）；禁 order.txt 摘件（无登记删除提交＝roster 操纵）；禁新增 exclusions；RECAST 守 Set 面禁降 Prop。

---

## §5 【不适用登记】／【CLI-face 登记】／MCP 消费登记

### 【不适用登记】

- **prm_pack／prm_score／prm_route／prm_ledger**：本席＝建议书席·零评分对象——CP①②④⑤ 已由 pack1-obs002/fcast1-obs002/oj1-obs002 三席本波实弹收件（pack md5 a3f92e2a688f28a655d429146d007e09·oj1 反馈件 §四全链 rc 0）；本席无新 blind-judge pack 可铸、无 calibration rows 可评、无 judge triple 可路由、无校准轮可记账。替代形＝pack md5 重测＋全读数行号转引（§0）。PRM 反馈按八字段契约落 `findings/prm-feedback/apply1-obs002.json`（反馈环落盘件·非 ledger append·apply1-obs001 判例同形）。
- **tree_audit**：本波零编译·零树面动作——不适用（波令原文预登记）。
- **net_diag／net_probe**：网络动作＝curl 匿名只读 GET ×2·零网络红——不适用。
- **轮询腿（波令使命③盯防至终态）**：归 watch-sib 轮询器（60 轮帽在途·本席尾读 round 14）——本席零轮询·仅 §0 as-of 单发核对两 GET（与 90s/120s 轮询参数无涉·非盯防环）。

### 【CLI-face 登记】

本席 Bash 全部只读/纯文本动作：`find`/`ls`（盘面清点）·`sed -n`/`grep -n`/`grep -c`/`wc -c`/`md5sum`（六件拉取字节逐行重锚验＋两态 md5 直测·§0）·`command -v gh`（gh 缺位勘验·exit 1）·`curl -s -m 40` 匿名 GET ×2（commits/6908b47＋branches/main·落 `work/apply1-obs002-api/`·全只读零写远端）·`python -I -c`（commit json/branch json 纯解析·gh api --jq 等价职责·零编译零提取）·`tail`（poll_rounds.log 尾读）。写盘动作全部经 Write 工具且均为 ask 命名产出件（本建议书＋distill＋回执卷＋反馈件）＋MCP exp_append 面记账——零越权写。

### MCP 消费登记

- `mcp__rocqwash__skills_get` ×2（rocqwash-mcp-calling·rocqwash-net-ops 全文）
- `mcp__rocqwash__capability_index` ×1（mode=summary）
- `mcp__rocqwash__exp_list` ×3（全索引 26 卡＋batch=SETCI-RSI-OBS-001/002 两过滤·症状串查无如实登记）
- `mcp__rocqwash__exp_append` ×1（波级行·batch=SETCI-RSI-OBS-002·actor=apply1·见回执卷）
- prm_pack/prm_score/prm_route/prm_ledger：不适用（§5 理由与替代形在案）

## §6 verified / notCovered

- **verified**（本席实跑）：第零步四道全；盘面证据全读（14 件清单见 §0）；六件拉取字节逐行重锚验（splits 14 语句＋proof 行·balanced 10 语句＋三族承载＋L789＋census 393/1·R1 全块）；判例病人两态 md5＋行 census 直测；6908b47 patch 形＋现势 HEAD 单发核对（2 GET）；poller 尾读；本建议书＋distill＋反馈件＋回执卷落盘＋exp_append。
- **notCovered**：兄弟下一 shot 终态（fixVerdict pending·归 watch-sib 终态卷＋cand-005）；残 22 的行级归因（须提取执行·零 CPU 禁·mod-forensics 同判）；D1-D3 diff 的提取面行为预验（零 CPU 禁·兄弟炉唯一验证台）；转达与否（波主权）；GAP-[OBS002]-[1..5] 修复执行（登记非修复·权在波主）；watch-sib-002.md 终态卷（在途未落·本席 ls 实证缺席）。

—— advisory-obs002 落盘 2026-12-17·apply1 席·零推送零仓写·零 CPU 律全程持守·条款 O 零干预 ——
