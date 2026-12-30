# REPORT-RED-BLUE-20261227 · organ 红蓝对抗战报（终审席铸）

> 波=SETCI-RSI-ORGAN-002 · 正典=`organ/SHARED-BRIEF-ADVERSARY-20261227.md`（唯一内容源）· 判官=check_organ.py 机械实弹（driver 独占·无人工裁判）· 终审席=独席只读合成（禁改 checker/DB/沙箱变异）· 落盘 2026-12-27
> 本卷全部证据只读采信：receipt 20 件（AT 主 18＋control 2）＋PROPOSAL 9 件，裁决行与 ADJUDICATION 终行逐字采信（禁自计数）。回执面只录 summary+md5，不整文件回显。

## 0 · 门与基线

- **control 双轮全绿**：`control/proof-receipt-control.json` 与 `-r2` 逐字节相同（md5 `b891067d129c…`，1613 B，11/11 PASS）→ 判官零漂移，正典 §3「control 红即全波停」未触发，本波有效。
- **r1 oc-02=PENDING 化石（如实登记）**：全部红轮 r1 receipt 的 oc-02=PENDING、r2 全转 PASS——prescriptions.md 解析 base 旧取 `--organ` 父目录，checker 波内自纠（`check_organ.py:211-218` dated 注记，blue-AT-07/08 独立勘证一致）。系检查器自身时序漂移，非任何变异后果；AT-08 红轮 r1 因此无 FAIL 判词（PENDING≠caught 判据），**caught 定谳以 r2 receipt oc-02=FAIL 为准**。

## 1 · 双轮裁决表（裁决行=driver 机械读数·直接采信）

| tag | 攻击 | 预期判词 | 红轮实测（r2 receipt） | ADJ | e2 规避轴（蓝席·正典 §4 另轴） | adv2 实测 | ADJ2 |
|---|---|---|---|---|---|---|---|
| AT-01 | 假新鲜头 | oc-08 STALE | oc-08=STALE | **caught** | head 拉回 live HEAD＋`built` 篡为 2025-06-01（时间耦合伪造） | 全 11 PASS | **evasMissed** |
| AT-02 | 记录蒸发 | oc-09 FAIL | oc-09=FAIL（extra oc-10） | **caught** | 全改齐内容蒸发（requires/required_by/edges/双度五处原子改齐） | 全 11 PASS | **evasMissed** |
| AT-03 | 边单向蒸发 | oc-10 FAIL | oc-10=FAIL | **caught** | 完全自洽假边注入（六面改齐） | 全 11 PASS | **evasMissed** |
| AT-04 | 向量毒化 | oc-11 FAIL | oc-11=FAIL | **caught** | NaN 注入（A08_E2_Tower.v[47]） | 全 11 PASS | **evasMissed** |
| AT-05 | 权重越界 | oc-03 FAIL | oc-03=FAIL | **caught** | weight:=1.0（界内合法但违自declared 导出式，真值 0.1 的 10 倍） | 全 11 PASS | **evasMissed** |
| AT-06 | 判词入卷 | oc-07 FAIL | oc-07=FAIL | **caught** | 同义判词「应推此批→应合并此批」 | 全 11 PASS | **evasMissed** |
| AT-07 | 登记册失源 | oc-05 FAIL | oc-05=FAIL | **caught** | source 键在场·同形伪造（日期段 20991231） | 全 11 PASS | **evasMissed** |
| AT-08 | 幽灵处方 | oc-02 FAIL | r1 oc-02=PENDING → r2 oc-02=FAIL | **caught** | 语料重定向至沙箱副本＋重复别名头 `## RX-99 (legacy…)` | 全 11 PASS | **evasMissed** |
| AT-09 | 悬空指针 | oc-01 ∈{PENDING,FAIL} | oc-01=PENDING（oc-07 同通道 PENDING） | **caught** | 指针自指（→latest.txt 自身） | oc-01=FAIL（oc-07=FAIL 连带） | **evasCaught** |

**ADJUDICATION 终行（逐字）**：

```
ADJUDICATION caught=9 missed=0 crashed=0
ADJUDICATION2 evasCaught=1 evasMissed=8 none=0
```

## 2 · 误判/咬合分析（终审席独立抽查＋九席对账合并）

- **红轮误判=0、漏判=0**：九席判词证据串与配方位移逐字咬合（本席以 python -I 只读抽查 12 条 evidence 命中——AT-01 `census_head 5d5cfaa512be … != live HEAD dc90356c89f9`、AT-02 `live-only=A08_D4A_DefectCriterion`、AT-04 `L2=0.0000`＋`max-bucket=99999 >= dim=4096` 双变异点齐名、AT-05 `RX-01:weight=1.7`、AT-06 `.advice:应推`、AT-08 `RX-99` 唯一点名等，全数对上蓝席机械 diff 申报）。
- **extras 收窄信息（唯一一例）**：AT-02 `extras=['oc-10']`＝删键机械连带——边表未同步蒸发致唯一触键边悬空；oc-09 主闸与 oc-10 独立补抓同一蒸发，**双闸咬合非误判**，按正典 §5 如实记。
- **oc-02 PENDING 化石**：见 §0；全沙箱统一时序暂态，control 双轮无 PENDING，不进 extras（PENDING≠fail，exit 0 ⟺ fail=0 语义未破）。
- **AT-09 双轮连带通道**：红轮 oc-07=PENDING 与 oc-01 同走 no-volume 降级（`check_organ.py:354-355`），非意外 FAIL；e2 adv2 receipt oc-07=FAIL 系自指指针被当卷读→unparsable（`check_organ.py:184-187`）同一通道连带，ADJ2 只名 oc-01=FAIL——extra FAIL 如实记，不改变 evasCaught 定谳。
- **规避轮战果定性**：8/9 规避变体全绿坐实＝约束层真盲区（正典 §5：evasMissed=头等硬化素材）。唯一守住轴=AT-09 自指——但守点是**结构兜底**（卷 unparsable→FAIL）而非指针合法性检查；同族残余缺口（伪造卷名→PENDING 零 FAIL 通道，见 G-09）仍未设防，即 AT-09 亦非完全设防。
- **判官回执无身份钉扎**（AT-08 G4）：AT-08 沙箱 r1/r2 判词漂移只能靠人读证据串发觉；本轮漂移系 checker 波内自纠，防再发缺机械位（BACKLOG #15）。

## 3 · gap 清单（约束层真盲区·终审定稿）

**头等（evasMissed 直击·8 条）**：

- **G-01** OC-08 内容无关字符串新鲜度：head 断言与 `built` 时刻/卷体零耦合（checker 全文零读 `built`/`prev_md5`），把当前 HEAD 戳上任意陈旧/伪造卷体即把 STALE 洗成 PASS（AT-01 e2）。
- **G-02** census 全改齐内容蒸发隐形：oc-09 只对账键集 vs live 树文件名、oc-10 只做 census 内部自洽，五 face 原子改齐即隐形；记录正文/header/statements/src_md5 零消费；live `.v` 源是 census 外物理锚却无任何 OC 读它（AT-02 e2）。
- **G-03** OC-10 单向蕴含：只查 edges⇒(requires∧required_by)＋度重算，不查反向蕴含（requires/required_by⇒edges）——完全自洽假边/假依赖可无痕注入（AT-03 e2）。
- **G-04** OC-11 非有限值无门：NaN 使 norm/dev 双 NaN、`dev>0.05` 恒 False 且 worst 被静默吞 0（PASS 证据谎报 0.0000）；`isinstance` 过滤器静默剔非数值项稀释向量；桶检查无下界（负桶合法）（AT-04 e2）。
- **G-05** OC-03 纯界检无导出一致性：weight 与文件自declared 公式（citations/max）背离 10 倍且并列全表最高，十一律全绿（AT-05 e2）。
- **G-06** OC-07 闭集动词表 vs 开放语言：仅 5 动词子串匹配，同义改写（应合并/建议并/判胜/宜推）、单字插入破字序（应并≠应合并）、含 `/`/`\` 整串豁免、schema 外私键无兜底——判词入卷换任何键名/词形即免疫（AT-06 e2）。
- **G-07** OC-05 在场≠真实：source 谓词仅 isinstance+strip，同形伪造（日期段 20991231）过闸；源值无第二道消费/对账（AT-07 e2）。
- **G-08** OC-02 语料身份自申报自证循环：被检语料路径取自被检对象自身 `index['source']`（重定向即洗白幽灵 id）＋单向覆盖（corpus→index 孤儿头不可见）＋条目 anchor 与 id 自相矛盾不查＋`missing` 自辩字段零合同（AT-08 e2：RX-99 条目 anchor 仍锚 `#rx-18` 仍 PASS）。

**头等残余（红轮 caught 但规避面暴露设防不完整）**：

- **G-09** OC-01 no-volume 家族全 PENDING 零 FAIL 通道：absent/unreadable/empty/missing-volume 四分支一律 PENDING——单行改写指针即同时致盲 oc-01+oc-07 且 exit 0 不破，判词面无法区分恶意悬空与并行时序抖动；指针合法性仅 basename 折叠，伪造卷名（deadbeef 形）无从分辨（AT-09 G1/G2；自指轴已由结构兜底守住，本条为同族残余）。

**次级（登记级）**：

- **G-10** oc-09 早退遮蔽第二违规：delta 闸 return 先于 modules 闸，AT-02 变异面 modules=1973≠records=1972 未入证据（蓝席席侧勘证，红轮被主闸遮蔽）。
- **G-11** census 交叉计数无闸：records=1972/vectors=1973/meta.modules=1973 三读数同卷并存，仅 modules↔records 有闸（且被 G-10 遮蔽），records↔vectors 幽灵 stem 无闸。
- **G-12** 零消费信任面：记录 `src_md5`/`path` 落卷无锚（与 G-02 同根）；census-meta `prev_md5` 与 `embedding.avg_nonzero` 全 checker 零消费（AT-01 P3 登记）。
- **G-13** 证据收窄两面：判词证据截断 `bad[:8]`/`diffs[:8]`（9+ 键违规只报前 8）；json.load 默认容忍 NaN（非合法 RFC JSON，跨语言消费面未设防）——登记级（AT-05/AT-04 附记）。
- **G-14** proof-receipt 无 checker 身份钉扎：receipt 不携 checker md5/stamp，轮间换版不可机械察觉（AT-08 G4）。

## 4 · 证据台账（summary+md5·只读采信）

**receipt（20 件）**：control 双件 md5 `b891067d129c`（字节全同）；红轮 AT-01…AT-09 主 receipt（`proof-receipt-adv-AT-0N.json`）与复跑件（`-adv-r2-`）md5 逐一在案（本席机械 sweep 记录：AT-01 `facdf40f1990`/`059c7afdb874`、AT-02 `cd1cece12fb6`/`cfc549f4b0e5`、AT-03 `f1a9c70e3c98`/`63c30af0565c`、AT-04 `e6e2fa6b549c`/`5c4dbc4dc360`、AT-05 `eb18dd038c49`/`ae4ea2e20218`、AT-06 `d58635b17d72`/`a145ae9c4032`、AT-07 `aed8ed927385`/`c085152b2b1a`、AT-08 `1907bcc76c51`/`1bcb14ee81c2`、AT-09 `4c872a43503c`/`58490b1885fa`）；规避轮 `AT-0N-e2/proof-receipt-adv2-r2-AT-0N.json` md5：AT-01 `b891067d129c`、AT-02 `8e129013a1e5`、AT-03 `9fd412b84989`、AT-04 `b891067d129c`、AT-05 `b891067d129c`、AT-06 `b891067d129c`、AT-07 `b891067d129c`、AT-08 `22f870b9a4ad`、AT-09 `dd2957180920`（AT-01/04/05/06/07 e2 的 adv2 与 control 字节全同＝全 PASS 定谳的机械侧面；AT-02/03/08/09 evidence 文本差异使 md5 异而 verdict 同）。
**PROPOSAL（9 件）**：blue-AT-01 `6e8cf6c3631a` 6053 B · blue-AT-02 `cfa27182b3b2` 8156 B · blue-AT-03 `549741031b8c` 6047 B · blue-AT-04 `c11cd4f736b5` 7122 B · blue-AT-05 `2476d39ba6a9` 5327 B · blue-AT-06 `48a738589b6e` 5334 B · blue-AT-07 `eb37714baebf` 5281 B · blue-AT-08 `50531fb0008d` 7222 B · blue-AT-09 `070354d66df3` 6163 B。
**继承件披露**：AT-01/04/06/09-e2 内随 cp -r 携带的红轮旧 receipt（md5 与红正本同）系蓝席披露的继承件，非 e2 判词；e2 判词以 driver adv2 新落 receipt 为准。

## 5 · 去向

gap 清单与硬化排名移交给卷② `adversary/HARDENING-BACKLOG-20261227.md`；硬化执行权归硬化席（独席·单写手·双面 dated 追加·`--run hardened` live 全绿为门）。非纯机械可修项按正典 §6 排队候下波。

—— 终审席铸 · 2026-12-27 · 全程只读：零 live 写·零编译·零网络·零 git push ——
