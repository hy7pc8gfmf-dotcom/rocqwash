// wf-setci-rsi-queue-001.dwf.ts — QUEUE-001 排队生成波（更强界闭合 29 件·勘验→五闸清洗→队列组装→排队验证→PRM 收口）
// 用户令 20261220 全约束：PRM＋反馈＋16 并发＋共享正典文档（98% 缓存设计·KPI 显影）＋双形态索引＋七字段链＋苹果侧零激活＋纯构造性隔离
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const PKG = "D:/SET-CI-推送队列-更强界闭合-20261219";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const OUT = "D:/ComplexAnalysis/OUT";
const DOMAIN = "SETCI-RSI-QUEUE-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface AuditOut extends SeatOut { totalParts?: number; onMain?: number; toPush?: number; quarantined?: number }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }

// 共享正典文档（缓存命中核心·KPI 面）：全席引用同一份路径·ask 只引路径禁注内容（paths-not-contents）
const CANONDOC = PKG + "/QUEUE-CANON.md";

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-QUEUE-001.md 全文＋共享正典文档 " + CANONDOC + "（本波唯一上下文源·其余面零注入）。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令与共享正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（全席禁编译/提取/认证）；**共享正典文档律——一切上下文只经 " + CANONDOC + " 引用·ask 内禁注入文件内容（paths-not-contents·积分节约 KPI）**；语言五闸（产出面国际化/标准化/英文化/剔黑话/剔工程话/剔AI味）；纯构造性红线（构造性违规件＝隔离禁推·提取≠达标·工程价值闸）；七字段链（claim/source file:line/cert/prior/bound/gaps/链型）·无链跳步＝GAP-[QUEUE]-[n]；fail-loud 禁修数；苹果侧守护（skip_mac=true 禁翻·macOS 零激活）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：ai_flavor_detect／norm_lint／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；gh/python/git 解析按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

artifact.board("cands", {
  title: "QUEUE001 排队看板",
  key: "candId",
  status: "status",
  columns: ["surveyed", "cleaned", "queue-assembled", "verified", "admitted"],
  cardTitle: "candId",
  detail: [{ field: "target", label: "target" }]
});

phase("防撞闸：anchors 复测＋包面在位");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'pkg',os.path.exists(r'" + PKG + "/SET-CI-QUEUE-MANIFEST.txt'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim());

phase("勘验：包 vs 主树 diff＋取消炉版本提取（对齐先行）");
const audit = await agent("audit-包主树对账").ask<AuditOut>(
  "波=" + DOMAIN + "·本席＝audit（对账席·对齐先行·全只读）。\n" +
  "首动作＝逐字跑：python -I -c \"import json,io;d=json.load(io.open(r'" + PKG + "/clean-report.json',encoding='utf-8'));print(d['total_parts'],d['constructivity_fails'],d['push_state'])\"\n" +
  "任务＝①clean-report 29 件逐件对 origin/main：gh api contents 只读查同名件在岸与否＋md5 异同（在岸 identical／在岸异字节 ours-or-main-wins／不在岸 new·严格超集裁定）②**新取消 CI 版本变化提取**：gh api runs 只读——cancelled 炉清单（50547526817@bd49c4d／50519487895·50537936187@23002fb）＋50518242009/50533615252 queued＋**僵尸炉 50472643022（in_progress 26h·判死三证取证：jobs API runner/job 步态＋本机进程查）**→版本变化＝bd49c4d docs 面未验＋23002fb 已三绿（重复炉＝空变化·如实）→队列纳入项清单③FIXUPLOAD001 波推送 sha 现势（其落地决定队列起始位）④僵尸判死建议书（证据·不擅权取消）⑤产出 " + RSI + "/data/queue-inventory-001.json＋" + RSI + "/findings/audit-queue.md（对账表·typed：totalParts/onMain/toPush/quarantined）。\n" +
  "typed 回执＝{ ok, totalParts, onMain, toPush, quarantined, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!audit.ok || !audit.toPush) {
  return { ok: false, wave: DOMAIN, reason: "对账未产真待推清单（fail-loud）", detail: audit.summary.slice(0, 300) };
}
report({ candId: "queue", status: "surveyed", wallMs: 0, target: String(audit.totalParts) + " parts" }, "cands");

phase("五闸清洗＋隔离面");
const clean = await agent("clean-五闸清洗").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝clean（五闸清洗席·只许写 " + PKG + "/clean-v2.json 与隔离目录 " + PKG + "/QUARANTINE/）。\n" +
  "首动作＝逐字跑：python -I -c \"import json,io;d=json.load(io.open(r'" + PKG + "/clean-report.json',encoding='utf-8'));print([p['rel'] for p in d['parts'] if p['status']!='PASS'])\"\n" +
  "任务＝①**隔离 4 件 constructivity_fails**（复制入 QUARANTINE/＋隔离单：件名/违规通道/GAP-[QUEUE]-n 登记·修复处方引处方库·禁推）②dedup：inventory 对账的 onMain-identical 件标 skip（勿重推）③语言五闸抽检：MCP ai_flavor_detect＋norm_lint（A/B/C 三 Tier .v 注释面＋AUDIT-README 面各抽检·36 面闸＋em-dash·FAIL=0 才过·YELLOW 登记放行）④clean-v2.json 落盘（逐件：rel/md5/state〔QUEUED/SKIP-ONMAIN/QUARANTINE〕·五闸读数）⑤产出 " + RSI + "/findings/clean-queue.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·隔离数/去重数/五闸读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("队列组装（共享正典文档＋双形态索引＋七字段链＋批次切分）");
const assembler = await agent("assembler-队列组装").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝assembler（队列组装席·只许写 " + PKG + "/ 三件＋QUEUE-CANON.md）。\n" +
  "首动作＝逐字跑：python -I -c \"print(open(r'" + CANONDOC + "',encoding='utf-8').read()[:80] if __import__('os').path.exists(r'" + CANONDOC + "') else 'CANON-ABSENT')\"\n" +
  "任务＝①**共享正典文档 " + CANONDOC + "**（98% 缓存命中设计）：单一稳定共享纪律串（本波全席 ask 逐字节同源）＋逐席读取点清单（谁读哪段·零重复注入）＋共享串字节计数与席次对账＝KPI 显影面②**七字段链逐件**：clean-v2 QUEUED 每件一条（claim/精确表述＋source file:line＋cert 证据〔wash2 读数〕＋prior named 锚〔源 wave zt97/zt98/zt99〕＋bound 边界＋gaps〔GAP-[QUEUE]-n〕＋链型 SOURCE/CERT/PRIOR/BOUND）③**index.json**（机读：id/category/rel_path/abs_path/md5/keywords/symptoms/skills/mcp_tools/summary＋顶层 mcp_routing 数组）④**INDEX.md**（人读：§〇 MCP 快捷路由表＋Tier 摘要表＋文末全量 source_path+MD5 溯源表）⑤**ORDER 表**（推送序：依赖序 C-canonical→A-compiled→B-stmt·批切分〔批≤50 件〕·**苹果侧零激活断言**〔skip_mac=true 现势核·批次零 yml 翻面〕·FIXUPLOAD 起始位标注）⑥产出 " + RSI + "/findings/assembler.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·QUEUED 数/批数/KPI 共享串字节数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
report({ candId: "queue", status: "queue-assembled", wallMs: 0, target: "package-v2" }, "cands");

phase("排队验证（三件齐＋守护断言＋外发回传约定面）");
const verify = await agent("verify-排队验证").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝verify（排队验证席·只许写 findings）。\n" +
  "任务＝①三件齐核（ORDER/INDEX.md/index.json 逐件抽验：index.json python 解析命中测试·INDEX 表行数对账）②共享正典文档 KPI 复核（共享串字节/席读取点/预计命中率自证——98% 设计目标偏差如实）③苹果侧守护断言（skip_mac=true 全链未翻·批次零 yml 变更）④**外发回传约定面**：打包 " + PKG + " → " + OUT + "（曾栢源侧约定位·重件必看.zip＋PRM-发行包.zip 两件名守约·md5 manifest 随包）⑤产出 " + RSI + "/findings/verify-queue.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-queue001").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-queue001.json（evidence≥8 逐字-at-line：inventory 对账判定行＋隔离面行＋五闸读数行＋QUEUE-CANON KPI 行＋ORDER 表头行＋index.json 解析命中行＋苹果侧守护断言行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-queue001.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-queue001").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-queue001.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝排队波数据成立：对账齐＋隔离面齐＋三件齐＋KPI 面＋苹果侧零激活）→预注册落 " + RSI + "/findings/prereg-queue001.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-queue001").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-QUEUE-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝对账表齐＋隔离面齐（4 件 GAP 在案）＋三件齐＋KPI 自证＋苹果侧断言过③rows " + RSI + "/data/score-rows-queue001.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[QUEUE]-[n] 终审（隔离 4 件修复票交下一波）⑤僵尸判死建议书终审（转用户/兄弟）。产出 " + RSI + "/findings/_oj-queue001.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("queue001-volume", RSI + "/findings/_oj-queue001.md", { title: "QUEUE001 排队生成波判定卷", description: "更强界闭合 29 件对账清洗排队＋双形态索引＋共享正典 KPI·零CPU收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [audit, clean, assembler, verify, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  agentsOk: okN + "/" + all.length,
  totalParts: audit.totalParts ?? 0,
  toPush: audit.toPush ?? 0,
  quarantined: audit.quarantined ?? 0,
  packageState: "QUEUED-v2",
  judge: (oj.summary || "").slice(0, 300),
} as any;
