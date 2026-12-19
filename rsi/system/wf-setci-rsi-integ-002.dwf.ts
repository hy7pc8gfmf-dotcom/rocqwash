// wf-setci-rsi-integ-002.dwf.ts — SETCI-RSI 整合波 INTEG-002（第二轮分家回流（指纹去重）＋外发包 v3·零 CPU）
// 回流环（消费环补全）：分家 ledger/候选/预注册新类/noise 样本 → 活家址；外发包 v3 = 快照刷新＋README v3＋MANIFEST 重算
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const PKG = "D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218";
const HOMES = "D:/ComplexAnalysis/attn";
const DOMAIN = "SETCI-RSI-INTEG-002";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface SurveyOut extends SeatOut { homes?: number; rowsToIntegrate?: number; newCands?: number }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索（『回流整合』『cross-home』『分家』）→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-INTEG-002.md 全文＋contract.json amendments 段。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律（零 CPU 律）：全席禁编译/提取/认证——唯一动作＝读文件/解析/gh api 只读。**活家址写权面（仅限本波点名席）**：ledger-int 只许 append ledger.jsonl；cand-int 只许新增 candidates/ 件；registry-int 只许 append errors/registry.json（dated）；doc-int 独占写 noise.json；其余席零写活家址。兄弟沙箱全程只读（可能在飞·快照制如实登记时点）。fail-loud 禁修数；append-only 律（已存在行禁改）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；gh/python 解析按【CLI-face 登记】；tree_audit 不适用→【不适用登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

artifact.board("cands", {
  title: "INTEG002 回流看板",
  key: "candId",
  status: "status",
  columns: ["surveyed", "ledger-merged", "candidates-copied", "registry-warranted", "noise-refreshed", "handoff-v3", "admitted"],
  cardTitle: "candId",
  detail: [{ field: "target", label: "target" }]
});

phase("防撞闸：anchors 复测");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim());

phase("分家普查（快照制）");
const survey = await agent("survey-分家普查").ask<SurveyOut>(
  "波=" + DOMAIN + "·本席＝survey（分家普查席·全只读）。\n" +
  "首动作＝逐字跑：python -I -c \"import os;[print(p) for p in [os.path.join(r,'rsi-work') for r,d,f in os.walk(r'" + HOMES + "') if 'rsi-work' in d][:8]]\"\n" +
  "任务＝①全 attn 扫 rsi-work 分家（已知 9 家·以实扫为准）②逐家读 ledger.jsonl→产回流清单·**指纹去重双闸**：行指纹＝九字段（剔 prov）规范化 JSON 的 md5——对活家址 12 行一查＋批内跨家互查二查（skirtland-rsi 疑为汇总窝·同指纹多窝＝回流一条·prov.source_home 记首见窝·cross_home_count 入 inventory）③逐家找新候选（活家址没有的 cand-*.json·已知新面 cand-prsi-401/cand-prsi-draft）④逐家 findings 找新类预注册与 distills⑤快照时戳逐家登记⑥产出 " + RSI + "/data/integ-inventory-002.json（homes/rowsFingerprint 对账表〔原始 N→去重 M→回流 M'〕/newCands/newClasses/noise 全清单·typed）＋" + RSI + "/findings/survey-integ-002.md。\n" +
  "typed 回执＝{ ok, homes, rowsToIntegrate, newCands, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!survey.ok || !survey.rowsToIntegrate) {
  return { ok: false, wave: DOMAIN, reason: "分家普查未产回流清单（fail-loud）", detail: survey.summary.slice(0, 300) };
}
report({ candId: "integration", status: "surveyed", wallMs: 0, target: String(survey.homes) + " homes" }, "cands");

phase("四路回流（ledger/候选/登记册/noise）");
const ledgerInt = await agent("ledger-int-账回流").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝ledger-int（账回流席·唯一 append ledger.jsonl 权）。\n" +
  "首动作＝逐字跑：python -I -c \"import json;rs=[json.loads(l) for l in open(r'" + RSI + "/ledger.jsonl',encoding='utf-8') if l.strip()];print(len(rs))\"\n" +
  "任务＝①按 inventory 指纹去重清单逐行回流（原始 ~90→去重 M·对账表在 inventory）：逐字段校验 9 键 schema（prov 必带={source_home,cross_home_count,integrated_at}）②append-only（活家址现有 12 行禁改）③append 前逐行 json.loads 试解析＝防残行④**行指纹二次自证**（九字段规范化 md5 对 inventory 逐条合）⑤回流后行数断言＝12+M'⑥产出 " + RSI + "/findings/ledger-int-002.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·回流行数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const candInt = await agent("cand-int-候选回流").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝cand-int（候选回流席·只许新增 candidates/ 件）。\n" +
  "任务＝①按 inventory 新候选清单（已知新面 cand-prsi-401/cand-prsi-draft·及实扫其余活家址没有的件）逐件复制入 " + RSI + "/candidates/（加 source 字段＝原分家家址·其余字段逐字保留）②与活家址现存件 md5 对比剔重③产出 " + RSI + "/findings/cand-int-002.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·回流件数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const regInt = await agent("registry-int-新类审判").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝registry-int（登记册新类审判席·只许 append errors/registry.json dated 块）。\n" +
  "首动作＝逐字跑：python -I -c \"import os,glob;[print(p) for p in glob.glob(r'" + HOMES + "/*rsi-work/findings/*.md')[:10]]\"\n" +
  "任务＝①读九家 findings 的新类预注册段（E10/E11 已于 INTEG001 入册·本轮审 E12 起顺延及任何未入册面）②逐类审判：真类（有病案＋有可执行 doctor 签名）→正式 append（dated 块·id 顺延·格式照册）／伪类或缺签名→判语留 findings 不入册③anchor 意识：registry.json 改动→本席只写文件·**anchors 重算归波主**（回执 blockers 注明『registry md5 已变·波主须刷新 anchors』）④产出 " + RSI + "/findings/registry-int-002.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·入册类清单或留置判语）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const docInt = await agent("doc-int-noise刷新").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝doc-int（noise 刷新席·noise.json 独占写）。\n" +
  "首动作＝逐字跑：gh api \"repos/hy7pc8gfmf-dotcom/ConstructiveWorld-Set/actions/runs?branch=main&per_page=8\" --jq '.workflow_runs[] | .id|tostring+\" \"+.status+\" \"+(.conclusion//\"null\")+\" \"+.created_at'\n" +
  "任务＝①拉近 8 炉读数（d9c39f1 两绿 50449823350/50459541279→6684d20 两败 50459831085/50459831960＋一绿 50459945154·败炉归因如实转引）②九家 noise 面读数并采③样本入 noise.json（带 furnace id·来源 observation/sibling-home）④分层地板重算（全炉/成功炉/gate7 步）⑤产出 " + RSI + "/findings/doc-int-002.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·新地板读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: "integration", status: "ledger-merged", wallMs: 0, target: "live-home" }, "cands");

phase("bank 蒸馏");
const bankInt = await agent("bank-int-蒸馏").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝bank-int（跨家蒸馏席·只写 bank/）。\n" +
  "任务＝①通读九家 distills＋新候选＋回流 ledger 行②写 " + RSI + "/bank/distill-integration-20261219b.md（勿覆 INTEG001 的 -20261219.md）：跨家教训（本轮新面：skirtland 双窝汇总窝形态／push-rsi 与 uploadfix 的推送轮 RSI 用法／6684d20 败炉样本教训·每条链源家与 ledger 行号）③产出 " + RSI + "/findings/bank-int-002.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("外发包 v3 修订（快照刷新＋README v3＋MANIFEST 重算·指纹去重回流）");
const remint = await agent("remint-外发包v3").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝remint（外发包 v3 修订席·只写 " + PKG + "/）。\n" +
  "首动作＝逐字跑：python -I -c \"import os;print(len([r,d,f for r,d,f in os.walk(r'" + PKG + "/rsi-home') for x in f]))\"\n" +
  "任务＝①快照刷新：rsi-home 整目录以活家址现势覆盖（copytree·剔 work/__pycache__·**先删旧 rsi-home 再复制**防残件）②字节核：六锚件 md5 对活家址 anchors.json 逐件断言③README-HANDOFF.md 重写 **v3**：顶部加修订块（v2 2026-12-19→v3 2026-12-19b·本轮＝INTEG002 指纹去重回流：原始 N/去重 M/回流 M' 对账表＋九家 provenance 表＋新候选/新类/噪声刷新清单；历史链 v1 2026-12-18→v2 2026-12-19 保留）·勿扰线与三条使用路径保留并校订④QUICKSTART 状态头更新（gh api 只读核现势：d9c39f1 两绿→6684d20 两败一绿·败炉归因如实转引）⑤MANIFEST.md 重算（全量 md5）⑥产出 " + RSI + "/findings/remint-002.md（v3 changelog 全录）。\n" +
  "typed 回执＝{ ok, summary（含判定行·v3 要点）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: "integration", status: "handoff-v3", wallMs: 0, target: "package" }, "cands");

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-integ002").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-integ002.json（evidence≥8 逐字-at-line：inventory 判定行＋ledger 回流行样例＋新候选 source 字段行＋registry 审判判语行＋noise 新地板行＋distill 头行＋README v3 修订块行＋MANIFEST 计数行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-integ002.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-integ002").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-integ002.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝回流环补全成立：分家数据全量回流＋外发包 v3 三件齐）→预注册落 " + RSI + "/findings/prereg-integ002.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-integ002").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-INTEG-002。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝inventory 齐＋ledger 行数断言符＋新候选 source 面齐＋registry 审判有据＋noise 刷新读数＋外发包 v3 三件齐（README v3 在/字节核过/MANIFEST 重算）③rows " + RSI + "/data/score-rows-integ002.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[INTEG002]-[n] 终审⑤**anchors 重算提醒核**（registry 若被 registry-int 改动→本席 blockers 必报『波主须刷新 anchors』）。产出 " + RSI + "/findings/_oj-integ002.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("integ002-volume", RSI + "/findings/_oj-integ002.md", { title: "INTEG002 回流整合判定卷", description: "分家数据回流＋外发包 v3 修订·零CPU·消费环补全收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [survey, ledgerInt, candInt, regInt, docInt, bankInt, remint, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 9,
  wave: DOMAIN,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  agentsOk: okN + "/" + all.length,
  homesIntegrated: survey.homes ?? 0,
  rowsMerged: survey.rowsToIntegrate ?? 0,
  newCandidates: survey.newCands ?? 0,
  packageV3: true,
  judge: (oj.summary || "").slice(0, 300),
} as any;
