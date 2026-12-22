// wf-setci-rsi-promote-001.dwf.ts — PROMOTE-001 fp-skip 激活晋升波（Rx-C·恰一文件·CANON §二）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const NEXTJ = "D:/ComplexAnalysis/ConstructiveWorld-Set/extraction/gate7_extract_baseline.next.json";
const DOMAIN = "SETCI-RSI-PROMOTE-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-PROMOTE-001.md 全文＋CANON.md §二。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（push 席 GPG 除外）；NETRED 单飞·退避 120s；正典律（推送走 CANON §一 P1-P8·NET-HEAL 前置·对齐先行·GPG·舞步六步）；恰一文件断言（其余零字节）；fail-loud 禁修数；语域令（commit 英文·尾注 `Rx: RX-C-fp-skip-activation`）；苹果侧守护（skip_mac 门零触碰）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：net_probe/net_diag／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；git/curl/python 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋账面核验＋NET-HEAL");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,io\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "n=json.load(open(r'" + NEXTJ + "',encoding='utf-8'))\n" +
  "mods=n.get('modules',{})\n" +
  "fp=sum(1 for v in mods.values() if isinstance(v,dict) and v.get('closure_fp'))\n" +
  "print('anchor_bad',bad,'ledger_mods',len(mods),'closure_fp',fp,'gate_ver',n.get('gate_ver'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0 || gate.stdout.indexOf("closure_fp 1599") < 0) {
  return { ok: false, wave: DOMAIN, reason: "防撞闸未过（宪法面漂移或账面不全）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
const net = await agent("net-promote-NETHEAL").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net（NET-HEAL 席·推送前置）。\n" +
  "首动作＝逐字跑：python -I -c \"import socket\ntry:\n s=socket.create_connection(('github.com',443),timeout=8);print('OPEN');s.close()\nexcept Exception as e:print('FAIL',type(e).__name__)\"\n" +
  "任务＝github.com:443 探活→死则按 rocqwash-net-ops 三栈差分重钉（池探活→hosts 追加三行活 IP→双清→复验双活）；深窗全灭＝等窗如实登记波停候窗。产出 " + RSI + "/findings/net-promote.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·双活读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（深窗候窗）", detail: net.summary.slice(0, 300) };
}

phase("恰一文件晋升＋正典推送");
const promote = await agent("promote-恰一文件").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝promote（晋升席·恰一文件·sha256 双读核）。\n" +
  "首动作＝逐字跑：python -I -c \"import hashlib;print(hashlib.sha256(open(r'" + NEXTJ + "','rb').read()).hexdigest())\"\n" +
  "任务＝①sha256 双读核（间隔 3 秒两读一致＝源稳定）②字节同一复制 → `" + SETREPO + "/scripts/gates/gate7_extract_baseline.json`（复制后 sha256 对源断言一致）③恰一文件断言（git -C " + SETREPO + " status --porcelain＝恰此件·其余零）④本地 yaml/json 解析断言（新基线 json 可解析·modules=1599）⑤产出 " + RSI + "/findings/promote.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·断言读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!promote.ok) {
  return { ok: false, wave: DOMAIN, reason: "恰一文件晋升未成（fail-loud 禁推）", detail: promote.summary.slice(0, 300) };
}
const push = await agent("push-promote-正典推送").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（正典推送席·P1-P8·唯此席可写远端）。\n" +
  "输入＝promote 晋升件（本地工作树）＋NET-HEAL 活网凭据。\n" +
  "任务＝**CANON §一 P1-P8**：P1 对齐重 fetch→P2 非编译面（基线数据件·前闸 N/A 登记）→P3 git add 恰 1 文件断言→GPG commit（英文·尾注 `Rx: RX-C-fp-skip-activation`）→P4 舞步六步（留痕·失败先复保护）→P5 缓存回写 N/A→P6 推后双验→P7 盯炉（**新炉排队候烧如实**·闭合判据＝gate7 段 skip 行/门时长坍缩至分钟级＋run success）→P8 进展申报（基线-only·order 行数不变）→产出 " + RSI + "/findings/push-promote.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id·队列位）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const watch = await agent("watch-promote").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch（盯守席·gh api 只读·15 分钟轮·帽 16h 含排队）。\n" +
  "任务＝①盯 push 新炉至终态（排队如实）②闭合判据：gate7 段 skip 实证（skip 行或门时长坍缩至分钟级）＋GATE7-GREEN＋run success③产出 " + RSI + "/findings/watch-promote.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·skip 读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-promote").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-promote.json（evidence≥8 逐字-at-line：账面 1599/1599 行＋sha256 双读行＋恰一文件断言行＋push sha 行＋watch skip 读数行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-promote.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-promote").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-promote.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝fp-skip 激活成立：恰一文件晋升＋新炉 skip 实证）→预注册落 " + RSI + "/findings/prereg-promote.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-promote").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-PROMOTE-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝恰一文件＋sha256 双读＋新炉 skip 实证③rows " + RSI + "/data/score-rows-promote.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[PROMOTE]-[n] 终审⑤**波主提醒**：契约 pin 修正案（gate7_extract_baseline.json 重钉）归波主波后。产出 " + RSI + "/findings/_oj-promote.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("promote-volume", RSI + "/findings/_oj-promote.md", { title: "PROMOTE001 fp-skip 激活晋升判定卷", description: "恰一文件晋升＋正典推送＋新炉 skip 实证·收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, promote, push, watch, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  skipEvidence: (watch.summary.match(/skip|坍缩/g) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;
