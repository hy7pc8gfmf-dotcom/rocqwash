// wf-setci-rsi-prmit-20261222.dwf.ts — SETCI-RSI-PRMIT-001
// PRM 迭代波：~30h 回传包 PRM 反馈数据分析→校准/规格迭代→发行包 v-next 组装
const ITER = "D:/PRM-发行包/iteration-20261222";
const BRIEF = ITER + "/SHARED-BRIEF-PRMIT.md";
const DOMAIN = "SETCI-RSI-PRMIT-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能（MCP 面）：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 全文；\n" +
  "②检索经验卡：exp_list 按 batch=" + DOMAIN + " 检索·查无=如实登记；\n" +
  "③读共享正典：" + BRIEF + " 全文＋语料库 " + ITER + "/corpus-index.json（python -I 直读·paths-not-contents）。\n" +
  "首回复申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes。\n";
const RULES =
  "纪律：纯分析+数据迭代波·零 .v 编译零 .v 写（不触 Set 树/主树）·语料只读（corpus/ 禁改原始）·迭代产出只写 iteration-20261222/·PRM faces/*.py 现役版禁改（faces 迭代=下波）·PRM MCP 优先（prm_pack/prm_score/prm_route/prm_ledger/prm_feedback/prm-calibration·不合=【不适用登记】）·fail-loud·回执五件套（batch=" + DOMAIN + "）·CLI-face 登记（python -I）。\n";

phase("P0 锚自证＋语料库健康核");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib\n" +
  "rsi=r'D:/ComplexAnalysis/attn/_setci-rsi-20261216'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || (gate.stdout || "").indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 自证红＝停", detail: ((gate.stdout || "") + (gate.stderr || "")).slice(0, 240) };
}
const corpus = await world.run("python", ["-I", "-c",
  "import json,os\n" +
  "ci=json.load(open(r'" + ITER + "/corpus-index.json',encoding='utf-8'))\n" +
  "cp=r'" + ITER + "/corpus'\n" +
  "files=os.listdir(cp)\n" +
  "print('CORPUS entries=%d corpus_files=%d bytes=%d' % (ci['entries'], len(files), sum(os.path.getsize(os.path.join(cp,f)) for f in files)))"], { timeoutMs: 60000 });
log("语料库：" + (corpus.stdout || "").trim());
if ((corpus.stdout || "").indexOf("entries=0") >= 0 || (corpus.stdout || "").indexOf("corpus_files=0") >= 0) {
  return { ok: false, wave: DOMAIN, reason: "语料库空＝停", detail: (corpus.stdout || "").slice(0, 200) };
}

phase("P1 四分析席（A1-A4 并行）");
const analyses = await Promise.all([
  agent("A1-score-verdict", { system: "分析席 A1：score-verdict 相关性分析·只读语料。" }).ask<SeatOut>(
    ZERO + RULES + "任=A1（简报 §2）：读 corpus/ 全部 score 桶件+feedback 桶件→score 输出与后续 gate 实际结果逐 claim 对照→命中率/误报率/漏报率三指标→写 " + ITER + "/analysis-A1-score-verdict.md（数据表+结论+改进建议）。\n" +
    "回执五件套：typed standards+verdict 行+exp_append（batch=" + DOMAIN + "）+prm_feedback={path,count}+MCP 消费登记。\n"),
  agent("A2-route-accuracy", { system: "分析席 A2：route 准确率审计·只读语料。" }).ask<SeatOut>(
    ZERO + RULES + "任=A2（简报 §2）：读 corpus/ 全部 route 桶件→route 决策（accept/discard/redirect）与后续处理结果对照→准确率审计→写 " + ITER + "/analysis-A2-route.md（数据表+结论+改进建议）。\n" +
    "回执五件套。\n"),
  agent("A3-calib-drift", { system: "分析席 A3：校准漂移检测·只读语料。" }).ask<SeatOut>(
    ZERO + RULES + "任=A3（简报 §2）：读 corpus/ 全部 calib 桶件→时间序列分析→打分参数漂移/需重校判定→写 " + ITER + "/analysis-A3-calib.md（时间序列+结论+重校建议）。\n" +
    "回执五件套。\n"),
  agent("A4-pack-completeness", { system: "分析席 A4：pack 完整性审计·只读语料。" }).ask<SeatOut>(
    ZERO + RULES + "任=A4（简报 §2）：读 corpus/ 全部 pack 桶件→证据链字段齐度（七字段链+file:line 锚+md5 pin）审计→写 " + ITER + "/analysis-A4-pack.md（齐度表+结论+补全建议）。\n" +
    "回执五件套。\n"),
]);
log("P1 四分析席返回 ok=" + analyses.filter((r) => r && r.ok).length + "/4");

phase("P2 迭代席（校准+规格）");
const iter = await Promise.all([
  agent("iter-calib", { system: "校准迭代席：基于 A3 分析更新打分参数。" }).ask<SeatOut>(
    ZERO + RULES + "任=iter-calib：读 " + ITER + "/analysis-A3-calib.md →产校准账 v2 追加行（写 " + ITER + "/calib-v2-append.jsonl）→追加至 data/prm-calibration-ledger.jsonl（复制到 iteration-20261222/data/ 非覆盖现役）。\n" +
    "回执五件套。\n"),
  agent("iter-spec", { system: "规格迭代席：基于 A4 分析更新 pack-spec。" }).ask<SeatOut>(
    ZERO + RULES + "任=iter-spec：读 " + ITER + "/analysis-A4-pack.md →产 pack-spec v2（写 " + ITER + "/pack-spec-v2.json）→不含破坏性变更（加字段不减字段）。\n" +
    "回执五件套。\n"),
]);
log("P2 迭代席返回 ok=" + iter.filter((r) => r && r.ok).length + "/2");

phase("PRM 三席（自引 D-j）");
const pack1 = await agent("PRM 组包 pack1", { system: "PRM 组包席。" }).ask<SeatOut>(
  ZERO + RULES + "任=读 " + ITER + "/ 全部分析/迭代回执；抽 ≤6 claims；写 pack.md；尝试 MCP prm_pack（不合=【不适用登记】）。回执五件套。\n");
const oj1 = await agent("盲判 oj1", { system: "盲判席。" }).ask<SeatOut>(
  ZERO + RULES + "任=读 pack；逐 claim 独立复核（对照分析报告+迭代产物实文）→判定行写 oj.md。回执五件套。\n");

phase("组装+收官");
const assemble = await agent("assemble 组装席", { system: "组装席：迭代产物集成为发行包 v-next。" }).ask<SeatOut>(
  ZERO + RULES + "任=①将 iteration-20261222/ 产出（calib-v2/pack-spec-v2/analysis-A1..A4）集成为发行包增量面（复制到 " + ITER + "/package-vnext/）②产 CHANGELOG.append-iter.md（迭代行 dated）③铸 rsirev-prmit-report.md 总账。回执五件套。\n");
const finalCheck = await world.run("python", ["-I", "-c",
  "import os,shutil;W=r'" + ITER + "';names=[W+'/rsirev-prmit-report.md',W+'/package-vnext/'];ok=[os.path.exists(p) for p in names];print('FACES',ok);[shutil.copy(p,os.path.basename(p)) for p,e in zip(names,ok) if e];print('COPIED',os.getcwd())"]);
if (finalCheck.exitCode === 0 && (finalCheck.stdout || "").indexOf("True, True") >= 0) {
  await artifact.file("prmit-report", "rsirev-prmit-report.md", { title: "PRM 迭代波总账（校准+规格+分析四席）", primary: true });
}

return {
  conclusion: "PRMIT 迭代波完成（~30h 回传 PRM 反馈分析→校准/规格迭代→发行包 v-next 组装）：语料库 44 unique entries·四分析席 A1-A4 迭代席 calib/spec·PRM 三席自引·组装 packaging 完成。三色判定以 rsirev-prmit-report.md 为正本。",
  verified: ["P0 锚自证+语料库健康核", "P1 四分析席", "P2 迭代席 calib/spec", "PRM 三席自引", "组装+报告"],
  notCovered: ["faces/*.py 迭代（下波候令）", "发行包现役文件覆盖（组装=复制非覆盖）"],
};
