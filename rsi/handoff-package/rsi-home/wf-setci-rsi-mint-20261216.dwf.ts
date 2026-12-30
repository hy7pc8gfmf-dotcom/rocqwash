// wf-setci-rsi-mint-20261216.dwf.ts — SETCI-RSI 铸造校验波（pin 实测→登记册签名→doctor 实弹→模板五查→InfraRSI 深读→契约对抗读→PRM 五点链收口）·反馈全席·16 帽
interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface DoctorOut extends SeatOut { nStar?: number; tempLine?: string }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }

const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const GUARD = "D:/ComplexAnalysis/规范术语/温控协议/cpu_guard_v3.ps1";
const COQC = "D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe";
const CTRL = "D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/lib/coq/user-contrib/Stdlib/Reals/ClassicalDedekindReals.vo";
const DOMAIN = "SETCI-RSI-MINT-20261216";

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索（『RSI』『冻结面 pin』『温控探测』『模板校验』）→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER.md 全文＋本席点名件。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：依附 PRM（零自设评判）；fail-loud 禁修数；paths-not-contents；只读面禁写（doctor 席唯二可写 noise.json 与 work/ 探针·bank 席唯 bank/·其余席产出只入 findings/ 与 data/）；NETRED 25s×N（lit 席逐次取件登记含失败项）；温控 v3（一切编译经 " + GUARD + " 包裹 -TempLimit 98 -CoreN 2 -AllowG3·占用帽 97%·G3 禁 taskkill）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记＋fail-loud（〇·五铁律）：net_probe（波前闸）／tree_audit／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；CLI gh/git/curl/node 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段 JSON（typed 回执强制携带 prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("波前探测与防撞闸");
const net0 = await agent("net0-波前闸").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net0（MCP net_probe 波前闸·开局必发）。\n" +
  "任务＝LocalToolSearch select:mcp__rocqwash__net_probe → DeferredToolCall 实弹（目标 github.com 面·限 3 探针）→探活与漂移台账落 " + RSI + "/data/net-probe.json；断连如实登记并给替代形（CLI curl 直读），禁静默。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const g1 = await world.run("python", ["-I", "-c",
  "import os,hashlib\n" +
  "rsi=r'" + RSI + "'\n" +
  "need=[rsi+'/contract.json',rsi+'/errors/registry.json',rsi+'/wf-setci-rsi.dwf.ts',rsi+'/noise.json',rsi+'/CHARTER.md',r'" + CTRL + "']\n" +
  "miss=[p for p in need if not os.path.exists(p)]\n" +
  "tpl=rsi+'/wf-setci-rsi.dwf.ts'\n" +
  "print('missing',miss,'tpl_md5',hashlib.md5(open(tpl,'rb').read()).hexdigest() if os.path.exists(tpl) else 'ABSENT')"]);
if (g1.exitCode !== 0 || g1.stdout.indexOf("missing []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "防撞闸未过（资产面缺失）", detail: (g1.stdout + " " + g1.stderr).slice(0, 300) };
}
log("防撞闸过·" + g1.stdout.trim());

phase("冻结面实测＋登记册签名＋经验卡链");
const [pin1, reg1, bank1] = await Promise.all([
  (async () => { const h = agent("pin1-冻结面实测"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝pin1（冻结面 pin 实测席）。\n" +
    "首动作＝逐字跑：python -I -c \"import json,hashlib;print(hashlib.md5(open(r'D:/ComplexAnalysis/ConstructiveWorld-Set/scripts/gates/gate5_vodep_quarantine.py','rb').read()).hexdigest(),hashlib.md5(open(r'D:/ComplexAnalysis/ConstructiveWorld-Set/.github/workflows/set-ci-core.yml','rb').read()).hexdigest())\"\n" +
    "任务＝①契约 frozen_surface 逐项实测（上 md5 两件＋HEAD rev-parse＋对照件 " + CTRL + "＋舞步载荷 _prot_v3c 两件＋GPG 目录）②契约 pin 与实测不符＝fail-loud 零放行③tree_audit（MCP 面）扫 Set scripts/gates 树④产出 " + RSI + "/data/pins-live.json（逐项 pin/live/verdict）。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("reg1-登记册签名实测"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝reg1（错误登记册签名实测席）。\n" +
    "首动作＝逐字跑：python -I -c \"import json;r=json.load(open(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216/errors/registry.json',encoding='utf-8'));print([c['id'] for c in r['classes']])\"\n" +
    "任务＝①E2-E7 签名逐条对现势执行（E2 扫 set-ci-core.yml gate 步 env 键；E6 双布局并测〔rocq.d/Reals 与 user-contrib/Stdlib/Reals〕；E5 扫 yml timeout-minutes 面；E7 核 push 律文本在案；E3/E4 对模板脚本内联块 ast 解析）②每类登记 fire/not-fire＋与 status 预期对照③产出 " + RSI + "/data/registry-verify.json。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("bank1-经验卡链"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝bank1（登记册病案链卡号席）。\n" +
    "任务＝①exp_list 按『gate5 对照组』『9.1 亡径』『env 注入』『超时帽』『protection 舞步』『non-fast-forward』检索→exp_get 命中卡②registry.json E1-E7 的 exp_card:pending-link 逐条链到命中卡号（无命中卡如实留 pending）③产出 " + RSI + "/bank/registry-card-links.json＋exp_append（batch=" + DOMAIN + "·本波铸造登记）。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
]);
log("冻结面/登记册/卡链：" + [pin1, reg1, bank1].map(x => (x && x.ok) ? "ok" : "RED").join("/"));

phase("doctor 实弹＋模板五查＋InfraRSI 深读＋契约对抗读");
const [doc1, doc2, tmpl1, tmpl2, lit1, lit2, contr1] = await Promise.all([
  (async () => { const h = agent("doc1-温度哨兵与钳位"); return h.ask<DoctorOut>(
    "波=" + DOMAIN + "·本席＝doc1（温度哨兵与 idle 钳位实测席）。\n" +
    "首动作＝逐字跑：python -I -c \"import os,time;p=r'D:/ComplexAnalysis/新算法实践/attn/_THERMAL_LEVEL';print(int(time.time()-os.path.getmtime(p)),open(p,encoding='utf-8',errors='replace').read().strip())\"\n" +
    "任务＝①哨兵鲜度核（>120s＝写手死·按保守 G3 解读·登记）②idle 钳位实测（静置读温 3 次·间隔 20s）③温度线裁决：钳位 ≥97 则温度线取 98 并在 noise.json 登记用户令 97° 偏差（TL98 律·fail-loud）④回写 " + RSI + "/noise.json 的 thermal 段。产出 " + RSI + "/findings/doc1.md。\n" +
    "typed 回执＝{ ok, nStar, tempLine, summary, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("doc2-并发容量探测"); return h.ask<DoctorOut>(
    "波=" + DOMAIN + "·本席＝doc2（安全并发 N* 实测席·有界 ≤8 炮）。\n" +
    "首动作＝逐字跑（建探针件）：python -I -c \"open(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/probe1.v','w').write('Definition probe_t := 1.\\n')\"\n" +
    "任务＝①探针编译两轮：K=2 再 K=4 并发（每炮：" + GUARD + " -Command \"" + COQC + " -noinit -q probe<i>.v\" -TempLimit 98 -CoreN 2 -AllowG3·授权源＝用户令 20261216 RSI 立项·回执逐炮登记墙钟/温度/档位）②档位 ≥2 时 seed-explore 型炮先让路（thermal_client -Polite）③占用 ≤97% 且温度不破线＝该 K 通过→nStar=最大通过 K④回写 noise.json n_star 与 probe_log。产出 " + RSI + "/findings/doc2.md。\n" +
    "typed 回执＝{ ok, nStar, tempLine, summary, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("tmpl1-模板解析五查"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝tmpl1（模板静态校验席）。\n" +
    "首动作＝逐字跑（type-strip 解析）：node --input-type=module -e \"import{readFileSync}from'fs';const s=readFileSync('D:/ComplexAnalysis/attn/_setci-rsi-20261216/wf-setci-rsi.dwf.ts','utf8');new Function('return (async()=>{'+s+'\\n})')();console.log('PARSE-OK')\"\n" +
    "任务＝①解析过＝L1②五查（cw-wf-dispatch §五）：禁词普查全 0（八词面·含 world-run-test 命令字面·正表见 cw-wf-dispatch §五①⑦两条原表）·phase 计数与席名唯一·world.run 命令名全字面量·引号平衡 odd=0·bash 式参数展开混入=0（正表第⑦条 dollar-curly 三变体）③dryrun：成对桩（成功路径＋一失败路径）头尾件法空跑④产出 " + RSI + "/data/template-verify.json（L 级阶梯如实申报：停在 L1 还是 L2）。产出另录 " + RSI + "/findings/tmpl1.md。\n" +
    "typed 回执＝{ ok, summary（含判定行与 L 级）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("tmpl2-模板语义复读"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝tmpl2（模板语义独立复读席·fresh eyes·禁改）。\n" +
    "任务＝只读 " + RSI + "/wf-setci-rsi.dwf.ts 全文＋CHARTER.md＋contract.json：①五步相位是否齐全且与宪章一致②防劫持四不变量是否真的长在控制流里（compiled 断言/pin 断言/S14 超时律/独立读数）③PRM 依附四环是否落位④挑毛病：哪些面会碎（候选文件缺席/doctor nStar 为 0/PRM 服务 down）——每条毛病给 file:line 锚⑤产出 " + RSI + "/findings/tmpl2.md。禁改任何文件。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("lit1-论文深读"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝lit1（InfraRSI 论文深读席）。\n" +
    "任务＝WebFetch https://arxiv.org/abs/2611.11558 与 https://arxiv.org/html/2611.11558v1 全文深读：①五步工作流逐步机制（init 固定契约/doctor 噪声校准/run 全局模型拟合与多样子/report 失败成本/apply 晋升）②防 reward hacking 的精确机制原文③两级 RSI 环（within-run prior update＋cross-cluster distillation）④censored 数据（OOM）利用法⑤NETRED 登记表逐次取件。产出 " + RSI + "/bank/infrarsi-notes.md（每条链论文节号）。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("lit2-仓库深读"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝lit2（InfraRSI 仓库深读席）。\n" +
    "任务＝WebFetch https://github.com/TokenRhythm/InfraRSI（README＋关键代码面·raw 优先·ghproxy 兜底）：①五步的工程实现形（脚本/配置/循环）②防劫持的代码级护栏③经验库 schema④与本仓 RSI 模板（" + RSI + "/wf-setci-rsi.dwf.ts）逐面对表：可吸收的 3-5 条具体改进（带差异面·禁空泛建议）⑤NETRED 登记。产出 " + RSI + "/bank/infrarsi-repo-notes.md。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
  (async () => { const h = agent("contr1-契约对抗读"); return h.ask<SeatOut>(
    "波=" + DOMAIN + "·本席＝contr1（契约对抗审读席·fresh eyes·禁改）。\n" +
    "任务＝只读 contract.json＋CHARTER.md＋errors/registry.json：①挑可钻面（防劫持四反制哪里可绕——如 skip 侧车可否伪造/噪声地板可否被候选污染）②挑遗漏面（哪些错误类该入册未入/哪些可变面该冻结未冻）③挑歧义面（执行席会读出两种做法的条款）——每条给 json 路径锚④产出 " + RSI + "/findings/contract-critique.md。禁改任何文件。\n" +
    "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
  ); })(),
]);
const sevenOk = [doc1, doc2, tmpl1, tmpl2, lit1, lit2, contr1].filter(a => a && a.ok).length;
log("七席并行回传：" + sevenOk + "/7 ok");
if (!tmpl1.ok) {
  return { ok: false, wave: DOMAIN, reason: "模板静态校验未过（fail-loud·模板是本波主交付）", detail: tmpl1.summary.slice(0, 300) };
}

phase("CP①②组包与盲预注册");
const packer = await agent("packcaster-mint").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝packcaster（CP①组包席）。\n" +
  "任务＝①写组包 spec " + RSI + "/data/pack-spec-mint.json（evidence≥8 处逐字-at-line：WAVE-ORDER 首闸锚段＋contract.json 依附 PRM 段＋pins-live.json 判定行＋registry-verify.json 判定行＋template-verify.json 判定行＋noise.json thermal 段＋tmpl2 毛病条＋contract-critique 首条——python 字节定位禁手抄·evidence_md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall（--spec … --out " + RSI + "/data/pack-mint.json）·md5 回填 typed。\n" +
  "typed 回执＝{ ok, summary（含 packMd5/packPath）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast-mint").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝FC-FORECAST 盲预注册席（CP②·pack-only·禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-mint.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（本波主张＝RSI 铸造全绿：pin 实测全对＋登记册签名符合预期＋nStar≥1 有据＋模板 L≥2）→预注册落 " + RSI + "/findings/prereg-mint.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字中文）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("CP④⑤判定收口");
const oj = await agent("oj-mint").ask<SeatOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝" + RSI + "/findings/WAVE-ORDER.md。\n" + ZERO +
  "CP② 盲预注册：读 " + RSI + "/findings/prereg-mint.json（核时戳先于各实测件 mtime）。\n" +
  "机器卷＝" + RSI + "/data/（pins-live／registry-verify／template-verify／net-probe）＋noise.json＋findings/（doc1/doc2/tmpl2/contract-critique/infrarsi-notes）。\n" +
  "任务＝①四实测件逐项核（pin 全对／签名符合预期／nStar≥1 有据／模板五查全绿）②critique 毛病条终审（真问题→GAP-[RSI-MINT]-[n] 入账）③CP④：写 rows " + RSI + "/data/score-rows-mint.json（单行·取盲判·label 机械裁定＝四件全过）→ LocalToolSearch select:mcp__rocqwash__prm_score → DeferredToolCall④CP⑤：prm_route（四信封·MISMATCH/INSUFFICIENT 升格如实）＋轮记录 " + RSI + "/data/ledger-round-mint.json（domain=" + DOMAIN + "/pilot_n=13/verdict 按 score 如实）→ prm_ledger --append → --state 复读自证⑤收口卷 " + RSI + "/findings/_wave-mint.md（判定总表/四实测读数/GAP/诚实边界·含【不适用登记】节）＋波级 exp_append。\n" +
  "typed 回执＝{ ok, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("mint-volume", RSI + "/findings/_wave-mint.md", { title: "SETCI-RSI 铸造校验波判定卷（20261216）", description: "pin/登记册/doctor/模板四实测＋PRM 五点链收口总卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net0, pin1, reg1, bank1, doc1, doc2, tmpl1, tmpl2, lit1, lit2, contr1, packer, fcast, oj];
const agentsOk = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && tmpl1.ok && agentsOk >= 12,
  wave: DOMAIN,
  agentsOk: agentsOk + "/" + all.length,
  nStar: (doc2 && doc2.nStar) || (doc1 && doc1.nStar) || 0,
  tempLine: (doc1 && doc1.tempLine) || "?",
  judge: (oj.summary || "").slice(0, 400),
} as any;
