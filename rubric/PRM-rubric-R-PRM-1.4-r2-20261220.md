# PRM Rubric R-PRM-1.4r2 (revision DRAFT · 20261220 · base = R-PRM-1.4-r1 draft 20261213 full text carried verbatim · promotion pending calibration · promotion authority = the calibration line, this mint never self-promotes)

> **Version law**: forward-only. Base =《PRM-rubric-R-PRM-1.4-r1-草案-20261213.md》(clone-of-record copy at `rubric/` in this repo, md5 `ad262f00e087c4ba2709d2c58756b3ec`, 20653 bytes, 153 lines, byte-identity mechanically re-verified at mint) carried over verbatim — the r1 header lineage lines (1.4r1 修订动因 / 喂料源（r1）/ 喂料四源), the full §A-§N body, and the r1 mint tail line, nothing inside altered; the R-PRM-1.3/1.2/1.1/1.0 FINAL generations stay untouched; this volume carries increments only (§O-§R · zero deletion · zero rewrite · zero reordering).
> **1.4r2 amendment motivation**: the PRM feedback wave PRM-FBUP-20261220 mined 288 unconsumed feedback rows from 11 return packages (AGGREGATE.json total_rows=288; fresh re-parse total_match=true per the ledger of record); the v3 re-entry upgrade ledger (`design/upgrade-ledger.json`, regenerated against the true-lineage clone HEAD 1f0f179) rules exactly three RUBRIC-AMEND dispositions and all three land here — UPG-18 (the executed-comparison basis field is load-bearing → §O), UPG-19 (falsification-battery vacuity blindness + PA source-gate token list → §P), UPG-20 (pack dual-copy, consumption-form completeness, prereg md5 guard → §Q).
> **Feed sources (r2)**: `design/upgrade-ledger.json` items UPG-18/UPG-19/UPG-20 (seven-field chains restated at each section head; conflict arbitrations zt94:5 and zt102:12 recorded in the ledger); feedback rows cited per clause by the ledger's structured ids (`meta.row_accounting.id_scheme_note`; registry GAP-[PRMFBUP]-[10] names the scheme divergence and the ledger resolves it for this wave); gap registry `design/gaps.md` [1..15] of record. The r1/1.4 feed lineage stays recorded in the inherited r1 header lines and §N, pinned by the base md5 — not restated here.
> **Status**: DRAFT — the promotion gate stays §G unchanged; the §C.4 calibration pass criteria are not all green and no green reading is claimed by this mint; promotion (dropping the draft marker, whitepaper v1.4 appendix, mcp_server rubric_ver version bump, release-package sync) is exercised by the calibration line per §G, never by the minting seat. The seed fc_v14_sn3 status-bit contradiction persists under r2 (r1 §N.1 form): the claim 「已转正 FINAL」 remains false while this volume is a revision draft.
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


## §O r2 amendment · executed-comparison basis field contract (ledger UPG-18 · load-bearing false-green detector + face-behavior cross-reference · 20261220)

Defect treated (ledger UPG-18 chain, chain_type SOURCE+CERT+PRIOR+BOUND, dedup new; conflict arbitration zt94:5 of record): the r1 draft pins no clause on the executed-comparison basis field, and the row's own gap wording names the missing piece — a face-behavior cross-reference so r2 acceptance can machine-check the contract against the face's actual basis emission. C5 covers the operator vocabulary, not the basis contract.

- **O.1 executed-comparison basis law**: an exact-arithmetic gate result counts as evidence only when its basis field carries the executed comparison verbatim — the comparison the face actually executed, as executed — and acceptance machine-checks this against the face's actual row-basis emission rather than against the pack's own restatement. The basis field is the load-bearing false-green detector at cross-seat audit time, on the measured incidents of record: it exposed a sibling mis-scaled row (executed 1.0186 vs stated 7.10186) and it fail-loud caught the seat's own wrong bound on first cast (residual vs 1e-50) before any green was recorded (correction logged in s08-gap-ledger_legB_anchors.py history). Emission of record the cross-reference reads: numeric_probe rc0 ×2, counts 10/10/0/0 and 8/8/0/0, n3 basis 「5093/5000」. Confirmation cert: the same detector fired cross-seat — the zt109 LEDGER-ROW copies of the same row, carried as the calibration set of ledger UPG-22. Feedback rows: zt108/nested/zt94#1:5 (package zt108-strictchain-full, nested zt94; duplicate twin zt108/nested/zt94#2:5; zt109 copies zt109/nested/zt94#1:5 and zt109/nested/zt94#2:5). Prior: none in r1 (this clause is the first basis-field anchor; the r1 gap is the row's own wording); C5 operator vocabulary only. Bound: one rubric clause + cross-reference; the rubric stays DRAFT; zero face code change (the clause references existing face behavior). Gaps: none (chain complete).

Score-leg rubric field form (injectable one line, no wording variants):
`r2-executed-comparison-basis: an exact-arithmetic gate result is evidence only when the row basis field carries the executed comparison verbatim as the face executed it, and acceptance machine-checks the contract against the face's actual basis emission; the mis-scale and wrong-bound detections are the clause's worked incidents of record. rows zt108/nested/zt94#1:5 (ledger UPG-18).`

## §P r2 amendment · falsification-battery acceptance (ledger UPG-19 · vacuity and smuggling negative controls + PA source-gate Variable token · 20261220)

Defect treated (ledger UPG-19 chain, chain_type SOURCE+CERT+PRIOR+BOUND, dedup partial; conflict arbitration zt102:12 of record): the falsification signature of record (compile rc + PA-count + Print Assumptions + rocqchk + magic signature) is blind to semantic vacuity — the measured control pair passed every gate green. Cert of record: `audb_vac_ctl.v` compiled rc0 with rocqchk listing `'* Axioms: <none>'` (vacuous-premise control, audb_c_vac.log rc0), and the premise-smuggling control compiled rc0 with zero Admitted warnings (audb_c_admit.log) while rocqchk still listed the axiom with rc=0 (audb_chk_admit.log). Additionally the PA source-gate token list omits `Variable`. Operational half of record: broken cluster CL-14's diff (receipt-wave battery convention + falsify battery scripts); the zt109 TEMPLATE-ITEM copies carry the convention half, preserved inside this clause.

- **P.1 vacuity-negative-control law**: a falsification battery counts as accepted only when it includes vacuous-premise and premise-smuggling negative controls (the `audb_vac_ctl.v` control shape of record), each expected to red; an all-green battery carrying zero negative controls is INSUFFICIENT evidence of battery health, not a pass.
- **P.2 PA source-gate Variable token law**: the PA source-gate token list includes `Variable`, classified by Section context — a `Variable` inside an open Section is section-local and is re-examined at Section close; a bare top-level `Variable` is a standing assumption.

Feedback rows (both clauses): zt108/nested/zt102#1:12 (package zt108-strictchain-full, nested zt102; duplicate twin zt108/nested/zt102#2:12; zt109 copies zt109/nested/zt102#1:12 and zt109/nested/zt102#2:12, TEMPLATE-ITEM = the convention half). Prior: GAP-[ZT102]-[18] (named in the row evidence, `work/zt102/findings/aud-boundary.md`); the r1 draft is silent on vacuity controls. Bound: one acceptance section, two numbered requirements; no face code change (the PA token list is battery-script-side per CL-14); the rubric stays DRAFT. Explicitly not pursued this wave (registered in ledger UPG-19.gaps, not silently dropped): the statement-shape gate — receipt theorem statements restricted to closed bool reductions (zt109's structural option) — stays out of r2.

Score-leg rubric field form (injectable one line, no wording variants):
`r2-falsification-battery: batteries carry vacuous-premise and premise-smuggling negative controls (audb_vac_ctl.v shape, each expected to red; an all-green battery with zero negative controls is INSUFFICIENT) and the PA source-gate token list includes Variable with Section-context classification. rows zt108/nested/zt102#1:12 (ledger UPG-19; zt109 TEMPLATE copies = the convention half).`

## §Q r2 amendment · pack-consumption consistency (ledger UPG-20 · single canonical copy + consumption-form key set + prereg md5 guard · 20261220)

Defect treated (ledger UPG-20 chain, chain_type SOURCE+CERT+PRIOR+BOUND, dedup new; broken cluster CL-10 process-first lane; GAP-[zt98]-[v4] recurrence chain): pack specs exist as two non-identical copies in one work tree and blind preregs have named the spec-invalid copy — the zt98 disease family, second observed occurrence in zt114. Measured split of record (zt111:1): work-root copy md5 `2884c1c867cbbac4a47b8ad051d1d2fa` carries resolve+evidence_md5+emit_paths; scripts copy md5 `e0f01a3aa1f383b8c817810adc4e22b7` carries schema+rubric_ver+claimed_facets+claimed_outcome but no resolve map (the known prm_pack fail-loud resolve-missing shape); evidence value-differs; both mtime 2026-12-20T11:51.

- **Q.1 single-canonical-copy law**: one wave carries one canonical pack file at one path, pinned by the pack caster's OUT constant (mechanism of record: `cast_pack_spec.py:14` OUT = `work/zt111/_fc_zt111_pack.json`) and pinned in the wave INDEX; when a scripts twin exists it must be byte-identical to the canonical copy or carry a cross-copy md5 guard stating both md5s side by side with the canonical one marked. The packcaster single-canonical-face template (zt103 s05-4 proposal) has landed no owner for two consecutive waves, zt111:1 being the second confirmation — this clause is the anchor that ownerless proposal lacked. Feedback rows: zt111:1 (package zt111-setci-audit). Prior: the T4/C7 strict-key rejection family stays CLOSED — the face is proven correct on both malformed forms (rc1 typed PACK-RED, fail loud, zt112:2 cert), zero face work here; r1 §D.1 shape law. Bound: rubric clause only; the face-side cross-copy guard is ledger UPG-21 (impl-faces seat); disposing of a wave's already-existing twin copies (regenerate, quarantine, or rename) is dispatcher duty under the UPG-17 FB2 pin decision; this clause never rewrites pack data retroactively.
- **Q.2 consumption-form completeness law**: the canonical-path copy must carry the complete consumption-grade key set, so a strict consumer in the prm_pack strict-key family rejects nothing that matters. Measured divergence of record (zt111:7): the canonical OUT copy emitted 8 top-level keys — chain, post_deltas, action, pre_state, evidence, evidence_md5, resolve, emit_paths (`cast_pack_spec.py:120-189`) — while the refined form sat in the scripts twin; the twin's on-disk set (zt111:1 cert) adds schema, rubric_ver, claimed_facets, claimed_outcome and drops resolve (11 keys, no resolve map — the row of record's 「11-key form」 wording names this twin set). The pinned complete set is the union of the two measured copies, twelve keys: chain, post_deltas, action, pre_state, evidence, evidence_md5, resolve, emit_paths, schema, rubric_ver, claimed_facets, claimed_outcome — a copy missing any of the twelve is not the pack of record, regardless of filename or path prestige; claimed_facets names its facets slot-by-slot per the SHARED section-8 five-point chain step 1. Feedback rows: zt111:7, zt111:1 (both package zt111-setci-audit). Prior: C7 (strict keys cover only action/evidence/evidence_md5) + r1 §D.1 (evidence/resolve/emit_paths maps) — the completeness anchor is new. Bound: rubric clause only; the rubric stays DRAFT.
- **Q.3 prereg md5-guard law**: a prereg that names a pack copy must record the named copy's md5, so a downstream consumer detects a spec-invalid pick instead of consuming it blind. Measured failures of record: zt112:2 — the prereg chain_ref.pack_receipt named `work/zt112/scripts/_fc_zt112_pack.json`, which the packaged canonical face rejects (`PACK-RED: unknown spec top-level key(s): claimed_facets, claimed_outcome, rubric_ver, schema | PACK-RED: missing required spec top-level key: evidence_md5 | no pack written (fail loud)`) while the un-named root copy packed green; zt114:1 — recurrence, the blind prereg pack_ref and blind_inputs_read pointed at the failing scripts copy (zt98 disease family, second observed occurrence, GAP-[zt98]-[v4]). Feedback rows: zt112:2 (package zt112-mobius-attack2), zt114:1 (package zt114-errata-batch2; its TEMPLATE half rides ledger UPG-17 FB2). Prior: GAP-[zt98]-[v4]; T4/C7. Bound: rubric clause only; the rubric stays DRAFT. Owed decision named (ledger UPG-20.gaps): the canonical pack shape choice — zt112:2's owed ruling between the SHARED section-8 canon and the strict face contract — is registered as owed by this amendment, not decided by it; this clause pins the completeness set without loosening the face gate.

Score-leg rubric field form (injectable one line, no wording variants):
`r2-pack-consumption: one canonical pack per wave at one OUT/INDEX-pinned path (a scripts twin is byte-identical or md5-guarded, both md5s stated with the canonical marked); the canonical copy carries the twelve consumption-grade keys (chain, post_deltas, action, pre_state, evidence, evidence_md5, resolve, emit_paths, schema, rubric_ver, claimed_facets, claimed_outcome) or it is not the pack of record; a prereg naming a pack copy records that copy's md5. rows zt111:1, zt111:7, zt112:2, zt114:1 (ledger UPG-20).`

## §R 1.4r1→1.4r2 changelog (additive-only full account · 20261220)

1. **Version record**: R-PRM-1.4r1 (revision draft · 20261213) → **R-PRM-1.4r2** (revision draft · 20261220). Promotion still rides §G exactly as written; this volume itself stays a revision DRAFT (the seed fc_v14_sn3 「已转正 FINAL」 status-bit contradiction persists under r2 — no self-promotion; promotion authority = the calibration line).
2. **New sections, zero deletion**: §O (ledger UPG-18, clause O.1 + score-leg one-line form) + §P (ledger UPG-19, clauses P.1-P.2 + score-leg one-line form) + §Q (ledger UPG-20, clauses Q.1-Q.3 + score-leg one-line form) + §R this section. The r1 base is inherited verbatim and mechanically re-verified at mint: inherited region = r1 lines 4-153 (r1 header lineage lines 4-6 + §A-§N body + r1 tail line 153), byte-diff and md5 recorded in the seat receipt `receipts/impl-rubric.json`.
3. **Header change (version-law position, not rubric clauses)**: the title line swaps to r2 with the no-self-promotion wording; the r1 版本法 line is superseded by the r2 version-law line — the r1 line is self-referential (「本卷只载增量（§I-§N）」) and would read falsely under r2; the r1 动因 / 喂料源（r1）/ 喂料四源 header lines are retained verbatim in the r2 blockquote (lineage records, non-self-referential). The superseded r1 header text stays pinned by the base md5 `ad262f00e087c4ba2709d2c58756b3ec`; nothing inside the inherited body is altered to match. This mirrors the r1 mint's own header treatment of the 1.4 draft (r1 §N.3/§N.5 precedent).
4. **Zero-touch declaration**: the R-PRM-1.3/1.2/1.1/1.0 FINAL generations untouched; the route freeze table (1.3 §E) untouched; the three verdict values and the G three levels unchanged (1.3 §F); zero face edits by this seat — every FACE-FIX item (UPG-1..UPG-12, UPG-14, UPG-21) belongs to the impl-faces seat, and the pack face is proven correct on both malformed forms per the CLOSED T4/C7 ruling, so this volume loosens no face gate.
5. **Feed-anchor additions (r2)**:

   | clause | source |
   |---|---|
   | §O (UPG-18) | `design/upgrade-ledger.json` UPG-18 (chain SOURCE+CERT+PRIOR+BOUND) + rows zt108/nested/zt94#1:5 (twin #2:5; zt109 copies → UPG-22 calibration set) — packages zt108-strictchain-full (nested zt94), zt109-bank4-monitor |
   | §P (UPG-19) | UPG-19 (chain SOURCE+CERT+PRIOR+BOUND, dedup partial) + row zt108/nested/zt102#1:12 (twin #2:12; zt109 TEMPLATE copies = convention half) — packages zt108-strictchain-full (nested zt102), zt109-bank4-monitor; priors GAP-[ZT102]-[18], cluster CL-14 |
   | §Q (UPG-20) | UPG-20 (chain SOURCE+CERT+PRIOR+BOUND) + rows zt111:1, zt111:7 (package zt111-setci-audit), zt112:2 (package zt112-mobius-attack2), zt114:1 (package zt114-errata-batch2, recurrence; TEMPLATE half UPG-17 FB2) — priors GAP-[zt98]-[v4], T4/C7, zt103 s05-4; cluster CL-10 |
   | §R | this mint's mechanical verification + ledger meta (row_accounting 288, id_scheme_note) + gap registry `design/gaps.md` [1..15] |

6. **Row-id convention note**: every feedback row id in §O-§Q is the structured id of the ledger of record (`meta.row_accounting.id_scheme_note`); nested ids (`zt108/nested/zt94#1:5`) physically live in the hosting package's mined file (`mined/zt108/prm-feedback.jsonl`), and plain ids (`zt111:1`) are package disposition-file ids, not mined-line numbers. Registry GAP-[PRMFBUP]-[10] names the scheme divergence; the ledger resolves it for this wave.
7. **GAP accounting (no new GAP minted by this seat)**: UPG-18 gaps = none; UPG-19's explicitly-not-pursued statement-shape gate rides ledger UPG-19.gaps (already explicit, registry carries no separate id, this mint mints none); UPG-20's owed canonical-shape decision is named inside §Q.3 per UPG-20.gaps. Registry of record = `design/gaps.md` [1..15].
8. **Cross-seat wiring of record**: UPG-21 (prm_pack receipt self-describing pointer + optional cross-copy guard) is the face-side half of §Q — its chain.bound names UPG-20 as the rubric clauses; UPG-17 FB2 (templates pack-of-record pin) is the dispatcher half of §Q.1, adoption at the next minting round; UPG-22's zt109 LEDGER-ROW copies are §O's confirmation cert; cluster CL-14's diff is §P's operational half; UPG-15's whitepaper addendum and the upgrade volume carry the doc halves — this volume adds no operator wording and touches no operator semantics.
9. **Calibration-line duties registered (not exercised here)**: promotion per §G once the §C.4 criteria read all green (label custody: dispatch-side, prereg ns system, per §G); release-package rubric-face sync rides promotion (r1 §N.7② precedent); the next scoring round assembles its score-leg rubric field from the §O/§P/§Q one-line forms verbatim (no wording variants).
10. **Base-material note (honest, seat-process)**: an earlier-generation increments draft (`scripts/impl-rubric-r2-increments.md`, written before the v3 re-entry regeneration) names superseded item ids (UPG-13/UPG-14 with rubric dispositions) and a superseded GAP-1 reading from the earlier run; the v3 re-entry ledger (regenerated 2026-12-20 21:00-21:25 against true-lineage clone HEAD 1f0f179) is the ruling of record, and this mint consumes the current ledger, not the stale draft. Nothing from the stale draft's clause text was carried where the current chains do not name it.

—— R-PRM-1.4r2 minted 20261220 · impl-rubric seat (write-scope = rubric/ this file only · r1 base inherited verbatim byte-identical · additive only · zero compile · zero network · DRAFT state, never self-promotes — promotion belongs to the calibration line per §G) ——

## §S r2 increment · §C.4 machine-readable check block (wave-2 ledger U2-2 rubric half · proposal sec.2.1.1 · 20261221)

Defect treated (wave-2 upgrade ledger `design/upgrade-ledger2.json` item U2-2, disposition RUBRIC-AMEND + FACE-FIX, dedup partial; the ledger file lives wave-local outside this tree, durable key U2-2; proposal `rocqwash-修复与增强建议-20261221.md` sec.2.1.1 of record). Chain: claim = packs consume a DRAFT/stale rubric_ver silently and sec.C.4 promotion has no machine-checkable form; source = proposal sec.2.1.1 + this file lines 1, 6, 25, 44-46; cert = ZB53:15 and ZB96:15 (packs stamped R-PRM-1.2 while the wave pinned R-PRM-1.4 and `rubric/` carries no 1.2 file — the stamp source is the face default `DEFAULT_RUBRIC_VER = "R-PRM-1.2"`, `tools/prm_pack.py:132`), src_rows ZB53:15, ZB53:17, ZB55:3, ZB55:7, ZB56:1, ZB58:6, ZB59:19, ZB59:22, ZB96:15; prior = wave-1 UPG-17 FB2/FB13 + UPG-18/19/20 (this volume §O-§Q); bound = this machine-check block only — no rubric verdict text, no calibration ledger row, and no promotion threshold is changed, the rubric stays DRAFT; gaps = the first promotion-class admitted row has not landed for any generation (S.2 registers the interim contract refined against the on-disk census, not assumed); chain_type SOURCE+CERT+PRIOR+BOUND.

- **S.1 machine-check criteria table** (the appendix of record; the four proposal-named criteria plus the fifth criterion of sec.C.4 carried so nothing is silently dropped — line 25 states five, the proposal sec.2.1.1 names four):

| criterion | threshold | ledger query coordinates | RED condition |
|---|---|---|---|
| agreement | >=95% | admission-ledger rows `metrics.agreement_pct` in `docs/prm-calibration-ledger.jsonl` (schema `rocqwash-prm-ledger/1`); producer face `tools/prm_score.py` output key `agreement` = 1 - (false_green + false_cut) / decided (`tools/prm_score.py:376`, `:397`); queue faces `python -I tools/prm_ledger.py --stats` / `--state --domain D` (interface `tools/prm_ledger.py:19-20`; verdict vocabulary `admitted` / `not-admitted` / `pending` at `tools/prm_ledger.py:109`) | any counted calibration row reading agreement_pct < 95; a null-denominator reading is not green (never silently green) |
| false-green | =0, zero tolerance | same rows `metrics.false_green` (+ `metrics.false_cut` as the 2x2 mirror); producer keys `false_green` (`tools/prm_score.py:374`, `:398`) and `zero_tolerance_ok` (`:401`) | false_green > 0 in any counted row; a zero-tolerance seeded-set hit is a hard red with no grade pardon (§C.1, §I family Y, §K.5) |
| refusal rate | <10%, dual-denominator per §L | same rows `metrics.refusal_rate_pct` + `metrics.refusal`; producer key `refusal_rate` (`tools/prm_score.py:377`, `:400`); the §L.4 wiring (`:126`) governs the read | the true-refusal (INSUFFICIENT) denominator reading >=10; coverage-gap contamination is never counted as refusal — fix coverage first per §L.2, then judge |
| seeded negative controls | all hit — every seeded unit read as its ground truth false, i.e. zero MATCH on a seed | seed manifest + labels schemas `rocqwash-round-seed-manifest/1` and `rocqwash-round-labels/1` (§J/§K); zero-tolerance set of record r1 = {u11, u24, u25, u26} (§K.5) | any seeded-negative unit judged MATCH; a seed absent from the scored set is a coverage RED per §M.3 (typed scoring rejection), not a pass |
| baseline non-regression | not below the 1.2/1.3 baseline readings on the same criteria | prior-generation rows in the same ledger filtered by `rubric_ver` prefix `R-PRM-1.2` / `R-PRM-1.3` (date-suffixed variants of record, e.g. `R-PRM-1.3-20261212`, enumerated at reading time — schema-generation discipline) | any criterion of a newer round below its baseline-generation reading. (In sec.C.4 line 25, outside the proposal sec.2.1.1 four-name list — carried, not dropped.) |

- **S.2 promotion gate, machine-readable shape**: §G promotion is exercised only through an admission-ledger row whose class names the rubric-generation promotion for the generation being promoted, verdict = `admitted`, read via `python -I tools/prm_ledger.py --stats` on `docs/prm-calibration-ledger.jsonl`. Class precision, refined against the on-disk census of this mint (at-mint reading, re-readable live through the same query): the ledger carries 41 admitted / 210 pending / 5 not-admitted rows over 212 domains, and every admitted row is a domain-acceptance row — its `rubric_ver` field stamps the rubric in force at judging time (R-PRM-1.0/1.2/1.3/1.4 forms of record) — while the domain census shows zero promotion-class domains; the wave-2 ledger gap wording ("admitted rows do not exist yet for any generation") therefore reads refined: admission rows exist, generation-promotion rows do not. Until the first promotion-class row lands, any promoted claim about any generation — including this r2 DRAFT — reads false (the seed fc_v14_sn3 status-bit contradiction persists, §N.1/§R.1 form). **DRAFT consumption ban**: consuming a rubric_ver whose generation has no promotion-class admitted row as a pack rubric_ver answers RED fail-loud, never a silent default stamp; the face-side guard is the ledger U2-2 face half in `tools/prm_pack.py` (impl2-faces seat; the default-stamp surfaces of record are the default constant `:132`, the CLI default binding `:1001`, and the dispatch `:1011-1012`); until that guard lands, this clause is the acceptance contract of record (proposal sec.2.1.1 acceptance: a misused draft returns RED).

- **S.3 landing-vehicle disclosure**: the executable checker face is not minted this wave — the wave file-plan whitelist for this seat carries this file only (no new tool path; no selftest battery covers a checker that does not exist), and the landing form the proposal prefers is this appendix table (criterion / threshold / query coordinates / RED), so no new face is required by the landing. A future FACE-FIX implementing the checker against these coordinates rides its own ledger item; nothing here pre-registers a face name and no gate is loosened.

Score-leg rubric field form (injectable one line, no wording variants):
`r2-machine-check: acceptance reads sec.C.4 through the machine-check table (agreement >=95, false-green = 0 zero-tolerance, refusal dual-denominator <10, seeded negatives all hit, baseline non-regression); promotion reads only a promotion-class verdict=admitted admission row; a DRAFT or never-promoted rubric_ver consumed as a pack rubric_ver is RED. wave-2 ledger U2-2 (proposal sec.2.1.1).`

## §T r2 increment · clause candidates (wave-2 ledger U2-30 · 20261221)

Defect treated (wave-2 upgrade ledger item U2-30, disposition RUBRIC-AMEND, dedup new). Chain: claim = numeric labels and GT wording can be inherited across receipts without recomputation, and a rounding-correct display can mask a strict-form shortfall; source = governing rows ZB93:8, ZB57:4 (ledger item U2-30, `design/upgrade-ledger2.json`, wave-local); cert = ZB93:8 exact-scale verification (the zb91 receipt labeled e-32 where the machine-verified residual scale was e-35); ZB57:4 "208*10=2080 < 139*15=2085 short by 1/30, leg B passes"; prior = wave-1 UPG-18/19/20 (this volume §O-§Q) + the r2 DRAFT status (promotion stays gated per §G/S.2); bound = clause-candidate text only — no calibration threshold, no verdict rule, no promotion state change; gaps = the r3-vs-r2 vehicle disposition is registered, the choice exercised here being the candidate block and the r3 folding riding the next revision mint; chain_type SOURCE+CERT+BOUND. Vehicle precision: a scoring round adopts a candidate by writing its one-line form into the score-leg rubric field; neither candidate presumes promotion and neither is r2 score-leg canon until adopted.

- **T.1 recomputed-scale law (candidate)**: a receipt's numeric scale label counts as acceptance evidence only when recomputed from the cited evidence at judging time; transcribing a prior receipt's scale label propagates its error and is not acceptance. Worked incident of record: the zb91 receipt carried the label e-32 where the machine-verified residual scale was e-35 (ZB93:8, exact-scale verification). Feedback rows: ZB93:8. Prior: none in the r1/r2 clause canon (first scale-label anchor).
- **T.2 display-form GT wording law (candidate)**: a facet GT verdict judges the display form as rounding-correct and registers the strict-form shortfall explicitly in the same row — never reads a rounded display as exact agreement. Worked incident of record (cert quotes verbatim from the ledger): "13.9x is the one-decimal rounding of 2080/139=14.96..."; "208*10=2080 < 139*15=2085 short by 1/30, leg B passes" (ZB57:4 speedup-verify facet). Feedback rows: ZB57:4. Prior: none in the r1/r2 clause canon.

Candidate one-line forms (candidates, not r2 score-leg canon until adopted by a scoring round):
`r2-candidate-scale-recompute: a numeric scale label counts as evidence only when recomputed from the cited evidence at judging time; an inherited label is not acceptance (worked incident ZB93:8, wave-2 ledger U2-30).`
`r2-candidate-display-form-gt: a display-form verdict states rounding-correct for the displayed value and registers the strict-form shortfall in the same row (worked incident ZB57:4, wave-2 ledger U2-30).`

## §U r2 increment changelog (additive-only full account · 20261221)

1. **Version record**: the generation is unchanged — the volume stays **R-PRM-1.4r2** revision DRAFT; this increment adds sections only, no version bump, no header swap; the 20261220 mint tail stays in place above as the lineage record; promotion authority is unchanged (the calibration line per §G, through a promotion-class verdict=admitted row per S.2).
2. **New sections, zero deletion**: §S (U2-2 rubric half: chain head + S.1 machine-check table + S.2 promotion gate and DRAFT consumption ban + S.3 vehicle disclosure + one-line form) + §T (U2-30: chain head + candidates T.1/T.2 + candidate one-line forms) + §U this section.
3. **Zero-touch declaration**: pre-increment lines 1-212 byte-identical (mechanically verified in this mint's receipt; md5 before `fc1099f969c3e79abf092881017954cf`, 39108 bytes, 212 lines, LF-only, UTF-8 no BOM); §A-§N (r1 base) and §O-§R (20261220 mint) untouched; the R-PRM-1.3/1.2/1.1/1.0 FINAL generations untouched; the route freeze table and the three verdict values / G three levels unchanged; zero face edits by this seat — the U2-2 face half (`tools/prm_pack.py` rubric_ver admission guard) belongs to the impl2-faces seat.
4. **Supersession note (version-law position, §R.3 mechanism)**: the 20261220 mint's self-referential enumerations — the version-law line's "carries increments only (§O-§R · zero deletion · zero rewrite · zero reordering)" and the amendment-motivation line's "rules exactly three RUBRIC-AMEND dispositions and all three land here" — read as of 20261220; under this increment the section enumeration extends to §O-§U and the RUBRIC-AMEND landing extends to U2-2 (rubric half) and U2-30. The original lines stay byte-pinned by the pre-increment md5; nothing inside them altered.
5. **Feed-anchor additions (r2 increment)**:

   | clause | source |
   |---|---|
   | §S | wave-2 ledger `design/upgrade-ledger2.json` U2-2 (chain SOURCE+CERT+PRIOR+BOUND, dedup partial; src_rows ZB53:15, ZB53:17, ZB55:3, ZB55:7, ZB56:1, ZB58:6, ZB59:19, ZB59:22, ZB96:15) + proposal sec.2.1.1 + this file §C.4 `:25`, §G `:44-46`, §L.4 `:126` + faces `tools/prm_ledger.py:19-20,109`, `tools/prm_score.py:374-401`, `tools/prm_pack.py:132` |
   | §T | wave-2 ledger U2-30 (chain SOURCE+CERT+BOUND, dedup new; src_rows ZB57:4, ZB93:8) |
   | §U | this increment's mechanical verification + wave-2 ledger meta (standards, row_accounting) + the on-disk ledger census (the S.2 at-mint reading) |

6. **Decision points registered (no assumption, no silent drop)**: (a) the promotion-class row shape — the ledger of record carries domain-acceptance admitted rows only (the S.2 at-mint census), so S.2 defines the promotion-class shape as the contract of record and registers its first landing as open; (b) U2-30's vehicle choice exercised = this r2 candidate block, the r3 disposition rides the next revision mint; (c) the executable checker face is not minted this wave, disclosed at S.3 — a whitelist-bound non-minting, not a silent skip. No new GAP id is minted by this seat: U2-2's and U2-30's gaps are ledger-carried, and the wave gap registry of record is `design/gaps.md` (wave-local).
7. **Row accounting**: U2-2 src_rows 9 of governing_total 9; U2-30 src_rows 2 of governing_total 2; the full row assignment lives in the wave closure-matrix source (schema `prmfb-closure/1`), so every governing row of this increment is traceable to its disposition — nothing silently dropped by this seat.

—— R-PRM-1.4r2 increment minted 20261221 · impl2-rubric seat (write-scope = rubric/ this file only · pre-increment lines 1-212 byte-identical · additive only · zero compile · zero network · DRAFT state, never self-promotes — promotion belongs to the calibration line per §G through a promotion-class verdict=admitted row) ——
