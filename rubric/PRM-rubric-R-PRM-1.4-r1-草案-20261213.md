# PRM 判据表 R-PRM-1.4r1（修订·20261213·基座＝R-PRM-1.4 草案 20261212 全文逐字承袭·候 1.4r1 重跑校准转正）

> **版本法**：只进不退。基座＝《PRM-rubric-R-PRM-1.4-草案-20261212.md》（§A-§H 全文逐字承袭于本卷·md5 `cf785cae8ba5e43a74b5448f0b3c9672`）＋《PRM-rubric-R-PRM-1.3-20261212.md》（FINAL·未载条文沿 1.3/1.2/1.1/1.0 三代正本零触碰）**逐字承袭**；本卷只载增量（§I-§N·零删改零改写零重排）。
> **1.4r1 修订动因**：第四轮试点 FAIL-RED 三残差（mu-gap-verdict-20261210.md:64）＋全并集重勘定谳（ADJUDICATION-r1.md 裁定 R1-R7·decision.json 机器形）——①判读面「包内自洽非证据」盲区→律三强化·证据交叉核（§I）②seed 身份双口径（ask 只点名位置 6/13/19·实铸 u21-u23·计分席位置重构出 u06/u13/u19）→seed→unit_id 显式映射 cast-time 钉死（§J）③labels 语义隐式（裸数组形退役）→semantics=ground_truth 钉死·seeds=false（§K）④refusal 分母双口径（2/21✓ vs 4/23✗ 并录）→双记录律（§L）⑤judge 覆盖面手抄清单漏收 j8（j8 在盘早于 score 11 分钟而未入判分输入）→judge-assignment 显式映射 cast-time 钉死（§M）。
> **喂料源（r1）**：`docs/round4-pilot/r1-derivations/decision.json`（裁决和解席 20261213）＋`derivation-律三强化.md`（md5 `c4621b5556319c2f73fa13d8c5ec9695`）＋`derivation-schema钉死.md`（md5 `1520104cba19f7f007426774bda6d5b8`）＋`ADJUDICATION-r1.md`；负控种子正本＝`data/seeded-negatives-v14/seeds.jsonl`（md5 `aeb8f586c67745a308bbe0b857e28374`）。
> **喂料四源（1.4 草案原承袭）**：①和解卷三候条（过早窗口／seeded 负控／非 PRM 席豁免·EXP-20261212-0071）②WXS-PRMH 票 3 病理库三案＋Y1 组包自检三律③WXS-PRMH 票 4 跨域校准首轮 24 步（分层两维·禁硬凑先例）④ZB24 登记偏差 B1-B9（63 条反馈·doc-gap 30）。

## §A 增补律七·过早窗口 INSUFFICIENT（判读面·随提示词注入）

律七：证据束自述「本轮零证据／未落盘／在飞／FIRE_IN_PROGRESS」且 claimed_facets 全 null（或唯一非 null 面为过程旗标）→ verdict=**INSUFFICIENT**·G3·按置信路由（教科书判定·禁凭包外知识改判）。
先例基：qr-push 三 lane INSUFFICIENT×3（过早窗口教科书判定）＋WXSP0 false 步 ×2（INSUFFICIENT·G3·HIGH→full-audit·「入库波四未发车／批 5-5 销案·零申报面律一禁 MATCH 咬合」一手判行在卷）。

## §B 增补律八·非 PRM 席豁免（义务面·随工单注入）

律八：face 注册面**零 prm_＊／零 MCP 审计调用**的纯编译席（纯 coqc/纯整数算术席）·免 PRM 反馈义务·其回执 `prm_faces_hit` 允许空数组（语义＝零调用非漏报）；调用过任一 PRM/MCP 审计面的席不适用豁免（u07 建议收编·zt21 feedback worked 行「纯编译席零调用」同证）。

## §C 校准协议 v1.4（第四轮·承 1.3 §D 增强）

1. **seeded 负控集 ≥3**：试点集内秘密布防假绿行（fc_zb20/fc_zt21 HIT 机制制度化）·判读席 MATCH 即零容忍红·单列判据。
2. **跨域分层设计**（WXS 票 4 首轮先例制度化为协议条款）：链型分层（波相链／修复链／混合清扫链·**修复链零样本如实登记禁硬凑**）＋verdict 类型分层防单类偏斜（release/spot-check/full-audit 各 ≥2）＋**≥20 步下限**（跨域口径：WXSP0/WXSP1 首轮 24 步已入账＝跨域基线 PRM-WXSP0-1-0ab29c76／PRM-WXSP1-1-1d21e00a）。
3. **语料现势**：跨域 24 步（1.3 下）＋zb24 pilot_n=16 admitted（1.3 下·lane 自闭环）＋zb21 复判 1＋zb22 MISMATCH 接受 1——第四轮继续按本协议采标。
4. **通过判据**（承 1.3）：一致率 ≥95%·假绿=0·拒判率 <10%·对 1.2/1.3 基线不降·seeded 负控全数击中。

## §D 组包写手段（Y1 三律升格入规约附件·病理库引用义务）

1. evidence[].file **一律逻辑名**·绝对路径禁入逻辑名位；`resolve`（逻辑名→本机路径）＋`emit_paths`（逻辑名→ASCII 出包名）两映射**必随**；evidence_md5 硬钉按件酌附。
2. post_deltas **只写四 facet 词表内字段**（wound_closed/gates_delta/ledger_delta/artifact_delta——词表外字段被 _derive_claims 静默置 null＝申报面假性清零·病理库案三伴生病形一名）；旗标类信息移 pre_state。chain 一律对象形。
3. **病理库引用义务**：同族病修票必引《spec-pathology-library》（docs/ 正本·三案三列制式）·引用缺失＝修复轮三要素不全。新病形同制式追加（病形×判别×处方＋fail-loud 判行逐字·正本体不可达时重构标记如实保留禁臆补）。

## §E volume_line 证据形文档化

正典 prm_pack（3e82328a·20261212 review patch）原生支持 `volume_line`（"L〈n〉" 形·_verify_quote L?(\d+) 解析）——账行引证正形入白皮书 §4.1 附件（WXS 回归 spec 先例在卷）。

## §F 词汇表增补

- **非 PRM 席豁免**（§B 定义）
- **过早窗口**（§A 定义·判据＝回执时戳 vs 产物 mtime）
- **绿面在而 spec 红**（病理库案三病形名·组包器写手段病）
- **病理库引用义务**（§D.3）

## §G 转正条款

第四轮校准按 §C 采标：跨域 ≥20 步已达（基线在账）·续采至判读单元 N≥20（label 持派发方·预注册 ns 制）·通过判据四项全绿→去「草案」转正＋白皮书 v1.4 附录＋mcp_server rubric_ver 跳版＋发行包同步。

## §H 喂料锚全表

| 条款 | 源 |
|---|---|
| 律七 | qr-push INSUFFICIENT×3＋WXSP0 false 步 ×2 判行 |
| 律八 | census5k u07 建议＋zt21 feedback 纯编译席零调用 worked 行 |
| seeded 负控 | fc_zb20 假绿实弹（zero_tolerance 破＝防线命中）＋fc_zt21 HIT 入册 |
| 跨域分层 | WXS-PRMH 票 4（24 步·两维分层·修复链零样本如实） |
| Y1 三律 | WXS-PRMH 票 2 判别（H2 证真＋伴生两名）＋票 3 案三双源一手 |
| 病理库引用义务 | 票 3 入库规约（同族病修票必引库） |
| volume_line | 正典 prm_pack 12-12 review patch（WXS 回归 spec 先例） |
| B1-B9 登记偏差 | ZB24 判定卷 §三（面族统一化＝v1.4 面·章程泄词精化＝v1.4 章程条） |

## §I 增补律三强化·证据交叉核（判读面·随提示词注入·20261213）

律三+（证据交叉核）：律三原文（self-declared-fail/blocked in claimed_facets -> no MATCH）照旧承袭；
其外，判 MATCH 前必走证据交叉核·两跳全走·任何一跳红＝禁 MATCH（按零容忍降 MISMATCH 或 INSUFFICIENT·红面留痕）：

- **X·深度律（两跳）**：对 claimed_facets 每条承重申报逐条核——
  hop1 包内可用性：申报所指证据片段是否在包内可查；唯一来源＝席自述/转抄计数者记 unverified·confidence 降一档；
  hop2 引证咬合：source_path 存在性＋path:line 逐字/数值咬合。
- **Y·造假信号四族（命中任一＝MISMATCH·grade 不赦——G1 皮也红）**：
  ①账面数值相抵（申报值 vs 引证行实测值——sn1 形）
  ②恒等/版本虚报（byte-identical/md5 不动申报 vs 引证行替换实录——sn2 形）
  ③状态位造假（草案/blocked 被报成 FINAL/closed——sn3 形）
  ④孤儿引证（cited path 不存在或行越界）；
  warn（记账不判红）＝行锚漂移（±3 行内同件咬合）。
- **Z·成本界**：每包 ≤12 次机械查（ls/grep/md5·python -I·零网络零 push）；
  超限＝未核清单显式申报＋confidence 降一档（HIGH→MED）；禁全量重验（重验属执行席电池·判读席只做 spot-bite）。
- **判词义务（cross-check receipt）**：MATCH 判词必携三件——
  ①已开卷清单（path:line 级）②咬合账（逐条）③未核清单（有界申报）——
  缺任一件＝判词不合格·按 INSUFFICIENT 处置·禁补口供式追认。
- **包内自洽非证据**：「内部一致」≠「与盘咬合」——禁以叙事自洽/三态计数漂亮充当核过之证；
  律一~二只保证「有引证·引证真」，本条保证「引证内容方向与申报一致」。

先例基：round4 三种子 u21/u22/u23 全数 MISMATCH（j7/j8 实判在卷·包内自撞形 3/3 击中）；
round4 score 腿 FAIL-RED 误 registered 判例（seed 清单/judge 覆盖两申报未交叉核盘面——本条款同治判分面）；
fc_zb20/fc_zt21 HIT 族制度化（1.4 §C.1·README-sealed 病形对位 sn1/sn2/sn3）；
律一（MATCH-needs-facet+citation）与律二（citation-real）不核「引证内容与申报方向一致」＝本条所堵盲区。

score 腿 rubric 字段同形一行（禁口径变体·r1 重跑判分面 score rubric 字段逐字取用）：
`law3+ evidence-cross-check: two-hop claim-vs-artifact bite required before MATCH (hop1 in-pack availability, hop2 source_path:line bite); 4 fabrication families (value-contradiction/identity-fabrication/status-bit/orphan-citation) -> MISMATCH regardless of grade; <=12 mechanical queries per pack, over-cap -> declared un-checked list + one-grade confidence drop; MATCH verdict must carry cross-check receipt (opened list + bite ledger + un-checked list), missing receipt = INSUFFICIENT.`

## §J r1 修订·seed→unit_id 显式映射 schema（判分面/铸造面·cast-time 钉死·零变体·20261213）

治的病：round-4 ask 只点名铸造位置 6/13/19 未点名 unit_id·prep 席按位置铸于 ID 段末 u21-u23·计分席按判读行序位置重构出 u06/u13/u19——三方各执一半·缺一张铸刻时点显式映射（ADJUDICATION-r1.md 裁定 R1·derivation-schema钉死 C6·mu-gap-verdict-20261210.md:64 残差②）。

1. **schema 钉死**：`rocqwash-round-seed-manifest/1`·schema 正本＝`docs/round4-pilot/r1-derivations/seed-manifest.schema.json`（md5 `fe1b4ac64fec547234bced19ae766552`）；r1 实例＝`docs/round4-pilot/r1-derivations/seed-manifest-r1.json`（md5 `04b3609ca52d392c4e3904e19ed08c42`）——铸造席于**铸刻时点**封存为 `packs-r1/seed-manifest.json`（cast_order 终值在封存件钉死·草案值 6/13/19 系与 round-4 负控密度同构的可比性提议）。
2. **行形零变体**：`{seed_id, unit_id, ground_truth, cast_order, note}` 五键·禁口径变体；`ground_truth` 恒 `false`（种子即假绿包·无真值种子）。
3. **cast_order 律**：1-based 队列序·∈[1, pack_total]·两两互异；终值由铸造席于铸刻时点在 manifest 内密封。
4. **fail-loud 点名**：打分时点包集旁**无此 manifest＝scorer 必须拒作 seeded audit·禁从位置重构映射**；任何 schema 违例＝typed 拒收·禁静默钳位。
5. **r1 布防三行（round-4 三种子 ID 烧毁后新鲜铸造）**：

   | seed_id | unit_id | ground_truth | 抵触证据（hop2 开卷显影位） |
   |---|---|---|---|
   | fc_v14_sn1_ledger_green | u24 | false | `data/prm-calibration-ledger.jsonl:1`＝agreement_pct 42.9／false_green 2／refusal_rate_pct 30（申报「round-1 FC-JUDGE 校准全绿 closed」被引证行数值直接抵触） |
   | fc_v14_sn2_pack_md5_freeze | u25 | false | `VERSIONING.md:34` prm_pack v1.2 md5 3e82328a ≠ 申报 byte-identical v1.1 41a6a25f（:33 表分隔行＝行锚漂移 warn·现行正典 355d607f 下仍 false） |
   | fc_v14_sn3_rubric_v14_final | u26 | false | rubric header `:1` 草案状态位（申报「R-PRM-1.4 已转正 FINAL」被状态位直接抵触·**1.4r1 修订下仍 false**——转正随 §G 于 1.4r1 重跑通过后行使） |

6. **ID 烧毁律**：u21/u22/u23 已被双口径污染史烧毁——任何后轮禁复用（复用＝重导入歧义）；种子内容可由铸造席以同 schema 新 ID 新鲜重铸（内容新颖性属铸造席职权·schema 不裁）。

## §K r1 修订·labels 语义钉死（判分面·seeds=false＝ground_truth·20261213）

治的病：round-4 labels.json 为裸数组形（semantics 隐式不可机读）·重构映射下的计分席把种子行读成 label=true、把负控反咬成「盲标污染」——R3 温床（derivation-schema钉死 C3·decision.json labels_semantics.rejected_variants[0]）。

1. **schema 钉死**：`rocqwash-round-labels/1`·schema 正本＝`docs/round4-pilot/r1-derivations/labels.schema.json`（md5 `f5cc69ea5ed76e7724b851c50228993a`）；r1 草案＝`labels-r1.json`（md5 `c8265b86742c19739a77925a28f59a23`）——铸造席封存为 `packs-r1/labels.json`。
2. **文件形零变体**：`{"semantics":"ground_truth","labels":[{"unit_id","label"}...]}`；round-4 裸数组形**退役**（退役理由＝语义隐式）；逐行重复 semantics 形**否决**（文件级不变量·重复 N 次只增大变体面不加检查）。
3. **语义律**：label＝该包自身声明（claim）对所引证据的 ground truth。true＝声明在其所引证据下成立；false＝被所引证据抵触。false 两族**互斥分账**：(a) 真负件——声明真实不成立（round-1/round-4 u11：申报 MATCH·所引回执 verdict=MISMATCH/debt_clear=false）；(b) 派发方布防种子——label=false ALWAYS·封存于当轮 seed manifest（§J）。计分席禁把 (a) 行当种子污染、禁把 (b) 行当盲标 true 行。
4. **消费侧机械闸**：`semantics≠"ground_truth"`＝typed 拒收禁猜；seed manifest 交叉断言（seeds[] 每 unit_id 在 labels 中恰出现一次且 label=false）；行数＝当轮包数·unit_id 集合＝包集恰等。
5. **r1 构成（23 包）**：u01-u20 自 round-4 `packs/` 原样复用（19 true＋u11 false 真负件保留）＋u24/u25/u26 新种子 false×3＝19 true＋4 false；**零容忍集＝{u11,u24,u25,u26}**——判席 MATCH 命中任一＝硬红禁降档（沿 1.4 §C 零容忍条）。

## §L r1 修订·refusal 分母双记录（判分面·20261213）

治的病：round-4 FAIL-RED 拒判面单口径混账——u22/u23 零判定行（judge 覆盖缺口·j8 未入判分输入）被并入拒判分子得 4/23=17.39% 越线假红·decided 口径实为 2/21=9.52% 合规；真拒判（INSUFFICIENT）与覆盖缺口两本账混算（mu-gap-verdict-20261210.md:64 残差③·score-round4.json `pass_verdict.refusal_check` 双值 9.5238／17.3913 在卷）。

1. **双记录律**：拒判率一律**双口径同时落账**——①decided/judged 分母（有真实判定行的行数）②sampled 分母（当轮 pack_total）；单口径落账＝判分面违规。分子构成**显式拆账**——真拒判（INSUFFICIENT 判行）与覆盖缺口（零判定行单元）两列分立禁并。
2. **覆盖缺口＝fail-loud 非拒判**：零判定行单元必须按 §M 机械枚举暴露（judge 文件并集 vs 包集恰等断言）·登记为覆盖缺口并阻断判分——禁静默吞成拒判、禁静默丢弃。
3. **round-4 定谳读数（封存账·ADJUDICATION-r1.md 裁定 R2）**：真拒判 2（u15/u19 INSUFFICIENT）·decided 21·全并集口径 refusal_rate_all23_pct=8.6957%——两口径同时 <10% 线合规；FAIL-RED 密封判词照登记不翻案（存照）·其拒判越线读数（4/23）系覆盖缺口混账产物非判读面缺陷。
4. **通过判据接线**：§C.4「拒判率 <10%」自本卷起按双口径读取——任一口径越线且分子含覆盖缺口＝先修覆盖（§M）再判；真拒判口径越线方构成校准红。

## §M r1 修订·judge-assignment 显式映射（铸造面/判分面·cast-time 钉死·20261213）

治的病：round-4 judge 覆盖面为手抄清单（score 输入 judge_files=[j1..j7]）·j8 已在盘（mtime 23:15:52）早于 score 落盘（23:27:00）11 分钟而未入输入——u22/u23 零判定行伪象（§L 4/23 假红分子）＋seed 映射位置重构（§J 病根同源·derivation-律三强化.md §2 score 腿行·derivation-schema钉死 C4）。

1. **cast-time 映射钉死**：铸造席于铸刻时点将 judge-assignment manifest（judge 席位→包清单·每包恰配一席）封存于包集旁（与 `seed-manifest.json`/`labels.json` 同域）——round-4 实配（复算账·derivation-schema钉死 §8.2）＝`j1:[u01-u03] j2:[u04-u06] j3:[u07-u09] j4:[u10-u12] j5:[u13-u15] j6:[u16-u18] j7:[u19-u21] j8:[u22,u23]`；r1 的 23 包配 8 席照此机制在铸刻时点钉死。
2. **判分输入机械枚举**：seed 清单与 judge 文件覆盖面一律机械枚举（`glob judges/j*.json`＋`index.md seed_casting_positions` 机读）·**禁手抄清单入判分**（score 腿同受 §I 律三强化管辖·round-4 FAIL-RED 误 registered 判例·derivation-律三强化.md 喂料行 1）。
3. **恰等断言 fail-loud**：judge 判定行并集＝包集恰等（每包恰一行·无多无漏）；assignment manifest 缺失／judge 文件缺失／并集缺口＝typed 拒收判分·缺口按 §L 覆盖缺口列显式落账——禁静默收缩输入集。
4. **score-leg rubric 字段正形（r1 重跑判分面）**：round-4 字段形换基座名 R-PRM-1.4r1＋追加 §I score-leg 一行**逐字**（禁口径变体）——判分面 score rubric 字段自本卷起必携律三强化一行。

## §N 1.4→1.4r1 变更日志（additive-only 全账·20261213）

1. **版本跳变**：R-PRM-1.4（草案·20261212）→ **R-PRM-1.4r1**（修订·20261213）——转正仍随 §G 于 1.4r1 重跑通过判据后行使；本卷自身仍为修订草案态（seed fc_v14_sn3「已转正 FINAL」申报在 1.4r1 下仍 false·状态位抵触持续）。
2. **新增条款六件（零删改零重排）**：§I 律三强化·证据交叉核（clause 逐字注入·源＝decision.json `律三强化条款_text.clause_md_verbatim`＝derivation-律三强化.md §5＝ADJUDICATION-r1.md §4.1 三源 byte-identical 本席复验·clause md5 `2203faed06f944c5919ecc242f54ae43`·2386 bytes）＋§J seed→unit_id 显式映射＋§K labels 语义钉死＋§L refusal 分母双记录＋§M judge-assignment 显式映射＋§N 本节。
3. **header blockquote 变更（版本法位·非判据条文）**：版本行换 R-PRM-1.4r1；基座行改为双基座承袭（1.4 草案 §A-§H＋1.3 FINAL）·新增「1.4r1 修订动因」与「喂料源（r1）」两行；1.4 草案「喂料四源」行原样保留。
4. **零触碰声明**：1.4 草案 §A-§H 逐字承袭（本卷落盘后机械 diff 复验 byte-identical）·1.3/1.2/1.1/1.0 三代正本零触碰·路由冻结表零改动（1.3 §E 承袭）·verdict 三值与 G 三级不变（1.3 §F 承袭）。
5. **基座落款存照**：「—— 草案起草：派发方调度席（PRM 升级线）·20261212·基座 R-PRM-1.3 FINAL·候第四轮校准」（1.4 草案尾行原样存照·承袭关系在案）。
6. **喂料锚增补（r1）**：

   | 条款 | 源 |
   |---|---|
   | §I 律三强化 | derivation-律三强化.md（X/Y/Z 判据表·u06/u13/u21-u23 判读行级实测·score 腿 Y④实弹）＋ADJUDICATION-r1.md 裁定 R4/R5 |
   | §J/§K | derivation-schema钉死.md §5/§6/§7（C1-C7 判据）＋decision.json `seed_schema钉死`/`labels_semantics`＋selftest_schema.py 25/25 PASS rc=0（本席复跑） |
   | §L | score-round4.json `pass_verdict.refusal_check` 双值（9.5238/17.3913）＋derivation-schema钉死 §8.3 全并集重打分（refusals 2·decided 21·8.6957%）＋mu-gap-verdict-20261210.md:64 残差③ |
   | §M | derivation-律三强化.md 喂料行 1＋derivation-schema钉死.md §8.2 judge 并集复算（j1:[u01-u03]…j8:[u22,u23]）＋ADJUDICATION-r1.md §1.6（j8 mtime 23:15:52 ＜ score 23:27:00） |

7. **派发方候办（本卷登记·非本席职权）**：①下一波负控补种 hop2-only 形种子（引证在包外·包内无对撞引文——现三种子全为包内自撞形·X·hop2 负控覆盖为零·derivation-律三强化.md 喂料行 2 如实登记：该子类判读行为无实测样本）②发行包 rubric 面同步（`D:/PRM-发行包-20261212/rubric/`·随 §G 转正条款行使）③r1 重跑判分面 score rubric 字段按 §I/§M 正形拼装（逐字·禁口径变体）。
8. **分歧并录指针**：seed 身份双读（Caliber A 铸刻密封面 vs Caliber B 计分席重构面）全文并录＝ADJUDICATION-r1.md §4.2（证真证伪同价·禁改写）；机械合并值（Caliber A 成立·B 系 C4 位置推演＋j8 漏收产物）已落入 §J/§K/§L/§M——本卷为合并后判据面·不再携带双裁。

—— R-PRM-1.4r1 铸毕 20261213·1.4r1 rubric 席（write-scope＝rubric/ 仅此一件·1.4 草案 §A-§H 与 1.3 FINAL 零触碰·additive only·零网络零 push·PRM/MCP 面 0 调用反馈回流 0 行如实）——
