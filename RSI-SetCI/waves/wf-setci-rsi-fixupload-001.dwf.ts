// wf-setci-rsi-fixupload-001.dwf.ts — FIXUPLOAD-001 修复波（NET-HEAL 重钉→E13 入册→fp-skip 触发面定谳→正典推送→候烧盯守→PRM 收口）
// CANON §二修复波首用·推送权经用户令转入本波（条款 O 持锁确认·WAVE-ORDER-FIXUPLOAD-001）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const GUARD = "D:/ComplexAnalysis/规范术语/温控协议/cpu_guard_v3.ps1";
const GPG = "D:/ComplexAnalysis/GPG";
const DOMAIN = "SETCI-RSI-FIXUPLOAD-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface NetOut extends SeatOut { githubLive?: boolean; receiverLive?: boolean }
interface DiagOut extends SeatOut { rootCause?: string; wiringFix?: string }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 **rocqwash-net-ops（本波必读·网络红路由律）** 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索（『ETIMEDOUT』『artifact 上传』『NET-HEAL 重钉』『gate7 指纹跳过』『results-receiver』）→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-FIXUPLOAD-001.md 全文＋CANON.md §二。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令与正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（唯一例外＝push 席的 GPG 签名与 net 席的探活轻量请求）；**NETRED 单飞·间隔 ≥30s·退避 120s·失败登记≠终点（重试至目标律）**；本波推送唯一权＝push 席（用户令转锁·条款 O 持锁确认·对齐先行三时点·保护舞步六步·GPG）；正典律（推送走 CANON §一·修复走 §二·修法引处方）；fail-loud 禁修数；语域令（commit 英文·零黑话）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：net_probe／net_diag／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；gh/curl/git 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸：anchors v10 复测＋R1 卷在位");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'r1zip',os.path.exists(rsi+'/work/upload-fail-context.txt'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim());

phase("NET-HEAL 重钉（推送前置）＋三源检索");
const net = await agent("net-repair-NETHEAL").ask<NetOut>(
  "波=" + DOMAIN + "·本席＝net-repair（NET-HEAL 席·rocqwash-net-ops 律执行·轻量探活请求为唯一网络面）。\n" +
  "首动作＝逐字跑：python -I -c \"import socket;s=socket.create_connection(('github.com',443),timeout=8);print('OPEN');s.close()\"（预期 FAIL＝钉面死确认）\n" +
  "任务＝①按 rocqwash-net-ops 三栈差分（MinGW curl --resolve 逐候选池探活×System32 curl×IWR）②从池（pool_universe/金核池）探 github.com 活 IP→**重钉 hosts 三行活 IP**（追加不覆盖·net_heal 注记）→双清→复验 github.com:443 与 api.github.com 活③results-receiver.actions.githubusercontent.com 探活（现 OPEN·如实登记·若钉则并钉）④深窗全灭＝等窗＋ghproxy 兜底链如实登记（禁硬闯）⑤产出 " + RSI + "/findings/net-repair.md。\n" +
  "typed 回执＝{ ok, githubLive, receiverLive, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok || !net.githubLive) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（github.com 仍死→推送禁发·深窗候窗如实）", detail: net.summary.slice(0, 300) };
}
const research = await agent("research-三源检索").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝research（三源检索席：经验卡＋技能＋社区）。\n" +
  "任务＝①MCP exp_list/exp_get：『artifact ETIMEDOUT』『upload trust cache』『gate7 指纹跳过』『results-receiver』症状检索②技能：rocqwash-net-ops 全文已载（ZERO 面）·社区：WebSearch『actions/upload-artifact ETIMEDOUT CreateArtifact self-hosted retry』与『upload-artifact many files timeout solution』≥3 问③产出 " + RSI + "/findings/research-fixupload.md（三源对照表：症状/根因/处方/出处·NETRED 登记逐次）。\n" +
  "typed 回执＝{ ok, summary（含判定行·处方要点）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const hardener = await agent("yml-hardener-upload").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝yml-hardener（上传步硬化席·社区解法入脚本·用户令 20261220）。\n" +
  "输入＝research-三源检索.md（社区解法表）＋origin/main 现势 set-ci-core.yml（gh api 只读拉取）。\n" +
  "任务＝①从社区解法表选**本机可执行的最小硬化形**（候选序：a.重试包裹〔run: 面重试环·≤3 次·60s 退避〕b.ARTIFACT 客户端超时/并发 env 注入〔以社区实证为准〕c.单档化〔归档后单文件上传——**须核 macOS 收割端消费者兼容·不兼容即弃**〕）②施于 .github/workflows/set-ci-core.yml 的 step16/18 两上传步·**最小 diff 断言（恰两步·其余零字节）**③patch 落 " + RSI + "/data/yml-hardening-001.patch＋产出 " + RSI + "/findings/yml-hardener.md（社区出处全引·diff 全文）④**本席禁写仓**（patch 交 push 席随正典推送落地）。\n" +
  "typed 回执＝{ ok, summary（含判定行·所选形与理由）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("fp-skip 触发面定谳＋E13 入册");
const diag = await agent("diag-fpskip-触发面").ask<DiagOut>(
  "波=" + DOMAIN + "·本席＝diag（fp-skip 触发面定谳席·全只读）。\n" +
  "首动作＝逐字跑：git -C \"" + SETREPO + "\" log --oneline -5 -- scripts/gates/gate7_extract_run.py\n" +
  "任务＝①版本面：origin/main head（23002fb）之 gate7_extract_run.py 是否含 v4 fingerprint-skip patch（gh api contents 只读·grep 'fingerprint-skip'）——cd47eac/23002fb 两炉跑的是新驱或旧驱②触发面：patch 的 skip 前提（D/rounds 前账？--skip 参数？首run保守全提取？）逐条对两炉日志面（无 skip 行）裁决三嫌疑③处方：接线修正＝yml 传参/rounds 账种子/头前进·最小 diff 形④产出 " + RSI + "/findings/diag-fpskip.md（三嫌疑裁决表＋接线处方）。\n" +
  "typed 回执＝{ ok, rootCause, wiringFix, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const reg = await agent("registry-int-E13").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝registry-int（E13 入册席·只许 append errors/registry.json dated 块）。\n" +
  "任务＝①E13 入册：id=E13·name=artifact-create-endpoint-window·病案＝run 50468934167 attempt1 step16/18 CreateArtifact ETIMEDOUT（同炉 step12 早 2h 同端点成功＝轮换窗实证）·doctor_signature＝{type:endpoint-probe,check:'推送/上传前 CreateArtifact 端点(results-receiver.actions.githubusercontent.com) TCP 探活；失败→NET-HEAL 重钉后再发·禁盲跑'}②anchor 意识：改动后 blockers 注明『波主须刷新 anchors』③产出 " + RSI + "/findings/registry-int-002b.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("正典推送（R6·P1-P8·修复件炉排队候烧）");
const push = await agent("push-fixupload-正典推送").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（正典推送席·P1-P8 全步·唯此席可写远端）。\n" +
  "输入＝NET-HEAL 活网凭据＋diag 处方（若处方为 yml 传参接线→按最小 diff 施于 .github/workflows/set-ci-core.yml·恰一处断言；若处方为头前进/种子账→如实登记『归兄弟下一轮·本波零仓写』）＋**yml-hardener 的上传步硬化补丁（data/yml-hardening-001.patch·随本席正典推送落地·用户令 20261220：社区解法入脚本本体）**。\n" +
  "任务＝**CANON §一 P1-P8 逐步**：P1 fetch 对齐留痕（origin/main 现势 23002fb 核）→P2 非编译面（yml 改动·前闸不适用·如实登记）→P3 git add 点名（staged 数断言）→GPG commit（英文·尾注 `Rx: RX-E13`）→P4 保护舞步六步（GET→PUT relax→push→PUT restore→GET 复验·留痕·失败先复保护）→P5 缓存回写（本波无新 vo·如实登记 N/A）→P6 推后双验（origin head==sha＋新炉触发确认）→P7 盯炉（**新炉排队候烧如实登记·用户令**·至终态）→P8 进展申报（order 行数不变·yml-only diff）→产出 " + RSI + "/findings/push-fixupload.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id 与队列位）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const watch = await agent("watch-fixupload").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch（候烧盯守席·gh api 只读·15 分钟轮·帽 12h＝排队＋烧全程）。\n" +
  "任务＝①盯 push 席新炉（queue→in_progress→terminal·排除 in_progress 前窗）②终态核：step16 Upload vo trust cache **conclusion success**（本红闭合判据）＋step18 success＋run success③gate7 面若 fp-skip 已接线：skip 行实证采集④产出 " + RSI + "/findings/watch-fixupload.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·step16 success 与否）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-fixupload").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-fixupload.json（evidence≥8 逐字-at-line：R1 ETIMEDOUT 行＋step12 成功对照行＋net-repair 重钉行＋diag 裁决表行＋E13 注册行＋watch step16 行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-fixupload.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-fixupload").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-fixupload.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝NET-HEAL 活网＋E13 入册＋fp-skip 定谳＋推送成功＋新炉上传面 success）→预注册落 " + RSI + "/findings/prereg-fixupload.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-fixupload").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-FIXUPLOAD-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝双活复验＋E13 在册＋diag 裁决表＋push sha 实证＋新炉 step16 success（若新炉仍在排队→waiting-verified 如实降格）③rows " + RSI + "/data/score-rows-fixupload.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[FIXUPLOAD]-[n] 终审⑤**anchors 提醒**：registry E13 已动册→blockers 报『波主须刷新 anchors』。产出 " + RSI + "/findings/_oj-fixupload.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("fixupload-volume", RSI + "/findings/_oj-fixupload.md", { title: "FIXUPLOAD001 修复波判定卷", description: "upload ETIMEDOUT 净面修复＋fp-skip 触发面定谳＋正典推送·收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, research, hardener, diag, reg, push, watch, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 9,
  wave: DOMAIN,
  githubLive: net.githubLive === true,
  receiverLive: net.receiverLive === true,
  rootCause: diag.rootCause || "?",
  wiringFix: diag.wiringFix || "?",
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;
