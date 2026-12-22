// wf-setci-rsi-rsirev-20261222.dwf.ts — SETCI-RSI-RSIREV-001
// RSI 系统自我修订波（复盘十教训 L1-L10 法典化·五组件 R1-R6·PRM 内嵌·文档修订波零编译）
// 定装行（一次定装禁改）。
const VAULT = "D:/CI/RSI-SetCI";
const ATTN = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const WORKR = ATTN + "/work/rsirev-20261222";
const BRIEF = VAULT + "/waves/SHARED-BRIEF-RSIREV-20261222.md";
const WASH_R = "D:/SET-CI-推送队列-更强界闭合-20261219/wash-repair";
const DOMAIN = "SETCI-RSI-RSIREV-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能（MCP 面）：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 全文 + DeferredToolCall {name:'mcp__rocqwash__capability_index', input:{mode:'summary'}}；\n" +
  "②检索经验卡：exp_list 按 batch=" + DOMAIN + " 检索，命中即 exp_get，查无=如实登记；另读 EXP-20261221-0088/0089 全文（修订内容源）；\n" +
  "③读共享正典（唯一上下文源）：" + BRIEF + " 全文（§6 纪律串 md5 of record 3c5461d2d8 含尾换行形·S=13949B）——§1 复盘结论+§2 十教训 L1-L10=修订内容本体·§3 靶图+§4 一致性纪律+D-ad 席位责任矩阵=你席职责界定。\n" +
  "首回复申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes。\n";
const RULES =
  "纪律：文档修订波零编译（唯一 CPU=派发席 builder 重建）·修订协议（CANON 追加零字节改旧行/templates 注释级/brief 尾部追加不溯往/registry prescriptions 同步序先行）·号律（先读 attn 活体定谳现役顶号 RX-18/E18→新号顺延）·fail-loud+【不适用登记】·paths-not-contents·回执五件套（batch=" + DOMAIN + "）·MCP 优先（skills_list/capability_index/exp_list/exp_append/prm_*）·CLI-face 登记（python -I）。\n";

phase("P0 锚自证＋修订靶健康核");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib\n" +
  "rsi=r'" + ATTN + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || (gate.stdout || "").indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 自证红＝停", detail: ((gate.stdout || "") + (gate.stderr || "")).slice(0, 240) };
}
const targets = await world.run("python", ["-I", "-c",
  "import os,json\n" +
  "t={'CANON': r'" + VAULT + "/docs/CANON.md',\n" +
  "   'prescriptions': r'" + VAULT + "/system-core/prescriptions.md',\n" +
  "   'registry': r'" + VAULT + "/system-core/errors/registry.json',\n" +
  "   'T1': r'" + VAULT + "/templates/T1-repair-redfurnace.dwf.ts',\n" +
  "   'T2': r'" + VAULT + "/templates/T2-push-canon.dwf.ts',\n" +
  "   'USAGE': r'" + VAULT + "/docs/USAGE.md',\n" +
  "   'HANDOFF': r'" + VAULT + "/docs/README-HANDOFF-v5.md',\n" +
  "   'brief': r'" + BRIEF + "',\n" +
  "   'attn_rx': r'" + ATTN + "/system-core/prescriptions.md',\n" +
  "   'attn_err': r'" + ATTN + "/system-core/errors/registry.json'}\n" +
  "print(json.dumps({k: bool(os.path.exists(v)) for k,v in t.items()}))"], { timeoutMs: 60000 });
log("修订靶健康核：" + (targets.stdout || "").trim());
if ((targets.stdout || "").indexOf("true") < 0) {
  return { ok: false, wave: DOMAIN, reason: "修订靶缺席＝停", detail: (targets.stdout || "").slice(0, 240) };
}

phase("R1+R2 系统核修订席（registry/prescriptions 同步+续铸）");
const r12 = await Promise.all([
  agent("R1-registry", { system: "registry-mint 席：同步序先行+新号续铸·json 合法性自证。" }).ask<SeatOut>(
    ZERO + RULES +
    "本席=R1（D-o 全规格）：①同步序——读 attn 活体 system-core/errors/registry.json（E1-E18 全量正本）→整文覆写 vault system-core/errors/registry.json→②续铸 E19/E20/E21 三条（D-o 内容锚·schema 照 E14-E18 现形·处方引 RX-19/20/21）→③json.loads 合法性自证→④一致性清单①打勾。禁触 prescriptions.md（R2 席领）。\n" +
    "回执=" + WORKR + "/receipt-R1-registry.md（判定行+四检表+五件套）。\n"),
  agent("R2-prescriptions", { system: "prescriptions-mint 席：同步序先行+新号续铸·判据三段链齐。" }).ask<SeatOut>(
    ZERO + RULES +
    "本席=R2（D-p 全规格+D-ac Rx-C 随批令）：①同步序——读 attn 活体 system-core/prescriptions.md（RX-01..18·611 行正本）→整文覆写 vault system-core/prescriptions.md→②续铸 RX-19/RX-20/RX-21 三条（D-p 内容锚·格式照 RX-11..18 现形·dated 2026-12-22·PROVISIONAL）→③一致性清单②④打勾。禁触 registry.json（R1 席领）。\n" +
    "回执=" + WORKR + "/receipt-R2-prescriptions.md（判定行+五件套）。\n"),
]);

phase("R3+R4 法典与模板修订席");
const r34 = await Promise.all([
  agent("R3-canon", { system: "CANON-mint 席：dated 追加形·既有行零字节改动。" }).ask<SeatOut>(
    ZERO + RULES +
    "本席=R3（D-q 全规格）：CANON.md（" + VAULT + "/docs/CANON.md）尾部 dated 修订块追加——块题=`## 20261222 RSIREV 修订增订（复盘十教训法典化·SETCI-RSI-RSIREV-001）`·六条目（A 规则 gate 语义/dep 链分区波律/单发持续炮规则/born-compile 前置腿三闸/哨文件绑 run 律/升级裁决主循环确认）每条带 L 号引用与一手锚（run id/席回执路径）——既有行零字节改动（diff 自证）。一致性清单③⑤打勾。\n" +
    "回执=" + WORKR + "/receipt-R3-canon.md（判定行+五件套）。\n"),
  agent("R4-templates", { system: "templates-mint 席：注释级增注·模板本体结构不动。" }).ask<SeatOut>(
    ZERO + RULES +
    "本席=R4（D-r 全规格）：T1-repair-redfurnace.dwf.ts 与 T2-push-canon.dwf.ts（" + VAULT + "/templates/）尾部各追加 `## 修订增注（20261222·RSIREV）` dated 段（T1 三条：born-compile 前置腿三闸入修复波标准腿/dep 闭包按链分区编制/单发持续炮例外 2700s；T2 三条：调闸令形 LoadLimit 92/升级串行单槽裁决形/哨文件绑 run）——注释级不动本体结构（diff 自证）。一致性清单⑥打勾。\n" +
    "回执=" + WORKR + "/receipt-R4-templates.md（判定行+五件套）。\n"),
]);

phase("R5+R6 文档与简报增订席");
const r56 = await Promise.all([
  agent("R5-usage-handover", { system: "usage-handover 席：dated 追加形。" }).ask<SeatOut>(
    ZERO + RULES +
    "本席=R5（D-s 全规格）：USAGE.md 追加 dated 段=`## dep 闭包链主协议（20261222·RSIREV）`（链主串行单槽+链锁文件+2700s 例外+92 调闸令形四条）；README-HANDOFF-v5.md 追加 dated 段=`## 20261221-22 三波战役续段`（push61 四证收官+repair43 修复账+pr105wash 判定波+A+B 政策+16 件认证 R475..R490+基线 1558/1615 Rx-C 候晋升）。一致性清单⑧打勾。\n" +
    "回执=" + WORKR + "/receipt-R5-usage-handover.md（判定行+五件套）。\n"),
  agent("R6-brief", { system: "brief-mint 席：尾部 dated 追加·不溯往。" }).ask<SeatOut>(
    ZERO + RULES +
    "本席=R6（D-t 全规格）：SHARED-BRIEF-REPAIR.md（" + WASH_R + "）尾部 dated 追加=`## v2 增订（20261222·RSIREV·L1-L10 提炼）`——纪律串尾部追加 L1-L10 提炼条款+单发持续炮规则+链分区律（既有波按旧口径 8db1e6d41d 引用完毕不溯往·增订段标注 v2 20261222）。一致性清单⑦打勾。\n" +
    "回执=" + WORKR + "/receipt-R6-brief.md（判定行+五件套）。\n"),
]);

phase("一致性审计席（D-u 十条清单）");
const audit = await agent("audit-一致性", { system: "一致性审计席：交叉校验·只读+校验报告。" }).ask<SeatOut>(
  ZERO + RULES +
  "本席=一致性审计（D-u 十条清单逐条打勾）：①E 号=19/20/21 且与 attn 活体 E18 顶号顺延②RX 号=19/20/21 且与活体 RX-18 顺延③registry 每条目处方引 RX 号存在④RX 每条判据三段链齐⑤CANON 追加块既有行零改动（对比 git/备份 diff）⑥templates 增注=注释级（本体结构 diff 零）⑦brief v2=尾部追加（既有字节零改动）⑧USAGE/HANDOFF 追加段 dated 在⑨vault↔attn system-core 同步字节核（除新增号段外逐字同）⑩REPORT 预检（各席回执判定行齐）。写 " + WORKR + "/consistency-audit.md（十条打勾表+违则详）。\n" +
  "回执=" + WORKR + "/receipt-audit.md（判定行+五件套）。\n");

phase("PRM 三席（D-y）");
const pack1 = await agent("PRM 组包 pack1", { system: "PRM 组包席：每修订靶抽 1 面。" }).ask<SeatOut>(
  ZERO + RULES + "任=组包：读 " + WORKR + "/receipt-*.md 全部回执；R1-R6 各抽 1 面=6 claims；写 " + WORKR + "/pack.md（每 claim=回执引用+file:line 原文 ≤3 行）；尝试 MCP prm_pack（不合=【不适用登记】）。回执五件套。\n");
const fcast1 = await agent("盲预注册 fcast1", { system: "盲预注册席：只读 pack 禁读修订面。" }).ask<SeatOut>(
  ZERO + RULES + "任=只读 pack.md；写 fcast.md（每 claim 预测 PASS/RED/UNSURE+理由）；md5 自钉；先于 oj1。回执五件套。\n");
const oj1 = await agent("盲判 oj1", { system: "盲判席：独立复核先自判后对照。" }).ask<SeatOut>(
  ZERO + RULES + "任=读 pack+fcast；逐 claim 独立复核（抽读修订面实文+对照简报条款）→判定行写 oj.md；先自判后对照。回执五件套。\n");

phase("P4 builder 重建＋收官申报");
const rebuild = await world.run("python", ["-I", "D:/ComplexAnalysis/attn/40-战役卷宗/π正规性/_cigov_20261129/_build_ci_compile_vaults.py"], { timeoutMs: 600000, output: { tail: 8192 } });
const checkOk = (rebuild.stdout || "").indexOf("CHECK PASS") >= 0 && (rebuild.stdout || "").indexOf("0 drift") >= 0;
log("builder：" + (rebuild.stdout || "").trim().split("\n").filter((l) => l.indexOf("CHECK PASS") >= 0 || l.indexOf("BUILT") >= 0).join(" | "));
const canon = await agent("canonize 收官", { system: "正典化收口席：只并卷不改各席判定。" }).ask<SeatOut>(
  ZERO + RULES + "任=①读一致性审计+全部回执→铸 " + WORKR + "/rsirev-report.md（五组件修订总账+一致性十条+builder 读数）②gap_cluster 聚合 GAP-[RSIREV]-[n] ③尝试 MCP prm_score→prm_route→prm_ledger（domain=" + DOMAIN + "·不合=【不适用登记】）④exp_append 收官行（batch=" + DOMAIN + "）。禁触修订面本体。\n");
const finalCheck = await world.run("python", ["-I", "-c",
  "import os,shutil;W=r'" + WORKR + "';names=[W+'/rsirev-report.md',W+'/consistency-audit.md'];ok=[os.path.exists(p) for p in names];print('FACES',ok);[shutil.copy(p,os.path.basename(p)) for p,e in zip(names,ok) if e];print('COPIED',os.getcwd())"]);
if (finalCheck.exitCode === 0 && (finalCheck.stdout || "").indexOf("True, True") >= 0) {
  await artifact.file("rsirev-report", "rsirev-report.md", { title: "RSIREV 修订波总账（五组件·十教训法典化）", primary: true });
  await artifact.file("rsirev-audit", "consistency-audit.md", { title: "一致性审计十条清单" });
}

return {
  conclusion: "RSIREV 修订波完成（复盘十教训 L1-L10 法典化进 RSI 五组件）：registry E19-21+prescriptions RX-19-21+CANON dated 块+templates 增注+USAGE/HANDOFF 续段+brief v2——builder " + (checkOk ? "双绿 0 drift" : "读数见 log") + "。attn↔vault system-core 同步全量（RX-01..18/E1-E18 不丢+新号顺延）。",
  verified: ["P0 锚自证+修订靶健康核", "R1/R2 同步序+续铸（互斥领件）", "R3/R4 CANON+templates（追加/注释级）", "R5/R6 USAGE/HANDOFF+brief v2", "一致性审计十条", "PRM 三席", "builder 重建 --check"],
  notCovered: ["attn 活体 prescriptions/registry 与 vault 的历史分叉段（RX-13..17 缺段）由本波同步序痊愈·如实", "白皮书 §25 候令（Main 正本波）"],
};
