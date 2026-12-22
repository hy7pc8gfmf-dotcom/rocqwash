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
| RX-11 | NETRED 净面三栈差分＋受控重钉（net-heal） | E13（artifact 首跳端点窗·ETIMEDOUT 族·WAVE-ORDER-FIXUPLOAD-001 入册） | `PROVISIONAL` | 本席 20261220 实测复验全绿（ls-remote 连 2 过·三栈一致）；升正典条件＝FIXUPLOAD 复烧炉 step16/18 上传面 success |
| RX-12 | yml 上传步 ARTIFACT 客户端 env 注入律（upload-window bridge） | E13（同 RX-11 病案的 yml 面硬化腿·WAVE-ORDER-FIXUPLOAD-001 R4「yml 传参接线」） | `PROVISIONAL` | 炉实例无——待 FIXUPLOAD 复烧炉 step16/18 上传面 success（R7 验证炉）；旋钮为 toolkit 官方面（config.ts）＋社区实证（#642/#527/#623） |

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

---

## RX-11 · NETRED 净面三栈差分＋受控重钉（net-heal）—— `PROVISIONAL`（dated 入库 2026-12-20·net-repair 席·FIXUPLOAD-001）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」。RX-01..RX-10 无网络面处方（rx-librarian 全表实读·prescriptions.md:14-23 原表零 NETRED/hosts/ETIMEDOUT 词）。索引头注「10 条」系 v1 原文不回改（append-only·现 11 条）。

### 适用签名

净面红族：artifact 上传 `Failed to CreateArtifact: ETIMEDOUT`（首跳 API 未达）／`git ls-remote` 443 超时／github.com 或 api.github.com 探活死／results-receiver 端点窗——凡 R6 推送前置 NET-HEAL 场景。

### 判例三段链

- **病灶态**：run 50468934167 attempt1 step16（vo-trust-cache-set-windows·3199 件）＋step18（coqchk-logs·144 件）双双 `Failed to CreateArtifact: Unable to make request: ETIMEDOUT`（各 21 秒连接超时＝CreateArtifact 首跳 results-receiver API 未达；同炉 step12 同端点 15:24Z success→17:35Z 死＝端点轮换窗）〔WAVE-ORDER-FIXUPLOAD-001.md:4·转引主会话日志 zip 5999 行全读定谳〕；波令铸时点 github.com:443 TIMEOUT〔WAVE-ORDER-FIXUPLOAD-001.md:6〕。
- **处方态**：①先诊后炮＝net_diag diagnose（MCP 面·三路判别·桥劫检查先行）②pool 择 hot（curl --resolve 逐候选）③三栈差分＝MinGW curl --resolve（不读 hosts·只证 IP 本体）×System32 curl（Windows 解析器真读 hosts·remote_ip 择行证据）×IWR（.NET 真读 hosts·浏览器路真值）④受控重钉＝net_diag repin（elicitation identifier=目标 IP 逐字·marker 块追加不覆盖·git curloptResolve 双键·审计账 rocqwash/docs/net-diag-audit.jsonl）⑤net_heal 三行活 IP 块追加（20.x 禁钉·配方 v2）＋results-receiver 自有域解析并钉（禁跨域错钉）⑥双清＝ipconfig /flushdns ×2 ⑦复验＝socket＋hosts 路三栈＋**direct ls-remote 连 2 过（GIT_CONFIG 洗净·20s timeout·裸取 rc）＝唯一判活判据**。
- **验证态**（本席 20261220 实测卷·findings/net-repair.md）：池 8 候选 7 hot（140.82.112.3/113.3/114.3/116.3/20.205.243.166/20.27.177.113/20.200.245.247 全 200·140.82.121.3 cold）；MinGW 15/15 连发 200（5 候选×3 streak≥3）；System32 hosts 路 github 3×200@140.82.114.4＋api 3×200@140.82.112.6；IWR 双 200；repin 释放（22:21:02Z·hosts-pin changed＋curloptResolve github.com:443:140.82.114.4）；双清毕；终验三 socket OPEN＋hosts 路 200/200/404（results-receiver 404=根路径无资源之活签名）＋ls-remote rc=0×2。**钉寿命小时级·深窗期允许复红→复红即重跑本处方**；升正典条件＝FIXUPLOAD 复烧炉 step16/18 上传面 success 实证（R7 验证炉）。

### 禁手清单

①新钉 IP 禁信——换钉必实测 3×200 连发（E-STAGING-2006 判例一）②GitHub 池 20.x 段禁钉（配方 v2 现行律）③跨域错钉禁——results-receiver 禁钉 github.com 池 IP、反之亦然（自有域真解为唯一候选源）④单行改钉禁——残留死行致解析器择行翻车；旧行以 `[superseded …]` 注释保全不删除 ⑤DNS 应答禁作判据（只作候选源）⑥管道取码禁（`ls-remote | head` 的 $? 是 head 的）⑦死窗内 rerun/push 禁（attempt 连坐·#291 判例）⑧ghproxy 只许 fetch 侧兜底·禁硬闯（探活判活以 direct 为准）⑨hosts 写测演练禁触真盘（ROCWASH_HOSTS_PATH 重定向 temp）——真盘写入仅限本处方授权修复面。

### 出处锚

卡族：`ConstructiveWorld/演变/经验/cards/E-STAGING-2006-NETRED-REPIN.md`（判词三条）＋`E-STAGING-NETRED-ROOTCAUSE-HOSTS-PIN-20261015.md`；技能：`skills/rocqwash-net-ops/SKILL.md` §二五族表/§三五律/§四 repin 纪律；波令：`findings/WAVE-ORDER-FIXUPLOAD-001.md:4-9`；正典：`CANON.md:20-30` §二 R4/R5/R6；实测卷：`findings/net-repair.md`（本席·20261220）。

—— RX-11 落盘 2026-12-20 · net-repair 席铸 · PROVISIONAL 待 R7 验证炉 ——


---

## RX-12 · yml 上传步 ARTIFACT 客户端 env 注入律（upload-window bridge）—— `PROVISIONAL`（dated 入库 2026-12-20·yml-hardener 席·FIXUPLOAD-001）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」。RX-01..RX-11 无 yml 上传步硬化处方（RX-03 系 gate 脚本 env 注入·病类 E2，非本症候；RX-11 系机器层净面重钉，非 yml 层）；WAVE-ORDER-FIXUPLOAD-001.md:7 R4 明列「yml 传参接线〔若诊断指需〕＋上传承试裁定」腿。索引头注「10 条」系 v1 原文不回改（append-only·现 12 条）。

### 适用签名

`actions/upload-artifact@v4+` 步（results-receiver 端点族）撞**间歇性** CreateArtifact 首跳 ETIMEDOUT／上传面瞬时失败——同 run 有同端点成功读数（窗活侧旁证）或同 sha 重跑即愈判例在案者。**永久断／DNS 死钉／桥劫不适用**（归 RX-11 净面族·先诊后炮）。

### 判例三段链

- **病灶态**：run 50468934167 attempt1 step16（vo-trust-cache-set-windows·3199 件）＋step18（coqchk-logs·144 件）双双 `Failed to CreateArtifact: Unable to make request: ETIMEDOUT`（21s 连接超时·首跳未达）；同炉 step12 同端点 15:24Z success→17:35Z 死＝端点轮换窗；attempt2 同 sha 全绿＝间歇窗非永久断〔WAVE-ORDER-FIXUPLOAD-001.md:4〕。
- **处方态**：对红件上传步（本案 step16/18）注入 artifact 客户端**官方旋钮**（actions/toolkit `packages/artifact` `config.ts` 正式配置面·RELEASES.md 列名）：`ACTIONS_ARTIFACT_RETRY_ATTEMPTS=8`（默认 5·加宽内建重试广度）＋`ACTIONS_ARTIFACT_RETRY_MAX_SECONDS=60`（默认 30·退避上限提到 60s＝内建指数退避窗桥接分钟级短窗）＋`ACTIONS_ARTIFACT_UPLOAD_CONCURRENCY=10`（默认 5·#642 维护者原文建议值·传输面并发）。落形＝`data/yml-hardening-001.patch`（恰两步·insert-only·24 行·`git apply --check` rc=0＋apply 后 cmp 逐字节 PASS·base/mod 双 YAML 解析过）。
- **验证态**：**无炉（如实登记）**——旋钮消费须 upload-artifact@v7 进程实读 env；升正典条件＝FIXUPLOAD 复烧炉 step16/18 上传面 success 且 env 生效行在炉日志可证（R7 验证炉）；深窗（半小时级）本处方不治——窗桥仅分钟级，深窗仍走 RX-11＋同 sha rerun-failed-jobs 候烧（Rx-B·NETRED 死窗禁触发律）。

### 禁手清单

①禁第三方 retry wrapper action（nick-fields/retry 包不了 JS action＝servo/servo#36143 实证；Marketplace upload-artifact-retry 系未审第三方＝供应链扩面）②禁 curl/Twirp 手写上传重实现（机制分叉·非最小 diff·禁自由发挥）③禁 self-rerun 步（死窗内自动 rerun＝attempt 连坐·#291 判例·NETRED 律⑦）④禁单档化预压缩（失败点首跳未达传输面＝Rx-C 不适用；且 macOS 收割端 `scripts/vo_sync_once.sh:66-71` 解包后 `find -name '*.vo'` 逐件 cp——嵌套档零命中且 ：70 先删本侧缓存＝清缓存事故·本席实读定谳不兼容）⑤禁 `ACTIONS_ARTIFACT_TIMEOUT` 注入（无本案实证；连接超时系 OS 层非客户端层·且提帽拉长挂起窗）⑥env 值非实证不改——10 系 #642 维护者原文；retry pair 系官方旋钮窗桥推算参数，改动须带新判例。

### 出处锚

社区：actions/toolkit `packages/artifact/src/internal/shared/config.ts`＋`packages/artifact/RELEASES.md`（官方旋钮面）；upload-artifact issues [#642](https://github.com/actions/upload-artifact/issues/642)（间歇失败→维护者建议 concurrency:10）＋[#527](https://github.com/actions/upload-artifact/issues/527)（macOS 挂起→同一旋钮治愈）＋[#623](https://github.com/actions/upload-artifact/issues/623)（自托管小文件海量→同族）＋servo/servo[#36143](https://github.com/servo/servo/issues/36143)（JS action 不可 run 包裹＝禁手①依据）；波卷：`findings/research-fixupload.md` §二/§三（三源检索）＋`findings/WAVE-ORDER-FIXUPLOAD-001.md:4-9`；正典：`CANON.md:20-30` §二 R4/R5；前例：RX-03（yml env 注入正形·炉验）＋RX-11（同病案机器层腿）；patch 实测：`data/yml-hardening-001.patch`＋`data/origin-main-set-ci-core.yml`（origin/main@curl REST GET 20261220）＋`data/origin-main-vo_sync_once.sh`（消费者实读）。

—— RX-12 落盘 2026-12-20 · yml-hardener 席铸 · PROVISIONAL 待 R7 验证炉 ——


---

## RX-13 · gate7 fp 账铸出传参接线（--baseline-out yml 传参律·fp-skip 触发面闭合）—— `PROVISIONAL`（dated 入库 2026-12-20·push 席铸·FIXUPLOAD-001）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」；处方素材＝`findings/diag-fpskip.md` §五 Rx-A（诊断席定谳·本席按素材铸条目·禁自由发挥边界＝逐字取材）。RX-01..RX-12 无 gate7 传参接线条目；`findings/diag-fpskip.md` §五 约束登记明示「修席须先成 dated 新处方引本文件为处方素材」。

### 适用签名

gate7 v4 驱动（GATE_VER=`g7fp1`·`scripts/gates/gate7_extract_run.py`）在 yml 中只传 `--extraction-dir` 而**全 yml `--baseline-out` 零出现** ⇒ 炉上永不铸 fp 账（L581-586 闸：`--baseline-out` 缺席＝绿炉也只打 `GATE7-BASELINE-NOT-WRITTEN` 同源律面）⇒ 无晋升件 ⇒ committed baseline 零 `closure_fp` ⇒ fp-skip 永不触发（持久缺口＝diag §四嫌疑③·rootCause 持久层）。

### 判例三段链

- **病灶态**：cd47eac 炉（run 50468934167）旧驱零 skip 面＋23002fb 炉（run 50472643022）新驱但 yml 未传 `--baseline-out` ⇒ 两炉日志面零 `SKIP closure-fp` 行·零 `GATE7-BASELINE-WRITTEN` 行〔diag-fpskip.md §三 两炉日志面＋§二·4 代码闸·L353-361/L693-703 赃证〕。
- **处方态**：最小 diff 四插行（`data/yml-hardening-001.patch` 同卷另录·驱动零 diff）：①windows 道 gate7 命令 `--extraction-dir extraction/ \` 后插 `--baseline-out extraction/gate7_extract_baseline.next.json \`（set-ci-core.yml@bd49c4d L360 后）②windows 上传步 `gate7-extraction-windows` path 块 `extraction/rounds/**` 后插同件（L378 后）③mac 道同形（L703 后）④mac 上传步 `gate7-extraction-macos` path 块同形（L717 后）。**安全性**：RED 炉驱动自拒写账（L582-586 `GATE7-BASELINE-NOT-WRITTEN`）＋上传步 `if-no-files-found: ignore` ⇒ 账件只可能在绿炉落盘；yml 不触 gate-script/blacklist 钉表 ⇒ 不触 no_gate_weakening（contract.json invariants 原文）。
- **验证态**：**无炉（如实登记）**——预期读数（diag §五 对答案律）：本波修复件过闸后第一绿炉＝`skip=0 cold=1599`＋`GATE7-BASELINE-WRITTEN` 行＋账件在 artifact；头前进（Rx-C 晋升）后的第二炉＝`skip_hits>0`。升正典条件＝晋升后第二炉 `SKIP closure-fp=` 行炉日志实证。

### 禁手清单

①**驱动零 diff**（v4 代码已全·gate7_extract_run.py 在钉表 a790ce40…·动即触钉漂移面·diag §五约束登记）②rounds 账种子禁用（Rx-B 否决·账无 `closure_fp` 字段·diag §二·5 代码钉死）③GATE_VER 禁 bump（纯增量禁 bump·L126-130 bump 律）④**头前进/晋升（Rx-C）本波禁施行**——归兄弟下一轮·绿炉账件落地后按 diag §五 Rx-C 全步走（下载→验行→sha256 核→byte-identical 晋升→同件重钉→CANON §一 P1-P8 推送）⑤diff 断言只许 yml 恰一处文件（四插行·+28 行硬数·staged 数断言承载）⑥禁改 `--skip` 豁免面（与 fp-skip 启用无关·仅 mac 豁免道在传）。

### 出处锚

处方素材：`findings/diag-fpskip.md` §二（v4 触发前提链 L326-339/L462-467/L483-494/L581-602/L604-611 行号锚）＋§四（三嫌疑裁决表）＋§五（Rx-A/Rx-B/Rx-C）；代码正本：`scripts/gates/gate7_extract_run.py`@bd49c4d（md5 fd57bd063010dcc7271dc5984a6b3a7f）；yml 正本：`.github/workflows/set-ci-core.yml`@bd49c4d（blob md5 4dd721a0b1676cdb338fda24df77dfce）；波令：`findings/WAVE-ORDER-FIXUPLOAD-001.md:5-8`（F2 三嫌疑＋R4「yml 传参接线」）；正典：`CANON.md:26-29` §二 R4/R5/R6；同病案腿：RX-11（机器层净面）＋RX-12（上传步硬化）。

—— RX-13 落盘 2026-12-20 · push 席铸 · PROVISIONAL 待晋升后第二炉验证 ——


---

## RX-14 · workflow_dispatch input 门形 opt-in 律（E14·mac 观察档门形族）—— `PROVISIONAL`（dated 入库 2026-12-20·接管席·MACOFF-001 波后义务）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」；R4 机检载体＝commit 48af0a8 尾注 `Rx: E14-mac-gate-opt-in`（push-macoff.md §三·引用号指本条＋errors/registry.json E14 同案）。RX-01..RX-13 无 yml 门形条目（RX-12 系上传步 env 旋钮·非门形）。

### 适用签名

- yml 面任何以 `workflow_dispatch` inputs 门控的 job lane；症候＝push 事件下该 lane 被意外激活（pending/排队/烧机）或「input 有 default」类 commit 词与 yml 实面不符（cd47eac 词面病）。

### 判例三段链

- **病灶态**：run 50552036964（push@62d29f8）coq-build-macos 面 pending 非 skipped＝苹果侧激活实锤；根因＝`if: ${{ inputs.skip_mac != true }}`（opt-out 形）——push 事件 inputs 空 → 判 true → 每推必激活；cd47eac commit 词「default skip_mac to true」未落地（input 无 default·diff 3 hunks 全在 upload/gate7 区＝病自 cd47eac 起就在）〔WAVE-ORDER-MACOFF-001.md R1 定谳·push-macoff.md §二 单 hunk 旧面逐字〕。
- **处方态**：永不随 push 激活的 lane 一律 opt-in 形 `if: ${{ inputs.macos_only == true }}`（push 永不激活·显式 dispatch 且 macos_only=true 才烧）；恰一行 diff＋yaml 双侧解析断言（恰 1 delta 路径 `.jobs.coq-build-macos.if`·push-macoff.md §二③④）。门形编审面见 errors/registry.json E14 doctor_signature（yml-scan：枚举凡含 `inputs.` 的 `if:` 逐 lane 分类 opt-in/opt-out 对意图面）。
- **验证态**：per-lane 活体实证＝tip 炉 run 50559883057 @0acb5b9（L620 opt-in 行逐字在·SEEDX insert-only 零损）macOS observation job **completed skipped**（jobs-api 2026-12-20T05:01Z 接管席直读）＋windows 认证面照常；**升正典条件＝tip 炉全炉 success 终态（四证齐·MACOFF 判据换乘 watch-macoff.md §二）**。

### 禁手清单

①禁 opt-out 形（`!= true`／缺席即真）驻留永不随 push 激活的 lane——push inputs 恒空必判 true ②禁「commit 词有 default」当「yml 实面有 default」（词面≠实面·cd47eac 判例）③禁以取消炉（50552036964 cancelled）代修复证据——修控行为面唯活体炉承载 ④禁在无 yml 双侧解析断言下改门形（恰 N delta 路径断言·P2/P3 面）⑤mac 观察档禁改为 push 默认激活（用户裁定 20261219 正形＝opt-in 观察档）。

### 出处锚

errors/registry.json E14（同案 dated append 2026-12-20）·findings/WAVE-ORDER-MACOFF-001.md（R1 定谳＋处方用户裁定原文）·findings/push-macoff.md（§二 单 hunk＋yaml 断言·§三 commit 48af0a8 尾注·§四 P4 死窗留痕）·findings/watch-macoff.md（§二 判据换乘 tip 炉制·L620 逐字）·findings/patch-macoff.md＋data/macoff-001.diff（恰一行 diff 实体）。

—— RX-14 落盘 2026-12-20 · 接管席铸 · PROVISIONAL 待 tip 炉 success 终态升级 ——


---

## RX-15 · instant-start-lane checkout must fetch by ref name（PROVISIONAL·dated 2026-12-20·rem 波主）

- 病灶态：本地自托管道合并瞬间 checkout 按 run SHA 取（actions/checkout 默认）→ 复制窗内 `not our ref` 三连败（rocqwash runs 50478393365／50601985420·E15）。
- 处方态：该道 checkout 钉 `ref: refs/heads/main`（分支引用恒物化·lag-safe；rocqwash PR #247 ci.yml selftest-local 步 +ref 行）。
- 验证态：**待修复后炉本地道全绿即升正典**（现 provisional）。
- 禁手：instant-start 道禁裸 SHA fetch；托管道（排队＞复制延迟）可维持默认。
- 出处：E15（errors/registry.json）＋rocqwash PR #247。


---

## RX-16 · workflow_run 工作流内禁用 github.token 做 ref 写操作（PROVISIONAL·dated 2026-12-20）

- 病灶态：selfheal（workflow_run 触发）stable 推进步用 github.token PATCH ref → GitHub 强制只读 → 404 refused（端点换什么都一样·E16）。
- 处方态：二选一——①ref 写步改用 repo secret PAT/App token（如 secrets.STABLE_PUSH_TOKEN）；②把写腿迁入 push/dispatch 触发的工作流（该类 github.token 自带写）。
- 验证态：待 lane owner 落其一且一个全绿 main 后的 selfheal 炉 stable 腿成功推进即升正典。
- 禁手：permissions: contents: write 块对 workflow_run 无效（GitHub 策略性只读·非配置错）；改端点路径不解决（E16 实证双端点皆 404）。
- 出处：E16＋用户 token 差分实证（user 200 / github-token 404·2026-12-20）。


---

## dated-correction 2026-12-20（RX-15 升正典·接管席·06② 职权面）

- **RX-15 验证态满足，去 PROVISIONAL，升正典**：PR #247 merged（rocqwash main=53b9748·E15 durable 修法落岸）＋首个 post-merge CI 炉 **run 50618602443 @1f0f1793 五 job 全绿**（2026-12-20T11:36-11:47·含 **Self-test suite (Windows (local self-hosted))** 本地道 success 11:36:22→11:46:55）——升格凭据两腿齐（handover 06② 条款原样）。

---

## RX-17 · git-data ref 更新端点律（stable-channel move 支 404 族）—— `PROVISIONAL`（dated 入库 2026-12-20·接管席·R4 先成处方再修律）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」；病案＝errors/registry.json **E17**（self-heal 炉 50621068901·job 156198617409）。

### 适用签名

- git-data ref 更新族（stable tag/滚动 ref 类）炉红：refused JSON 带非空 `stable_target`＋`the ref update returned HTTP 404`＝本族；GET ref 404 且 stable_target 空则非本族（ref 缺席走 create 支）。

### 判例三段链

- **病灶态**：self-heal 炉 50621068901（@1f0f1793）stable_channel.py --move→refused HTTP 404·stable_target=251badad…非 None＝move 支实锤；script :102 move 支 PATCH `git/tags/stable`＝tag-OBJECT 端点（GET 语义）·PATCH 非法路由→404；权限面排除（job token Contents:write 在案）〔E17 案全链〕。
- **处方态**：move 支 PATCH 端点一行修 `git/{0}` → `git/refs/{0}`（ref 端点正形·与 create 支 POST `git/refs` 同族对仗）；create 支零触碰。
- **验证态**：**无炉（诚实登记）**——现 stable==main 绿头（1f0f1793·外部 bootstrap 手补已到位）→下一炉 decide=hold 不走 PATCH＝rerun 不验本处方；**升正典条件＝下一个新绿头（main 前进后）self-heal 炉 move 落岸读数**（`action=move`→`landed_sha` 在 JSON·exit 0）。

### 禁手清单

①禁手动 tag 推进替代脚本通道（stable channel 语义＝唯脚本机械推进·手补只许 bootstrap 一次性且 dated 登记——本日 bootstrap 已登记）②禁动 create 支（POST git/refs 正形·v3-create-on-absence selftest 向量在案）③禁以 rerun 红炉代验证（hold 分支 exit 0≠move 支验）④禁权限面再查绕路（E17 已排除权限假说·fail-loud 读数在卷）。

### 出处锚

errors/registry.json E17 · job 156198617409 log（16,728 B 在卷 work/takeover-20261220/rocqwash-selfheal-fail.log）·stable_channel.py:102（main@1f0f1793 现版未修·raw 在卷 stable_channel_now.py）·tags/stable 现值核（1f0f1793·2026-12-20T12:2xZ）。

—— RX-17 落盘 2026-12-20 · 接管席铸 · PROVISIONAL 待下个绿头 move 落岸 ——


---

## dated 升正典块 · RX-11/RX-12/RX-13（2026-12-20·接管席·R7 验证实证在卷）

> 依 CANON §三「升正典处方须获验证炉实证」＋各条升正典条件逐条核销：

- **RX-13（fp-skip 激活链）→ 正典**：升正典条件「晋升后第二炉 `SKIP closure-fp=` 行炉日志实证」**已满足**——激活炉 run 50608879917 @8ae92b7（job 156160442683 log 822,116B 在卷）：`GATE7 [n/1599] <module> SKIP closure-fp=<fp>` 行族铺卷＋`GATE7-BASELINE-WRITTEN … skip_hits=1560/1599`＋`GATE7-GREEN: no extraction-execution regression (modules=1599)`。**诚实注**：本炉 conclusion=failure 系 E13 窗连坐（上传红→job failed→success() 门跳 coqchk→gate2 BANNER-ABSENT·四环链验尸卷 findings/autopsy-activation-50608879917-20261220.md）——E12/E13 律「基建 upload 红不计入门/认证判定」适用，gate7 判定面成立；COQCHK 腿候 rerun 补齐。八重件照烧（跳过前提不成立·移交票 handoff-rc9-heavy8-20261220.md）＝门时长坍缩边界如实。
- **RX-12（yml 上传步 ARTIFACT env 旋钮）→ 正典**：升正典条件「复烧炉 step16/18 上传面 success 且 env 生效行在炉日志可证」**已满足**——验炉 run 50559883057（62d29f8+ 面·env 块落岸后首全绿炉）：step16 vo-trust-cache 上传 success（Uploaded bytes 75184473→finalized）＋tree-stats success；env 生效行（`ACTIONS_ARTIFACT_RETRY_ATTEMPTS: 8／RETRY_MAX_SECONDS: 60／UPLOAD_CONCURRENCY: 10`）在 50559883057 与 50608879917 两炉日志 upload-artifact@v7 with/env 组均可证。
- **RX-11（net-heal 净面重钉）→ 正典**：升正典条件同上炉证——50559883057 上传面 success 实证＋本日多窗实测（死窗/活窗多轮翻转·net-repair/net-promote 两卷 repin 后 ls-remote 连 2 过判活判据反复实弹）。
- **E13 族连坐新知（不成新类·知识面入档）**：「上传步红→job failed→success() 门跳 coqchk→gate2 GATE-BANNER-ABSENT 连带」全链四环（50608879917 验尸卷四环铁证）——硬化候选二件：①set-ci-core.yml coqchk 步 `if: always()` 化 ②上传步 continue-on-error——**FROZEN 面→FIXG5 型修波＋CONF 候裁**（并催办清单·现九项）。


---

## RX-18 · 提取写侧捷径设计律（Tier-SKIP 分层指纹＋原子晋升＋红线底线）—— `PROVISIONAL`（dated 入库 2026-12-21·派发席·wave SETCI-RSI-EXTRACT-DESIGN-001·用户裁六条）

**病礈态**：提取阶段每炉全冷——fp-skip 未分层：600KB 大件（≈1h/炉）与秒级小件同机同规，簿记固定账在小件上倒亏；提取产物沙箱生成后复制副本落缓存（重复工＋撕裂件风险）；CI 提取阶段做内容级重验（与上游 .vo 四门重复支付）。

**处方态**（用户裁六条·CI_Set §八 E-1..E-6 正典·v1.16）：
1. **E-1 Tier-SKIP**：ml≥30KB 或上轮提取≥60s → closure-fp 注册＋不变即跳＋门过覆写基线（600KB 件=头号锚点）；
2. **E-2 Tier-REDEXTRACT**：小件每轮重提取·md5 照登台账·不设跳过机器；
3. **E-3 原子晋升**：staging 同卷→门过→rename 入 `extraction/modules`（撕裂件永不入库·禁直写缓存）；
4. **E-4 红线底线**：任何体量首烧编译通过（首烧=唯一强制验证点·豁免的只是指纹机器）；
5. **E-5 内容重验上移**：CI 提取阶段不做内容级重验（ml=已认证 .vo 确定性函数）；
6. **E-6 span 计量台账**：阈值定标器＋overlap 归因（前置件）。

**禁手清单**：直写缓存（撕裂中毒+绕门）；小件上指纹机器（簿记倒亏）；帽烧静默吞（响红进 triage·帽=熵断器非调度量子）；豁免首烧编译（红线）。

**验证态**：`PROVISIONAL`——升正典条件=Tier-SKIP 落地炉实证三件齐（600KB 锚点件 SKIP 行＋帽烧归零＋首烧编译收据）。锚：CI_Set §八／卡 E-CI-EXTRACTION-TIERSKIP-ATOMICPROMO-20261221／cw-ci-sop §6·J／社区对标五轴（fiat-crypto/dune 基准·四轴严格高于社区·用户判据 20261221 准设）。

—— RX-18 落盘 2026-12-21 · 派发席铸 · PROVISIONAL 待 Tier-SKIP 落地炉实证 ——
---

## dated 升正典块 · RX-18（2026-12-21·派发席·炉四四证实锚·升正典条件三件齐核销）

**RX-18（提取写侧捷径设计律·Tier-SKIP 分层指纹＋原子晋升＋红线底线）→ 正典**：升正典条件「Tier-SKIP 落地炉实证三件齐」**已满足**——炉四 run 50745713072 @a609d6f7（A+B 首炉·head 含 A 规则驱动器+LW3 Qed 封印+CONSTRAINTS §3 政策行）**四证全绿**：①`GATE7-GREEN modules=1615`＋`GATE7-BASELINE-WRITTEN skip_hits=1558/1615`（SKIP 行族铺卷·A 规则代际新基线铸出）②**帽烧归零**（八重件 240min/炉→gate7 全程 1h48m 零 TIMEOUT·pre-A 对账=b34→b40→b42 精确 30min/件）③首烧编译收据（16 落岸件 born rc0＋LW3FamScale 568.3s/LW3JointFill 171.3s 消费者链 rc0）。伴随实证：GATE5 CLEAN（pn2/pn6 墙未复发）＋GATE4/GATE6 GREEN。锚：CI_Set §九/v1.17＋§九收官补记·卡 E-CI-EXTRACTION-SCOPE-PROGRAM-ONLY-20261221·CONSTRAINTS §3 dated 政策行（a609d6f7 在库）。

—— RX-18 升正典 2026-12-21 · 派发席铸 · 炉四四证实锚核销 ——

---

## RX-19 · 提取范围政策（A 规则程序常量名单＋B 证明 Qed 封印）—— `PROVISIONAL`（dated 入库 2026-12-22·R2-prescriptions 席·SETCI-RSI-RSIREV-001）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」；内容锚＝SHARED-BRIEF-RSIREV-20261222.md §2 L1/L2（唯一内容源·禁自造）＋EXP-20261221-0088（提取范围政策＋数字面量爆炸＋帽烧尸检·rocqwash docs/exp-ledger.jsonl 追加账）。RX-01..RX-18 无提取名单面处方（RX-18 系提取写侧捷径 Tier-SKIP 分层指纹设计律·非名单过滤面）。

### 适用签名

- Separate Extraction 名单编审面（驱动器名单行编审）；症候＝证书面证明常量（Theorem/Lemma/Corollary/Proposition/Example）入名单→巨数 N 字面量术语图代码生成遍历帽烧；伴诊签名＝coqc stderr 零字节＋driver.v 30min 级 mtime 间隔＋帽杀 rc=-9（E20 doctor_signature 同案·R1 席随批铸）。

### 判例三段链

- **病灶态**：证书面证明常量入 Separate Extraction 名单→OCaml 像=__ 无运行时内容，而代码生成遍历巨数 N 字面量术语图（factorial 260k≈147 万位·百万构造器节点）——30min/件×8=240min/炉 纯烧帽墙（pre-A 活证据链 b34→b40→b42 mtime 精确 30min 间隔）〔L1/L2·EXP-20261221-0088〕。
- **处方态**：①**A 规则**＝提取名单过滤为**程序常量**（Definition/Fixpoint/Function/Instance/Record），**证明常量出范围**（Theorem/Lemma/Corollary/Proposition/Example）——提取=代码生成·证书非代码·证书证据=内核 Qed 本身；②**B 封印**＝透明 Defined vm_compute 证明→Qed 封印（透明证明体=全归一化计算项·提取遍历即爆炸源·lw381_rev_* 八条实证 rc0）〔EXP-20261221-0088 配套 B〕。
- **验证态**：炉四 run 50745713072 @a609d6f7 四证全绿——gate7 skip 1558/1615＋GATE7-BASELINE-WRITTEN（A 规则代际新基线铸出）＋gate7 全程 1h48m 零 1800s 帽烧（对照 pre-A 精确 30min/件）＋compiled=3 skipped=1612 fail=0〔SHARED-BRIEF §6 D-ab 炉四四证证据块〕。本条入库时点标 `PROVISIONAL`——升正典核销＝dated 升正典块职权面（RX-18 前例·派发席铸），非铸席本波职权。

### 禁手清单

①证明常量回名单禁（证书面入名单=帽烧复辟·L1 判例）②透明 Defined vm_compute 证明禁（B 封印律·lw381_rev_* 八条实证）③gate7_extract_baseline.json 注 stock 禁（伪绿洗白通道·RX-01 禁手⑤同源）④首烧编译豁免禁（RX-18 E-4 红线底线联动）⑤帽烧静默吞禁（响红进 triage·帽=熵断器非调度量子·RX-18 禁手同源）。

### 出处锚

SHARED-BRIEF-RSIREV-20261222.md §2 L1/L2＋§6 D-p②/D-ab · EXP-20261221-0088 · errors/registry.json E20（同案兄弟条目·R1 席随批铸）· RX-18（写侧捷径设计律·分层指纹面）· 炉四 run 50745713072 @a609d6f7。

—— RX-19 落盘 2026-12-22 · R2-prescriptions 席铸 · PROVISIONAL 候升正典核销 ——

---

## RX-20 · dep 链分区＋单发持续炮（链主串行单槽·L4/L5）—— `PROVISIONAL`（dated 入库 2026-12-22·R2-prescriptions 席·SETCI-RSI-RSIREV-001）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」；内容锚＝SHARED-BRIEF-RSIREV-20261222.md §2 L4/L5（唯一内容源·禁自造）＋§6 D-n 四升级裁决链（升级一/二/四）＋EXP-20261221-0089（guard 并发死锁面）。RX-01..RX-18 无 dep 编制面/开炮纪律面处方。

### 适用签名

- 多席 dep 闭包波编制面（按件 vs 按链分区裁定）；大炉终态后热 bounce 帽杀重试循环（96-97C 积热地板·guard 占空 20-25%）；伴诊签名＝≥2 席 guard 同时冷却挂起＋全机 LoadPercentage 持续>阈＋零 coqc 诊断（E19 doctor_signature 同案·R1 席随批铸）。

### 判例三段链

- **病灶态**：dep 席按「件」分区→共享闭包链（zzm1_gauss→…→laur_extract→step/build_n*）被 4 席并行互编译互踩——最后写者胜＋截断废件 bad object＋90 coqc 同树三证（升级四 w-dep-24·波设计缺陷派发席认领）；叠加热 bounce 占空比不收敛定律——占空 20-25%×帽杀零检查点（coqc 无检查点·每杀从零）＝重试永不收敛（12 发零累积实证·升级二 w-dep-20）〔L4/L5〕。
- **处方态**：①**按链分区**＝依赖闭包席按「链」分区禁按「件」分区——链主串行单槽（一席一链一次权威链炮·链锁文件·兄弟席停链守候·链 rc0 收据全链共享·升级四裁 w-dep-24 链主任命）；②**单发持续炮**＝大炉终态后单发持续炮 2700s 一次到底（禁中途重试）·弹则 DEFER+GAP（判据链三件齐：guard 挂起日志＋有效算力未收敛＋stderr 零诊断·升级二裁 45min 单发长炮＋DEFER 兜底）〔L5〕。
- **验证态**：`PROVISIONAL`（候链主串行收口炉证·D-p③）——收口通路＝DEFER 两轮协议（D-aa：一轮=本波 QUALIFY-DEFER+GAP·二轮=修复波链主串行＋单发持续炮 2700s＋帽延逐错轮制·仍弹=终局 DEFER 三色账）。

### 禁手清单

①dep 闭包按件分区禁（链=唯一编制单位·升级四判例）②兄弟席动链禁（链主串行单槽·链锁文件在位·停链守候）③帽杀中途重试禁（热 bounce 不收敛定律·单发持续炮 2700s 一次到底）④单席自造裁决禁（改帽/改闸/改编制=派发席职权·升级席证据链三件齐→裁决即生即效·D-x 五件套形）⑤DEFER 记失败禁（DEFER 非失败=行动序原料·GAP=下一波工单·D-aa）。

### 出处锚

SHARED-BRIEF-RSIREV-20261222.md §2 L4/L5＋§6 D-p③/D-n/D-x/D-aa · EXP-20261221-0089 · errors/registry.json E19（同案兄弟条目·R1 席随批铸）· RX-04（超时提帽 S14 律·帽面联动）。

—— RX-20 落盘 2026-12-22 · R2-prescriptions 席铸 · PROVISIONAL 候链主串行收口炉证 ——

---

## RX-21 · born-compile 前置腿三闸（洗波双闸缺口闭合·L3/L9）—— `PROVISIONAL`（dated 入库 2026-12-22·R2-prescriptions 席·SETCI-RSI-RSIREV-001）

> 入库依据：CANON.md:26 R4「库无此病→先成新处方（dated 入库）再修」；内容锚＝SHARED-BRIEF-RSIREV-20261222.md §2 L3/L9（唯一内容源·禁自造）＋EXP-20261221-0089（born-compile 前置腿闸立法）。RX-08（dep-precheck）/RX-09（头形 lint）系 born-leg 单病静态闸前例；本条＝「凡入推送宇宙 .v 必过三闸」的洗波标准闸升格律面（L9 元教训·前置腿三闸升格为洗波标准闸）。

### 适用签名

- 凡入推送宇宙的 .v 件入场检（洗波 G2 面及以上）；症候＝洗波词面扫全绿而 born-compile 前置腿红（「born-compile 前置腿红而洗波五闸全绿」＝E21 doctor_signature 同案·R1 席随批铸）；非法文件名（stem 含连字符等非标识符形）。

### 判例三段链

- **病灶态**：洗波双闸缺口——词面扫不含编译模拟、不含树级正典→43/50 漏网率实证（45 非法名连发＋编译伤＋gate4/gate6 伤全穿闸）〔L3/L9〕。
- **处方态**：凡入推送宇宙 .v 必过**前置腿三闸齐**：①文件名合法性静态闸（stem 合 `^[A-Za-z][A-Za-z0-9_]*$`·文件名即标识符定律·连字符=非法标识符）②树映射真编译 rc0（依赖拓扑序·doorb 字母序错位判例）③gate4+gate6 本地树级正典（词面禁则＋五字段别名 Mission./Dependencies./Constructivity./Build./References.＋Prop 普查）〔EXP-20261221-0089〕。
- **验证态**：前置腿实证 45 拦＋43 分诊（born-compile 四轮全图：45 非法名改名＋syntax 9＋content 3＋dep 30＋zt95 gate6 ch1）〔EXP-20261221-0089〕·`PROVISIONAL` 候炉证（升正典条件＝洗波波次前置腿三闸全绿收口实证）。

### 禁手清单

①静态闸绿=编译过禁信（RX-09 禁手①同源·gates 扫的头面不是编译器读的头面）②三闸缺一入场禁（缺任一闸=双闸缺口复发形）③非标识符 stem 推送禁（45 连发判例·文件名即标识符定律）④洗波词面扫代三闸禁（G2 缺口根源·L9 元教训）。

### 出处锚

SHARED-BRIEF-RSIREV-20261222.md §2 L3/L9＋§6 D-p④ · EXP-20261221-0089 · errors/registry.json E21（同案兄弟条目·R1 席随批铸）· RX-08/RX-09（born-leg 静态闸前例）。

—— RX-21 落盘 2026-12-22 · R2-prescriptions 席铸 · PROVISIONAL 候炉证 ——
