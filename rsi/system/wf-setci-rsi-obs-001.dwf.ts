// wf-setci-rsi-obs-001.dwf.ts — RSI 首轮实战·观测映射模式（零 CPU：兄弟炉子当试跑台）
// 防撞闸 anchors 复测→doctor 历史噪声（纯解析）→映射 #77 只读盯至终态→对答案→PRM 盲判→建议书
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const FLOG = "D:/ComplexAnalysis/attn/_furnace49742630566";
const RUN77 = "49815017981";
const REPOAPI = "hy7pc8gfmf-dotcom/ConstructiveWorld-Set";
const DOMAIN = "SETCI-RSI-OBS-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface DoctorOut extends SeatOut { noiseFloorPct?: number }
interface MapOut extends SeatOut { mapped?: boolean; run77State?: string }
interface WatchOut extends SeatOut { terminal?: boolean; conclusion?: string; gate5Pass?: boolean; gate7Green?: boolean }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; cand002Verdict?: string; ledgerState?: string }
interface ApplyOut extends SeatOut { pkgPath?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-OBS-001.md 全文。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律（零 CPU 律·最高律·违者废单）：全席禁编译·禁提取·禁认证·禁一切重活——唯一本机动作＝读文件/解析文本/md5/gh api 只读。兄弟会话正推进 CI 前动作：不碰 Set 仓（连 fetch 都禁）·云端零写操作（无 push/cancel/rerun）·轮询只读且间隔 ≥90s·失败退避 120s。依附 PRM（零自设评判）；discard 同样计胜（环真转了）；fail-loud 禁修数。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；tree_audit 本波不适用（零编译树面无新增）→【不适用登记】；gh/curl/python 解析按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

artifact.board("cands", {
  title: "OBS001 预测候选看板",
  key: "candId",
  status: "status",
  columns: ["predicted", "scored-keep", "scored-discard", "pending", "expired"],
  cardTitle: "candId",
  detail: [{ field: "target", label: "target" }]
});

phase("防撞闸：anchors 复测＋零 CPU 声明核");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os,time\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "therm='unreadable'\n" +
  "try:\n" +
  "    p=r'D:/ComplexAnalysis/新算法实践/attn/_THERMAL_LEVEL'\n" +
  "    age=int(time.time()-os.path.getmtime(p))\n" +
  "    therm=open(p,encoding='utf-8-sig',errors='replace').read()[:12].strip()+' age_s='+str(age)\n" +
  "except Exception as e:\n" +
  "    therm='sentinel-unreadable:'+type(e).__name__\n" +
  "print('anchor_bad',bad,'thermal',therm,'log77_dir',os.path.exists(r'" + FLOG + "'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim() + "——本波零编译面·脚本无任何编译调用（构造性保证）");

phase("doctor 历史噪声＋映射建档");
const docObs = await agent("doc-obs-历史噪声").ask<DoctorOut>(
  "波=" + DOMAIN + "·本席＝doc-obs（历史噪声席·noise.json 唯一合法写手·纯解析零编译）。\n" +
  "首动作＝逐字跑：python -I -c \"import os;p=r'" + FLOG + "';print(sorted(os.listdir(p))[:6])\"\n" +
  "任务＝①解析 #76 红炉落盘日志（gate 分步时长/编译读数）＋gh api 只读拉历史 main 炉清单时长（含 #77 已烧时长）②噪声地板 pct＝可重复面（gate7 读数/编译件数）的波间离散＋墙钟波间极差比均值③回写 noise.json（samples 带 furnace run id·来源标 observation）④产出 " + RSI + "/findings/doc-obs.md。\n" +
  "typed 回执＝{ ok, noiseFloorPct, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!docObs.ok || !docObs.noiseFloorPct) {
  return { ok: false, wave: DOMAIN, reason: "历史噪声未成（无真实数据支撑的判据·fail-loud）", detail: docObs.summary.slice(0, 300) };
}
const mapObs = await agent("map-obs-映射建档").ask<MapOut>(
  "波=" + DOMAIN + "·本席＝map-obs（映射建档席）。\n" +
  "任务＝①建映射表 " + RSI + "/data/obs-map-001.json：炉#77（run " + RUN77 + "·head 4297fe2）↔ 迭代行；cand-002↔#77 终态签名；cand-003↔合格炉签名（pending·expires 2026-12-24）；cand-001↔deferred 留痕②迭代行 append " + RSI + "/ledger.jsonl（schema setci-rsi-ledger-row/1·run_id=furnace-" + RUN77 + "·wall_ms/compiled=null 待终态回填）③#77 现势只读探（gh api runs/" + RUN77 + "·status/conclusion/attempt）。\n" +
  "typed 回执＝{ ok, mapped, run77State, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("只读盯 #77 至终态＋对答案");
const watch = await agent("watch-obs-77").ask<WatchOut>(
  "波=" + DOMAIN + "·本席＝watch-obs（只读盯守席·零写零干预）。\n" +
  "首动作＝逐字跑：gh api repos/" + REPOAPI + "/actions/runs/" + RUN77 + " --jq '.status+\" \"+(.conclusion//\"null\")'\n" +
  "任务＝①轮询 #77（gh api 只读·间隔 ≥90s·退避 120s·帽 60 轮）至终态②终态即提四读数：run conclusion／gate5 步日志 CONTROL-SELF-HIT-PASS 有无／gate7 我方 5 件 0/0／COQCHK 结论行（jobs/logs 只读拉取·解析后即弃不留大件）③cand-002 对答案：预测签名逐项命中表④产出 " + RSI + "/findings/watch-obs-77.md。本席禁一切写操作·禁 cancel/rerun·禁 push。\n" +
  "typed 回执＝{ ok, terminal, conclusion, gate5Pass, gate7Green, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: "cand-002", status: watch.gate5Pass ? "scored-keep" : "scored-discard", wallMs: 0, target: "furnace-77" }, "cands");
report({ candId: "cand-003", status: "pending", wallMs: 0, target: "next-cache-furnace" }, "cands");

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-obs001").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-obs001.json（evidence≥8 逐字-at-line：cand-002 预测签名行＋watch 对答案命中表行＋doc 噪声判定行＋映射表关键行＋ledger 迭代行＋#77 终态读数行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-obs001.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-obs001").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-obs001.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝观测环首圈成立：cand-002 预测命中＋噪声地板出自真实历史数据＋映射入账）→预注册落 " + RSI + "/findings/prereg-obs001.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-obs001").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-OBS-001。\n" + ZERO +
  "任务＝①时戳核（E8 律：prereg 先于本席 label 裁定）②label 机械裁定＝cand-002 对答案命中全签名＋噪声地板有真实数据出处＋映射表在 ledger③rows " + RSI + "/data/score-rows-obs001.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[OBS001]-[n] 终审⑤观测首圈教训入 bank（含 shadow 方案撤回判例）。产出 " + RSI + "/findings/_oj-obs001.md。\n" +
  "typed 回执＝{ ok, admitted, cand002Verdict, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("apply 建议书（零推送）");
let pkg = "?";
if (oj.admitted === true) {
  const apply1 = await agent("apply1-obs001").ask<ApplyOut>(
    "波=" + DOMAIN + "·本席＝apply1（建议书席·零推送零仓写）。\n" +
    "任务＝①建议书 " + RSI + "/data/advisory-obs001/：cand-002 判定读数＋对 4297fe2 修复的炉实证背书（供 FIXG5 收口引用·非替代）＋cand-003 pending 盘点＋下轮候选建议②bank 蒸馏 " + RSI + "/bank/distill-obs001.md（观测模式首圈：映射律/对答案律/候选降级如实）③波级 exp_append。产出 " + RSI + "/findings/apply-obs001.md。\n" +
    "typed 回执＝{ ok, pkgPath, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  );
  pkg = apply1.pkgPath ?? "?";
} else {
  log("admitted 未得——观测首圈如实收卷（环已真转·教训全入 bank）");
}

phase("交付");
try {
  await artifact.file("obs001-volume", RSI + "/findings/_oj-obs001.md", { title: "RSI 观测首圈判定卷（OBS001）", description: "映射#77终态＋#76历史噪声＋cand-002对答案＋PRM收口·零CPU全环。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const okAll = [docObs, mapObs, watch, packer, fcast, oj].filter(a => a && a.ok).length;
return {
  ok: oj.ok && okAll >= 5,
  wave: DOMAIN,
  loopTurned: true,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  run77Conclusion: watch.conclusion || "?",
  cand002: oj.cand002Verdict || "?",
  noiseFloorPct: docObs.noiseFloorPct ?? 0,
  advisory: pkg,
  judge: (oj.summary || "").slice(0, 300),
} as any;
