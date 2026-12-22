// wf-setci-rsi-push61-20261221.dwf.ts — SETCI-RSI-PUSH61-001
// T2-push-canon 定装：CANON §一 P1-P8 · 59 模块（50 Q19 + 9 zt21 wave-cleaned）
// 六条定案随炉（EXTRACT-DESIGN-001 E-1..E-6·RX-18/RX-13）·炉绿门控内嵌（不打扰在飞炉）
// 定装行（一次定装禁改）。
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const REPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const WORK = RSI + "/work/push61-20261221";
const DOMAIN = "SETCI-RSI-PUSH61-001";
const DRIVER = WORK + "/push61_driver.py";
const STATE = WORK + "/furnace-state.json";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能（MCP 面）：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 全文；\n" +
  "②检索经验卡：exp_list 按 batch=" + DOMAIN + " 检索，命中即 exp_get，查无=如实登记；\n" +
  "③读共享正典：" + RSI + "/docs/CANON.md 全文（裁决序=红线律白皮书＞contract.json＞CANON＞单波 WAVE-ORDER＞席位 ask）＋" + WORK + "/landing-manifest.json（59 行落岸清单）。\n" +
  "首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes。\n";
const RULES =
  "纪律：只零 CPU（NET-HEAL/gits/判读面除外）·NETRED 窗口制红配 full backoff 120s（rsi-home net-ops 技能）·CANON P1-P8 顺序·NET-HEAL 网络侧六判例·GPG 提交·fail-loud 如实上报·commit message 带 `Rx: RX-18/RX-13`·MCP 优先（net_probe/net_diag/exp_append batch=" + DOMAIN + "·prm_pack/prm_score/prm_route/prm_ledger）·git/curl/python 走 CLI-face 登记。\n";
const RECEIPT =
  "回执五件套：typed standards＋ok/summary（≤200 字）＋blockers 如实＋report 四字段＋exp_append（batch=" + DOMAIN + "）＋prm_feedback={path,count} 落 " + RSI + "/findings/prm-feedback/。\n";

phase("P0 锚自证＋炉绿门控（只读·不打扰在飞炉）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || (gate.stdout || "").indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 自证红＝K4 门禁停", detail: ((gate.stdout || "") + " " + (gate.stderr || "")).slice(0, 300) };
}
let furnace = "pending";
let verdict = "";
for (let round = 0; round < 260; round++) {
  const chk = await world.run("python", ["-I", "-c",
    "import json,os,time\nc=" + JSON.stringify(STATE) + "\n" +
    "try:\n    s=json.load(open(c,encoding='utf-8'))\n    age=time.time()-os.path.getmtime(c)\n" +
    "    print('FURNACE',s.get('status'),s.get('conclusion'),'age=%d'%age)\n" +
    "except Exception as e:\n    print('FURNACE state-unreadable',str(e)[:60])"], { timeoutMs: 60000 });
  const out = (chk.stdout || "").trim();
  if (out.indexOf("FURNACE completed") >= 0) {
    furnace = "completed";
    verdict = out.split("FURNACE completed ")[1] || "";
    log("炉终态：" + verdict + "（round " + round + "）");
    break;
  }
  await world.run("python", ["-I", "-c", "import time;time.sleep(90)"]);
}
if (furnace !== "completed") {
  return { ok: false, wave: DOMAIN, reason: "炉绿门控超帽（260×90s）＝停（哨仍挂·后报）", detail: verdict || "no-terminal" };
}
if (verdict.trim().split(/\s+/)[0] !== "success") {
  return { ok: false, wave: DOMAIN, reason: "炉 conclusion=" + verdict + " ≠ success＝推送停（R1 修复另波·E12/E13 分面律由修复波裁定）", detail: verdict.slice(0, 200) };
}

phase("NET-HEAL 门（git 面健康）");
const net = await agent("net-NETHEAL", { system: "网络侧 NET-HEAL 席：只读判活·零树写。" }).ask<SeatOut>(
  "任=" + DOMAIN + "·NET-HEAL 门（CANON P1 前置）。\n" +
  "动作：两道 git -C \"" + REPO + "\" ls-remote --heads origin main（直连 rc 判）·红则按 rocqwash-net-ops 技能 NET-HEAL 六判例处置（禁改 hosts 钉面除非判死）。\n" +
  "typed 判定 { ok, summary, blockers, prm_feedback={path,count} }·standards 申报。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 门红＝停", detail: net.summary.slice(0, 300) };
}

phase("六条定案补丁 apply（infra GPG commit·EXTRACT-DESIGN-001）");
const patch = await world.run("python", ["-I", DRIVER, "--phase", "patch", "--run3"], { timeoutMs: 600000, output: { tail: 8192 } });
const patchOut = (patch.stdout || "");
if (patch.exitCode !== 0 || patchOut.indexOf("COMMIT-OK") < 0) {
  return { ok: false, wave: DOMAIN, reason: "六条补丁相红＝停（R4 处方路径）", detail: patchOut.slice(-260) };
}
log("六条补丁 commit 落岸（E-1..E-6·8 hunks）");

phase("P2 born-compile 前置腿（50 件真编译·guard@96·串行停炮律）");
let bornRed = "";
for (let round = 0; round < 60; round++) {
  const c = await world.run("python", ["-I", DRIVER, "--phase", "compile", "--run4"], { timeoutMs: 1800000, output: { tail: 8192 } });
  const o = (c.stdout || "");
  if (c.exitCode === 0 && o.indexOf("ALREADY-DONE") >= 0) { log("born-compile 全绿收讫"); break; }
  if (c.exitCode !== 0) { bornRed = o.slice(-260); log("born-compile 停炮：" + bornRed); break; }
  log("born-compile " + o.trim().slice(0, 110));
}
if (bornRed !== "") {
  return { ok: false, wave: DOMAIN, reason: "P2 born-compile 红＝停（Born-edge pre-leg·R4 GAP）", detail: bornRed };
}

phase("P3 注册面与落岸 commit（R475..R533·双册）");
let stage = await world.run("python", ["-I", DRIVER, "--phase", "stage"], { timeoutMs: 600000, output: { tail: 8192 } });
if (stage.exitCode === 3) {
  const reg = await agent("registry-reg", { system: "注册面席：registry_regen 工具面·零 CPU 判读。" }).ask<SeatOut>(
    "任=" + DOMAIN + "·order.txt hash8 派生约定判读（driver 校准未定谳）：\n" +
    "读 " + REPO + "/ConstructiveWorld_Live/order.txt 现行 ≥6 行·对每行验 name.v 内容 md5-8 或 sha-8 等值（python -I）→定谳约定后修 " + WORK + "/push61_driver.py 的 phase_stage 校准段（正形=约定的哈希）→重跑 python -I " + DRIVER + " --phase stage。\n" +
    "或尝试 MCP registry_regen 面（不合=【不适用登记】CLI 判读替代）。\n" + ZERO + RULES + RECEIPT
  );
  if (!reg || !reg.ok) {
    return { ok: false, wave: DOMAIN, reason: "注册面 hash8 约定未定谳＝停（R4）", detail: (reg && reg.summary || "").slice(0, 260) };
  }
  stage = await world.run("python", ["-I", DRIVER, "--phase", "stage"], { timeoutMs: 600000, output: { tail: 8192 } });
}
if (stage.exitCode !== 0 || (stage.stdout || "").indexOf("COMMIT-OK") < 0) {
  return { ok: false, wave: DOMAIN, reason: "P3 注册面相红＝停", detail: (stage.stdout || "").slice(-260) };
}
log("落岸 commit 落岸（59 件+双册 R475..R533）");

phase("P4 保护舞步直推（GET→relax→push main→restore→verify）");
const dance = await world.run("python", ["-I", DRIVER, "--phase", "dance"], { timeoutMs: 900000, output: { tail: 8192 } });
if (dance.exitCode !== 0 || (dance.stdout || "").indexOf("pushed=True") < 0) {
  return { ok: false, wave: DOMAIN, reason: "P4 保护舞步红＝停（NETRED 窗口制·restored 判读在 stdout）", detail: (dance.stdout || "").slice(-260) };
}

phase("P6 对齐验证与炉触发申报");
const verify = await world.run("python", ["-I", DRIVER, "--phase", "verify"], { timeoutMs: 300000, output: { tail: 4096 } });
const p6ok = verify.exitCode === 0 && (verify.stdout || "").indexOf("match=True") >= 0;
if (!p6ok) {
  return { ok: false, wave: DOMAIN, reason: "P6 对齐红＝停（origin head ≠ pushed sha）", detail: (verify.stdout || "").slice(-200) };
}

phase("P8 账面·PRM 与收官");
const canon = await agent("canonize-账面", { system: "正典化收口席：只并卷不改各席判定·账面+PRM 收口+经验沉淀。" }).ask<SeatOut>(
  ZERO + RULES + RECEIPT +
  "本席职责（P8·CANON）：①读 " + WORK + "/furnace-state.json 与 born/born-results.json 与 landing-manifest.json→铸 " + WORK + "/push61-receipt.md（判定行=push61·59 模块（50+9）·R475..R533·六条补丁随炉·在飞炉态申报）；②新炉触发确认（git ls-remote 后 Actions 列表最新 run·只读）；③尝试 MCP prm_pack→fcast 盲预→oj1 盲判→score/route/ledger（domain=" + DOMAIN + "·不合=【不适用登记】CLI 替代）；④gap_cluster 聚合 GAP-[PUSH61]-[n]；⑤exp_append 收官行（batch=" + DOMAIN + "）。禁触树面。\n"
);
const finalCheck = await world.run("python", ["-I", "-c",
  "import os,shutil;W=r'" + WORK + "';names=[W+'/push61-receipt.md',W+'/landing-manifest.json',W+'/furnace-state.json'];ok=[os.path.exists(p) for p in names];print('FACES',ok);[shutil.copy(p,os.path.basename(p)) for p,e in zip(names,ok) if e];print('COPIED',os.getcwd())"]);
const facesOk = finalCheck.exitCode === 0 && (finalCheck.stdout || "").indexOf("True, True, True") >= 0;
if (facesOk) {
  await artifact.file("push61-receipt", "push61-receipt.md", { title: "PUSH61 推送收据（59 模块·CANON P1-P8）", primary: true });
  await artifact.file("push61-manifest", "landing-manifest.json", { title: "59 模块落岸清单" });
}

return {
  conclusion: "PUSH61 推送完成（CANON P1-P8 全航道）：59 模块（50 Q19+9 zt21 wave-cleaned·R475..R533）直推 main·六条定案补丁（EXTRACT-DESIGN-001 E-1..E-6）随炉生效·P7 四证判定挂新炉（完成通知自理）。",
  verified: ["P0 锚自证+炉绿门控", "NET-HEAL 门", "六条补丁 8 hunks+infra commit", "P2 born-compile 50 件全绿", "P3 双册 R475..R533", "P4 保护舞步（restored 判读在 stdout）", "P6 对齐 match=True"],
  notCovered: ["P7 新炉四证判定（新炉在飞·完成另报）", "zip/伴随面（登记不清洗）"],
};
