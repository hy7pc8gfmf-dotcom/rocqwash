// wf-setci-rsi-organ-20261227.dwf.ts — SETCI-RSI-ORGAN-001
// organ v0.1→v0.2 升级波（用户令 20261227：工作流执行·20 并发帽·共享正典高缓存 KPI·PRM 反馈内嵌）。
// 交付=JSON 数据库两件（rx-signature-index/rx-usage-weights）+透明定理约束层（constraints/check_organ/proof-receipt）+act v0.2+T1 四道样板+册档同步。
const ORGAN = "D:/CI/RSI-SetCI/organ";
const VAULT = "D:/CI/RSI-SetCI";
const BRIEF = ORGAN + "/SHARED-BRIEF-ORGAN-20261227.md";
const RXDOC = VAULT + "/system-core/prescriptions.md";
const LEDGER = "D:/ComplexAnalysis/rocqwash/docs/exp-ledger.jsonl";
const REPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const DOMAIN = "SETCI-RSI-ORGAN-001";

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

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 全文；\n" +
  "②exp_list(batch=SETCI-RSI-RED32-001) 命中即 exp_get，查无=如实登记；另 exp_list(batch=SETCI-RSI-ORGAN-001) 同法；\n" +
  "③读共享正典：" + BRIEF + " 全文（唯一内容源·禁自造 schema·禁凭记忆引 RX）。\n" +
  "首回复申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填写。\n";
const RULES =
  "纪律：零编译（禁 coqc/rocqworker）·禁 git push·Set 仓只读（git log/status 只读允许）·冻结面零触碰·最小补丁·交付物 Write 落盘·回执禁整文件回显（只 summary+md5+行数）·七字段链回执·收尾 exp_append(batch=" + DOMAIN + ")·回执带 prm_feedback={path,count}·遇阻如实 stop 禁硬凑·指令互斥或闸不可过=escalation 直说禁绕。\n";

phase("P0 预检（器官件+正典+台账在盘）");
const pre = await world.run("python", ["-I", "-c",
  "import os; need=[r'" + BRIEF + "',r'" + ORGAN + "/repo_pulse.py',r'" + RXDOC + "',r'" + LEDGER + "']; miss=[p for p in need if not os.path.exists(p)]; print('PREFLIGHT missing=%d'%len(miss)); [print('MISS',m) for m in miss]"],
  { timeoutMs: 120000, output: { tail: 2048 } });
if ((pre.stdout || "").indexOf("PREFLIGHT missing=0") < 0) {
  return { ok: false, wave: DOMAIN, reason: "预检缺件＝停", detail: (pre.stdout || "").slice(-300) };
}
log("P0 预检绿·缓存设计=ZERO+RULES 全席同字节前缀+任务尾≤200B+正典单源在盘（KPI 面向 99.9%）");

phase("P1 五席并组（签名索引/权重账/透明定理约束/act 升级/四道样板）");
const seatDefs: Array<[string, string]> = [
  ["正典席·签名索引", "任=铸 organ/rx-signature-index.json（正典 §3.1 schema 逐字·源=" + RXDOC + " 现役 RX 全量逐条实读·signatures 取 ASCII 判定行/词面优先）"],
  ["正典席·权重账", "任=铸 organ/rx-usage-weights.json（正典 §3.2·git -C " + REPO + " log --format=%B 的 Rx: 计数+exp-ledger join·透明公式律=method 字段公式逐字·regex 与 §3.3 checker 逐字同源）"],
  ["约束席·透明定理", "任=铸 organ/constraints.json + organ/check_organ.py（正典 §3.3·OC-01..07 逐字·--run selftest 自测落 proof-receipt·exit 0 当且仅当 fail=0·PENDING=依赖缺席不判 FAIL）"],
  ["集成席·act升级", "任=repo_pulse.py act v0.2 最小 diff（正典 §3.4·act 区增 rx_index_facts·缺文件优雅降级·禁改 stamp/probe_anchor 现役形·改后实弹一卷自证并报告 PULSE 行）"],
  ["册档席·四道样板", "任=T1 模板 ZERO 四道+CHARTER dated 追加块+README 补清单（正典 §3.5·第四道样板句逐字·追加块禁改既有行）"],
];
const asks = seatDefs.map((d) => agent("organ升级·" + d[0]).ask<SeatOut>(ZERO + RULES + d[1] + "。完成后按纪律收尾（exp_append+prm_feedback）。"));
const settled = await Promise.allSettled(asks.map((p) => p));
const outs = settled.map((s) => (s.status === "fulfilled" ? s.value : { ok: false, summary: String((s as PromiseRejectedResult).reason).slice(0, 140) }));
const okN = outs.filter((o) => o.ok).length;
log("P1 席群收队 ok=" + okN + "/" + outs.length);
const fails = outs.filter((o) => !o.ok).map((o) => (o.summary || "").slice(0, 90));
if (fails.length) log("红席摘要：" + fails.join(" ‖ "));
if (okN < 3) {
  return { ok: false, wave: DOMAIN, reason: "席位收队<3＝停（疑系统性阻塞）", detail: fails.join(" | ") };
}

phase("P2 机械验真（透明定理 checker→act 重卷→checker 复验）");
const chk1 = await world.run("python", ["-I", ORGAN + "/check_organ.py", "--organ", ORGAN, "--repo", REPO, "--run", "postbuild1"], { timeoutMs: 600000, output: { tail: 4096 } });
const c1line = (chk1.stdout || "").split("\n").filter((l) => l.indexOf("CONSTRAINTS") >= 0)[0] || "";
log("checker#1 " + (c1line || (chk1.stderr || "").slice(-120)));
if (c1line.indexOf("fail=0") < 0) {
  return { ok: false, wave: DOMAIN, reason: "checker#1 有 FAIL＝停（约束层红）", detail: ((chk1.stdout || "") + (chk1.stderr || "")).slice(-500) };
}
const pulse2 = await world.run("python", ["-I", ORGAN + "/repo_pulse.py"], { timeoutMs: 300000, output: { tail: 2048 } });
const pLine = (pulse2.stdout || "").split("\n").filter((l) => l.indexOf("PULSE") >= 0)[0] || "";
log("act v0.2 重卷 " + (pLine || "PULSE 行缺席"));
if (!pLine) {
  return { ok: false, wave: DOMAIN, reason: "act v0.2 重卷无 PULSE 行＝停", detail: ((pulse2.stdout || "") + (pulse2.stderr || "")).slice(-300) };
}
const actchk = await world.run("python", ["-I", "-c",
  "import json,io; p=io.open(r'" + ORGAN + "/state/latest.txt',encoding='utf-8').read().strip(); v=json.load(io.open(p,encoding='utf-8')); print('ACT-FIELD', 'rx_index_facts' in v.get('act',{}))"],
  { timeoutMs: 120000, output: { tail: 2048 } });
if ((actchk.stdout || "").indexOf("ACT-FIELD True") < 0) {
  return { ok: false, wave: DOMAIN, reason: "act 区 rx_index_facts 缺席＝停", detail: ((actchk.stdout || "") + (actchk.stderr || "")).slice(-200) };
}
const chk2 = await world.run("python", ["-I", ORGAN + "/check_organ.py", "--organ", ORGAN, "--repo", REPO, "--run", "final2"], { timeoutMs: 600000, output: { tail: 4096 } });
const c2line = (chk2.stdout || "").split("\n").filter((l) => l.indexOf("CONSTRAINTS") >= 0)[0] || "";
log("checker#2 " + (c2line || (chk2.stderr || "").slice(-120)));
if (c2line.indexOf("fail=0") < 0) {
  return { ok: false, wave: DOMAIN, reason: "checker#2 有 FAIL＝停（act v0.2 卷或库面违反约束）", detail: ((chk2.stdout || "") + (chk2.stderr || "")).slice(-500) };
}

phase("P3 册档同步（manifest 刷新）+收官账");
const sync = await world.run("python", ["-I", "-c",
  "import hashlib,io\n" +
  "vault='D:/CI/RSI-SetCI/'\n" +
  "craft=['organ/CHARTER.md','organ/README.md','organ/repo_pulse.py','organ/flights.json','organ/artifacts.json','organ/SHARED-BRIEF-ORGAN-20261227.md','organ/rx-signature-index.json','organ/rx-usage-weights.json','organ/constraints.json','organ/check_organ.py','waves/wf-setci-rsi-organ-20261227.dwf.ts']\n" +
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
  "    out.append('# 2026-12-27: organ v0.2 craft registered (SETCI-RSI-ORGAN-001); state/+proof-receipt=data faces excluded')\n" +
  "    for f in missing: out.append(hashlib.md5(open(vault+f,'rb').read()).hexdigest()+'  '+f)\n" +
  "io.open(vault+'MANIFEST-md5.txt','w',encoding='utf-8').write(chr(10).join(out)+chr(10))\n" +
  "print('MANIFEST-SYNC craft=%d missing=%d'%(len(craft),len(missing)))"],
  { timeoutMs: 120000, output: { tail: 2048 } });
const sLine = (sync.stdout || "").split("\n").filter((l) => l.indexOf("MANIFEST-SYNC") >= 0)[0] || "";
log(sLine || ("manifest sync stderr: " + (sync.stderr || "").slice(-120)));
if (!sLine) {
  return { ok: false, wave: DOMAIN, reason: "manifest 同步无终行＝停", detail: ((sync.stdout || "") + (sync.stderr || "")).slice(-300) };
}
log("exp_append 终账=各席自记（batch=" + DOMAIN + "·令在 RULES）·proof-receipt-*.json=数据面不入册·B 波 dwfrun-9bc43a1c 候 12-28 19:05 自动续勿扰");

phase("P4 普查库四席并组（全维度现势普查·开放 schema·向量+纵横索引）");
const CBRIEF = ORGAN + "/SHARED-BRIEF-CENSUS-20261227.md";
const ZERO2 = ZERO + "④读普查正典：" + CBRIEF + " 全文（本波第二唯一内容源·schema/算法逐字禁自造）。\n";
const censusDefs: Array<[string, string]> = [
  ["普查席·铸库", "任=铸 organ/census_build.py（正典 §3 合同逐字·五面一炉 records/graph/inverted/vectors/meta·增量 src_md5·Require 本地正则禁 coqdep·crc32 特征哈希 TF-IDF 向量·终行 CENSUS-BUILT）"],
  ["普查席·检索", "任=铸 organ/census_query.py（正典 §4 命令合同 info/deps/rdeps/impact/search/family/vector/stats/--selftest·纯 stdlib·首行 CENSUS-HEAD fresh 披露·--selftest exit0 当且仅当 fail=0）"],
  ["普查席·约束", "任=check_organ.py 扩 OC-08..11+constraints.json dated 追加四条（正典 §6 逐字·禁改 OC-01..07 现役形·STALE 第四判词仅 census 类·STALE 不计入 fail·输出终行加 stale=%d）"],
  ["普查席·册档", "任=CHARTER dated 追加 census 面+README 补 census 件+repo_pulse.py act 增 census_facts 最小 diff（正典 §7·缺文件优雅降级·禁改现役冻结形）"],
];
const asks2 = censusDefs.map((d) => agent("organ普查·" + d[0]).ask<SeatOut>(ZERO2 + RULES + d[1] + "。完成后按纪律收尾（exp_append+prm_feedback）。"));
const settled2 = await Promise.allSettled(asks2.map((p) => p));
const outs2 = settled2.map((s) => (s.status === "fulfilled" ? s.value : { ok: false, summary: String((s as PromiseRejectedResult).reason).slice(0, 140) }));
const ok2 = outs2.filter((o) => o.ok).length;
log("P4 普查席群收队 ok=" + ok2 + "/4");
const fails2 = outs2.filter((o) => !o.ok).map((o) => (o.summary || "").slice(0, 90));
if (fails2.length) log("普查红席摘要：" + fails2.join(" ‖ "));
if (ok2 < 3) {
  return { ok: false, wave: DOMAIN, reason: "普查席收队<3＝停", detail: fails2.join(" | ") };
}

phase("P5 普查验真（全库实建→验證席冷读→selftest→OC 复检→册档）");
const build = await world.run("python", ["-I", ORGAN + "/census_build.py", "--repo", REPO, "--live", REPO + "/ConstructiveWorld_Live", "--out", ORGAN + "/census", "--incremental"], { timeoutMs: 1200000, output: { tail: 4096 } });
const bLine = (build.stdout || "").split("\n").filter((l) => l.indexOf("CENSUS-BUILT") >= 0)[0] || "";
log("普查实建 " + (bLine || (build.stderr || "").slice(-120)));
if (bLine.indexOf("modules=") < 0) {
  return { ok: false, wave: DOMAIN, reason: "普查实建无终行＝停", detail: ((build.stdout || "") + (build.stderr || "")).slice(-500) };
}
const audit = await agent("organ普查·验证席").ask<SeatOut>(
  ZERO2 + RULES +
  "任=普查库 born 冷读验证（正典 §1/§3/§4·只读禁写代码）：\n" +
  "①python -I " + ORGAN + "/census_build.py --repo " + REPO + " --live " + REPO + "/ConstructiveWorld_Live --out " + ORGAN + "/census --incremental 复跑记 secs；\n" +
  "②census_query.py 逐命令实测（info cwb_wall_rs12 / impact 一个 required_by≥1 件 / search wall / vector \"wall hstep closed\" / stats）记录输出与耗时；\n" +
  "③抽查三记录 vs 实文件（registered/bytes/requires 对表）；\n" +
  "④异常如实 blockers。回执=实测读数+结论，禁整文件回显。");
log("验证席 " + (audit.ok ? "绿：" : "红：") + (audit.summary || "").slice(0, 160));
const qtest = await world.run("python", ["-I", ORGAN + "/census_query.py", "--census", ORGAN + "/census", "--selftest"], { timeoutMs: 300000, output: { tail: 4096 } });
const qLine = (qtest.stdout || "").split("\n").filter((l) => l.indexOf("QUERY-SELFTEST") >= 0)[0] || "";
log("查询自测 " + (qLine || (qtest.stderr || "").slice(-120)));
if (qLine.indexOf("fail=0") < 0) {
  return { ok: false, wave: DOMAIN, reason: "查询自测有 fail＝停", detail: ((qtest.stdout || "") + (qtest.stderr || "")).slice(-500) };
}
const chk3 = await world.run("python", ["-I", ORGAN + "/check_organ.py", "--organ", ORGAN, "--repo", REPO, "--run", "census1"], { timeoutMs: 600000, output: { tail: 4096 } });
const c3line = (chk3.stdout || "").split("\n").filter((l) => l.indexOf("CONSTRAINTS") >= 0)[0] || "";
log("checker#3 " + (c3line || (chk3.stderr || "").slice(-120)));
if (c3line.indexOf("fail=0") < 0) {
  return { ok: false, wave: DOMAIN, reason: "checker#3 有 FAIL＝停（普查库违反约束）", detail: ((chk3.stdout || "") + (chk3.stderr || "")).slice(-500) };
}
const sync2 = await world.run("python", ["-I", "-c",
  "import hashlib,io\n" +
  "vault='D:/CI/RSI-SetCI/'\n" +
  "craft=['organ/CHARTER.md','organ/README.md','organ/repo_pulse.py','organ/flights.json','organ/artifacts.json','organ/SHARED-BRIEF-ORGAN-20261227.md','organ/rx-signature-index.json','organ/rx-usage-weights.json','organ/constraints.json','organ/check_organ.py','organ/census_build.py','organ/census_query.py','organ/SHARED-BRIEF-CENSUS-20261227.md','waves/wf-setci-rsi-organ-20261227.dwf.ts']\n" +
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
  "    out.append('# 2026-12-27: organ census craft registered (SETCI-RSI-ORGAN-001 P4/P5); census/ data faces excluded')\n" +
  "    for f in missing: out.append(hashlib.md5(open(vault+f,'rb').read()).hexdigest()+'  '+f)\n" +
  "io.open(vault+'MANIFEST-md5.txt','w',encoding='utf-8').write(chr(10).join(out)+chr(10))\n" +
  "print('MANIFEST-SYNC2 craft=%d missing=%d'%(len(craft),len(missing)))"],
  { timeoutMs: 120000, output: { tail: 2048 } });
const s2Line = (sync2.stdout || "").split("\n").filter((l) => l.indexOf("MANIFEST-SYNC2") >= 0)[0] || "";
log(s2Line || ("sync2 stderr: " + (sync2.stderr || "").slice(-120)));
if (!s2Line) {
  return { ok: false, wave: DOMAIN, reason: "manifest 同步2 无终行＝停", detail: ((sync2.stdout || "") + (sync2.stderr || "")).slice(-300) };
}
return {
  ok: true,
  wave: DOMAIN,
  summary: "ORGAN v0.2+普查收官 席=" + okN + "/5+" + ok2 + "/4+验证席" + (audit.ok ? "绿" : "红") + " · " + c2line + " · " + bLine + " · " + qLine + " · " + c3line + " · " + s2Line,
  detail: ((chk3.stdout || "") + "\n" + bLine + "\n" + qLine + "\n" + (audit.summary || "")).slice(-800),
};
