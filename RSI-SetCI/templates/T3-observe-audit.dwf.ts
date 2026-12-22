// [FITTING] T3-observe-audit.dwf.ts — 观测审计通用模板（零 CPU·gh/api 只读·兄弟炉当试跑台·对答案→盲判→入册）
// 派发前必换：__RSI_HOME__ / __DOMAIN__ / __TARGET_RUN__（被观测炉 run id）/ __CLAIM_FILE__（预测/主张候选 json）
const RSI = "__RSI_HOME__";
const TARGET_RUN = "__TARGET_RUN__";
const DOMAIN = "__DOMAIN__";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-__DOMAIN__.md 全文＋CANON.md §四。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：**零 CPU 律（最高·违者废单）——全席禁编译/提取/认证·唯一动作＝读文件/解析/gh api 只读**；NETRED 单飞·轮询 ≥90s·退避 120s；依附 PRM（零自设评判·discard 同样计胜）；预测签名只引日志词表字面（禁凭记忆铸字面·GAP-3 律）；日志解析锚 ASCII 判定行（GBK 面禁解析·GAP-6 律）；fail-loud 禁修数。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；tree_audit 不适用（零编译）→【不适用登记】；gh/curl/python 解析按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋对答案取证");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim());
const obs = await agent("obs-对答案取证").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝obs（对答案取证席·gh/api 只读·零干预）。\n" +
  "首动作＝逐字跑：gh api repos/__REPO_API__/actions/runs/" + TARGET_RUN + " --jq '.status+\" \"+(.conclusion//\"null\")'\n" +
  "任务＝①预测签名逐项对答案（__CLAIM_FILE__ 的 observable 逐条 vs " + TARGET_RUN + " 实测·gh/api 只读＋已落盘日志解析·锚 ASCII 判定行）②命中表落 " + RSI + "/findings/obs-evidence.md（逐项：预测/实测/判✅逐字或⚠️语义变体）③旁证读数采集④零写零干预铁律全程。\n" +
  "typed 回执＝{ ok, summary（含判定行·命中 N/N）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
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
  "任务＝①时戳核（E8 律：prereg 先于本席 label 裁定）②label 机械裁定＝命中全签名＋不变量全持③rows " + RSI + "/data/score-rows.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP 终审。产出 " + RSI + "/findings/_oj.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("obs-volume", RSI + "/findings/_oj.md", { title: "观测审计判定卷", description: "对答案＋盲判收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [obs, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 4,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  hitRatio: (obs.summary.match(/\d+\/\d+/) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;
