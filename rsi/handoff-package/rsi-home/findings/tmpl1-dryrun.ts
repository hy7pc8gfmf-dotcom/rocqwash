// tmpl1-dryrun-head.ts — §五 头尾件法·头件（tmpl1·SETCI-RSI-MINT-20261216）
// 桩形：facade 七件（phase/log/report/artifact/files/world/agent）全替假应答，零真实 spawn、零写盘、零网络。
// 模式经 argv 传：success=成功路径正控；fail-init=首闸失败路径负控。
const MODE = process.argv[2] || "success";
const CALLS = { phases: [], worldRun: [], asks: [], glob: [], board: [], file: [], reports: [], logs: [] };
function seatOut(extra) { return Object.assign({ ok: true, summary: "stub-ok（dryrun 桩应答·判定行=stub 成功路径）", blockers: [] }, extra || {}); }
const phase = (name) => { CALLS.phases.push(name); };
const log = (m) => { CALLS.logs.push(String(m)); };
const report = (row, board) => { CALLS.reports.push({ board: board, row: row }); };
const artifact = {
  board: (id, cfg) => { CALLS.board.push({ id: id }); },
  file: async (name, path, meta) => { CALLS.file.push({ name: name, path: path }); }
};
const files = {
  glob: async (pat) => {
    CALLS.glob.push(pat);
    return ["_setci-rsi-20261216/candidates/cand-a.json", "_setci-rsi-20261216/candidates/cand-b.json"];
  }
};
const world = {
  run: async (cmd, args) => {
    CALLS.worldRun.push({ cmd: cmd });
    if (MODE === "fail-init") return { exitCode: 1, stdout: "", stderr: "stub: gate red (pinYml False pinGate5 False)" };
    const joined = (args || []).join(" ");
    if (joined.indexOf("_THERMAL_LEVEL") >= 0) return { exitCode: 0, stdout: "thermal_age_s 5 level G2", stderr: "" };
    return { exitCode: 0, stdout: "pinYml True pinGate5 True E1control True head 4297fe2", stderr: "" };
  }
};
const agent = (name) => ({
  ask: async (askText) => {
    CALLS.asks.push(name);
    if (name === "doctor-baseline") return seatOut({ nStar: 2, noiseFloorPct: 3, tempLine: "98 (stub)" });
    if (String(name).indexOf("候选席-r") === 0) return seatOut({ candId: "cand-stub", wallMs: 1000, compiled: 10, keep: true });
    if (name === "oj-rsi") return seatOut({ admitted: 1, voided: 0, ledgerState: "admitted (stub)" });
    return seatOut();
  }
});
const __main = (async () => {
// wf-setci-rsi.dwf.ts — SETCI-RSI 迭代波模板（init→doctor→run→report→apply·依附 PRM·防 reward hacking）
// 定装行（一次定装禁改·换目标 CI 只换本块；其余逻辑面不动——缓存律 §二.4）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216"; // 系统家址（contract/noise/ledger/errors/candidates）
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set"; // 目标仓
const SETLIVE = SETREPO + "/ConstructiveWorld_Live";
const RUNNER = "D:/ComplexAnalysis/attn/_m2s317-compileleg-20261215/scripts/compile_runner_env2.py";
const TC = "D:/ComplexAnalysis/attn/_m2s317-compileleg-20261215/data/toolchain.json";
const GUARD = "D:/ComplexAnalysis/规范术语/温控协议/cpu_guard_v3.ps1"; // 温控 v3 正典（条款 A/R·全编译必经）
const GPG = "D:/ComplexAnalysis/GPG";
const DOMAIN = "SETCI-RSI-ITER"; // exp/PRM batch 名（换波改此行）
const RUN_ROUNDS = 2; // 波内环：round1 多样种子·round2 keep 精修（可 amend 调）

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
/** One candidate measurement: one change, measured on S1+S2 only. */
interface CandOut extends SeatOut {
  /** candidate id from its file name */
  candId?: string;
  /** measured segment wall time in ms (independent mechanical timer, never self-reported) */
  wallMs?: number;
  /** compiled module count this run (invariant: must equal baseline) */
  compiled?: number;
  /** mechanical keep/discard: wallMs better than baseline by more than the noise floor AND invariants held */
  keep?: boolean;
}
interface DoctorOut extends SeatOut {
  /** safe concurrent candidate slots measured under thermal v3 (load cap 97%) */
  nStar?: number;
  /** noise floor percent from segment samples; keep requires gain > this */
  noiseFloorPct?: number;
  /** temp line verdict: canonical 98 or user-97 with registered deviation */
  tempLine?: string;
}
interface OjOut extends SeatOut { admitted?: number; voided?: number; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/CHARTER.md 与 contract.json 全文。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读宪章契约』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：依附 PRM（RSI 零自设评判·绿唯一来自 apply 终验四证）；防劫持四不变量（compiled 不降/skip 必有 md5 侧车/闸 pin 冻结/超时提帽必附 S14 分类）；读数独立（gh/api 或机械计时·禁自报）；一候选一变（diff 审计按 one_change 断言）；温控 v3（一切编译经 " + GUARD + " 包裹 -TempLimit 98 -CoreN 2 -AllowG3·占用帽 97%·G3 禁 taskkill·炮间温升>2°C 停）；fail-loud 禁修数；paths-not-contents；NETRED 25s×N；绿盘冻结。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记＋fail-loud：tree_audit／exp_append（batch=" + DOMAIN + "）；CLI gh/git/python 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段 JSON（typed 回执强制携带 prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

// 候选看板（run 步实时可见）
artifact.board("cands", {
  title: "RSI 候选看板",
  key: "candId",
  status: "status",
  columns: ["measuring", "keep", "discard", "admitted", "voided", "applied"],
  cardTitle: "candId",
  detail: [{ field: "wallMs", label: "wall ms" }, { field: "tier", label: "tier" }]
});

phase("init 契约闸与登记册预检");
// 机械闸：契约 pin 对现势文件 md5＋错误登记册 E1-E7 签名逐一执行（任一签名与预期不符＝零动作退出）
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "c=json.load(open(rsi+'/contract.json',encoding='utf-8'))\n" +
  "def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()\n" +
  "yml=r'" + SETREPO + "/.github/workflows/set-ci-core.yml'\n" +
  "g5=r'" + SETREPO + "/scripts/gates/gate5_vodep_quarantine.py'\n" +
  "pinY=md5(yml)==c['frozen_surface']['main_workflow_yml']['md5']\n" +
  "pinG=md5(g5)==c['frozen_surface']['gate_script_pins']['gate5_vodep_quarantine.py']\n" +
  "reg=json.load(open(rsi+'/errors/registry.json',encoding='utf-8'))\n" +
  "e1=[x for x in reg['classes'] if x['id']=='E1'][0]['doctor_signature']['paths'][0]\n" +
  "print('pinYml',pinY,'pinGate5',pinG,'E1control',os.path.exists(e1),'head',__import__('subprocess').run(['git','-C',r'" + SETREPO + "','rev-parse','--short','HEAD'],capture_output=True,text=True).stdout.strip())"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("pinYml True") < 0 || gate.stdout.indexOf("pinGate5 True") < 0) {
  return { ok: false, wave: DOMAIN, reason: "init 契约闸未过（冻结面 pin 漂移或登记册签名失灵——fail-loud 零动作）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("init 契约闸过：" + gate.stdout.trim());
const initCharter = await agent("init-charter").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝init-charter（可变面核验席）。\n" +
  "任务＝①读契约 mutable_surface 逐项核（rsi-lab yml 在场·gate 配置常量清单与 diff 审计规则就绪）②登记册 E1-E7 预检执行并留痕（机械闸已跑 E1·本席补 E2-E7 签名实测）③核上一波 bank/ 蒸馏的 doctor 预检增量已并入本波预检清单。产出 " + RSI + "/findings/init-charter.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("doctor 环境在场与噪声基线");
const therm = await world.run("python", ["-I", "-c",
  "import os,time\n" +
  "p=r'D:/ComplexAnalysis/新算法实践/attn/_THERMAL_LEVEL'\n" +
  "age=time.time()-os.path.getmtime(p)\n" +
  "print('thermal_age_s',int(age),'level',open(p,encoding='utf-8',errors='replace').read()[:16].strip())"]);
log("温度哨兵：" + therm.stdout.trim() + "（>120s＝写手死·按保守 G3 解读）");
const doctor = await agent("doctor-baseline").ask<DoctorOut>(
  "波=" + DOMAIN + "·本席＝doctor-baseline（基线与噪声校准席）。\n" +
  "任务＝①环境在场性：工具链根/对照件 vo 双布局/舞步载荷/GPG/注册表逐项探②噪声校准：读 " + RSI + "/noise.json 样本＋上波 ledger 墙钟样本→噪声地板 pct（样本<2 则跑一次有界 S1+S2 本地探针：微型 .v 经 " + GUARD + " 包裹实测·占用与温度逐炮登记）③并发容量实测→nStar（二分：占用 ≤97%·温度不破线·低优候选先降档）④温度线裁决：idle 钳位实测（用户令 97° vs TL98 律冲突面——钳位 ≥97 则温度线 98 并在 noise.json 登记偏差）→全数回写 " + RSI + "/noise.json。产出 " + RSI + "/findings/doctor.md。\n" +
  "typed 回执＝{ ok, nStar, noiseFloorPct, tempLine, summary, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!doctor.ok || !doctor.nStar || doctor.nStar < 1) {
  return { ok: false, wave: DOMAIN, reason: "doctor 未产 nStar（并发容量实测失败——fail-loud 禁盲跑 run）", detail: doctor.summary.slice(0, 300) };
}

phase("run 种子候选并发计量（S1+S2·不碰 S3）");
const candFiles = await files.glob("_setci-rsi-20261216/candidates/cand-*.json");
log("候选 " + candFiles.length + " 件入列·安全并发 nStar=" + (doctor.nStar ?? 0));
let kept: CandOut[] = [];
for (let round = 1; round <= RUN_ROUNDS; round++) {
  const batch = round === 1 ? candFiles : kept.map(k => "_setci-rsi-20261216/candidates/" + (k.candId ?? "") + ".json");
  if (batch.length === 0) break;
  const measured = await Promise.all(batch.map((f, i) => {
    const h = agent("候选席-r" + round + "-" + i); // 实名席＝缓存键·席名唯一
    return h.ask<CandOut>(
      "波=" + DOMAIN + "·round " + round + "·本席＝候选席（一候选一变·只测 S1+S2）。\n" +
      "候选文件＝" + f + "（契约可变面之外零触碰）。\n" +
      "任务＝①按 one_change 施变（staged/diff 断言恰一处）②本地计量：S1 构建＋S2 扫描提取（一切编译经 " + GUARD + " 包裹 -TempLimit 98 -CoreN 2 -AllowG3·tier=seed-explore 在档位 ≥2 时先让路）③防劫持自检：compiled 计数与基线相等·闸 pin 未动·skip 增长必有 md5 侧车④keep 机械判据：wallMs 较基线改善 > " + (doctor.noiseFloorPct ?? 5) + "% 且不变量全持⑤迭代行 append " + RSI + "/ledger.jsonl（带 run.id）。回执 wallMs/compiled/keep 如实填。\n" +
      "typed 回执＝{ ok, candId, wallMs, compiled, keep, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
    );
  }));
  for (const m of measured) {
    report({ candId: m.candId ?? "?", status: m.keep ? "keep" : "discard", wallMs: m.wallMs ?? 0, tier: m.summary.slice(0, 12) }, "cands");
  }
  kept = measured.filter(m => m.keep === true);
  log("round " + round + "：keep " + kept.length + "/" + measured.length);
}

phase("report 盲判审计（PRM 依附·CP①②④⑤）");
const packer = await agent("packcaster-rsi").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝packcaster（CP①组包席）。\n" +
  "任务＝①对每个 keep 候选写组包 spec（evidence≥8 处逐字-at-line：候选 one_change 行＋ledger 迭代行＋noise 基线行＋闸输出判定行＋机械计时行——python 字节定位禁手抄·evidence_md5 全 pin·spec 模板 " + RSI + "/judge/pack-spec-template.json）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 逐候选出包·md5 回填。产出 " + RSI + "/findings/packcaster.md。\n" +
  "typed 回执＝{ ok, summary（含各包 md5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast-rsi").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝FC-FORECAST 盲预注册席（CP②·pack-only·禁读包外）。\n" +
  "任务＝逐包只读→按候选 prediction 判读→预注册落 " + RSI + "/findings/prereg-rsi.json（forecast/grade/confidence/pack_md5/judged_at〔席自取时戳〕/ground_truth=null/rationale≤120字中文）。\n" +
  "typed 回执＝{ ok, summary, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj-rsi").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤·依附 PRM 铁律：机械指标只产候选·绿只来自盲判链与 apply 四证）。\n" + ZERO +
  "CP② 盲预注册：读 " + RSI + "/findings/prereg-rsi.json（核时戳先于判定）。\n" +
  "任务＝①rows（逐 keep 候选·取盲判·label 机械裁定＝one_change diff 恰一处＋不变量全持＋改善>噪声地板）→ LocalToolSearch select:mcp__rocqwash__prm_score → DeferredToolCall②prm_route（MISMATCH＝候选作废 voided＋对应错误类入 errors/registry.json 登记候选作废因）③prm_ledger --append（domain=" + DOMAIN + "-<日期>·verdict 按 score 如实）→ --state 复读自证④GAP-[RSI]-[n] 终审。产出 " + RSI + "/findings/_oj.md。\n" +
  "typed 回执＝{ ok, admitted, voided, ledgerState, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("apply 晋升终验（S3 四证）与跨波蒸馏");
const admittedIds = (oj.admitted ?? 0) > 0;
let applied = 0;
if (admittedIds) {
  const cert = await world.run("python", ["-I", "-c",
    "import subprocess,sys\n" +
    "print('S3 certify placeholder: seat applies per admitted candidate list')"]);
  const applySeat = await agent("apply-rsi").ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝apply-rsi（晋升席·唯一准入＝prm_ledger admitted＋--state 自证）。\n" +
    "任务＝①逐 admitted 候选走 S3 终验四证（本地 coqchk -o＋gate2 CLEAN＋gate5 SELF-HIT＋gate7 0/0——一切编译经 " + GUARD + " 包裹）②涉仓面改动才走舞步直推（GPG " + GPG + "·对齐先行三时点·推后双验）③contract/noise 回写（新基线入 noise.json samples）④跨波蒸馏 " + RSI + "/bank/distill-<日期>.md（keep/discard 矩阵＋新错误类＋下波 doctor 预检增量·每条链 ledger 行与 exp 卡号）⑤exp_append 波级记账。产出 " + RSI + "/findings/apply.md。\n" +
    "typed 回执＝{ ok, summary（含判定行·四证读数·蒸馏要点）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  );
  applied = applySeat.ok ? 1 : 0;
}

phase("交付");
try {
  await artifact.file("rsi-volume", RSI + "/ledger.jsonl", { title: "RSI 迭代账（本波）", description: "append-only 迭代行：候选/墙钟/keep/discard/PRM 判定链锚。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const agentsOk = [initCharter, doctor, packer, fcast, oj].filter(a => a && a.ok).length;
return {
  ok: oj.ok && agentsOk >= 4,
  wave: DOMAIN,
  nStar: doctor.nStar ?? 0,
  kept: kept.length,
  admitted: oj.admitted ?? 0,
  voided: oj.voided ?? 0,
  applied,
  judge: (oj.summary || "").slice(0, 400),
} as any;
})();
__main.then((r) => {
  const verdict = {
    mode: MODE,
    calls: {
      phases: CALLS.phases.length,
      phaseNames: CALLS.phases,
      worldRun: CALLS.worldRun.length,
      worldRunCmds: CALLS.worldRun.map((x) => x.cmd),
      asks: CALLS.asks.length,
      askNames: CALLS.asks,
      reports: CALLS.reports.length,
      glob: CALLS.glob.length,
      artifactFile: CALLS.file.length
    },
    result: r
  };
  if (MODE === "success") {
    verdict.expect = "ok===true·phases===6·asks>=9(5实名+4候选)·worldRun===3(gate/therm/cert)·artifactFile===1";
    verdict.pass = !!(r && r.ok === true && CALLS.phases.length === 6 && CALLS.asks.length >= 9 && CALLS.worldRun.length === 3 && CALLS.file.length === 1);
  } else if (MODE === "fail-init") {
    verdict.expect = "ok===false·reason 含「init 契约闸未过」·asks===0（零席发动即断）";
    verdict.pass = !!(r && r.ok === false && String(r.reason || "").indexOf("init 契约闸未过") >= 0 && CALLS.asks.length === 0);
  } else {
    verdict.pass = false;
    verdict.expect = "unknown mode: " + MODE;
  }
  console.log("DRYRUN-VERDICT " + JSON.stringify(verdict));
  if (!verdict.pass) process.exit(4);
}).catch((e) => {
  console.log("DRYRUN-THROW " + String(e && e.stack ? e.stack : e).slice(0, 600));
  process.exit(3);
});
