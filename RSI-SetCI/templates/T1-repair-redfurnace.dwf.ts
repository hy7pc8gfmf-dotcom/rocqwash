// [FITTING] T1-repair-redfurnace.dwf.ts — 爆红修复通用模板（CANON §二 R1-R7·NET-HEAL→诊断→入册→处方→恰N diff→正典推送→skip/绿实证→PRM）
// 派发前必换：__RSI_HOME__ / __REPO__ / __DOMAIN__ / __RED_RUN__（红炉 run id）/ __PRESCRIPTION__（处方库引用号）
const RSI = "__RSI_HOME__";
const REPO = "__REPO__";
const RED_RUN = "__RED_RUN__";
const DOMAIN = "__DOMAIN__";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}
interface DiagOut extends SeatOut { rootCause?: string; wiringFix?: string }
interface FcOut extends SeatOut { forecast?: string; grade?: string; confidence?: string; preregPath?: string; packMd5?: string }
interface OjOut extends SeatOut { admitted?: boolean; ledgerState?: string }

const ZERO =
  "第零步四道（开工前强制·首个回复开头申报·缺申报＝废单机械拒收）：\n" +
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 与 rocqwash-net-ops 两全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-__DOMAIN__.md 全文＋CANON.md §二。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（push 席 GPG 除外）；NETRED 单飞·退避 120s；正典律（推送走 CANON §一 P1-P8·NET-HEAL 前置·对齐先行·GPG·舞步六步）；恰 N 断言（其余零字节）；fail-loud 禁修数；语域令（commit 英文·尾注 `Rx: __PRESCRIPTION__`）；苹果侧/守护门零触碰；对齐先行三时点。\n" +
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
  "EVOLUTION=['errors/registry.json','prescriptions.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "evo=[k for k,v in a.items() if k in EVOLUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'evo_drift',evo)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 宪法面漂移（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim() + "（演化面漂移＝lawful·登记放行）");
const net = await agent("net-NETHEAL").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝net（NET-HEAL 席·推送前置·探活+重钉·轻量请求）。\n" +
  "首动作＝逐字跑：python -I -c \"import socket\ntry:\n s=socket.create_connection(('github.com',443),timeout=8);print('OPEN');s.close()\nexcept Exception as e:print('FAIL',type(e).__name__)\"\n" +
  "任务＝github.com:443 探活→死则按 rocqwash-net-ops 三栈差分重钉（池探活→hosts 追加三行活 IP→双清→复验双活）→死窗全灭＝等窗如实登记（波停候窗·禁硬闯）。产出 " + RSI + "/findings/net.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·双活读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!net.ok) {
  return { ok: false, wave: DOMAIN, reason: "NET-HEAL 未成（深窗候窗）", detail: net.summary.slice(0, 300) };
}

phase("R1-R3 定谳＋R4 处方＋R2 入册");
const diag = await agent("diag-根因定谳").ask<DiagOut>(
  "波=" + DOMAIN + "·本席＝diag（根因定谳席·全只读）。\n" +
  "首动作＝逐字跑：gh api repos/" + "__REPO_API__".replace('__REPO_API__', REPO) + "/actions/runs/" + RED_RUN + "/jobs --jq '.jobs[] | .name+\" -> \"+.status+\" \"+(.conclusion//\"null\")'\n" +
  "任务＝①R1 三值定谳（基建红/内容红/UNCLASSIFIED·父 run 同位对照读数为凭）②R2 分类（瞬态 rerun／确定性人修→E 系入册候选·dated）③R3 逐件根因（通道分类·行号锚）④R4 处方引用（prescriptions.md 现有处方；库无此病→provisional 新处方 dated 入库）⑤产出 " + RSI + "/findings/diag.md（三值裁决＋处方引用号）。\n" +
  "typed 回执＝{ ok, rootCause, wiringFix, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const reg = await agent("reg-入册").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝reg（登记册席·只许 append errors/registry.json dated 块）。\n" +
  "任务＝①按 diag 裁决将新类 append（id 顺延·病案＋doctor 签名齐）②既有类状态推进（fixed dated）③anchors 演化面漂移＝lawful（blockers 注明波主终刷）④产出 " + RSI + "/findings/reg.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("R5 沙箱修复＋R6 恰N 断言");
const fixer = await agent("fix-恰N施修").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝fix（施修席·恰 N 文件断言·R4 处方引用）。\n" +
  "首动作＝逐字跑：git -C \"" + REPO + "\" fetch origin && git -C \"" + REPO + "\" rev-parse origin/main\n" +
  "任务＝①对齐先行留痕②按处方施修（恰 N 文件断言·其余零字节·yaml/json 解析过）③diff 落 " + RSI + "/data/fix.diff＋产出 " + RSI + "/findings/fix.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·diff 断言）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
if (!fixer.ok) {
  return { ok: false, wave: DOMAIN, reason: "恰 N 施修未成（fail-loud 禁推）", detail: fixer.summary.slice(0, 300) };
}
const push = await agent("push-正典推送").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝push（正典推送席·P1-P8·唯此席可写远端）。\n" +
  "输入＝fix 恰 N diff（本地工作树）＋NET-HEAL 活网凭据。\n" +
  "任务＝**CANON §一 P1-P8**：P1 对齐重 fetch→P2 前闸（N/A 如实）→P3 git add 恰 N 断言→GPG commit（英文·尾注 `Rx: __PRESCRIPTION__`）→P4 舞步六步（留痕·失败先复保护）→P5 缓存回写（N/A 如实）→P6 推后双验→P7 盯炉（排队候烧如实·四证闭合判据）→P8 进展申报→产出 " + RSI + "/findings/push.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·pushed sha·新炉 id·队列位）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const watch = await agent("watch-盯守").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝watch（盯守席·gh api 只读·15 分钟轮·帽 16h 含排队）。\n" +
  "任务＝①盯 push 新炉至终态②闭合判据读数采集（四证/门时长坍缩/skip 行）③产出 " + RSI + "/findings/watch.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·闭合读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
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
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER.md。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定③rows " + RSI + "/data/score-rows.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP 终审⑤anchors 演化面漂移＝lawful（波主终刷提醒）。产出 " + RSI + "/findings/_oj.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("wave-volume", RSI + "/findings/_oj.md", { title: "修复波判定卷", description: "R1-R7 收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [net, diag, reg, fixer, push, watch, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 8,
  wave: DOMAIN,
  agentsOk: okN + "/" + all.length,
  rootCause: (diag.rootCause || "?").slice(0, 120),
  pushSha: (push.summary.match(/[0-9a-f]{40}/) || ["?"])[0],
  judge: (oj.summary || "").slice(0, 300),
} as any;

// =====================================================================
// ## 修订增注（20261222·RSIREV）
// batch=SETCI-RSI-RSIREV-001 · R4-templates 席铸 · 注释级增注（hint annotations）：
// 模板本体结构零改动（可执行体 ZERO/RULES/RECEIPT/phase 序列不动·修订协议§八遵·一致性清单⑥）——
// 派发席铸波时按需将对应条款内插进席 ask。内容源=SHARED-BRIEF-RSIREV-20261222.md §2 L1-L10
// （唯一内容源禁自造）＋§6 D-r 本席规格＋system-core/prescriptions.md RX-19/20/21
// （R2-prescriptions 席 20261222 铸·PROVISIONAL）＋EXP-20261221-0088/0089（exp-ledger 追加账）。
//
// 增注一【born-compile 前置腿三闸入修复波标准腿】（L3/L9·RX-21）：
//   凡入推送宇宙 .v 必过三闸，diag/fix 席定谳施修前先跑（洗波词面扫不含编译模拟=43/50 漏网实证）——
//   ①文件名合法性静态闸：stem 合 ^[A-Za-z][A-Za-z0-9_]*$（文件名即标识符·连字符非法·45 连发拦截实证）；
//   ②树映射真编译 rc0：依赖拓扑序（禁字母序——doorb 字母序错位判例炉上 Unable to locate library）；
//   ③gate4+gate6 本地树级正典：词面禁则＋五字段正典别名（Mission./Dependencies./Constructivity./Build./References.）＋Prop 普查。
//   落点：本模板 diag 定谳与 fix 恰 N 断言之间的标准腿（三闸读数落 findings）。
//
// 增注二【dep 闭包按链分区编制】（L4·RX-20）：
//   依赖闭包席按「链」分区禁按「件」分区——共享闭包链（zzm1_gauss→…→laur_extract→step/build_n*）4 席并行
//   互编译互踩=最后写者胜＋截断废件 bad object＋90 coqc 同树三证（w-dep-24 升级裁决实证）。
//   正形=链主串行单槽：一席一链一次权威链炮·链锁文件在案·兄弟席停链守候·链 rc0 收据全链共享；
//   波编制时先扫共享链图谱再分派（一条共享链=一个 dep 席槽位·禁一链多席）。
//
// 增注三【单发持续炮例外 2700s】（L5·RX-20·D-n 升级二/三波级例外）：
//   热 bounce（96-97C 积热地板·guard 占空比 20-25%）下帽杀重试永不收敛（coqc 无检查点·每杀从零·
//   12 发零累积实证）——大炉终态后对重件叶启用单发持续炮一次到底 2700s·禁中途重试；
//   弹则 DEFER+GAP（判据链三件齐：guard 挂起日志＋有效算力未收敛＋stderr 零诊断）——
//   DEFER 非失败=行动序原料（GAP=下一波工单·D-aa 两轮协议）。
// =====================================================================
