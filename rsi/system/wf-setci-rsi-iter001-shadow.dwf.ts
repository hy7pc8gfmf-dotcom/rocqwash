// wf-setci-rsi-iter001-shadow.dwf.ts — RSI 首轮实战·影子全程（anchors 复测→影子克隆→doctor 噪声→候选实测→PRM 盲判→影子落＝落地包）
// 零干扰铁律见 WAVE-ORDER-iter001：Set 仓原件只读·云端零操作·并发帽 2·共享文件零触碰
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const SHADOW = RSI + "/work/shadow-set";
const RUNSRC = "D:/ComplexAnalysis/attn/_m2s317-compileleg-20261215/scripts/compile_runner_env2.py";
const RUNSHADOW = RSI + "/work/runner-iter001/compile_runner_shadow.py";
const TC = "D:/ComplexAnalysis/attn/_m2s317-compileleg-20261215/data/toolchain.json";
const GUARD = "D:/ComplexAnalysis/规范术语/温控协议/cpu_guard_v3.ps1";
const GPG = "D:/ComplexAnalysis/GPG";
const DOMAIN = "SETCI-RSI-ITER001-SHADOW";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface DoctorOut extends SeatOut { noiseFloorPct?: number; baselineWallMs?: number }
interface CandOut extends SeatOut { candId?: string; wallMs?: number; compiled?: number; keep?: boolean }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }
interface ApplyOut extends SeatOut { pkgPath?: string; fourEvidence?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-iter001.md 全文＋契约 mutable_surface。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律（影子四律·违者废单）：Set 仓 " + SETREPO + " 原件只读（连 fetch 都禁）·云端零操作（无 push/cancel/rerun/API 写）·并发帽 2·编译发数帽 8·一切编译经 " + GUARD + " 包裹 -TempLimit 98 -CoreN 2 -AllowG3（授权源＝用户令 20261217 影子实战）·G3/危机自动降档暂停·共享 runner 只许在影子副本 " + RUNSHADOW + " 上改；依附 PRM（零自设评判·绿只认 admitted）；fail-loud 禁修数；NETRED 本波不适用＝本地波【不适用登记】。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：tree_audit／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；git/curl 本地面按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

artifact.board("cands", {
  title: "ITER001 候选看板",
  key: "candId",
  status: "status",
  columns: ["keep", "discard", "admitted", "voided"],
  cardTitle: "candId",
  detail: [{ field: "wallMs", label: "wall ms" }]
});

phase("防撞闸：anchors 复测＋零干扰预检");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os,time,subprocess\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "p=r'D:/ComplexAnalysis/新算法实践/attn/_THERMAL_LEVEL'\n" +
  "age=int(time.time()-os.path.getmtime(p))\n" +
  "st=subprocess.run(['git','-C',r'" + SETREPO + "','status','--porcelain'],capture_output=True,text=True).stdout\n" +
  "thr=os.path.exists(r'D:/ComplexAnalysis/attn/_RATE_THROTTLE')\n" +
  "print('anchor_bad',bad,'thermal_age',age,'repo_dirty_lines',len(st.splitlines()),'rate_throttle',thr)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸：" + gate.stdout.trim() + "（repo 脏面只记录不动·rate_throttle=True 则全波 sleep 120 再发）");

phase("影子克隆＋doctor 噪声基线");
const docIter = await agent("doc-iter-doctor").ask<DoctorOut>(
  "波=" + DOMAIN + "·本席＝doc-iter（影子克隆＋噪声基线席·noise.json 唯一合法写手）。\n" +
  "首动作＝逐字跑（影子克隆·原件零触碰）：git clone --no-hardlinks --depth 1 \"" + SETREPO + "\" \"" + SHADOW + "\"\n" +
  "任务＝①克隆核（HEAD 与 " + SETREPO + " 同点·构造活树在场）②runner 影子化：复制 " + RUNSRC + " → " + RUNSHADOW + "（并发参数钉基线值 2·正本零触碰）③S1 切片基线×2 遍：从 _CoqProject 依赖序取前 40 件·经 " + GUARD + " 包裹逐发编译（COQLIB/ROCQLIB 全字面双 export·发数帽 8·并发 2·每发墙钟/温度/档位逐发登记）④噪声地板 pct＝两遍墙钟极差/均值→回写 noise.json（samples 带 run id 与本席 id）⑤产出 " + RSI + "/findings/doc-iter.md。\n" +
  "typed 回执＝{ ok, noiseFloorPct, baselineWallMs, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!docIter.ok || !docIter.noiseFloorPct) {
  return { ok: false, wave: DOMAIN, reason: "doctor 噪声基线未成（fail-loud 禁盲测候选）", detail: docIter.summary.slice(0, 300) };
}

phase("run 候选实测（一变·影子内）");
const cand = await agent("cand-001-实测").ask<CandOut>(
  "波=" + DOMAIN + "·本席＝cand-001（一候选一变席）。\n" +
  "候选＝" + RSI + "/candidates/cand-001-s1-parallel-3.json（唯一改动＝影子 runner " + RUNSHADOW + " 并发参数 2→3）。\n" +
  "任务＝①施变（diff 审计断言：与基线 runner 恰一行之差·其余零字节）②同切片同法 S1×2 遍（并发 3·温控包裹·档位 ≥2 或 HARDFAULT 旗在挂＝先让渡重试两次·仍拒＝诚实判 discard 环境）③防劫持自检：compiled 计数与基线逐件相等·Set 仓原件 git status 与波前一致（只读核）④keep 机械判据：wallMs 降幅 > " + (docIter.noiseFloorPct ?? 5) + "% 且不变量全持⑤迭代行 append " + RSI + "/ledger.jsonl（schema setci-rsi-ledger-row/1·带 run_id）。产出 " + RSI + "/findings/cand-001.md。\n" +
  "typed 回执＝{ ok, candId, wallMs, compiled, keep, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: cand.candId ?? "cand-001", status: cand.keep ? "keep" : "discard", wallMs: cand.wallMs ?? 0, tier: "primary" }, "cands");

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-iter001").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-iter001.json（evidence≥8 逐字-at-line：候选 one_change 行＋runner 影子 diff 行＋doc 噪声判定行＋cand 墙钟行＋ledger 迭代行＋不变量自检行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-iter001.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-iter001").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-iter001.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝cand-001 达 keep 且 PRM admitted）→预注册落 " + RSI + "/findings/prereg-iter001.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-iter001").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-iter001。\n" + ZERO +
  "任务＝①时戳核（E8 律：prereg 先于本席 label 裁定·非实测件 mtime）②label 机械裁定＝runner diff 恰一行＋compiled 相等＋降幅>噪声地板③写 rows " + RSI + "/data/score-rows-iter001.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[ITER001]-[n] 终审。产出 " + RSI + "/findings/_oj-iter001.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("apply 影子落（admitted 才走·落地包待命）");
let pkg = "?";
if (oj.admitted === true) {
  const apply1 = await agent("apply1-iter001").ask<ApplyOut>(
    "波=" + DOMAIN + "·本席＝apply1（影子落席·零推送零仓写）。\n" +
    "任务＝①S3 子闭包终验（影子副本 40 件切片：gate1/gate2/gate5/gate7 扫描＋切片 coqchk -o·温控包裹）——卷面注明『子闭包级·非全树认证』②落地包 " + RSI + "/data/landing-package-001/：影子 runner 变更补丁（git diff 形）＋四证读数＋待命说明（真落地＝标准舞步＋GPG " + GPG + "·窗口开时另波执行）③bank 蒸馏 " + RSI + "/bank/distill-iter001.md（首轮全环教训·每条链 ledger 行）④波级 exp_append。产出 " + RSI + "/findings/apply-iter001.md。\n" +
    "typed 回执＝{ ok, pkgPath, fourEvidence, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  );
  pkg = apply1.pkgPath ?? "?";
} else {
  log("候选未获 admitted——环已诚实走完（discard 也是环的一次真实转动）·教训入 bank");
}

phase("交付");
try {
  await artifact.file("iter001-volume", RSI + "/findings/_oj-iter001.md", { title: "RSI 首轮影子实战判定卷（ITER001）", description: "提出→试跑→留/扔→盲判→影子落 全环首圈收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const okAll = [docIter, cand, packer, fcast, oj].filter(a => a && a.ok).length;
return {
  ok: oj.ok && okAll >= 4,
  wave: DOMAIN,
  loopTurned: true,
  noiseFloorPct: docIter.noiseFloorPct ?? 0,
  candidateKeep: cand.keep === true,
  admitted: oj.admitted === true,
  landingPackage: pkg,
  judge: (oj.summary || "").slice(0, 300),
} as any;
