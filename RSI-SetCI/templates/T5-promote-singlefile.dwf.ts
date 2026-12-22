// [FITTING] T5-promote-singlefile.dwf.ts — 恰一文件晋升通用模板（sha256 双读→正典推送→skip/生效实证→PRM·零 CPU）
// 派发前必换：__RSI_HOME__ / __REPO__ / __DOMAIN__ / __SRC_FILE__（候选账/晋升源·真 face）/ __DST_FILE__（正典位·仓内路径）/ __RX__（处方引用号）
const RSI = "__RSI_HOME__";
const REPO = "__REPO__";
const SRC_FILE = "__SRC_FILE__";
const DST_FILE = "__DST_FILE__";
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
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-__DOMAIN__.md 全文＋CANON.md §二。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（push 席 GPG 除外）；NETRED 单飞·退避 120s；正典律（推送走 CANON §一 P1-P8·NET-HEAL 前置·对齐先行·GPG·舞步六步）；恰一文件断言（其余零字节）；sha256 双读核（间隔 3 秒两读一致＝源稳定）；fail-loud 禁修数；语域令（commit 英文·尾注 `Rx: __RX__`）；苹果侧/守护门零触碰。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：net_probe/net_diag／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；git/curl/python 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋账面核验＋NET-HEAL");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,io\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "import os\n" +
  "print('anchor_bad',bad,'src_in',os.path.exists(r'" + SRC_FILE + "'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
const net = await agent("net-NETHEAL").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net（NET-HEAL 席·推送前置·探活+重钉·轻量请求）。\n" +
  "首动作＝逐字跑：git -C \"" + REPO + "\" ls-remote --heads origin main && git -C \"" + REPO + "\" ls-remote --heads origin main\n" +
  "任务＝判活唯一探针＝direct ls-remote 裸 rc 连 2 过→死窗＝等窗如实登记（波停候窗·禁硬闯）→活则复验 api 面双活。产出 " + RSI + "/findings/net.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·双活读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（深窗候窗）", detail: net.summary.slice(0, 300) };
}

phase("恰一文件晋升＋正典推送");
const promote = await agent("promote-双读").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝promote（晋升席·恰一文件·sha256 双读核）。\n" +
  "首动作＝逐字跑：python -I -c \"import hashlib;print(hashlib.sha256(open(r'" + SRC_FILE + "','rb').read()).hexdigest())\"\n" +
  "任务＝①sha256 双读核（间隔 3 秒两读一致＝源稳定）②字节同一复制 → `" + DST_FILE + "`（复制后 sha256 对源断言一致）③恰一文件断言（git -C " + REPO + " status --porcelain＝恰此件·其余零）④目标格式解析断言（json 可解析·结构性字段在）⑤产出 " + RSI + "/findings/promote.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·断言读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!promote.ok) {
  return { ok: false, wave: DOMAIN, reason: "恰一文件晋升未成（fail-loud 禁推）", detail: promote.summary.slice(0, 300) };
}
const push = await agent("push-正典推送").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（正典推送席·P1-P8·唯此席可写远端）。\n" +
  "任务＝**CANON §一 P1-P8**：P1 对齐重 fetch→P2 前闸（N/A 如实）→P3 git add 恰 1 文件断言→GPG commit（英文·尾注 `Rx: __RX__`）→P4 舞步六步（留痕·失败先复保护·≤3）→P5 缓存回写 N/A→P6 推后双验→P7 盯炉（排队候烧如实·闭合判据按工单）→P8 进展申报（VERIFIED not declared）→产出 " + RSI + "/findings/push.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id·队列位）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const watch = await agent("watch-盯守").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch（盯守席·gh api 只读·15 分钟轮·帽 16h 含排队）。\n" +
  "任务＝①盯 push 新炉至终态（排队如实）②闭合判据读数采集（按工单：skip 行/门时长坍缩/四证）③产出 " + RSI + "/findings/watch.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·闭合读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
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
  "任务＝①时戳核（E8 律）②label 机械裁定（工单定义·候验未达＝waiting-verified 如实降格）③rows " + RSI + "/data/score-rows.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP 终审⑤**anchors 演化面漂移＝lawful**（波主终刷提醒）。产出 " + RSI + "/findings/_oj.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("promote-volume", RSI + "/findings/_oj.md", { title: "晋升波判定卷", description: "恰一文件＋正典推送＋实证收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, promote, push, watch, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;
