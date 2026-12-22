// wf-setci-rsi-seedx-001.dwf.ts — SEEDX-001 提取面种子步结构修正波（恰两处 insert-only·断每炉首轮循环·CANON §二）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const SETREPO = "D:/ComplexAnalysis/ConstructiveWorld-Set";
const DOMAIN = "SETCI-RSI-SEEDX-001";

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
  "③读 " + RSI + "/findings/WAVE-ORDER-SEEDX-001.md 全文＋CANON.md §二。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（push 席 GPG 除外）；NETRED 单飞·退避 120s；正典律（推送走 CANON §一 P1-P8·NET-HEAL 前置）；恰两文件三 hunks 断言（step7 种子块＋step15 回灌块＋.gitignore 查补）；fail-loud 禁修数；语域令（commit 英文·尾注 `Rx: RX-13`）；苹果侧守护（skip_mac 门零触碰）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：net_probe/net_diag／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；git/curl/python 按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋NET-HEAL（推送前置）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'exface',__import__('os').path.exists(r'D:/ComplexAnalysis/ConstructiveWorld-Set/extraction/rounds'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
const net = await agent("net-seedx-NETHEAL").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net（NET-HEAL 席·推送前置）。\n" +
  "首动作＝逐字跑：python -I -c \"import socket\ntry:\n s=socket.create_connection(('github.com',443),timeout=8);print('OPEN');s.close()\nexcept Exception as e:print('FAIL',type(e).__name__)\"\n" +
  "任务＝github.com:443 探活→死则按 rocqwash-net-ops 三栈差分重钉（池探活→hosts 追加三行活 IP→双清→复验双活）→活则如实登记零动作；深窗全灭＝等窗如实登记波停候窗。产出 " + RSI + "/findings/net-seedx.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·双活读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（深窗候窗）", detail: net.summary.slice(0, 300) };
}

phase("恰两处 patch＋正典推送");
const patcher = await agent("patch-seedx-种子步").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝patch（提取面种子步修复席·恰两文件三 hunks）。\n" +
  "首动作＝逐字跑：git -C \"" + SETREPO + "\" fetch origin && git -C \"" + SETREPO + "\" rev-parse origin/main\n" +
  "任务＝①对齐先行留痕②patch A＝`set-ci-core.yml` step7（Seed）run 块末尾追加提取面种子块（目录存在才播：真缓存 face `extraction/` → 沙箱 `extraction/`·cp -rf·echo EXTRACTION-SEED 行）③patch B＝step15（vo manifest）run 块末尾追加回灌块（沙箱 `extraction/` → 真缓存 face·echo EXTRACTION-PERSIST 行）④.gitignore 查 `extraction/`（缺则补一行·第三 hunk）⑤断言：恰 2 文件（.gitignore 缺时 3）·hunks≤3·其余零字节·yaml 解析过⑥diff 落 " + RSI + "/data/seedx-001.diff＋产出 " + RSI + "/findings/patch-seedx.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·diff 断言）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!patcher.ok) {
  return { ok: false, wave: DOMAIN, reason: "恰两处 patch 未成（fail-loud 禁推）", detail: patcher.summary.slice(0, 300) };
}
const push = await agent("push-seedx-正典推送").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（正典推送席·P1-P8·唯此席可写远端）。\n" +
  "输入＝patch-seedx 落树 diff＋NET-HEAL 活网凭据。\n" +
  "任务＝**CANON §一 P1-P8**：P1 对齐重 fetch→P2 非编译面（yml+gitignore·前闸 N/A 登记）→P3 git add 恰 2-3 文件断言→GPG commit（英文·尾注 `Rx: RX-13`）→P4 舞步六步（留痕·失败先复保护）→P5 缓存回写 N/A→P6 推后双验→P7 盯炉（**排队候烧如实**·闭合判据＝新炉 log 出现 EXTRACTION-SEED 行＋gate7 skip 行/门时长坍缩）→P8 进展申报（yml+gitignore-only·order 行数不变）→产出 " + RSI + "/findings/push-seedx.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id·队列位）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const watch = await agent("watch-seedx").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch（盯守席·gh api 只读·15 分钟轮·帽 16h 含排队）。\n" +
  "任务＝①盯 push 新炉至终态（排队如实）②闭合判据：新炉 job log 出现 `EXTRACTION-SEED` 行＋gate7 段 skip 实证（skip 行或门时长较前炉 1599 件 3 小时显著坍缩）＋run success③产出 " + RSI + "/findings/watch-seedx.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·闭合判据读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-seedx").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-seedx.json（evidence≥8 逐字-at-line：R1 根因行＋RX-13 处方行＋恰两处 diff 断言行＋net 双活行＋push sha 行＋watch EXTRACTION-SEED/skip 行＋迁移面 3121 行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-seedx.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-seedx").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-seedx.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝提取面种子步结构修正成立：恰两处 patch＋推送成功＋新炉种子行/skip 实证）→预注册落 " + RSI + "/findings/prereg-seedx.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-seedx").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-SEEDX-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝恰两处 diff＋推送实证＋新炉 EXTRACTION-SEED/skip 实证③rows " + RSI + "/data/score-rows-seedx.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[SEEDX]-[n] 终审⑤E14 入册提醒（opt-out 门形族归波主波后 dated）。产出 " + RSI + "/findings/_oj-seedx.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("seedx-volume", RSI + "/findings/_oj-seedx.md", { title: "SEEDX001 提取面种子步修正判定卷", description: "提取面种子/回灌结构修正＋正典推送＋skip 触发实证·收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, patcher, push, watch, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 6,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  skipEvidence: (watch.summary.match(/EXTRACTION-SEED|skip/g) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;
