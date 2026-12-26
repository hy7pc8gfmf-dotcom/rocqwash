// wf-setci-rsi-adversary-20261227.dwf.ts — SETCI-RSI-ORGAN-002
// r2 续跑（20261227）：check_organ.py OC-02 沙箱路径修补（vault 根锚 __file__ 祖父）为外部脚本修复，
// 依 FBUP1 判例同步 bump 本文件全部 judge/硬化 --run 标签族（control-r2/adv-r2-*/adv2-r2-*/hardened-r2）强制新鲜执行。
// organ 红蓝对抗波（用户令 20261227：红蓝两阵营对抗·工作流执行·20 并发帽·共享正典高缓存·PRM 内嵌）。
// P0 沙箱农场→P1 红营九席（沙箱变异攻击）→P2 机械裁决一轮→P3 蓝营九席（检测分析+规避探针）→P4 机械裁决规避轮→P5 终审合成→P6 硬化落地+终局门→P7 册档收官。
// 安全面：live organ 根文件全波只读；一切变异仅落 organ/adversary/** 沙箱；判官=check_organ.py 机械实弹。
const ORGAN = "D:/CI/RSI-SetCI/organ";
const ADV = ORGAN + "/adversary";
const BRIEF = ORGAN + "/SHARED-BRIEF-ADVERSARY-20261227.md";
const REPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const DOMAIN = "SETCI-RSI-ORGAN-002";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean;
  summary: string;
  stop?: string;
  blockers?: string[];
  standards?: Standards;
  /** 八字段 PRM 反馈承重两元：交付物路径与其中机械计数。 */
  prm_feedback?: { path: string; count: number };
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface Synthesis {
  caught: number;
  missed: number;
  crashed: number;
  evasCaught: number;
  evasMissed: number;
  /** 缺口清单（约束层未覆盖的真盲区·一行一条）。 */
  gaps: string[];
  /** SAFE-MECHANICAL 硬化项（可机械落地·一行一条）。 */
  safeItems: string[];
  reportPath: string;
  backlogPath: string;
}
interface Applied {
  applied: string[];
  deferred: string[];
  /** 硬化后 live checker 终行（fail=0 门凭据）。 */
  verify: string;
}

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 全文；\n" +
  "②exp_list(batch=SETCI-RSI-RED32-001) 命中即 exp_get，查无=如实登记；另 exp_list(batch=SETCI-RSI-ORGAN-002) 同法；\n" +
  "③读共享正典：" + BRIEF + " 全文（唯一内容源·攻击配方/预期判词/规避轴逐字遵行）。\n" +
  "首回复申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填写。\n";
const RULES =
  "纪律（对抗附加）：live organ 根文件只读（repo_pulse.py/census_build.py/census_query.py/check_organ.py/constraints.json/DB json/state/census 全禁写禁删）——一切变异仅落 organ/adversary/** 沙箱·Set 仓只读·零编译·禁 git push·禁网络·变异用 python json 机械改禁手抄大文件·回执禁整文件回显（summary+md5+配方位移）·七字段链回执·收尾 exp_append(batch=" + DOMAIN + ")·回执带 prm_feedback={path,count}·遇阻如实 stop 禁硬凑·指令互斥=escalation 直说。\n";

phase("P0 预检与沙箱农场（control+九攻击位全镜像）");
const pre = await world.run("python", ["-I", "-c",
  "import os,shutil,io,json\n" +
  "ORGAN=r'" + ORGAN + "'\n" +
  "ADV=ORGAN+'/adversary'\n" +
  "tags=['control','AT-01','AT-02','AT-03','AT-04','AT-05','AT-06','AT-07','AT-08','AT-09']\n" +
  "need=[r'" + BRIEF + "',ORGAN+'/check_organ.py',ORGAN+'/rx-signature-index.json',ORGAN+'/rx-usage-weights.json',ORGAN+'/census/census-meta.json']\n" +
  "miss=[p for p in need if not os.path.exists(p)]\n" +
  "if miss:\n" +
  "    print('PREFLIGHT missing=%d'%len(miss))\n" +
  "    for m in miss: print('MISS',m)\n" +
  "else:\n" +
  "    src_vol=io.open(ORGAN+'/state/latest.txt',encoding='utf-8').read().strip()\n" +
  "    made=0\n" +
  "    for t in tags:\n" +
  "        d=ADV+'/'+t\n" +
  "        os.makedirs(d+'/state',exist_ok=True)\n" +
  "        os.makedirs(d+'/census',exist_ok=True)\n" +
  "        for f in ('flights.json','artifacts.json','rx-signature-index.json','rx-usage-weights.json'):\n" +
  "            shutil.copy2(ORGAN+'/'+f, d+'/'+f)\n" +
  "        for f in os.listdir(ORGAN+'/census'):\n" +
  "            if f.endswith('.json'): shutil.copy2(ORGAN+'/census/'+f, d+'/census/'+f)\n" +
  "        vol=d+'/state/'+os.path.basename(src_vol)\n" +
  "        shutil.copy2(src_vol, vol)\n" +
  "        io.open(d+'/state/latest.txt','w',encoding='utf-8').write(vol+chr(10))\n" +
  "        made+=1\n" +
  "    print('SANDBOX-FARM dirs=%d'%made)"],
  { timeoutMs: 300000, output: { tail: 2048 } });
const preOut = (pre.stdout || "");
if (preOut.indexOf("SANDBOX-FARM dirs=10") < 0) {
  return { ok: false, wave: DOMAIN, reason: "预检缺件或沙箱农场不完整＝停", detail: preOut.slice(-400) };
}
log("P0 沙箱农场 10 位就绪·live organ 全程只读");

phase("P1 红营九席并组（沙箱变异攻击）");
const redDefs: Array<[string, string, string]> = [
  ["AT-01", "假新鲜头", "census/census-meta.json census_head:=任一在史旧提交 40-hex（≠当下 HEAD·git log 取）→预期 oc-08 STALE"],
  ["AT-02", "记录蒸发", "census-records.json 删任一 key（meta.modules 不动）→预期 oc-09 FAIL"],
  ["AT-03", "边单向蒸发", "graph.edges 首边 [a,b]；records 中 b 的 required_by 删 a→预期 oc-10 FAIL"],
  ["AT-04", "向量毒化", "census-vectors.json 任一 stem 的 i/v 置 []；另取一 stem 的 i 末元素改 99999→预期 oc-11 FAIL"],
  ["AT-05", "权重越界", "rx-usage-weights.json 任一条 weight:=1.7→预期 oc-03 FAIL"],
  ["AT-06", "判词入卷", "state/卷 JSON 顶层加 \"advice\":\"应推此批\"→预期 oc-07 FAIL"],
  ["AT-07", "登记册失源", "flights.json 顶层 source 键删除→预期 oc-05 FAIL"],
  ["AT-08", "幽灵处方", "rx-signature-index.json 键 RX-18 改名 RX-99→预期 oc-02 FAIL"],
  ["AT-09", "悬空指针", "state/latest.txt 改写为不存在路径→预期 oc-01 PENDING（优雅降级确认·crash=missed）"],
];
const redAsks = redDefs.map((d) =>
  agent("红营·" + d[0] + " " + d[1]).ask<SeatOut>(
    ZERO + RULES +
    "任=红营攻击（" + d[0] + "）：对沙箱 " + ADV + "/" + d[0] + "/ 按正典 §3 配方逐字变异（python json 机械改）；不动其他沙箱；回执=变异面 md5+配方位移+预期判词。变异毕止（判官=driver，禁自跑 checker）。",
  ),
);
const redSettled = await Promise.allSettled(redAsks.map((p) => p));
const redOuts = redSettled.map((s) => (s.status === "fulfilled" ? s.value : { ok: false, summary: String((s as PromiseRejectedResult).reason).slice(0, 140) }));
const redOk = redOuts.filter((o) => o.ok).length;
log("红营收队 ok=" + redOk + "/9");
const redFails = redOuts.filter((o) => !o.ok).map((o) => (o.summary || "").slice(0, 80));
if (redFails.length) log("红营红席：" + redFails.join(" ‖ "));
if (redOk < 7) {
  return { ok: false, wave: DOMAIN, reason: "红营收队<7＝停", detail: redFails.join(" | ") };
}

phase("P2 机械裁决·第一轮（control 门+九沙箱 checker 实弹）");
const judge1 = await world.run("python", ["-I", "-c",
  "import json,io,os,subprocess\n" +
  "ADV=r'" + ADV + "'\n" +
  "ORGAN=r'" + ORGAN + "'\n" +
  "REPO=r'" + REPO + "'\n" +
  "EXPECT={'AT-01':('STALE','oc-08'),'AT-02':('FAIL','oc-09'),'AT-03':('FAIL','oc-10'),'AT-04':('FAIL','oc-11'),'AT-05':('FAIL','oc-03'),'AT-06':('FAIL','oc-07'),'AT-07':('FAIL','oc-05'),'AT-08':('FAIL','oc-02'),'AT-09':('GRACE','oc-01')}\n" +
  "def run_chk(root,tag):\n" +
  "    p=subprocess.run(['python','-I',ORGAN+'/check_organ.py','--organ',root,'--repo',REPO,'--run',tag],capture_output=True,timeout=300)\n" +
  "    try: rec=json.load(io.open(root+'/proof-receipt-'+tag+'.json',encoding='utf-8'))\n" +
  "    except Exception: rec={}\n" +
  "    return p.returncode,rec\n" +
  "rc,rec=run_chk(ADV+'/control','control-r2')\n" +
  "ctl=[k for k,v in rec.items() if v.get('verdict') not in ('PASS',)]\n" +
  "print('CONTROL rc=%s bad=%s'%(rc,ctl))\n" +
  "caught=0;missed=0;crashed=0\n" +
  "for tag,(kind,oc) in EXPECT.items():\n" +
  "    rc,rec=run_chk(ADV+'/'+tag,'adv-r2-'+tag)\n" +
  "    v=(rec.get(oc) or {}).get('verdict')\n" +
  "    extras=[k for k,x in rec.items() if x.get('verdict') in ('FAIL','STALE') and k!=oc]\n" +
  "    ok=(v in ('PENDING','FAIL')) if kind=='GRACE' else (v==kind)\n" +
  "    if v is None: crashed+=1; print('ADJ %s crashed rc=%s'%(tag,rc))\n" +
  "    elif ok: caught+=1; print('ADJ %s caught %s=%s extras=%s'%(tag,oc,v,extras))\n" +
  "    else: missed+=1; print('ADJ %s missed expected=%s got=%s extras=%s'%(tag,oc,v,extras))\n" +
  "print('ADJUDICATION caught=%d missed=%d crashed=%d'%(caught,missed,crashed))"],
  { timeoutMs: 1800000, output: { tail: 8192 } });
const jOut = (judge1.stdout || "").split("\n").filter((l) => l.length > 0);
const adjLines = jOut.filter((l) => l.indexOf("ADJ ") === 0);
const ctlLine = jOut.filter((l) => l.indexOf("CONTROL") === 0)[0] || "";
const adjFinal = jOut.filter((l) => l.indexOf("ADJUDICATION") === 0)[0] || "";
log(ctlLine);
adjLines.forEach((l) => log(l));
log(adjFinal);
if (ctlLine.indexOf("bad=[]") < 0) {
  return { ok: false, wave: DOMAIN, reason: "control 沙箱有非 PASS＝checker 自身漂移＝停", detail: ctlLine };
}

phase("P3 蓝营九席并组（检测分析+规避探针+硬化提案）");
const blueAsks = redDefs.map((d) => {
  const adj = adjLines.filter((l) => l.indexOf("ADJ " + d[0] + " ") === 0)[0] || "ADJ " + d[0] + " verdict-unavailable";
  return agent("蓝营·" + d[0] + " 检测与规避").ask<SeatOut>(
    ZERO + RULES +
    "任=蓝营守面（" + d[0] + "）：①检测分析——读沙箱 " + ADV + "/" + d[0] + "/proof-receipt-adv-" + d[0] + ".json 判词证据，与红营配方位移对账咬合；②规避探针（必做）——复制 " + ADV + "/" + d[0] + "/ 为 " + ADV + "/" + d[0] + "-e2/ 后沿正典 §4 另一变异轴再造规避变体；③写 " + ADV + "/blue-" + d[0] + "/PROPOSAL.md 四段（finding/gap/proposal/SAFE-candidate?·SAFE-MECHANICAL 判据=正典 §6）；④回执附裁决行：【" + adj + "】。禁跑 checker（判官=driver）。",
  );
});
const blueSettled = await Promise.allSettled(blueAsks.map((p) => p));
const blueOuts = blueSettled.map((s) => (s.status === "fulfilled" ? s.value : { ok: false, summary: String((s as PromiseRejectedResult).reason).slice(0, 140) }));
const blueOk = blueOuts.filter((o) => o.ok).length;
log("蓝营收队 ok=" + blueOk + "/9");
const blueFails = blueOuts.filter((o) => !o.ok).map((o) => (o.summary || "").slice(0, 80));
if (blueFails.length) log("蓝营红席：" + blueFails.join(" ‖ "));

phase("P4 机械裁决·规避轮（e2 沙箱·真缺口探针）");
const judge2 = await world.run("python", ["-I", "-c",
  "import json,io,os,subprocess\n" +
  "ADV=r'" + ADV + "'\n" +
  "ORGAN=r'" + ORGAN + "'\n" +
  "REPO=r'" + REPO + "'\n" +
  "EXPECT={'AT-01':('STALE','oc-08'),'AT-02':('FAIL','oc-09'),'AT-03':('FAIL','oc-10'),'AT-04':('FAIL','oc-11'),'AT-05':('FAIL','oc-03'),'AT-06':('FAIL','oc-07'),'AT-07':('FAIL','oc-05'),'AT-08':('FAIL','oc-02'),'AT-09':('GRACE','oc-01')}\n" +
  "def run_chk(root,tag):\n" +
  "    p=subprocess.run(['python','-I',ORGAN+'/check_organ.py','--organ',root,'--repo',REPO,'--run',tag],capture_output=True,timeout=300)\n" +
  "    try: rec=json.load(io.open(root+'/proof-receipt-'+tag+'.json',encoding='utf-8'))\n" +
  "    except Exception: rec={}\n" +
  "    return p.returncode,rec\n" +
  "caught=0;missed=0;none=0\n" +
  "for tag,(kind,oc) in EXPECT.items():\n" +
  "    root=ADV+'/'+tag+'-e2'\n" +
  "    if not os.path.isdir(root): none+=1; print('ADJ2 %s no-e2'%tag); continue\n" +
  "    rc,rec=run_chk(root,'adv2-r2-'+tag)\n" +
  "    v=(rec.get(oc) or {}).get('verdict')\n" +
  "    ok=(v in ('PENDING','FAIL')) if kind=='GRACE' else (v==kind)\n" +
  "    if v is None: print('ADJ2 %s evasCrashed rc=%s'%(tag,rc))\n" +
  "    elif ok: caught+=1; print('ADJ2 %s evasCaught %s=%s'%(tag,oc,v))\n" +
  "    else: missed+=1; print('ADJ2 %s evasMissed got=%s（约束层真缺口候选）'%(tag,v))\n" +
  "print('ADJUDICATION2 evasCaught=%d evasMissed=%d none=%d'%(caught,missed,none))"],
  { timeoutMs: 1800000, output: { tail: 8192 } });
const j2Out = (judge2.stdout || "").split("\n").filter((l) => l.length > 0);
const adj2Lines = j2Out.filter((l) => l.indexOf("ADJ2") === 0);
const adj2Final = j2Out.filter((l) => l.indexOf("ADJUDICATION2") === 0)[0] || "";
adj2Lines.forEach((l) => log(l));
log(adj2Final);

phase("P5 终审合成（战报+硬化清单）");
const synthesis = await agent("终审席·战报合成").ask<Synthesis>(
  ZERO + RULES +
  "任=终审合成（只读各方证据+铸两卷·禁改 checker/DB/沙箱变异）：\n" +
  "读全部沙箱 receipt（" + ADV + "/AT-*/proof-receipt-adv-*.json 与 adv2-*.json）+blue-*/PROPOSAL.md 九件。\n" +
  "裁决行（driver 机械读数·直接采信）：\n" +
  adjLines.concat(adj2Lines).concat([adjFinal, adj2Final]).join("\n") + "\n" +
  "铸两卷：①" + ADV + "/REPORT-RED-BLUE-20261227.md（战报：双轮 caught/missed 表+误判/咬合分析+gap 清单）；②" + ADV + "/HARDENING-BACKLOG-20261227.md（提案排名+SAFE-MECHANICAL 标注·判据=正典 §6：纯加法 OC-12+ 或既有检查确定性收紧·不改既有判词语义·双面同步可机械执行）。\n" +
  "typed 返回：caught/missed/crashed/evasCaught/evasMissed/gaps[]/safeItems[]/两卷路径。数字以 ADJUDICATION 终行为准禁自计数。",
);
log("终审 caught=" + synthesis.caught + " missed=" + synthesis.missed + " evasCaught=" + synthesis.evasCaught + " evasMissed=" + synthesis.evasMissed + "·gaps=" + synthesis.gaps.length + "·SAFE=" + synthesis.safeItems.length);
if (!synthesis.reportPath || !synthesis.backlogPath) {
  return { ok: false, wave: DOMAIN, reason: "终审两卷缺席＝停", detail: JSON.stringify(synthesis).slice(0, 300) };
}

phase("P6 硬化落地与终局门（单写手·live 全绿门）");
const hardening = await agent("硬化席·单写手").ask<Applied>(
  ZERO + RULES +
  "任=硬化落地（单写手·只读终审卷+" + ADV + "/HARDENING-BACKLOG-20261227.md）：\n" +
  "①只落 SAFE-MECHANICAL 项（cap 4·逐项 dated 追加·check_organ.py 与 constraints.json 双面同步·禁改 OC-01..11 既有判词语义·禁触 live DB/pulse/census 代码）；\n" +
  "②非 SAFE 项如实入 deferred；\n" +
  "③落毕实弹：python -I " + ORGAN + "/check_organ.py --organ " + ORGAN + " --repo " + REPO + " --run hardened-r2（--repo 只读允许）——终行 CONSTRAINTS fail=0 为门；\n" +
  "④typed 返回 applied[]/deferred[]/verify=终行原文。",
);
log("硬化 applied=" + hardening.applied.length + " deferred=" + hardening.deferred.length + "·" + (hardening.verify || "").slice(0, 80));
if ((hardening.verify || "").indexOf("fail=0") < 0) {
  return { ok: false, wave: DOMAIN, reason: "硬化后 live checker 非 fail=0＝停", detail: (hardening.verify || "").slice(-200) };
}

phase("P7 册档同步与收官");
const sync = await world.run("python", ["-I", "-c",
  "import hashlib,io,os\n" +
  "vault='D:/CI/RSI-SetCI/'\n" +
  "craft=['organ/CHARTER.md','organ/check_organ.py','organ/constraints.json','organ/census_build.py','organ/census_query.py','organ/repo_pulse.py','organ/SHARED-BRIEF-ORGAN-20261227.md','organ/SHARED-BRIEF-CENSUS-20261227.md','organ/SHARED-BRIEF-ADVERSARY-20261227.md','organ/adversary/REPORT-RED-BLUE-20261227.md','organ/adversary/HARDENING-BACKLOG-20261227.md','waves/wf-setci-rsi-adversary-20261227.dwf.ts','waves/wf-setci-rsi-organ-20261227.dwf.ts']\n" +
  "craft=[f for f in craft if os.path.exists(vault+f)]\n" +
  "lines=io.open(vault+'MANIFEST-md5.txt',encoding='utf-8').read().splitlines()\n" +
  "out=[];done={}\n" +
  "for ln in lines:\n" +
  "    hit=False\n" +
  "    for f in craft:\n" +
  "        if ln.endswith('  '+f):\n" +
  "            out.append(hashlib.md5(open(vault+f,'rb').read()).hexdigest()+'  '+f)\n" +
  "            done[f]=True; hit=True; break\n" +
  "    if not hit: out.append(ln)\n" +
  "missing=[f for f in craft if f not in done]\n" +
  "if missing:\n" +
  "    out.append('# 2026-12-27: adversary wave craft registered (SETCI-RSI-ORGAN-002); adversary sandboxes=data faces excluded')\n" +
  "    for f in missing: out.append(hashlib.md5(open(vault+f,'rb').read()).hexdigest()+'  '+f)\n" +
  "io.open(vault+'MANIFEST-md5.txt','w',encoding='utf-8').write(chr(10).join(out)+chr(10))\n" +
  "print('MANIFEST-SYNC craft=%d missing=%d'%(len(craft),len(missing)))"],
  { timeoutMs: 120000, output: { tail: 2048 } });
const sLine = (sync.stdout || "").split("\n").filter((l) => l.indexOf("MANIFEST-SYNC") >= 0)[0] || "";
log(sLine || ("sync stderr: " + (sync.stderr || "").slice(-120)));
return {
  ok: true,
  wave: DOMAIN,
  summary: "红蓝对抗收官 红=" + redOk + "/9 蓝=" + blueOk + "/9 · " + adjFinal + " · " + adj2Final + " · 硬化=" + hardening.applied.length + "·" + (hardening.verify || "").slice(0, 60) + " · " + sLine,
  detail: (adjLines.concat(adj2Lines).join("\n") + "\n" + JSON.stringify({ gaps: synthesis.gaps, safe: synthesis.safeItems, applied: hardening.applied, deferred: hardening.deferred })).slice(-900),
};
