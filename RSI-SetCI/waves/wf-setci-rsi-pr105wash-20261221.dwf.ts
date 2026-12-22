// wf-setci-rsi-pr105wash-20261221.dwf.ts — SETCI-RSI-PR105WASH-001
// PR #105（live-lumen rolling-20261205·182 .v）合格性判定：清洗 Prop+注释清洗
// 20 并发·共享简报 SHARED-BRIEF-REPAIR（KPI 99.01% 复用）·PRM 内嵌·不推送（资格判定波）
const WASH = "D:/SET-CI-推送队列-更强界闭合-20261219/wash-repair";
const BRIEF = WASH + "/SHARED-BRIEF-REPAIR.md";
const DRIVER = WASH + "/pr105_wash_driver.py";
const DOMAIN = "SETCI-RSI-PR105WASH-001";

interface Standards { skillsLoaded?: string[]; cardsRead?: string[]; triageNotes?: string }
interface SeatOut {
  ok: boolean; summary: string; stop?: string; blockers?: string[];
  standards?: Standards;
  report?: { conclusion?: string; findings?: string; verified?: string; notCovered?: string };
}

const ZERO =
  "第零步三道（缺申报=机械拒收）：\n" +
  "①载技能（MCP 面）：LocalToolSearch select:mcp__rocqwash__skills_get → DeferredToolCall 取 rocqwash-mcp-calling 全文；\n" +
  "②检索经验卡：exp_list 按 batch=" + DOMAIN + " 检索，命中即 exp_get，查无=如实登记；\n" +
  "③读共享正典：" + BRIEF + " 全文（§6 KPI md5 of record 8db1e6d41d 含尾换行·S=13768B）＋伤图 " + WASH + "/pr105-wound-map.json＋本席领件清单（ask 内列）。\n" +
  "首回复申报『第零步：已载 <技能>＋已读卡×N＋已读正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes。\n";
const RULES =
  "纪律：纯构造性红线（零公理/零假设/零前提/零跳过/零承认/零 Prop 泄露·提取≠达标须工程价值）·语言五闸（国际/标准/英文化/剔黑话/剔工程话/剔 AI 味）·只动本席领件（工作位=" + WASH + "/pr105-tree/ConstructiveWorld_Live/）·最小补丁（禁整文件重写）·七字段链（GAP-[PR105WASH]-[n]）·fail-loud+【不适用登记】·born-compile rc0 自证（guard@96）·gate4 头注五字段正典+词面禁则（简报 D-d/D-e）·gate6 零 Prop 位（简报 D-f/D-ag 载体句式库）·回执五件套（batch=" + DOMAIN + "）·CLI-face 登记。\n";

phase("P0 锚自证＋机械洗波（born-compile 全图+gate4/gate6 伤图）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib\n" +
  "rsi=r'D:/ComplexAnalysis/attn/_setci-rsi-20261216'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "CONSTITUTION=['contract.json','CHARTER.md','wf-setci-rsi.dwf.ts','candidates/README.md','judge/pack-spec-template.json','CANON.md']\n" +
  "bad=[k for k,v in a.items() if k in CONSTITUTION and hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad)"]);
if (gate.exitCode !== 0 || (gate.stdout || "").indexOf("anchor_bad []") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors 自证红＝停", detail: ((gate.stdout || "") + (gate.stderr || "")).slice(0, 240) };
}
const wash = await world.run("python", ["-I", DRIVER], { timeoutMs: 14400000, output: { tail: 16384 } });
const washOut = (wash.stdout || "").trim();
if (wash.exitCode !== 0 && washOut.indexOf("WASH-DONE") < 0) {
  return { ok: false, wave: DOMAIN, reason: "机械洗波红＝停", detail: washOut.slice(-260) };
}
log("机械洗波：" + washOut.split("\n").filter((l) => l.indexOf("WASH-DONE") >= 0)[0]);

phase("伤图解析与修复席路由（≤20 并发）");
const mapRead = await world.run("python", ["-I", "-c",
  "import json,io\n" +
  "m=json.load(open(r'" + WASH + "/pr105-wound-map.json',encoding='utf-8'))\n" +
  "import re, collections\n" +
  "groups=collections.defaultdict(list)\n" +
  "for n,t in m.get('reds',{}).items():\n" +
  "    if 'scope delimiting key Z' in t or 'reference Z.' in t: groups['import-z'].append(n)\n" +
  "    elif 'Syntax error' in t: groups['syntax'].append(n)\n" +
  "    elif 'Unable to locate library' in t or 'not found in the current' in t: groups['dep'].append(n)\n" +
  "    elif 'Unable to unify' in t or 'Nested Proofs' in t: groups['content'].append(n)\n" +
  "    else: groups['misc'].append(n)\n" +
  "for n in m.get('uncompiled',[]): groups['uncompiled'].append(n)\n" +
  "for n in m.get('gate4_fails',{}): groups['g4lex'].append(n)\n" +
  "for n,c in m.get('gate6_newfile',{}).items():\n" +
  "    if c: groups['propface'].append(n)\n" +
  "print(json.dumps({k:sorted(v) for k,v in groups.items()}, ensure_ascii=False))"], { timeoutMs: 120000 });
let groups: Record<string, string[]> = {};
try {
  groups = JSON.parse((mapRead.stdout || "").trim().split("\n").filter((l) => l.indexOf("{") === 0)[0] || "{}");
} catch (e) { groups = {}; }
log("伤图分组：" + Object.keys(groups).map((k) => k + "=" + groups[k].length).join(" "));

const seats: Array<{ name: string; files: string[]; ask: string }> = [];
const mkGroup = (k: string, files: string[], ask: string, chunk: number) => {
  for (let i = 0; i < files.length; i += chunk) {
    seats.push({ name: k + "-" + (Math.floor(i / chunk) + 1), files: files.slice(i, i + chunk), ask });
  }
};
mkGroup("w-import", groups["import-z"] || [], "任=import 类伤件（简报 D-e 配方）：补/改 import 行→born-compile rc0 自证→gate4/gate6 本地命中复核。", 6);
mkGroup("w-syntax", groups["syntax"] || [], "任=syntax cast 伪迹件（简报 D-n 手术 playbook）：读伤行±2→修转写→语义自述→born-compile 自证。", 3);
mkGroup("w-dep", groups["dep"] || [], "任=dep 类伤件（简报 D-c/D-q/D-y/D-am 闭包协议·预扫 10/10 FOUND）：定位定义件→四检→Require 接线或同批闭包→born-compile 自证。", 3);
mkGroup("w-content", (groups["content"] || []).concat(groups["misc"] || []), "任=content/misc 伤件（回传源核对·简报 D-u 判定梯）：可修即修（born-compile 自证）·不可修=QUALIFY-DEFER+GAP 如实。", 3);
mkGroup("w-g4lex", groups["g4lex"] || [], "任=gate4 词面/头注伤件（简报 D-d/D-e 正典+D-r 全例）：五字段别名补齐（Mission./Dependencies./Constructivity./Build./References.）+词面改写→gate4 单件复核。", 4);
mkGroup("w-propface", groups["propface"] || [], "任=Prop 面件（简报 D-f/D-p Path-A 重铸规程+D-ag 载体句式库）：Prop 位清单→载体替换→ch1=0 断言→born-compile 自证→映射表入回执。", 3);
const toDo = seats.filter((s) => s.files.length > 0);
log("修复席路由： " + toDo.map((s) => s.name + "(" + s.files.length + ")").join(" "));

const done: SeatOut[] = [];
for (let i = 0; i < toDo.length; i += 20) {
  const chunk = toDo.slice(i, i + 20);
  const part = await Promise.all(chunk.map((s) =>
    agent("wash·" + s.name, { system: "清洗修复席：最小补丁·只动领件·born-compile rc0 自证·不可能过闸时 QUALIFY-DEFER 如实上报非硬凑。" }).ask<SeatOut>(
      ZERO + RULES +
      "本席领件=" + JSON.stringify(s.files) + "（工作位=" + WASH + "/pr105-tree/ConstructiveWorld_Live/）。\n" +
      s.ask + "\n回执文件=" + WASH + "/receipt-" + s.name + ".md。\n"
    )));
  done.push(...part);
  log("席群批次 " + (Math.floor(i / 20) + 1) + "：ok=" + part.filter((r) => r && r.ok).length + "/" + part.length);
}

phase("P3 闭合复扫（driver 再跑·md5 变更门自动复编）");
const wash2 = await world.run("python", ["-I", DRIVER], { timeoutMs: 14400000, output: { tail: 16384 } });
log("闭合复扫：" + (wash2.stdout || "").trim().split("\n").filter((l) => l.indexOf("WASH-DONE") >= 0)[0]);

phase("PRM 三席");
const pack1 = await agent("PRM 组包 pack1", { system: "PRM 组包席：跨类抽样。" }).ask<SeatOut>(
  ZERO + RULES + "任=读 " + WASH + "/receipt-w-*.md 全部回执；抽 ≤6 件跨类 claims；写 " + WASH + "/pack105.md；尝试 MCP prm_pack（不合=【不适用登记】）。回执五件套（batch=" + DOMAIN + "）。\n");
const fcast1 = await agent("盲预注册 fcast1", { system: "盲预注册席：只读 pack。" }).ask<SeatOut>(
  ZERO + RULES + "任=只读 pack105.md；写 " + WASH + "/fcast105.md（预测+理由）；md5 自钉；先于 oj1。回执五件套。\n");
const oj1 = await agent("盲判 oj1", { system: "盲判席：独立复核。" }).ask<SeatOut>(
  ZERO + RULES + "任=读 pack+fcast；逐 claim 独立复核（born/g4/g6 收据+抽读件面）→判定行写 " + WASH + "/oj105.md；先自判后对照。回执五件套。\n");

phase("资格判定报告（PR #105 全 182 件·合格/修复后合格/不合格）");
const canon = await agent("canonize 资格判定", { system: "正典化收口席：只并卷不改各席判定。" }).ask<SeatOut>(
  ZERO + RULES + "任=①读 pr105-wound-map.json（复扫版）+全部回执+born-results→逐件判定：合格（零伤）/修复后合格（本波修复+复扫绿）/不合格-DEFER（残伤如实+GAP-[PR105WASH]-[n]）→铸 " + WASH + "/pr105-verdict.md（182 行全账+三色统计）②gap_cluster 聚合 ③尝试 MCP prm_score→prm_route→prm_ledger（domain=" + DOMAIN + "·不合=【不适用登记】）④exp_append 收官行。禁触主树。\n");
const finalCheck = await world.run("python", ["-I", "-c",
  "import os,shutil;W=r'" + WASH + "';names=[W+'/pr105-verdict.md',W+'/pr105-wound-map.json'];ok=[os.path.exists(p) for p in names];print('FACES',ok);[shutil.copy(p,os.path.basename(p)) for p,e in zip(names,ok) if e];print('COPIED',os.getcwd())"]);
if (finalCheck.exitCode === 0 && (finalCheck.stdout || "").indexOf("True, True") >= 0) {
  await artifact.file("pr105-verdict", "pr105-verdict.md", { title: "PR #105 资格判定总账（182 件三色）", primary: true });
}

return {
  conclusion: "PR105WASH 完成（PR #105·182 .v 合格性判定+清洗 Prop+注释清洗）：三色判定以 pr105-verdict.md 为正本（合格/修复后合格/不合格-DEFER）·闭合复扫读数=" + (wash2.stdout || "").trim().split("\n").filter((l) => l.indexOf("WASH-DONE") >= 0)[0] + "·不推送（落岸另令）。",
  verified: ["P0 锚自证", "机械洗波 born-compile 全图+gate4/gate6 伤图", "伤图驱动修复席群（≤20 并发）", "闭合复扫", "PRM 三席", "资格判定三色全账"],
  notCovered: ["落岸推送（另令·若需重开 PR/新批按判定账执行）", "REPAIR43 波（并行独立在飞）"],
};
