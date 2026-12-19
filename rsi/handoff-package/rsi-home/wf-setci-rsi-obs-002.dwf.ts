// wf-setci-rsi-obs-002.dwf.ts — 红炉独立定谳＋兄弟修复审计波（观测模式·零 CPU·零推送·first-lock-wins 尊重）
// 六件 NEW-module born-clean 违规根因逐件定谳→正解处方→兄弟修法 正解/偏航/假绿 三判据审计→PRM 收口
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const LOGDIR = RSI + "/work/logs_50003738686/Certification (shared body) _ Rocq 9.3 build + coqchk (single Live tree, cold build)";
const REPO = "hy7pc8gfmf-dotcom/ConstructiveWorld-Set";
const REDRUN = "50003738686";
const SIX = "cwb_rs_balanced|leaf_splits_a|leaf_splits_b|leaf_splits_c|leaf_splits_d|R1_ProperWitnessBijection_draft";
const DOMAIN = "SETCI-RSI-OBS-002";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; fixVerdict?: string; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索（『born-clean 违规』『magic 清零 RECAST』『leaf_splits』『vm_cast』）→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-OBS-002.md 全文。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律（零 CPU 律＋条款 O·违者废单）：全席禁编译/提取/认证——唯一动作＝读本地日志＋gh api 只读；**兄弟会话持修复锁（first-lock-wins）：零推送零抢跑零 mid-flight 干预**；轮询 ≥90s·退避 120s；依附 PRM（零自设评判）；fail-loud 禁修数；日志解析锚 ASCII 判定行（GBK 面禁解析·GAP-[OBS001]-6）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；tree_audit 不适用（零编译）→【不适用登记】；gh/python 解析按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

artifact.board("cands", {
  title: "OBS002 审计看板",
  key: "candId",
  status: "status",
  columns: ["root-caused", "watching", "fix-verified", "fix-flagged", "pending"],
  cardTitle: "candId",
  detail: [{ field: "target", label: "target" }]
});

phase("防撞闸：anchors 复测＋日志面在位");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os,time\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "log7=os.path.exists(r'" + LOGDIR + "/10_gate7 extraction execution (post-build, red-on-growth).txt')\n" +
  "print('anchor_bad',bad,'gate7log',log7)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim());

phase("日志法证＋六件源面定谳＋pin 审计");
const logF = await agent("log-forensics-日志法证").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝log-forensics（红炉日志法证席·纯解析）。\n" +
  "首动作＝逐字跑：python -I -c \"io=open(r'" + LOGDIR + "/10_gate7 extraction execution (post-build, red-on-growth).txt',encoding='utf-8',errors='replace');ls=io.read().splitlines();print(len(ls))\"\n" +
  "任务＝①gate7 红块逐行取六件读数（magic/missing 具体数字·rc 值·逐件行号留痕）②build 面（compiled=63 的 63 件清单尾部 20 行）与 #77 读数（compiled=5）对照＝谁落了这批件③step2/3 面取 head sha 与 quiescence 判定④gate1/4/6 前闸读数留痕⑤产出 " + RSI + "/findings/log-forensics-002.md（行号锚全带）。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const modF = await agent("mod-forensics-六件定谳").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝mod-forensics（六件源面根因席·gh api 只读）。\n" +
  "首动作＝逐字跑：gh api repos/" + REPO + "/contents/ConstructiveWorld_Live?ref=$(gh api repos/" + REPO + " --jq .default_branch) --jq '.[].name' | grep -iE \"" + SIX + "\" || echo NONE-IN-ROOT\n" +
  "任务＝①定位六件在仓内实际路径（gh api 只读·contents/tree 递归）②逐件拉源全文（contents API·base64 解码）③泄露三通道逐件分类：vm_cast_no_check 位点数／Obj.magic 面／Require Reals 等毒 token／Admitted/sorry／Prop 承载语句面④逐件根因定谳（判例对表：PRB3 rs_weighted 7 magic RECAST 处方形）⑤产出 " + RSI + "/findings/mod-forensics-002.md（逐件：路径/通道/位点行号/根因判语）。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const pinA = await agent("pin-audit-闸pin审计").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pin-audit（防假绿闸 pin 审计席·gh api 只读）。\n" +
  "首动作＝逐字跑：gh api repos/" + REPO + "/commits?per_page=5 --jq '.[] | .sha[0:7]+\" \"+.commit.message' | head -8\n" +
  "任务＝①origin/main 现势 HEAD 的 gate 脚本族 md5 实测（contents API base64 解码→md5·对照契约 gate_script_pins 八件：gate7_extract_run.py/gate7_extract_baseline.json/gate5/gate1/2/4/6/黑名单）②main_workflow_yml md5 对照③落岸提交面走查（redrun 前后 10 commit·谁落的六件）④审计三判据基线读数留痕（pin 表逐件 match/mismatch）。产出 " + RSI + "/findings/pin-audit-002.md＋" + RSI + "/data/pin-audit-002.json。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: "cand-005", status: "watching", wallMs: 0, target: "sibling-fix-furnace" }, "cands");

phase("只读盯兄弟修复炉至终态");
const watchS = await agent("watch-sib-兄弟炉").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch-sib（兄弟修复炉只读盯守席·零干预）。\n" +
  "首动作＝逐字跑：gh api \"repos/" + REPO + "/actions/runs?branch=main&per_page=3\" --jq '.workflow_runs[] | .id|tostring+\" \"+.status+\" \"+(.conclusion//\"null\")+\" \"+.head_sha[0:7]'\n" +
  "任务＝①识别 redrun " + REDRUN + " 之后的新 main 炉（兄弟修复载体）②轮询其终态（≥90s 间隔·退避·帽 60 轮）③终态即提读数：六件逐件 gate7 行（" + SIX + "）＋gate7 总结行＋gate 脚本 pin 面是否被动（对照 pin-audit 基线）④修法三判据初判：RECAST 形（六件 rc=0 magic=0/0）/删件形（roster 减且有删除提交）/闸动形（pin mismatch＝假绿红旗）⑤产出 " + RSI + "/findings/watch-sib-002.md。若帽满未现新炉＝如实 pending 收卷。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: "cand-005", status: watchS.ok ? "fix-verified" : "pending", wallMs: 0, target: "sibling-fix-furnace" }, "cands");

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-obs002").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-obs002.json（evidence≥8 逐字-at-line：六件 gate7 红行＋逐件根因判语行＋pin 审计判定行＋watch 修法三判据读数行＋WAVE-ORDER 派令律行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-obs002.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-obs002").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-obs002.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝六件根因定谳成立＋正解处方 born-clean 形＋审计三判据有读数）→预注册落 " + RSI + "/findings/prereg-obs002.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-obs002").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-OBS-002。\n" + ZERO +
  "任务＝①时戳核（E8 律：prereg 先于本席 label 裁定）②label 机械裁定＝六件根因表齐（逐件通道＋行号锚）＋处方引 born-clean 判例＋pin 审计有读数③fixVerdict 三判据终审（正解/偏航/假绿·若兄弟炉已现；未现则 pending 如实）④rows " + RSI + "/data/score-rows-obs002.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证⑤GAP-[OBS002]-[n] 终审。产出 " + RSI + "/findings/_oj-obs002.md。\n" +
  "typed 回执＝{ ok, admitted, fixVerdict, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("apply 建议书（零推送·交用户裁决）");
let pkg = "?";
if (oj.admitted === true) {
  const apply1 = await agent("apply1-obs002").ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝apply1（建议书席·零推送·交用户裁决转达）。\n" +
    "任务＝①建议书 " + RSI + "/data/advisory-obs002/：六件逐件 RECAST 处方（判例形·位点行号）＋正解/偏航/假绿审计结论＋与兄弟修法对照表（若可对照）＋『若偏航时的 diff 级正解建议』（交用户裁决是否转达兄弟·禁直干预）②bank 蒸馏 " + RSI + "/bank/distill-obs002.md③波级 exp_append。产出 " + RSI + "/findings/apply-obs002.md。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  );
  pkg = RSI + "/data/advisory-obs002/";
} else {
  log("admitted 未得——如实收卷（定谳面已产·教训入 bank）");
}

phase("交付");
try {
  await artifact.file("obs002-volume", RSI + "/findings/_oj-obs002.md", { title: "OBS002 红炉定谳＋兄弟修复审计卷", description: "六件 born-clean 违规根因表＋正解处方＋修法三判据审计·零CPU全只读。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [logF, modF, pinA, watchS, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  agentsOk: okN + "/" + all.length,
  fixVerdict: oj.fixVerdict || "pending",
  advisory: pkg,
  judge: (oj.summary || "").slice(0, 300),
} as any;
