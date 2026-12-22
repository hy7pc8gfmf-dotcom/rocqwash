// wf-setci-rsi-skillrecon-001.dwf.ts — SKILLRECON-001 双技能目录和解波（超集保留·零矛盾零过时零废弃·零CPU）
const K = "D:/ComplexAnalysis/knowledge/skills";
const Z = "C:/Users/Live/.zcode/skills";
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const CANONDOC = RSI + "/findings/recon-canon-001.md";
const DOMAIN = "SETCI-RSI-SKILLRECON-001";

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
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-SKILLRECON-001.md 全文＋共享正典 " + CANONDOC + "（裁决表·全席唯一上下文源）。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令与裁决表』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（纯文本对勘/合并）；**双树写权＝裁决表逐件点名（Z→K 传播席只写 K·内容裁决席只写裁决表与 Z 侧并段·零越界）**；超集保留（K 独有段并入 Z·禁丢段）；零矛盾零过时零废弃（终版逐件扫）；字符限（SKILL.md 逐件字节计数·超限拆档登记）；语言五闸（产出面随文件既有语域）；fail-loud 禁修数。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；ai_flavor_detect 不适用（零新 EN 产出面·随既有语域）→【不适用登记】；文件操作按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋裁决表铸造（共享正典）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'K',os.path.isdir(r'" + K + "'),'Z',os.path.isdir(r'" + Z + "'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
const adjud = await agent("adjud-裁决表铸造").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝adjud（裁决表铸造席·只许写裁决表 " + CANONDOC + "）。\n" +
  "首动作＝逐字跑：python -I -c \"import os,hashlib\nK=r'" + K + "';Z=r'" + Z + "'\nfor r,d,fs in os.walk(K):\n    for f in fs:\n        kp=os.path.join(r,f); zp=os.path.join(Z,os.path.relpath(kp,K))\n        if os.path.exists(zp):\n            mk=hashlib.md5(open(kp,'rb').read()).hexdigest(); mz=hashlib.md5(open(zp,'rb').read()).hexdigest()\n            if mk!=mz: print('DIV',os.path.relpath(kp,K))\"\n" +
  "任务＝①复跑全量 md5 对勘（对表主会话三分类：14 一致／8 分歧〔7 Z-newer＋cw-tail-supply 同分钟异字节〕／K README 留守）②八件逐件内容 diff 裁决：K 独有段有无（有→并段令：先并 Z 再传）／Z 纯超集→Z 字节直传播令／cw-tail-supply 逐行 diff 定谳③**字符限核**：传播后逐 SKILL.md 字节计数表④产出裁决表 " + CANONDOC + "（逐件：分类/动作/去向/K 独有段判定/字符计数·typed 全表）＋" + RSI + "/findings/adjud.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·八件裁决）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!adjud.ok) {
  return { ok: false, wave: DOMAIN, reason: "裁决表未成（fail-loud）", detail: adjud.summary.slice(0, 300) };
}

phase("双树和解执行（Z→K 传播＋并段＋过时扫）");
const reconcile = await agent("reconcile-和解执行").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝reconcile（和解执行席·只许写 K 侧被裁决件与 Z 侧并段）。\n" +
  "首动作＝逐字跑：python -I -c \"import io;t=io.open(r'" + CANONDOC + "',encoding='utf-8').read();print(t.count('DIV'))\"\n" +
  "任务＝①按裁决表逐件执行：Z 纯超集件→字节 copy Z→K（K 原件先移入 K 侧 .pre-recon-bak-20261220/ 留档）／K 独有段件→先并段入 Z（dated 块）再传播②cw-tail-supply 按裁决行执行③终态核：两树共享面 md5 全对称（K README 例外登记）④**过时/废弃扫面**：终版逐 SKILL.md 扫 9.1 现役词面／死路径／被取代版本钉／空壳段→发现即修或登记⑤产出 " + RSI + "/findings/reconcile.md（逐件执行单）。\n" +
  "typed 回执＝{ ok, summary（含判定行·传播件数/并段数/扫面结果）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("终态验证（对称＋字符限＋零过时）");
const verify = await agent("verify-终态验证").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝verify（终态验证席·全只读）。\n" +
  "任务＝①全量 md5 终核：两树 13 目录共享面逐件一致表（K README 例外行）②字符限核：逐 SKILL.md 字节计数表（超限件如实登记候裁）③零过时复扫（reconcile 扫面复读）④零矛盾抽检（终版三件跨读：cw-ci-sop／rocqwash-net-ops／cw-tail-supply 无互斥条款）⑤产出 " + RSI + "/findings/verify-recon.md（终态对称表）。\n" +
  "typed 回执＝{ ok, summary（含判定行·对称率/字符限表）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-skillrecon").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-skillrecon.json（evidence≥8 逐字-at-line：裁决表头行＋逐件裁决行样例＋和解执行单行＋终态对称表行＋字符限表行＋零过时扫面行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-skillrecon.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-skillrecon").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-skillrecon.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝双树和解成立：八件裁决全执行＋终态全对称＋零过时＋字符限内）→预注册落 " + RSI + "/findings/prereg-skillrecon.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-skillrecon").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-SKILLRECON-001＋裁决表。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝裁决表逐件执行＋终态全对称＋零过时扫面③rows " + RSI + "/data/score-rows-skillrecon.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[SKILLRECON]-[n] 终审。产出 " + RSI + "/findings/_oj-skillrecon.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("skillrecon-volume", RSI + "/findings/_oj-skillrecon.md", { title: "SKILLRECON001 双技能目录和解判定卷", description: "超集保留·零矛盾零过时零废弃·两树对称终态·收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [adjud, reconcile, verify, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 5,
  wave: DOMAIN,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  agentsOk: okN + "/" + all.length,
  judge: (oj.summary || "").slice(0, 300),
} as any;
