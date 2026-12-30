# QUICKSTART · 六件速修处方（v5 状态头 2026-12-19b·INTEG-002 现势·处方转判例档案）

> **【v5 状态头·INTEG-002 2026-12-19b·修订席 remint·curl 匿名 API 只读实读（gh 本机缺席·CLI-face 判例同 doc-int-002·读窗 2026-12-19T09:08Z 前后）】**
> - **波令桥面核实 ✓**：d9c39f1 → 6684d20。6684d20 三炉＝50459831085（set-ci-core #1）**failure**＋50459831960（set-ci-main #89）**failure**＋50459945154（Set self-heal #256）**success**＝**两败一绿**。
> - **败炉归因（如实转引·判权属推送席/波主·源＝`_m2s317-skirtland-rsi-20261219/findings/rsi-report-push.md:15-26`＋`scripts/push_yml_dupfix.py:18`）**：两败皆**启动即死幽灵炉**（jobs 空面 total_count=0·零步骤·wall≈0·run name＝文件路径字面）——根因＝workflow_dispatch POST **422 `(Line:514,Col:11) 'path' is already defined`**（coqchk-logs 步历史修订残留重复 `path:` 块·PyYAML 静默合并＝本地全盲·GitHub startup 严格拒绝＝全场瞬死·零编译）。**判读修正（转引）**：6684d20 起「上传 ETIMEDOUT」判读**全部作废**＝炉未启动非上传伤；#85 上传红属 51c0fce 旧炉实录＝**E12 唯一真炉案例不变**。修复＝删旧块 dupfix（e7e6c9a）。
> - **d9c39f1 绿面（现读比波令「两绿」更宽·如实登记）**：50432869648 Set CI (main) #88 push **success＝真烧炉绿**＋50449823350 triage #134／50459541279 self-heal #255／50432874681 #253 三维护族绿（另 50433292344 #254 failure＝上传红族）。
> - **主树已前移（在飞右删失·以再读为准）**：4e6900c＝50466255024（set-ci-main #90）＋50466253894（set-ci-core #2）**成对瞬死**（同秒 startup-death 新形·观侧登记不诊断）→ 25f6d8c＝50468690953 **#92 cancelled**（self-heal #257/#258 两绿）→ 现头 **cd47eac**（ci: default skip_mac to true）＝**50468934167 #93 in_progress**；**e7e6c9a 修后炉 50466953645 #91 已完结 failure＝step8 Build Live tree＋step17 gate2 axioms sentinel 双红（真启动真烧 21.6min＝内容面红·jobs API 本席实读·归因判权归盯守席/波主·新红走 CANON §二 R1-R7）**。
> - **滚动基线不变**：**1463**（contract 2026-12-19 修正案）；噪声地板现势＝INTEG-002 刷新面（全炉 93.5%／成功炉 21.1%／gate7 步 50.1% CV16.2·stale-after 2026-12-26·noise.json acc1dac5）；startup-death 幽灵炉×4 与维护族按全烧判据**不入噪声池**。
> - 以下 v4 正典行与 v2 状态头保留（v2 处方＝判例档案·病灶 51c0fce 时代已清勿照单重修；v2 状态头内「近三炉」等在飞读数为 16:0x 时点历史·以本 v5 头为准）。

> **【v4 正典行·CANON-001 2026-12-19】修六件（及一切新红修复）＝走修复正典 R1-R7（CANON.md §二·R4 修法必引处方）＋处方库 born-clean RECAST 引用（prescriptions.md `RX-01`·判例病人 cwb_rs_weighted 8af5c2f→run#81 炉证 0/0）；修讫推送走 CANON §一 P1-P8。偏离正典＝违规（偏航/假绿）。〔v5 注：CANON 现为 v1.1·prescriptions 为 corrected 重写面 e8c4bf69·第 8 锚已入〕**

> **v2 状态头（gh api 只读实读·2026-12-19·修订席 remint·主树 51c0fce）**
> - **六件现势＝已修讫**：run 50286088272（51c0fce 头·2026-12-18）gate7 面逐件——`cwb_rs_balanced [1409/1463] names=831 rc=0 magic=0/0`／`leaf_splits_a [1439] names=5 rc=0 magic=0/0`／`leaf_splits_b [1440] names=7 rc=0 magic=0/0`／`leaf_splits_c [1441] names=7 rc=0 magic=0/0`／`leaf_splits_d [1442] names=13 rc=0 magic=0/0`／`R1_ProperWitnessBijection_draft [1454] names=117 rc=0 magic=0/0`；判定行＝`GATE7-GREEN: no extraction-execution regression (modules=1463)`。
> - **同炉四证面**：GATE5-GREEN（hard token 0-hit＋digest 0-hit＋control SELF-HIT pass）＋COQCHK_ALL_PASS（2026-12-18T18:10:52Z）＋gate2 步 success（jobs API 直读）；run conclusion=failure **仅系两 artifact-upload 步 ETIMEDOUT**（Upload vo trust cache／Upload coqchk logs·基础设施面·非认证面）。
> - **近三炉 success 面**（Set CI (main) 炉）：50368629723 **in_progress**（51c0fce·workflow_dispatch·19:11:46Z 起飞）／50286088272 **failure**（如上·病灶在 upload 面）／50208169323 **success**（15dc8630c 旧头·02:17:24Z）。另 51c0fce 上支援炉三炉 success（self-heal 50357997385／triage 50340931307／self-heal 50317290367）；50371398704（self-heal）与 50386972074（triage）queued。在飞中·以再读为准（快照制）。
> - **如实注记**：本炉 gate7 另有 **2 行 rc=-9**（LW3FamScale／LW3JointFill·driver TIMEOUT after 1800s·E5 timeout 类·missing=0）——盯炉时勿误读为六件复发。
> - **滚动基线**：现势 **1463**（contract 2026-12-19 修正案 1400→1463·GATE7 modules=1463 实读吻合；v1 所记 1400 作废）。
> - 以下 v1 处方全文保留作**判例档案**——病灶已清勿照单重修；新红炉出现时照处方形（归纳头改形／构造子直证／R1 头注）开工。

---

## 【v1 档案】当前红炉六件速修处方（红炉 50003738686·gate7 born-clean 违规×6）

> **根因一句话**：六件源面全干净（七通道全零），病灶全在**承载型语句的 `exact tt` 收尾**——bool 分派（`match <bool> with true=>unit|false=>Empty_set`）在提取面产生 Obj.magic。这是 PRB3 已治好的病，处方现成（weighted 判例：7 magic→RECAST→run#81 实测 0/0）。

## 处方五条（判例形·照抄即可）

1. **归纳头改形**：承载语句改 Id 归纳头形（正形示范＝`cwb_rs_balanced` 文件内现成的 `rsB_InT L39-41`——照它写）。
2. **构造子直证**：`exact tt` 全数替换为 `id_refl` 直证（判例＝8af5c2f：`exact tt` 7→0）。
3. **R1 专条头注**：R1_draft 的专条加头注声明（判例＝R1 正本头注 L31-32 形）。
4. **守 Set 面禁降 Prop**：改铸中禁把语句降回 Prop 承载（born-clean 律四a＋登记册冻结）。
5. **禁手清单**：禁 vm_cast_no_check 回填／禁 Admitted／禁 Reals 系 Require／禁 roster 操纵／禁闸基线改动（gate7_extract_baseline.json 已入契约 pin·改动＝假绿红旗）。

## 六件位点表（行号锚·照单逐件清）

| 件 | magic | 位点（源文件行号） |
|---|---|---|
| cwb_rs_balanced | 22 | rsB_allDvdT L49-52／rsB_allT L95-99／rsB_act_inv L777-784＋承载族 L57/L64/L104/L125/L180/L254/L786/L900/L981/L1071；**正形示范＝rsB_InT L39-41** |
| leaf_splits_a | 2 | cp89_splitT L15-16＋语句 L843/L846-847＋`exact tt` L844/L848 |
| leaf_splits_b | 3 | L838/L841/L849 |
| leaf_splits_c | 3 | L839/L842/L850 |
| leaf_splits_d | 6 | L840/L843/L851/L868/L874/L877 |
| R1_ProperWitnessBijection_draft | 4 | BoolEq L35-36／ZeqS..QleS L38-42／prodS L47-48＋承载型语句 L1922-1994＋prodS 嵌套 L2008-2015；**注意：draft 件——语句面若未定稿，建议先摘除（登记删除提交）或与作者确认定稿** |

## 修毕自检四件套（推送前）

1. 本地 born-clean 复验：提取差分零失名＋**Obj.magic=0 逐件**（gate7 同款驱动本地跑）。
2. gate1/gate4/gate6 前闸复跑（全绿才推）。
3. 一切编译温控包裹：`cpu_guard_v3.ps1 -Command "<命令>" -TempLimit 98 -CoreN 2 -AllowG3`。
4. 推后盯炉四证：run success＋COQCHK_ALL_PASS＋gate2 CLEAN＋gate5 SELF-HIT PASS＋gate7 六件 rc=0 magic=0/0。

## 备选路径（若不想逐件修）

**选择性摘除**：只有 R1_draft 建议考虑摘除（draft 未定稿风险）；其余五件全是分钟级机械改铸，摘了反而多烧一炉。摘除必须带**登记删除提交**（roster 操纵无登记＝假绿红旗）。

## 交接面速查

- 处方正本（证据行号全锚）：`rsi-home/data/advisory-obs002/`＋`rsi-home/findings/mod-forensics-002.md`＋判定卷 `rsi-home/findings/_oj-obs002.md`（三件均在 v2 快照内）。
- 预测签名律：observable 只引日志词表字面（`GATE7-GREEN`/`rc=0 magic=0/0`）。
- 滚动基线：skip 判读以触发时刻最近一炉为基（**现势 1463·contract 2026-12-19 修正案**；勿按 1395/1397/1400 旧值）。
