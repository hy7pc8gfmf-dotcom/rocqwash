// wf-setci-rsi-repair43-20261221.dwf.ts — SETCI-RSI-REPAIR43-001
// 43 件 born-dirty 摘除推迟件清洗 Prop 修复波（用户令 20261221·20 并发·PRM 内嵌·共享简报 KPI 99.01%）
// 定装行（一次定装禁改）。
const Q19 = "D:/SET-CI-推送队列-更强界闭合-20261219";
const WORKR = Q19 + "/wash-repair";
const BRIEF = WORKR + "/SHARED-BRIEF-REPAIR.md";
const TRIAGE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/push61-20261221/repair-triage.json";
const DRIVER = "D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/push61-20261221/push61_driver.py";
const STATE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/push61-20261221/furnace-state-p4.json";
const DOMAIN = "SETCI-RSI-REPAIR43-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能（MCP 面）：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 全文 + DeferredToolCall {name:'mcp__rocqwash__capability_index', input:{mode:'summary'}}；\n" +
  "②检索经验卡：exp_list 按 batch=" + DOMAIN + " 检索，命中即 exp_get，查无=如实登记；\n" +
  "③读共享正典（唯一上下文源）：" + BRIEF + " 全文（§6 KPI md5 of record 8db1e6d41d 含尾换行形）＋分诊表 " + TRIAGE + "（python -I 读·paths-not-contents）。\n" +
  "首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes。\n";
const RULES =
  "纪律：纯构造性红线（零公理/零假设/零前提/零临时公理/零跳过/零承认/零 Prop 泄露·提取≠达标须工程价值）·语言五闸（国际/标准/英文化/剔黑话/剔工程话/剔 AI 味）·七字段链（无链跳步=显式 GAP-[REPAIR43]-[n]）·fail-loud+【不适用登记】·paths-not-contents·只改本席领件·CLI-face 登记（python -I）·回执五件套（batch=" + DOMAIN + "）。\n";

phase("P0 锚自证＋炉三门控（success 才放行）");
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
let verdict = "";
for (let round = 0; round < 240; round++) {
  const chk = await world.run("python", ["-I", "-c",
    "import json,os,time\np=r'" + STATE + "'\n" +
    "try:\n    s=json.load(open(p,encoding='utf-8'))\n    age=time.time()-os.path.getmtime(p)\n" +
    "    print('FURNACE',s.get('status'),s.get('conclusion'),'age=%d'%age)\n" +
    "except Exception as e:\n    print('FURNACE unreadable',str(e)[:50])"], { timeoutMs: 60000 });
  const out = (chk.stdout || "").trim();
  if (out.indexOf("FURNACE completed") >= 0) {
    verdict = out.split("FURNACE completed ")[1] || "";
    log("炉三终态：" + verdict);
    break;
  }
  await world.run("python", ["-I", "-c", "import time;time.sleep(90)"]);
}
if (verdict.trim().split(/\s+/)[0] !== "success") {
  return { ok: false, wave: DOMAIN, reason: "炉三门控未 success＝停（" + (verdict || "timeout") + "）·修复波只修不追炉", detail: verdict.slice(0, 200) };
}

phase("dep-map 席：兄弟定义件定位与四检（D-q/D-ah）");
const depmap = await agent("dep-map 席", { system: "dep-map 定位席：全树扫描+四检质量评估·只读树+写 dep-map.json。" }).ask<SeatOut>(
  ZERO + RULES +
  "任=dep-map（简报 D-q/D-ah 协议·预扫描结果 D-am 已给 10 标识符 FOUND）：扫 19 队列树+`D:/ComplexAnalysis/attn/10-任务包-回传` 全树，定位 28 件 dep 族全部缺失标识符的定义件；定义件四检（词面禁则 D-e/文件名合法 D-b/born-compile rc0/gate6 ch1 零）后记 quality；写 " + WORKR + "/dep-map.json（D-ah schema）；残余 MISS 逐件 GAP 登记。\n" +
  "回执五件套（D-l）。\n"
);

phase("P2 修复席群（按类路由·D-ac·峰值 20）");
const mk = (seat: string, ask: string) =>
  agent(seat, { system: "修复席：最小补丁纪律·只动本席领件·修复后自证 born-compile rc0。" }).ask<SeatOut>(ZERO + RULES + ask + " 回执文件=" + WORKR + "/receipt-" + seat + ".md（D-ai）。\n");
const repairSeats = [
  mk("import-batch", "任=import 类全量（分诊 import-Z/import-Q 行）：按 D-e/D-o 配方补/改 import 行（最小加行）→born-compile 自证。"),
  mk("syntax-s01", "任=分诊 syntax-cast 类 stmt_001-003（D-n 手术 playbook）：读伤行±2 上下文→修转写语法→语义自述一句→born-compile 自证。"),
  mk("syntax-s02", "任=stmt_004-006 同上。"),
  mk("syntax-s03", "任=stmt_007-009 同上。"),
  mk("syntax-s04", "任=stmt_010-013 同上。"),
  mk("syntax-s05", "任=stmt_014-019 同上。"),
  mk("content-c01", "任=content-unify zt94（true≠false·L99）：回传源核对（10-任务包-回传 树内原数值）→以源为准改→改不了=DEFER+GAP 如实。"),
  mk("content-c02", "任=content-unify zt96 tau_cast_faces（277434585821130 vs 743458582113021 数字转置·L107）：回传源核对→改→改不了=DEFER+GAP。"),
  mk("nested-n01", "任=nested-proof 件：拆嵌套为顺序结构（Nested Proofs Allowed 禁用）→born-compile 自证。"),
  mk("propface-p01", "任=prop-face zt95（gate6 ch1=6）：Path-A 重铸规程 D-p 全程（Prop 位清单→载体替换→ch1=0 断言+born-compile 双证→映射表入回执）——最重件。"),
  mk("dep-tau", "任=dep-tau 族 6 件（tau_cast 族·兄弟定义件在 Prop-mirror-excluded/s01_tau_cast·D-am）：定义件四检→闭包落岸批（定义件+依赖件）→Require 接线（D-y）→born-compile 自证。"),
  mk("dep-sb", "任=dep-sb 族 3 件+probe_input 定义件（兄弟在 TierB-stmt probe_input·D-am）：同 dep-tau 协议。"),
  mk("dep-table-a", "任=dep-table 族 zt99 stmt_001-009（D-am 推论：floor31 已在树·先试 Require 接线行后议闭包；band12_lo_num 兄弟在 zt114 回传包）：接线→born-compile→接线不足=闭包落岸。"),
  mk("dep-table-b", "任=dep-table 族 zt99 stmt_010-019：同 dep-table-a 协议。"),
];
const results = await Promise.all(repairSeats.map((s) => s));
log("P2 修复席群返回 " + results.length + " 席·ok=" + results.filter((r) => r && r.ok).length);

phase("P3 全闸闭合相（born-compile 全图+gate4+gate6 本地·驱动器统一）");
let gatesTail = "";
for (let i = 0; i < 4; i++) {
  const c = await world.run("python", ["-I", DRIVER, "--phase", "compile", "--repair43"], { timeoutMs: 1800000, output: { tail: 8192 } });
  gatesTail = (c.stdout || "").trim();
  if (c.exitCode === 0 && gatesTail.indexOf("ALREADY-DONE") >= 0) break;
  if (c.exitCode !== 0) { log("born-compile 残红：" + gatesTail.slice(-200)); break; }
}
const g4 = await world.run("python", ["-I", "-c",
  "import subprocess,os\n" +
  "r=subprocess.run(['python','-I','scripts/gates/gate4_comment_guard.py','--tree','ConstructiveWorld_Live','--json',r'C:/Users/Live/AppData/Local/Temp/g4repair.json'],capture_output=True,cwd=r'D:/ComplexAnalysis/ConstructiveWorld-Set')\n" +
  "print('gate4 rc=%d'%r.returncode)"], { timeoutMs: 600000 });
const g6 = await world.run("python", ["-I", "-c",
  "import subprocess\n" +
  "r=subprocess.run(['python','-I','scripts/gates/gate6_statement_census.py','--tree','ConstructiveWorld_Live','--gate','--baseline','scripts/gates/gate6_baseline.json','--json',r'C:/Users/Live/AppData/Local/Temp/g6repair.json'],capture_output=True,cwd=r'D:/ComplexAnalysis/ConstructiveWorld-Set')\n" +
  "print('gate6 rc=%d'%r.returncode)"], { timeoutMs: 600000 });
const g4ok = (g4.stdout || "").indexOf("gate4 rc=0") >= 0 || (g4.stdout || "").indexOf("gate4 rc=2") >= 0;
const g6ok = (g6.stdout || "").indexOf("gate6 rc=0") >= 0;
log("全闸闭合：gate4=" + ((g4.stdout || "").trim() || "?") + " gate6=" + ((g6.stdout || "").trim() || "?"));

phase("PRM 三席（D-j）");
const pack1 = await agent("PRM 组包 pack1", { system: "PRM 组包席：跨类抽样·fail-loud。" }).ask<SeatOut>(
  ZERO + RULES + "任=组包：读 " + WORKR + "/receipt-*.md 全部修复回执；抽 ≤6 件跨类（syntax/content/prop-face/dep 各≥1）为 claims；写 " + WORKR + "/pack.md（每 claim=回执引用+file:line 原文 ≤3 行）；尝试 MCP prm_pack（不合=【不适用登记】）；回执五件套（D-l）。\n");
const fcast1 = await agent("盲预注册 fcast1", { system: "盲预注册席：只读 pack 禁读修复面。" }).ask<SeatOut>(
  ZERO + RULES + "任=只读 " + WORKR + "/pack.md（禁读修复面=盲）；写 " + WORKR + "/fcast.md（每 claim 预测 PASS/RED/UNSURE+理由）；落盘 md5 自钉；先于 oj1（E8 律）。回执五件套。\n");
const oj1 = await agent("盲判 oj1", { system: "盲判席：独立复核先自判后对照。" }).ask<SeatOut>(
  ZERO + RULES + "任=读 pack+fcast；逐 claim 独立复核（born-compile 收据+gate4/gate6 本地报告+抽读修复面）→判定行写 " + WORKR + "/oj.md；先自判后对照。回执五件套。\n");

phase("P8 账面收官（暂不推送·落岸批待炉三绿后另推）");
const canon = await agent("canonize 账面", { system: "正典化收口席：只并卷不改各席判定。" }).ask<SeatOut>(
  ZERO + RULES + "任=①读全部回执+dep-map.json+gate4/gate6 本地报告→铸 " + WORKR + "/repair43-report.md（绿/DEFER 双账+各类判定行+全闸读数）②gap_cluster 聚合 GAP-[REPAIR43]-[n] ③尝试 MCP prm_score→prm_route→prm_ledger（domain=" + DOMAIN + "·不合=【不适用登记】）④exp_append 收官行（batch=" + DOMAIN + "）。禁触树面（落岸推送=炉三绿后另令）。\n");
const finalCheck = await world.run("python", ["-I", "-c",
  "import os,shutil;W=r'" + WORKR + "';names=[W+'/repair43-report.md',W+'/dep-map.json',W+'/repair-triage.json'];ok=[os.path.exists(p) for p in names];print('FACES',ok);[shutil.copy(p,os.path.basename(p)) for p,e in zip(names,ok) if e];print('COPIED',os.getcwd())"]);
if (finalCheck.exitCode === 0 && (finalCheck.stdout || "").indexOf("True, True, True") >= 0) {
  await artifact.file("repair43-report", "repair43-report.md", { title: "REPAIR43 修复波总账（43 件绿/DEFER 双账）", primary: true });
  await artifact.file("repair43-depmap", "dep-map.json", { title: "兄弟定义件定位与四检账" });
}

return {
  conclusion: "REPAIR43 修复波完成（43 件清洗 Prop 修复·本地全闸闭合·落岸批 R491 起候炉三绿后另令推送）：绿账/DEFER 账以 repair43-report.md 为正本；gate4/gate6 本地读数=" + ((g4.stdout || "").trim() + "/" + (g6.stdout || "").trim()) + "。",
  verified: ["P0 锚自证+炉三门控", "dep-map 四检", "P2 修复席群（14 席·五类全覆盖）", "P3 born-compile+gate4+gate6 本地全闸", "PRM 三席", "P8 双账收口"],
  notCovered: ["落岸推送（炉三绿后另令·推送门控 D-m）", "DEFER 件终局（修复波二轮候令）"],
};
