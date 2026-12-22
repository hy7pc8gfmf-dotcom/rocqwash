// [FITTING] T2-push-canon.dwf.ts — 正典推送通用模板（CANON §一 P1-P8·恰 N 文件·四证盯守·PRM）
// 派发前必换：__RSI_HOME__ / __REPO__ / __DOMAIN__ / __FILES__（推送文件清单·空格分隔）/ __RX__（处方引用号）
const RSI = "__RSI_HOME__";
const REPO = "__REPO__";
const FILES = "__FILES__";
const DOMAIN = "__DOMAIN__";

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
  "③读 " + RSI + "/findings/WAVE-ORDER-__DOMAIN__.md 全文＋CANON.md §一。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（push 席 GPG 除外）；NETRED 单飞·退避 120s；正典律（推送走 CANON §一 P1-P8·NET-HEAL 前置·对齐先行·GPG·舞步六步）；恰 N 断言（其余零字节）；fail-loud 禁修数；语域令（commit 英文·尾注 `Rx: __RX__`）；苹果侧/守护门零触碰；对齐先行三时点。\n" +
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
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
const net = await agent("net-NETHEAL").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net（NET-HEAL 席·推送前置）。\n" +
  "首动作＝逐字跑：git -C \"" + REPO + "\" ls-remote --heads origin main && git -C \"" + REPO + "\" ls-remote --heads origin main\n" +
  "任务＝判活唯一探针＝direct ls-remote 裸 rc 连 2 过（裸 socket 假阴性已备案）→死窗＝等窗如实登记（禁硬闯）→活则复验 api 面双活。产出 " + RSI + "/findings/net.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·双活读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（深窗候窗）", detail: net.summary.slice(0, 300) };
}

phase("P1-P3 对齐＋点名＋GPG 提交");
const stage = await agent("stage-恰N点名").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝stage（恰 N 点名席·对齐先行）。\n" +
  "首动作＝逐字跑：git -C \"" + REPO + "\" fetch origin && git -C \"" + REPO + "\" rev-parse origin/main\n" +
  "任务＝①对齐先行留痕（origin/main 读数）②git add 仅点名文件（" + FILES + "）→staged 数量硬断言③GPG commit（英文·零黑话·尾注 `Rx: __RX__`）④产出 " + RSI + "/findings/stage.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·staged 断言）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!stage.ok) {
  return { ok: false, wave: DOMAIN, reason: "恰 N 点名未成（fail-loud 禁推）", detail: stage.summary.slice(0, 300) };
}

phase("P4-P6 舞步＋双验＋盯炉四证");
const push = await agent("push-舞步六步").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（舞步席·P4-P8·唯此席可写远端）。\n" +
  "任务＝**CANON §一 P4-P8**：保护舞步六步（GET→PUT relax→push origin HEAD:main→PUT restore→GET 复验→留痕·失败先复保护再重试·≤3）→推后双验（origin head==sha＋新炉触发确认）→盯炉四证（gh/api 直读禁自报：COQCHK_ALL_PASS＋gate2 CLEAN＋gate5 SELF-HIT PASS＋gate7 0/0＋baseline pin 同验）→P8 进展申报（VERIFIED not declared）→产出 " + RSI + "/findings/push.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec.json（evidence≥8 逐字-at-line·python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读→预注册落 " + RSI + "/findings/prereg.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定（四证 gh/api 直读）③rows " + RSI + "/data/score-rows.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP 终审。产出 " + RSI + "/findings/_oj.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("wave-volume", RSI + "/findings/_oj.md", { title: "正典推送判定卷", description: "P1-P8＋四证＋PRM 收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, stage, push, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 5,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  fourEvidence: (push.summary.match(/COQCHK_ALL_PASS|GATE7-GREEN/) || ["pending"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;

// =====================================================================
// ## 修订增注（20261222·RSIREV）
// batch=SETCI-RSI-RSIREV-001 · R4-templates 席铸 · 注释级增注（hint annotations）：
// 模板本体结构零改动（可执行体 ZERO/RULES/RECEIPT/phase 序列不动·修订协议§八遵·一致性清单⑥）——
// 派发席铸波时按需将对应条款内插进席 ask。内容源=SHARED-BRIEF-RSIREV-20261222.md §2 L1-L10
// （唯一内容源禁自造）＋§6 D-r 本席规格＋D-x 升级裁决链精义＋system-core/prescriptions.md RX-19/20/21
// （R2-prescriptions 席 20261222 铸·PROVISIONAL）＋EXP-20261221-0089（exp-ledger 追加账）。
//
// 增注一【调闸令形 LoadLimit 92】（L6·RX-20）：
//   多席各自 LoadLimit 判「全局」负载→全机永>阈→全员互等（16 炮闸前冻结实证·w-dep-19）——
//   guard 挂起≠红炉·正形=派发席调闸令（LoadLimit 60→92·TempLimit 硬线不动）＋dep 族 bank 序串行放行；
//   升级席禁自造裁决（单席无权改闸/改帽/改编制·D-x）——席遇 guard 全冷却挂起即升级候裁·禁自行放宽闸值。
//
// 增注二【升级串行单槽裁决形】（L8·D-x 四裁共同形态）：
//   升级→裁决→复活=治理主循环（四升级活体账：16 炮死锁／12 发热 bounce／laur_extract 帽墙／共享链互踩——
//   派发席分钟级裁决·席即复活·波时效依赖派发席在线=如实登记项）。
//   形态=五件套：升级席证据链三件齐（guard/日志＋md5＋零诊断）→派发席裁决即生即效→席复活续走→
//   串行单槽执行→判例入典；本模板各席 ask 铸造时内插此升级通道条款（防静默死锁空转）。
//
// 增注三【哨文件绑 run】（L7）：
//   炉哨 state json 文件名必随 run 派生（furnace-state-v2/v3/p4.json 形）＋波内门控 STATE 常量同步指
//   当前 run 文件——陈迹假门红判例（age 吻合假 failure 而炉实 in_progress·REPAIR43 v1 停点）；
//   本模板盯炉读数（push 席四证／oj 判定）疑义即 API 直判（gh/api 一手读数优先于哨文件陈迹）·
//   禁以陈迹哨文件定谳终态。
// =====================================================================
