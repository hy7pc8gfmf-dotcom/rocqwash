// [FITTING] T4-integrate-merge.dwf.ts — 分家回流整合通用模板（指纹去重双闸→四路回流→包重铸→PRM·零 CPU）
// 派发前必换：__RSI_HOME__ / __DOMAIN__ / __HOMES_ROOT__（分家扫描根）/ __SRC_HOMES__（已知分家清单·空格分隔）
const RSI = "__RSI_HOME__";
const HOMES_ROOT = "__HOMES_ROOT__";
const SRC_HOMES = "__SRC_HOMES__";
const DOMAIN = "__DOMAIN__";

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
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-__DOMAIN__.md 全文＋contract.json amendments 段。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律；活家址写权面（点名席限定）；append-only（已存在行禁改）；指纹去重双闸（对活家址一查＋批内跨家互查二查）；fail-loud 禁修数；演化面漂移＝lawful（登记放行）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；python/git 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸（宪法面硬停/演化面放行）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}

phase("分家普查＋指纹去重双闸");
const survey = await agent("survey-分家普查").ask<SurveyOut>(
  "波=" + DOMAIN + "·本席＝survey（分家普查席·全只读·快照制）。\n" +
  "首动作＝逐字跑：python -I -c \"import os;[print(os.path.join(r,'rsi-work')) for r,d,f in os.walk(r'" + HOMES_ROOT + "') if 'rsi-work' in d][:8]\"\n" +
  "任务＝①全根扫 rsi-work 分家（已知：" + SRC_HOMES + "·以实扫为准）②逐家读 ledger.jsonl→**指纹去重双闸**：行指纹＝九字段（剔 prov）规范化 JSON 的 md5——对活家址一查＋批内跨家互查二查（同指纹多窝＝回流一条·prov.source_home 记首见窝·cross_home_count 入 inventory）③新候选/新类预注册/distills 清单④快照时戳逐家登记⑤产出 " + RSI + "/data/integ-inventory.json（对账表：原始 N→去重 M→回流 M'）＋" + RSI + "/findings/survey.md。\n" +
  "typed 回执＝{ ok, homes, rowsToIntegrate, newCands, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!survey.ok || !survey.rowsToIntegrate) {
  return { ok: false, wave: DOMAIN, reason: "分家普查未产回流清单（fail-loud）", detail: survey.summary.slice(0, 300) };
}

phase("四路回流");
const ledgerInt = await agent("ledger-int").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝ledger-int（账回流席·唯一 append ledger.jsonl 权）。\n" +
  "任务＝①按 inventory 逐行回流（prov 必带={source_home,cross_home_count,integrated_at}）②append-only（现有行禁改）③逐行 json.loads 试解析④回流后行数断言⑤产出 " + RSI + "/findings/ledger-int.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·回流行数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const candInt = await agent("cand-int").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝cand-int（候选回流席·只许新增 candidates/ 件）。\n" +
  "任务＝①inventory 新候选逐件复制入 candidates/（加 source 字段）②与现存件 md5 剔重③产出 " + RSI + "/findings/cand-int.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·回流件数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const regInt = await agent("reg-int").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝reg-int（登记册席·只许 append errors/registry.json dated 块）。\n" +
  "任务＝①新类预注册逐类审判（真类＝病案＋doctor 签名齐→正式 append dated；伪类→判语留 findings）②**anchors 演化面漂移＝lawful**（blockers 注明波主终刷）③产出 " + RSI + "/findings/reg-int.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec.json（evidence≥8 逐字-at-line·python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读→预注册落 " + RSI + "/findings/prereg.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定（对账表齐＋prov 全带＋隔离面齐）③rows " + RSI + "/data/score-rows.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP 终审⑤**anchors 演化面漂移＝lawful**（波主终刷提醒）。产出 " + RSI + "/findings/_oj.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("integ-volume", RSI + "/findings/_oj.md", { title: "回流整合判定卷", description: "指纹去重回流＋包重铸收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [survey, ledgerInt, candInt, regInt, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  homesIntegrated: survey.homes ?? 0,
  rowsMerged: survey.rowsToIntegrate ?? 0,
  judge: (oj.summary || "").slice(0, 300),
} as any;
