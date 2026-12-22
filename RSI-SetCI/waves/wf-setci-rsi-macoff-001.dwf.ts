// wf-setci-rsi-macoff-001.dwf.ts — MACOFF-001 苹果侧激活回归修复波（NET-HEAL→恰一行门形修复→正典推送→skipped 面验收→PRM）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const DOMAIN = "SETCI-RSI-MACOFF-001";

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
  "③读 " + RSI + "/findings/WAVE-ORDER-MACOFF-001.md 全文＋CANON.md §二。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（push 席 GPG 签名除外）；NETRED 单飞·间隔 ≥30s·退避 120s；正典律（推送走 CANON §一 P1-P8·NET-HEAL 前置·对齐先行三时点·GPG·舞步六步）；恰一行 diff 断言（R4 处方引用＝commit 尾注 `Rx: E14-mac-gate-opt-in`）；fail-loud 禁修数；语域令（commit 英文零黑话）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：net_probe/net_diag／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；git/curl 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋NET-HEAL（推送前置）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,io\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "EVOLUTION=['errors/registry.json','prescriptions.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "evo=[k for k,v in a.items() if k in EVOLUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'evo_drift',evo)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim() + "（演化面漂移＝lawful·登记放行）");
const net = await agent("net-macoff-NETHEAL").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net（NET-HEAL 席·推送前置·探活+重钉·轻量请求）。\n" +
  "首动作＝逐字跑：python -I -c \"import socket\ntry:\n s=socket.create_connection(('github.com',443),timeout=8);print('OPEN');s.close()\nexcept Exception as e:print('FAIL',type(e).__name__)\"\n" +
  "任务＝①github.com:443 探活（FAIL 实锤已知）→rocqwash-net-ops 三栈差分→池探活→重钉 hosts 三行活 IP（追加不覆盖）→双清→复验 github.com:443＋api.github.com 双活②死窗全灭＝等窗如实登记（禁硬闯·波停候窗）③产出 " + RSI + "/findings/net-macoff.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·双活读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（深窗·推送禁发·候窗）", detail: net.summary.slice(0, 300) };
}

phase("恰一行门形修复＋正典推送");
const patcher = await agent("patch-macoff-一行门形").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝patch（门形修复席·恰一行 diff）。\n" +
  "首动作＝逐字跑：git -C \"" + SETREPO + "\" fetch origin && git -C \"" + SETREPO + "\" rev-parse origin/main\n" +
  "任务＝①对齐先行：fetch→origin/main 留痕（现势应以 62d29f8 或更新）②施恰一行 diff：`set-ci-core.yml` coq-build-macos 之 `if: ${{ inputs.skip_mac != true }}` → `if: ${{ inputs.macos_only == true }}`（**恰一行·其余零字节**·diff 断言）③本地 yaml 解析断言（python yaml safe_load 或行级结构核）④patch/diff 落 " + RSI + "/data/macoff-001.diff＋产出 " + RSI + "/findings/patch-macoff.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·diff 行数断言）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!patcher.ok) {
  return { ok: false, wave: DOMAIN, reason: "恰一行门形修复未成（fail-loud 禁推）", detail: patcher.summary.slice(0, 300) };
}
const push = await agent("push-macoff-正典推送").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（正典推送席·P1-P8·唯此席可写远端）。\n" +
  "输入＝patch-macoff 一行 diff（已在本地工作树）＋NET-HEAL 活网凭据。\n" +
  "任务＝**CANON §一 P1-P8**：P1 对齐（重 fetch·origin/main 读数）→P2 非编译面（yml 门形·前闸 N/A 登记）→P3 git add 点名（恰 1 文件断言）→GPG commit（英文·尾注 `Rx: E14-mac-gate-opt-in`）→P4 舞步六步（留痕·失败先复保护）→P5 缓存回写 N/A 登记→P6 推后双验（origin head==sha＋新炉触发）→P7 盯炉（**新炉排队候烧如实**·mac 面 skipped＝闭合判据·windows 面 success＝照常）→P8 进展申报（yml-only）→产出 " + RSI + "/findings/push-macoff.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id·mac 面结论）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const watch = await agent("watch-macoff").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch（盯守席·gh api 只读·15 分钟轮·帽 12h 含排队）。\n" +
  "任务＝①盯 push 新炉至终态（排队如实登记）②闭合判据：**mac 面（macOS observation）conclusion＝skipped**＋windows 面 success＋全 run success③产出 " + RSI + "/findings/watch-macoff.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·mac 面结论）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-macoff").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-macoff.json（evidence≥8 逐字-at-line：62d29f8 门形行＋mac pending 面行＋恰一行 diff＋net 双活行＋push sha 行＋watch skipped 面行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-macoff.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-macoff").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-macoff.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝mac 门回归修复成立：恰一行＋新炉 mac 面 skipped＋windows success）→预注册落 " + RSI + "/findings/prereg-macoff.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-macoff").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-MACOFF-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝恰一行 diff 断言＋watch mac 面 skipped＋windows success③rows " + RSI + "/data/score-rows-macoff.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[MACOFF]-[n] 终审⑤**anchors 提醒**：本波零动册·无刷锚义务（E14 入册归波主波后）。产出 " + RSI + "/findings/_oj-macoff.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("macoff-volume", RSI + "/findings/_oj-macoff.md", { title: "MACOFF001 苹果侧门形回归修复判定卷", description: "恰一行门形修复（opt-in 形）＋skipped 面验收·PRM 收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, patcher, push, watch, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  macFaceVerdict: (watch.summary.match(/skipped|success|failure|pending/) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;
