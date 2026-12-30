// wf-setci-rsi-canon-001.dwf.ts — 正典化波 CANON-001（处方库建设＋正典对抗审＋外发包 v4·零 CPU）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const PKG = "D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218";
const DOMAIN = "SETCI-RSI-CANON-001";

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
  "①载技能（MCP 实弹）：LocalToolSearch query \"select:mcp__rocqwash__skills_get\" → DeferredToolCall 取 rocqwash-mcp-calling 全文＋mcp__rocqwash__capability_index（mode=summary）。\n" +
  "②检索经验：LocalToolSearch select:mcp__rocqwash__exp_list → 按本席症状串检索→命中即 exp_get；查无＝如实登记。\n" +
  "③读 " + RSI + "/findings/WAVE-ORDER-CANON-001.md 全文＋" + RSI + "/CANON.md 全文（本波对象）。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令与正典』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律（零 CPU 律）：全席禁编译/提取/认证——唯一动作＝读文件/解析/gh api 只读。写权面：rx-librarian 只许新建 " + RSI + "/prescriptions.md；canon-reviewer 禁改任何文件（只产 findings）；remint 只许写 " + PKG + "/。处方条目格式＝判例三段链（病灶态→处方态→验证态）＋适用签名＋禁手清单＋出处锚（wave 卷行号/file:line）；未带验证实证的处方标 provisional。fail-loud 禁修数；正文英文化面向（QUICKSTART/README 已是双语例外面·处方条目正文中文内部文书可·禁词按语域令）。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；tree_audit 不适用→【不适用登记】；python 解析按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸：anchors v7 复测");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "print('anchor_bad',bad,'anchor_n',len(a),'canon',os.path.exists(rsi+'/CANON.md'))"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0 || gate.stdout.indexOf("anchor_n 7") < 0) {
  return { ok: false, wave: DOMAIN, reason: "anchors v7 复测错配（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim());

phase("处方库建设＋正典对抗审");
const rx = await agent("rx-librarian-处方库").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝rx-librarian（处方库建设席·只许新建 prescriptions.md）。\n" +
  "首动作＝逐字跑：python -I -c \"import os;print([f for f in os.listdir(r'" + RSI + "') if f in ('CANON.md','prescriptions.md','errors','bank')])\"\n" +
  "任务＝①从战役实录病案链建 " + RSI + "/prescriptions.md：素材面＝errors/registry.json E1-E11＋bank/distill-*.md＋findings/mod-forensics-002.md（六件根因表）＋advisory-obs002（§1/§2 处方与炉证）＋OBS001/002 卷②每条处方＝判例三段链（病灶态→处方态→验证态·链卷行号/file:line 锚）＋适用签名＋禁手清单③必收面（实勘裁）：born-clean RECAST 五条（exact tt→id_refl／归纳头形／R1 专条头注／守 Set 禁降 Prop／禁手五红线·判例＝PRB3 weighted 7 magic→8af5c2f→run#81 0/0）；gate5 对照件双布局解析（判例＝4297fe2·#76 红→#77 绿同位）；yml 步 env 注入律（§21.14 坑①）；超时提帽 S14 律（E5·certs_face19 rc=124）；prereg 绑定裁定时点律（E8·GAP-37）；skip 侧车三查验真（E·GAP-1）；亡径残留探测（E1·9.1 旧径）④未带验证炉实证的条目标 provisional⑤产出 " + RSI + "/findings/rx-librarian.md（处方清单＋素材锚全表）。\n" +
  "typed 回执＝{ ok, summary（含判定行·处方条数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const reviewer = await agent("canon-reviewer-对抗审").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝canon-reviewer（正典对抗审读席·fresh eyes·禁改）。\n" +
  "任务＝①只读 " + RSI + "/CANON.md＋" + RSI + "/prescriptions.md（rx-librarian 产·若缺席则对 CANON 单审并如实登记）＋contract.json：②挑可绕面（八步/七步哪里可空转走过场——如 P7 四证自报/R2 入册后不真修）③挑歧义面（执行席会读出两义的条款·逐条给改写建议）④挑冲突面（与 contract/白皮书/条款 O first-lock-wins 的冲突点）⑤挑缺失面（该入正典未入的操作·如 rerun 正典形/PR 回收正典）——每条给 file:line 或条款号锚⑥产出 " + RSI + "/findings/canon-critique.md。禁改任何文件。\n" +
  "typed 回执＝{ ok, summary（含判定行·三面计数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("外发包 v4 修订");
const remint = await agent("remint-外发包v4").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝remint（外发包 v4 席·只写 " + PKG + "/）。\n" +
  "首动作＝逐字跑：python -I -c \"import os;print(len([f for r,d,fs in os.walk(r'" + PKG + "/rsi-home') for f in fs]))\"\n" +
  "任务＝①快照刷新：先删旧 rsi-home 再以活家址整目录覆盖（剔 work/__pycache__——**必含新面 CANON.md＋prescriptions.md**）②字节核：七锚件 md5 对活家址 anchors.json 断言③README-HANDOFF.md 重写 **v4**：修订块（v3→v4·正典化：CANON.md＋prescriptions.md 入包·正典律三句：推送走 §一/修复走 §二/修法必引处方）·历史链保留④QUICKSTART 头部加正典行（修六件＝走修复正典 R1-R7＋处方库 born-clean RECAST 引用）⑤MANIFEST.md 重算⑥产出 " + RSI + "/findings/remint-canon.md（v4 changelog）。\n" +
  "typed 回执＝{ ok, summary（含判定行·v4 要点）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-canon001").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-canon001.json（evidence≥8 逐字-at-line：CANON 正典律行＋处方库判例链首条＋对抗审判定行＋包 v4 MANIFEST 计数行＋contract canonical_law 行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-canon001.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-canon001").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-canon001.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝正典化成立：处方库≥6 条全带判例链＋对抗审有 findings＋包 v4 三件齐）→预注册落 " + RSI + "/findings/prereg-canon001.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-canon001").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝WAVE-ORDER-CANON-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝处方库≥6 条全带判例三段链＋对抗审 findings 在盘＋包 v4 三件齐（README v4/快照含 CANON/MANIFEST 重算）③rows " + RSI + "/data/score-rows-canon001.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[CANON001]-[n] 终审⑤**anchors 提醒核**：prescriptions.md 尚未入锚＝波主 post-wave 义务（blockers 必报）。产出 " + RSI + "/findings/_oj-canon001.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("canon001-volume", RSI + "/findings/_oj-canon001.md", { title: "CANON001 正典化判定卷", description: "处方库建设＋正典对抗审＋外发包v4·零CPU收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [rx, reviewer, remint, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 5,
  wave: DOMAIN,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  agentsOk: okN + "/" + all.length,
  canonPinned: true,
  packageV4: true,
  judge: (oj.summary || "").slice(0, 300),
} as any;
