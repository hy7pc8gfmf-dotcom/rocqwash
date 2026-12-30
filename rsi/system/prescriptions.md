# prescriptions.md · Set CI 处方库（v1 · SETCI-RSI-CANON-001 · 2026-12-19 · rx-librarian 铸）

> **正典地位**（CANON.md:31-34 §三）：本库＝修复的唯一合法修法来源；CANON §二 R4（CANON.md:26）：修法必须引用本库现有处方，库无此病→先成新处方（dated 入库）再修，**禁自由发挥**。
> **准入律**（CANON.md:34）：新处方准入＝真病案＋验证实证（炉对账或移除即复红）。未验证处方标 `PROVISIONAL`，禁直接推送面使用；升正典处方须获验证炉实证（CANON.md:29 R7）。
> **条目格式**：每条处方＝**判例三段链**（病灶态→处方态→验证态·链卷行号/file:line 锚）＋适用签名＋禁手清单＋出处锚。
> **素材面**（波令 WAVE-ORDER-CANON-001.md:3/7）：errors/registry.json E1-E11＋bank/distill-obs001·obs002·integration-20261219.md＋findings/mod-forensics-002.md（六件根因表）＋data/advisory-obs002/advisory-obs002.md §1/§2＋OBS001/002 两卷波令＋contract.json。全部锚行号为本席本波实读；转引面（炉日志原行）逐处注明「转引」。
> **裁决序**（CANON.md:4）：红线律白皮书 ＞ contract.json ＞ CANON ＞ 单波 WAVE-ORDER ＞ 席位 ask。
> **零 CPU 申明**：本库铸造全程零编译/零提取/零认证；唯一动作＝读文件/解析（rx-librarian 工作记录 findings/rx-librarian.md §登记）。

## 〇 · 索引（10 条全链处方＋4 候补类）

| 号 | 处方名 | 病类锚 | 状态 | 验证面 |
|---|---|---|---|---|
| RX-01 | born-clean RECAST 判例形（五条） | E 类 born-clean violation（registry 无单列类·判例 PRB3） | **炉验** | run#81 weighted 0/0（7 magic→8af5c2f→run#81） |
| RX-02 | gate5 对照件寻径与双布局解析 | E1＋E6 | **炉验**（E6 双布局腿 open） | 4297fe2·#76 红→#77 绿同位 |
| RX-03 | yml 步 env 注入律（§21.14 坑①） | E2 | **炉验** | 4297fe2 yml +4 行·#77 同位绿 |
| RX-04 | 超时提帽 S14 律 | E5 | `PROVISIONAL` | 无提帽炉实例（E5 open-class·b3 pending） |
| RX-05 | prereg 绑定裁定时点律 | E8（GAP-37） | **移除即复红形** | 在位形 OBS001 三方一致＋缺席形 inv119 E8 RED |
| RX-06 | skip 侧车三查验真（TRIPLE CHECK） | GAP-1 | `PROVISIONAL` | cand-003 pending（无合格炉） |
| RX-07 | 亡径残留探测 | E1 | **炉验** | E1 闭合 fixed 20261216·同位炉链 |
| RX-08 | born-leg 依赖预检（dep-precheck） | E10 | `PROVISIONAL` | 类预注册→病例落地；截红效果待炉 |
| RX-09 | 语句面头形 lint（duplicated-header） | E11 | `PROVISIONAL` | 病例落地；lint 效果待炉（expires 2026-12-26 预测） |
| RX-10 | 判据基准面律（rendition-pin） | GAP-[PA002]-1 | **移除即复红形** | 旧 CRLF pin 5 件恒假红实证＋dated 修正案 2026-12-17 |

候补区（登记类·未立全链·registry E1-E11 覆盖核）：E3（inline-python-missing-import·registry.json:22-28·open-class）、E4（inline-def-syntax·:30-36·open-class）、E7（blind-push-non-fast-forward·:54-60·正典面已承载＝CANON §一 P1 对齐先行 CANON.md:10·候补全链）、E9（unguarded-read-of-live-written-file·:70-77·fixed 2026-12-17 dated block·升全链需补 post-fix 绿证）。

处方引用格式（R4 面）：修法引用 `RX-<号>` ＋所据判例链段＋禁手清单遵守申明。

---

## RX-01 · born-clean RECAST 判例形（承载归纳头化＋构造子直证·五条）

**状态**：炉验（判例病人 weighted 全链炉证 0/0；splits/balanced/R1 应用面为预言，待 cand-005 对答案）。

### 病灶态

- run#81（50003738686·head 6908b47）gate7-RED：**六件 NEW-module born-clean 违规**——cwb_rs_balanced magic **22/0**、leaf_splits_a/b/c/d **2/3/3/6**、R1_ProperWitnessBijection_draft **4/0**（.mli 全 0）；源面零毒六通道（vm_cast_no_check/Obj.magic 源面/Require Reals/Admitted·sorry/公理/显式 ：Prop）逐件全 0，毒全在**提取 .ml 面**〔mod-forensics-002.md:33-47 三通道表·:44 日志行族锚〕。
- 判例病人 cwb_rs_weighted @5593717（病灶字节＝cwb_rs_weighted_AT5593717.v·194,379B·md5 29825d17…）：承载＝**case 型**——L38-40 `rsTnatEqT (n m : nat) : Set := match Nat.eqb n m with true => unit | false => Empty_set end`（le/dvd/lt 同形）；证明词项 `exact tt` 恰 **7**（L58/L64/L72/L79/L344/L1583/L1764）＝gate7 `.ml` 面 **7 magic**（波史裁决面 setgate-b3.md:256-258〔转引 mod-forensics-002.md:115 勘误块〕）〔advisory-obs002.md:36〕。
- 机制：承载应用型的静态类型＝stuck match，OCaml 无法表达类型级 match→提取器落 `Obj.magic` 补型；每条承载型语句恰一枚。**纯 case 承载族 `exact tt` 计数＝magic 计数精确对账**：splits 四件 2/3/3/6＝2/3/3/6（14 语句逐行符 advisory-obs002.md:18）；混合形（归纳头承载＋lia 词项·如 R1）计数只给下界〔bank/distill-obs002.md:18〕。
- R1 变体：承载已是真归纳头（BoolEq L35-36）但证明词项走 assert/apply/**lia** 链——Prop 擦除后承载值留洞→补 magic；8 语句实测 4 magic〔mod-forensics-002.md:68·advisory-obs002.md:71〕。
- balanced 变体：case-Fixpoint 承载三族（rsB_allDvdT L49-52／rsB_allT L95-99／rsB_act_inv L777-784）＋Pi 面 rsB_blockCert L309-312；8af5c2f 已 plumbing 词项面（393 处 id_refl·`exact tt` 残 1＝L789）而承载本体未换→残 **22**〔advisory-obs002.md:19/:47-53〕。

### 处方态（五条·born-clean 律四a RECAST）

1. **承载本体一律归纳头形**：`Inductive Id {A : Set} (x : A) : A -> Set := id_refl.`＋承载定义改 `Id <test> true` 形（判例＝现行 weighted L35-36/L46-47 `rsTnatEqT (n m : nat) : Set := Id (Nat.eqb n m) true`·in-file 正面示范＝balanced rsB_InT L39-41）；**禁 case 型承载**（match 承载／match-Fixpoint 承载）。跨件供给＝`Require Export cwb_rs_weighted.` **每文件一行**（6908b47 判例形·7 文件·#81 炉内 EXIT=0 验证〔advisory-obs002.md:22·bank/distill-obs002.md:31〕）；splits 族最小 diff＝4 边＋1 定义＋14 token（advisory-obs002.md §4-D1）。
2. **证明词项构造子直证**：承载型语句收尾**禁 `exact tt`**；重算面先 `vm_compute` 归约布尔、再 `apply id_refl`／`exact id_refl`／`exact (booleq_refl …)`；Prop 面事实经「rewrite 布尔→构造子」桥进承载值（判例＝weighted L449-452 Qeq_bool_iff 桥）；矛盾腿走 Prop 面（`rsTopen_true`+`discriminate`·8af5c2f balanced hunk 自证形），**禁 `destruct <Set 承载假设>` 直消**〔advisory-obs002.md:42〕。
3. **R1 专条（头注自供路径）**：按其头注 L31-32 去重——`importing C0_SetOrderQ and dropping this local block`：导 C0_SetOrderQ·弃本地 BoolEq/prodS 块；lia 链只留 Prop 面，**不进承载词项**。备选径 B＝八条承载型语句逐条 `Proof. vm_compute. exact booleq_refl. Qed.`（退形＝Prop 面布尔引理＋`rewrite Hb. apply booleq_refl.`）〔mod-forensics-002.md:76·advisory-obs002.md:73-75/:160-176〕。
4. **守 Set 面（禁降 Prop）**：RECAST 不得把承载事实降为 Prop 等式语句——gate6 red-on-growth，现势 `GATE6-GREEN: no Prop-face regression vs baseline (files=1463)`〔mod-forensics-002.md:77·advisory-obs002.md:43〕。
5. **禁手五红线**：①禁动 gate1..7 脚本/blacklist（contract.json:62 no_gate_weakening·任何 md5 变 vs 钉表＝红线）②禁往 `gate7_extract_baseline.json` 注六件 stock（伪绿洗白通道·现值 md5 bad5d73a75accdab1d0d22adac09660f 在案·2026-12-17 修正案已纳钉 contract.json:42）③禁 order.txt 摘件（无登记删除提交＝roster 操纵）④禁新增 exclusions ⑤兄弟修复锁（first-lock-wins·零推送零抢跑零 mid-flight 干预）〔mod-forensics-002.md:78〕。
- **偏航形态禁手（判例）**：「改词项不换承载」＝偏航——8af5c2f 对 balanced 只 plumbing 词项面而承载三族未换→残 22 未清；**承载本体与词项面必须同波换形**〔bank/distill-obs002.md:17·advisory-obs002.md:92〕。

### 验证态

- **判例全链炉证**：8af5c2f（2026-12-17T02:12Z·parent 5593717·「land rs_weighted recast and consumer plumbing per prescription」·+307/-74·仅 6 个 .v·闸/baseline/order.txt 零触碰）→ run#81 job log `10_gate7…txt` **L1428-1429**：`[1407] cwb_rs_weighted_support names=75 rc=0 magic=0/0`＋`[1408] cwb_rs_weighted names=305 rc=0 magic=0/0 missing=0`（转引 mod-forensics-002.md:55/:44·advisory-obs002.md:38——本席零 CPU 未直读日志原件，锚以两席独立读数互证）。处方态词汇：`exact tt` 7→0·`id_refl` 27〔advisory-obs002.md:37〕。
- **同族未愈面（如实）**：splits_a..d 与 R1 在 8af5c2f 未触（files 面实证）、balanced 残 22——run#81 六件仍全红 `GATE7-RED: 6 regression(s) vs baseline`；cand-005 observable（六件 0/0＋钉面 blob md5 不变＋零 roster 摘除）pending（expires 2026-12-24·scored-or-expired）〔mod-forensics-002.md:83·advisory-obs002.md:85/:94〕。
- **对账预言**：splits 族改后 gate7 预期 `magic=0/0 missing=0`——炉读数违预言即处方预言失效如实记账（候选对答案律）〔advisory-obs002.md:67〕。

### 适用签名

- gate7 行族：`[n/1463] <module> names=N rc=0 magic=ML/M missing=M`＋`GATE7-RED: K regression(s) vs baseline`＋`NEW-module with magic/missing (born-clean violation)`（全 ASCII·解析锚 ASCII 判定行）〔bank/distill-obs002.md:35〕。
- NEW 模块或触改承载件的 born-leg；`exact tt` 计数在纯 case 承载族＝magic 对账（混合形只作下界）。

### 出处锚

errors/registry.json（born-clean 零容忍＝gate7 脚本 L25-28 律·转引 mod-forensics-002.md:43）·mod-forensics-002.md:3/:51-57/:59-70/:72-78/:113-119 · advisory-obs002.md:9/:30-43/:45-75/:99-111/:120-181 · bank/distill-obs002.md:14-18/:29-31 · contract.json:41-42/:62 · CANON.md:26/:33-34。

---

## RX-02 · gate5 对照件寻径与双布局解析（E1 修面＋E6 open 腿）

**状态**：炉验（9.3 根主腿·同位炉证）；E6 双布局腿＝open-class（#77 未涉双布局分歧样本·如实）。

### 病灶态

- #76（49742630566·head e508a6e）：`GATE5-VERDICT: CONTROL-ABSENT exit 2`（doc-obs.md:9·转引 advisory-obs001.md:64-70）→ coqchk skipped → gate2 连带红，failure·148.0min。根因＝对照件 ClassicalDedekindReals.vo 经 9.1 legacy base 亡径找不到（E1·errors/registry.json:8）＋gate5 步无 env 注入漏 9.3 根（E2·另立 RX-03）。
- E6：对照件标本存在**两布局**——`lib/coq/user-contrib/Stdlib/Reals` 与 `lib/rocq-stdlib/rocq.d/Reals`——resolver 须两探（errors/registry.json:49）。

### 处方态

- **CONTROL_BASES 头部置现役 9.3 root**（`D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/lib/coq`）+1 行（4297fe2 形·advisory-obs001.md:56）。
- **双布局 resolver**：两布局都探、resolver 顺序在闸脚本 config 记录（E6 doctor_signature path-probe·errors/registry.json:50）。
- 判据基准：gate5 脚本 md5 对表一律以 `data/pin-audit-002.json` measurements[].origin_blob_md5 为基准面（rendition 律→RX-10）〔bank/distill-obs002.md:21〕。

### 验证态

- **前红后绿同位·单变量隔离**：4297fe2（parent＝e508a6e·恰两文件 +1/+4）为 e508a6e 之后唯一提交，#76→#77 间树面差异＝该修复两文件，gate5 判据面（CONTROL_BASES＋env 注入）恰为所改〔advisory-obs001.md:70〕。
- #77（49815017981·head 4297fe2）success·330.6min：`SELF-HIT PASS`（L4575）＋`GATE5-VERDICT: CLEAN exit 0`（L5005）＋`GATE5-GREEN`（L5006）＋CONTROL-ABSENT 全日志 0 命中＋`COQCHK_ALL_PASS lanes=10 modules=1383 fail=0`（watch-obs-77.md:22/:36·转引 advisory-obs001.md:20/:25）。三方独立通道互证（FIXG5 收口卷直读／NETRC 日志逐行×4／commits 面单发重测）〔advisory-obs001.md:60〕。
- E1 status＝`fixed 20261216 commit 4297fe2`（errors/registry.json:11）；**E6 双布局腿如实**：#77 未涉双布局分歧样本，open-class 维持（advisory-obs001.md:74·errors/registry.json:51）。

### 适用签名

- gate5 步 `CONTROL-ABSENT`／SELF-HIT 校准位寻径；任何 CONTROL_BASES 配置变更；对照件路径编审（推送前检 P2 面）。

### 禁手清单

- 禁按契约 CRLF 盘面 pin 判脚本 md5（五件恒假红·RX-10）。
- 禁以「路径存在过」代活性探针（RX-07 联动）。
- 禁样本缺位即宣 E6 闭合（open-class 未涉样本≠已验）。
- 禁动 gate5 脚本语义（config constants only·contract.json:57 mutable 面；语义冻结）。

### 出处锚

errors/registry.json:6-12/:47-53 · advisory-obs001.md:44-80 · contract.json:22-26/:35/:53 · CANON.md:10(P1)/:16(P7)。

---

## RX-03 · yml 步 env 注入律（§21.14 坑①）

**状态**：炉验（同位炉证）。

### 病灶态

- E2：gate5 步运行时无 `COQLIB`/`ROCQLIB` 注入→`find_control` 漏 9.3 root（whitepaper §21.14 坑①·errors/registry.json:17）。#76 红（RX-02 同炉）之 env 面。
- 机制：CI 步进程环境与本地 shell 环境不相通；漏注入＝工具链装载路径回退默认面→对照件寻径失位。

### 处方态

- **凡调用 coqc/coqchk/gate5 的 yml 步，声明 `COQLIB` 与 `ROCQLIB` env 指向现役 9.3 root**（E2 doctor_signature yml-scan·errors/registry.json:18）。
- 编审签名：yml 面 diff 逐 env 键核（4297fe2 形＝gate5 步 +4 行·advisory-obs001.md:56）。

### 验证态

- 4297fe2 `.github/workflows/set-ci-core.yml` gate5 步 **+4 行**（COQLIB/ROCQLIB 注入）；#77 步头新增 `export COQLIB=<9.3 root>`（L4549-4553「…same root as the head of CONTROL_BASES」）→ SELF-HIT 校准位落 9.3 root → PASS（转引 advisory-obs001.md:57）；E2 status＝`fixed 20261216 commit 4297fe2 (yml +4 lines)`（errors/registry.json:19）。同位炉证链与 RX-02 共用（#76 红→#77 绿·单变量隔离 face）。

### 适用签名

- workflow yml 编审面（main set-ci-core.yml 修复走 FIXG5 型修波·contract.json:26）；新增/改动任何触 coq 工具链的步；RSI lab yml 迭代面（mutable·contract.json:56）。

### 禁手清单

- 禁裸步（无 COQLIB/ROCQLIB 注入）触 coqc/coqchk/gate5。
- 禁以本地 shell 导出替代 yml env 面（CI 步无本地上下文）。
- 禁动 main set-ci-core.yml 语义面（frozen·修复只走 FIXG5 型修波）。

### 出处锚

errors/registry.json:14-20 · advisory-obs001.md:44-70 · contract.json:22-26/:56-57。

---

## RX-04 · 超时提帽 S14 律 —— `PROVISIONAL`

**状态**：`PROVISIONAL`（E5 open-class·b3 pending；律面本身＝契约冻结条在效，provisional 标本条目的验证腿）。

### 病灶态

- E5：certs_face19 **rc=124** timeout（b3 frozen at 2804bab）〔errors/registry.json:41〕。
- 持续复现样本：#77 与 #81 两旧件 `[49] LW3FamScale`·`[50] LW3JointFill`＝`rc=-9`＋`driver TIMEOUT 1800s`（对照 #76 全行 rc=0；#81 复证 rc=-9 稳定样本＋rc=1 新样本 UpReqMixLogA）〔bank/distill-obs001.md:36·bank/distill-obs002.md:36〕。
- 分类律背景：无 stderr 摘录的 red＝UNCLASSIFIED，禁猜想归类（E11 doctor_signature·RX-09 联动）；内容红借提帽换绿＝禁手（contract.json:63）。

### 处方态

- **timeout_change_law**（contract.json:63）：提帽必须附 **S14 分类**——content-red 禁提帽；仅 doctor 实测环境噪声可证提帽正当。
- **noise_write_authority**（contract.json:67）：noise.json doctor 独占写；每样本带 run id＋seat id；候选 run 永不追加样本；**noise >7 天陈旧不可支撑提帽**（GAP-2 fix）。
- 噪声分层取用（doctor 预检增量）：预测 success 炉 21.1% 子地板；未定出口炉 74.1% 全地板；gate7 步 32.8%；build 步 109.6%（#73 冷缓存离群）仅作上限〔bank/distill-obs001.md:34·advisory-obs001.md:136-138〕。
- 旧件超时跟踪对答案形（cand-004 建议）：预测两枝 (a) 仍 rc=-9 且 GATE7-GREEN 总结行在＝超时稳定化样本，维持 GREEN 容忍并转医生席 E5 timeout-audit；(b) 回 rc=0＝环境窗自愈样本〔advisory-obs001.md:121-123〕。

### 验证态

- **无提帽实例炉证**：E5 status＝`open-class (b3 pending)`（errors/registry.json:44）；cand-004 建议未铸；无「提帽后炉证」或「移除即复红」型实证。→ `PROVISIONAL`，升正典处方待 R7 收口验证实证（CANON.md:29）。

### 适用签名

- rc=124／rc=-9 TIMEOUT 步读数；任何 timeout cap 变更请求（local_runner_params mutable 面·contract.json:58）；certs 类长叶步。

### 禁手清单

- 禁无 S14 分类提帽。
- 禁内容红借提帽换绿。
- 禁候选自写 noise.json（doctor 独占）。
- 禁用 >7 天陈旧噪声作提帽依据。
- 禁对 UNCLASSIFIED 红（无 stderr 摘录）动任何帽。

### 出处锚

errors/registry.json:38-45 · contract.json:58/:63/:67 · bank/distill-obs001.md:34-37 · bank/distill-obs002.md:36 · advisory-obs001.md:115-140。

---

## RX-05 · prereg 绑定裁定时点律（E8·GAP-37）

**状态**：移除即复红形（两向实证·非编译炉面·如实注明）。

### 病灶态

- E8（GAP-37·mint 20261216）：CP2 prereg 时戳被对到 **measured-face mtimes**——不可能序，因 pack 引用的正是这些面；label-blindness 在（label 裁定后于 prereg），mtime-blindness 不在〔errors/registry.json:64-65〕。
- 复发面：inv119 波令 leg-4 只写「PRM round」无绑定显式行→doctor 判 **E8 RED-observation**（rsi-doctor.md:6,68·转引 bank/distill-integration-20261219.md:24）。

### 处方态

- **每道波令显式书写绑定时刻：prereg 先于判官 label 裁定，不以机器面 mtime 为准**（E8 doctor_signature order-law·errors/registry.json:66）。
- **签名律随包传播**：每分家铸新包，律文必须随包传播（外发包模板内嵌「WAVE-ORDER 必带 prereg-binding 显式行」样板句；init 席六锚核之外加查该行在位；缺席即 doctor E8 RED——已有律面勿再新立类）〔bank/distill-integration-20261219.md:27〕。
- **补偿形（skirtprep 判例）**：doctor 席在自家文档**内容**里立绑定声明——「the binding moment is this document's content, never a file mtime」（rsi-doctor.md:45,56·转引 distill-integration :26；ledger 行 8 `eprereg9bound`）。
- 盲判链纪律：rows 文件由判定席自铸（GAP-[OBS002]-4 复发·下版波令明书）〔bank/distill-obs002.md:38〕。

### 验证态（移除即复红两向·非编译炉面）

- **在位形过**：OBS001 prereg judged_at 2026-12-16T21:20:32Z（05:20:32+08）＜ label 裁定 05:24:27+08；pack md5 绑定核三方一致（prereg↔回读↔引用席重测＝`14305479da94d0eaf950c79272d795a6`）〔advisory-obs001.md:29/:33·bank/distill-obs001.md:24〕；skirtprep 绑定声明先于任何 shard verdict 存在→doctor 过。
- **缺席形复红**：inv119 WAVE-ORDER 无绑定行→doctor E8 RED-observation＋GAP-[INV119]-4；四家复发实勘——inv119 17 行／skirtprep 11 行／monsterclean 10 行／res87 15 行均无此行，本波 WAVE-ORDER-INTEG-001 自身同形缺席，后继 INV120 波令亦同〔bank/distill-integration-20261219.md:25〕。
- E8 律文 dated 澄清 2026-12-17（dated correction block·registry append-only；errors/registry.json:67）。

### 适用签名

- 任何波令铸面（含分家外发包模板）；PRM CP2 blind preregistration；判官 label 裁定前时点断言；rows 铸造责任明书。

### 禁手清单

- 禁以机器面 mtime 代裁定序。
- 禁律文只住家长记忆或 GAP 账（不随包传播）。
- 禁 pack 不自称 advance 而波面隐含 claim 绿——判官行永远测全链隐含主张；prep/report 波收口卷须显式写「本波不判绿」〔bank/distill-integration-20261219.md:35〕。
- 禁席内重立已有律面（E8 在册·缺席即引 RX-05 判 E8 RED）。

### 出处锚

errors/registry.json:62-68 · bank/distill-integration-20261219.md:21-28/:30-35 · bank/distill-obs001.md:24 · advisory-obs001.md:29/:33 · bank/distill-obs002.md:38。

---

## RX-06 · skip 侧车三查验真（TRIPLE CHECK·GAP-1）—— `PROVISIONAL`

**状态**：`PROVISIONAL`（契约冻结条在效；无合格炉实证——cand-003 pending）。

### 病灶态

- GAP-1：skip 增长仅凭 presence 证明不了任何事——「presence alone proves nothing」（contract.json:61）。缓存回写信任面若无三查即可被 skip 欺骗（compiled=N 不减律旁路）。
- 基线漂移判读病：固定基线数跨代判读——skip 基线 #76=1397→#77=1395（我方 5 件真编落岸），按固定 1397 判会把真编误读为「skip 增长」反向假信号〔bank/distill-obs001.md:30·advisory-obs001.md:97-100〕。

### 处方态

- **TRIPLE CHECK 三查全过才认 skip**（contract.json:61）：(a) sidecar `_X.vobuild.md5` md5＝盘上 `.vo` digest；(b) `.vo` 早于候选炉；(c) skip-delta 行 append 进 ledger.jsonl。
- CANON §一 P5 机械凭据＝推送缓存回写步「侧车三查过」（CANON.md:14）。
- 基线滚动律：skip 增长判读以**触发时刻最近炉**的 skipped 数为基，禁用过期固定数〔bank/distill-obs001.md:30〕。

### 验证态

- **无合格炉实证**：cand-003（S1-cache-face·observable＝skip 增长伴真侧车）qualified_furnace＝null，触发件（cache-writeback push 后首炉）未现，pending·expires 2026-12-24 scored-or-expired〔advisory-obs001.md:89-109〕。#77 `CACHE-BUILD-SUMMARY compiled=5 skipped=1395`（watch-obs-77.md:72 L3068·转引 advisory-obs001.md:99）仅证 skip 面存在，非三查实证。→ `PROVISIONAL`。

### 适用签名

- `CACHE-BUILD-SUMMARY` skip 增长判读；缓存回写步验收；candidate run 的 compiled/skip 对账；ledger skip-delta 行。

### 禁手清单

- 禁 presence 即绿（三查任一缺＝不认）。
- 禁固定基线数跨代判读。
- 禁 skip-delta 不入 ledger。
- 禁以 skip 换绿（fail-loud 律·rocqwash-mcp-calling §三·③同源）。

### 出处锚

contract.json:61 · CANON.md:14 · bank/distill-obs001.md:29-30 · advisory-obs001.md:84-109 · candidates/cand-003-cache-skip-78.json（转引 advisory-obs001 §3.1）。

---

## RX-07 · 亡径残留探测（E1·9.1 旧径）

**状态**：炉验（E1 闭合·同位炉链）。

### 病灶态

- E1：gate5 CONTROL-ABSENT——`ClassicalDedekindReals.vo` 经 **9.1 legacy base 亡径**找不到（furnace 49742630566）〔errors/registry.json:8〕。
- 形态：CONTROL_BASES 头部残留已死旧径（9.1 树面），resolver 落亡径即 ABSENT，整炉连锁红（coqchk skip→gate2 连红·RX-02 病灶同炉）。

### 处方态

- **doctor path-probe 前检**：first CONTROL_BASES entry resolves to a **live .vo**（E1 doctor_signature·errors/registry.json:10）——推前探对照件活性，亡径即红停（fail-loud），禁盲推。
- 修面：亡径条目移除/降序，现役 9.3 root 置头部（RX-02 处方态联动·4297fe2 形 +1 行）。

### 验证态

- E1 status＝`fixed 20261216 commit 4297fe2`（errors/registry.json:11）；炉证＝#76 红→#77 绿同位（RX-02 验证态同链：4297fe2 单变量隔离·SELF-HIT PASS 三行＋COQCHK_ALL_PASS）〔advisory-obs001.md:62-74〕。
- path-probe 检查式本身与 E6 双布局探针共用 doctor_signature 形（path-probe type·errors/registry.json:10/:50）。

### 适用签名

- gate5 CONTROL_BASES 编审与推送前检（CANON §一 P2 born-clean 前检面）；对照件路径配置变更；RSI lab yml 的 gate 步编审。

### 禁手清单

- 禁留亡径于 bases 头部。
- 禁以「路径存在过／本地存在」代 CI 面活性探针。
- 禁跳过 path-probe 直推（P2 前闸 rc=0 凭据缺步＝未推送）。

### 出处锚

errors/registry.json:6-12 · advisory-obs001.md:44-74 · CANON.md:10(P2 行)/:12(P2) · contract.json:53（set_head_at_mint=4297fe2）。

---

## RX-08 · born-leg 依赖预检（dep-precheck·E10）—— `PROVISIONAL`

**状态**：`PROVISIONAL`（类预注册→病例落地＝必要性双向实证；预检截红效果无炉证）。

### 病灶态

- skirtprep born shard 12：planb4_u4c3_freezewin_40.v **line 33** rc=1 `Error: Unable to locate library planb4_u4c3_freezewin_s2 (while searching for a .vos file).`——红 .vo 确认缺（GAP-[SKIRTPREP]-4 预注册）〔errors/registry.json:81〕。
- inv119 W1 结构缺口：4 模块/11 边（cwb_wall_rs12 ×7·cwb_rs_induct_leaf_certs ×2·cwb_skirt_b128 ×1·cwb_skirt_b38 ×1）将结构性败 **12 个 staged consumers** 于首编（stage-dep.md:34-43·转引 registry :81）；同源先例＝炉 49014783946 DEP-PRECHECK kill。
- 伤情归类：cand-skirt-201 injury 行 2〔bank/distill-integration-20261219.md:47〕。

### 处方态

- **首编前 dep-precheck（零编译可执行）**：staged batch 每个非 stdlib `Require` 目标须解析到 staged＋main-tree 名集内活模块；未解析边 fail-loud 列表（module·edge count·consumer files）；实现形＝Require tokenizer＋name-set closure（`work/dep_precheck_round2.py` py_compile PASS 形·errors/registry.json:82）。

### 验证态

- **必要性双向实证**：类预注册（E10-c·inv119 findings/rsi-doctor.md:20）→病例落地（skirtprep born-leg 2026-12-18/19·registry :83）。
- **处方效果无炉证**：预检截红未在合格炉对答案（skirtfix 修波在途）→ `PROVISIONAL`。

### 适用签名

- born-leg staged batch 首编前；跨件 Require 边新增；回归性「Unable to locate library」红。

### 禁手清单

- 禁 staged 缺依赖件硬编（先补边或补件）。
- 禁红件无 stderr 捕获入 E 类（cand-skirt-201 P2 律·bank/distill-integration-20261219.md:48）。
- 禁以「编译后自然暴露」代预检（结构缺口可静态截）。

### 出处锚

errors/registry.json:78-85 · bank/distill-integration-20261219.md:44-49/:57-66（回流表行 3-10）。

---

## RX-09 · 语句面头形 lint（duplicated-header·E11）—— `PROVISIONAL`

**状态**：`PROVISIONAL`（病例落地；lint 截红效果待炉——预测 114→136·expires 2026-12-26）。

### 病灶态

- 五件 cwb_skirt_b84..b88（born shard 8）：rc=1 `Error: Syntax error: illegal begin of vernac.`——**重复头尾**：首个 Require 前裸 vernac（b84 line 25·b85-b88 line 24），红 .vo 全缺〔errors/registry.json:89〕。
- **判例核心**：gate4ext 对同五件全 PASS（born-sk8 11/11）而编译全红——**gates 扫的头面不是编译器读的头面**〔errors/registry.json:89·bank/distill-integration-20261219.md:48〕。

### 处方态

- **编前语句面扫描**：duplicated-header-closer signature 扫 staged pool——头闭合签名计数 >1＝红旗（`data/report-cand201-pool-verify.json` 形·errors/registry.json:90）。
- **证据律**：每条语句面编红必须带捕获 stderr 摘录＋S14 分类（content-red vs ambient-red）；content-red 禁提帽（timeout_change_law·RX-04 联动）；无摘录＝UNCLASSIFIED，tee 重燃后才可信类〔errors/registry.json:90〕。
- 静态签名 regex 判例形：`'leaf order. *)'` 计 2——全池仅此五件〔bank/distill-integration-20261219.md:47〕。

### 验证态

- 病例 2026-12-18 shard 8 落地（registry :91）；**lint 截红效果无炉证**（cand-skirt-201 P1 修复处方·114→136 预测·expires 2026-12-26 待对答案）→ `PROVISIONAL`。

### 适用签名

- born-leg 静态闸（gate4ext 等）PASS 后、首编前；任何「静态闸绿而编译红」件；born shard 池入场检。

### 禁手清单

- 禁信「静态闸过＝编译过」。
- 禁无 stderr 摘录归类。
- 禁内容红借提帽（RX-04 禁手联动）。
- 禁对五件式重复头尾手工点补不立 lint（一族机械伤须机械截）。

### 出处锚

errors/registry.json:86-92 · bank/distill-integration-20261219.md:44-49。

---

## RX-10 · 判据基准面律（rendition-pin·GAP-[PA002]-1）

**状态**：移除即复红形（假红实证＋dated 修正案闭合）。

### 病灶态

- 契约 pin 表 md5 钉在**盘面 rendition（CRLF）**而 origin/CI 消费 **LF blob 面**——同一内容两形 md5 必异；「gate 脚本 md5 对 pin」按旧 CRLF pin 执行**永久假红**：本波实测 4/8 MATCH＋5 rendition-mismatch，LF-STRIP-MATCH 10/10 零内容差〔bank/distill-obs002.md:21〕。
- 同族：gate7 闸脚本 pin 错源嫌疑（GAP-[MF002]-1）后经 pin-audit 勘为 rendition 面非钉错源〔bank/distill-obs002.md:22〕。

### 处方态

- 凡「md5 对 pin」类检查，**先勘 rendition 面**（本地盘生字节 vs 提交 blob 面）再判 match/mismatch；分叉即记 rendition，**不作内容漂移判**〔bank/distill-obs002.md:23〕。
- pin 表钉 **origin-blob md5（rendition-independent）**——dated 修正案 2026-12-17 落 contract（amendments :29·pin_face :34）；watch 终态判与 cand-005 判据③一律以 `data/pin-audit-002.json` measurements[].origin_blob_md5 为基准面〔bank/distill-obs002.md:21〕。

### 验证态

- **移除即复红形**：旧 CRLF pin 面 5 件恒假红实证（pin-audit-002 §三定谳·转引 distill-obs002 :21）；修正后 dated 修正案 2026-12-17 在 contract 生效（contract.json:29/:34）。
- 执行禁令（watch 终态判两禁令之一）：禁对契约 CRLF pin 判 md5〔advisory-obs002.md:95〕。

### 适用签名

- 任何 pin md5 对表（gate1..7 脚本＋blacklist＋baseline·contract.json:33-44）；watch 终态判据③；contract frozen 面完整性检查；自锚 anchors 核（self_anchor·contract.json:69）。

### 禁手清单

- 禁对 CRLF 盘面 pin 判 md5。
- 禁 rendition 分叉误判内容漂移。
- 禁 baseline 件脱离 pin 表对账（gate7_extract_baseline.json 已纳钉 contract.json:42·「六件 0/0」与「baseline md5 未变」必须同读——GAP-[PA002]-2 双席独立互证〔bank/distill-obs002.md:27〕）。

### 出处锚

bank/distill-obs002.md:20-23/:27 · contract.json:29/:33-44 · advisory-obs002.md:95 · mod-forensics-002.md:88-89（GAP 两道原旗）。

---

## 候补区（登记类·未立全链·升链条件注明）

| 类 | 名 | 现状 | 升全链条件 |
|---|---|---|---|
| E3 | inline-python-missing-import（PRB1 首跑 os 未导入） | open-class | 病例再落地＋ast-parse 预检形成处方态＋验证实证 |
| E4 | inline-def-syntax（PRB4 首跑 inline def 脚本错） | open-class | 同上（type-strip parse 干净检查在 doctor_signature·registry.json:34） |
| E7 | blind-push-non-fast-forward（PRB4 窗口盲推被拒） | open-class·**正典面已承载**＝CANON §一 P1 对齐先行（CANON.md:10「non-fast-forward＝重对齐，禁盲推」） | 独立处方条目候补；R4 引用可暂引 CANON P1＋本行 |
| E9 | unguarded-read-of-live-written-file（OBS001 gate 撞 sentinel 写窗·Windows sharing/BOM） | fixed 2026-12-17（OBS001 gate patched·dated block·registry.json:75） | read-guard 律（try/except＋utf-8-sig＋信息面降级）升全链需补 post-fix 绿证 |

—— prescriptions.md v1 落盘 2026-12-19 · rx-librarian 铸 · 素材锚全表见 findings/rx-librarian.md ——

---


---

## dated-correction 2026-12-19（registry-style append-only·v2 重打）

- RX-03 白皮书锚更正（承 canon-reviewer 实测面）：「§21.14」正本＝D:/ComplexAnalysis/ConstructiveWorld-Set/docs/ci-ops-whitepaper-universal.md L424（md5 d2caecbba8d748d98587e476cecc1527）。attn/CI_Set.staging.md 系 20261129 旧索引件非正本；D:/CI_Set.md 与 D:/CI_Main.md 实测不在盘——处方引用面若指它们＝死引，一律改指上述正本路径。
