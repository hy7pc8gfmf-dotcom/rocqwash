// wf-setci-rsi-docrev-001.dwf.ts — DOCREV-001 两库逆向修订波（备份→四修订席→镜像同步→五闸验证→PRM·16并发）
const RSI = "D:/ComplexAnalysis/attn/_setci-rsi-20261216";
const DELTA = RSI + "/findings/docrev-delta-source.md";
const CI = "D:/CI";
const SKILLS = "C:/Users/Live/.zcode/skills";
const BAK = RSI + "/work/docrev-bak";
const DOMAIN = "SETCI-RSI-DOCREV-001";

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
  "③读 " + RSI + "/findings/WAVE-ORDER-DOCREV-001.md 全文＋共享正典 " + DELTA + " 全文（**本波唯一上下文源·修订席零他源注入**）。\n" +
  "④首回复开头申报『第零步：已载 <技能>＋已读卡×N＋已读波令与增量源』，typed standards 填 skillsLoaded/cardsRead/triageNotes——缺失＝机械拒收。\n";
const RULES =
  "纪律：零 CPU 律（纯文本修订）；**修订三律＝①备份先行（本波已在 docrev-bak 镜像·修订席零再备份）②恰靶最小 diff（只动增量源点名的节/面·其余零字节·逐处 dated 锚＋实证引用）③随文件既有语域（活技能 EN·CI_Set/cards 中文内部·产出面语言五闸）**；同步律（白皮书快照禁就地改·附录卡形）；fail-loud 禁修数。\n" +
  "MCP 实弹必走 MCP 面＋不适用登记：ai_flavor_detect／norm_lint／exp_append（batch=" + DOMAIN + "）／prm_pack／prm_score／prm_route／prm_ledger；tree_audit 不适用（纯文档）→【不适用登记】；文件操作按【CLI-face 登记】。\n" +
  "PRM 反馈八字段（prm_feedback={path,count}）落 " + RSI + "/findings/prm-feedback/<席名>.json。\n";
const RECEIPT =
  "回执（五件齐全缺一＝废单）：①typed standards＋ok＋summary（≤200字·必含判定行）＋blockers；②report 四字段（中文）；③exp_append（batch=" + DOMAIN + "）；④prm_feedback={path,count}；⑤MCP 消费登记。\n";

phase("防撞闸＋备份镜像（修订前原件保全）");
const gate = await world.run("python", ["-I", "-c",
  "import json,hashlib,os,shutil\n" +
  "rsi=r'" + RSI + "'\n" +
  "a=json.load(open(rsi+'/anchors.json',encoding='utf-8'))['anchors']\n" +
  "bad=[k for k,v in a.items() if hashlib.md5(open(rsi+'/'+k,'rb').read()).hexdigest()!=v]\n" +
  "bak=r'" + BAK + "'\n" +
  "targets=[(r'" + SKILLS + "/cw-ci-sop/SKILL.md','cw-ci-sop__SKILL.md'),(r'" + SKILLS + "/rocqwash-net-ops/SKILL.md','rocqwash-net-ops__SKILL.md'),(r'" + CI + "/CI_Set.md','CI_Set.md'),(r'" + CI + "/INDEX.md','INDEX.md'),(r'" + CI + "/index.json','index.json')]\n" +
  "n=0\n" +
  "for s,t in targets:\n" +
  "    os.makedirs(os.path.dirname(os.path.join(bak,t)),exist_ok=True)\n" +
  "    shutil.copy2(s,os.path.join(bak,t)); n+=1\n" +
  "print('anchor_bad',bad,'backed',n)"]);
if (gate.exitCode !== 0 || gate.stdout.indexOf("anchor_bad []") < 0 || gate.stdout.indexOf("backed 5") < 0) {
  return { ok: false, wave: DOMAIN, reason: "防撞闸/备份未成（K4 红线停）", detail: (gate.stdout + " " + gate.stderr).slice(0, 300) };
}
log("防撞闸过：" + gate.stdout.trim() + "（五原件已镜像 docrev-bak）");

phase("四修订席并行（活技能×2＋CI_Set＋卡片索引）");
const revSop = await agent("rev-cwsop-活技能SOP").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝rev-cwsop（cw-ci-sop 活技能修订席·EN 面·只许改 " + SKILLS + "/cw-ci-sop/SKILL.md）。\n" +
  "首动作＝逐字跑：python -I -c \"import io;t=io.open(r'" + SKILLS + "/cw-ci-sop/SKILL.md',encoding='utf-8').read();print(len(t.splitlines()))\"\n" +
  "任务＝①按增量源 D1/D2/D3/D4 四面施 EN 修订（新小节或既有节内条目·各带 dated 锚＋实证引用〔run id/commit/issue 号〕·EN 语言五闸）②D1＝artifact upload ETIMEDOUT endpoint-window face（results-receiver family＋official env knobs retry 8/60＋concurrency 10＋rerun-failed-jobs same-sha mitigation＋#786/#531/#642）③D2＝mac lane opt-in law（opt-out pitfall on push events）④D3＝gate7 fp-skip activation chain（--baseline-out→baseline.next→promotion→committed baseline→skip；rounds-seeding vetoed）⑤D4＝red-furnace banking law（per-file four-gate admission＋extraction-face seed/persist blocks·fail-open semantics）⑥修订后全文结构核（标题层级/断链零）⑦产出 " + RSI + "/findings/rev-cwsop.md（逐面 diff 摘要）。\n" +
  "typed 回执＝{ ok, summary（含判定行·修订面数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const revNet = await agent("rev-netops-活技能NET").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝rev-netops（rocqwash-net-ops 活技能修订席·EN/双语随既有·只许改 " + SKILLS + "/rocqwash-net-ops/SKILL.md）。\n" +
  "任务＝①按增量源 D1 端点族面：results-receiver.actions.githubusercontent.com＋blob 端点族入判别表（deep-window 子形·窗实证读数·RX-12 官方旋钮·rerun-failed-jobs 缓解）②既有五族表结构零破坏（追加形·dated 锚）③产出 " + RSI + "/findings/rev-netops.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const revSet = await agent("rev-ciset-CI_Set正本").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝rev-ciset（CI_Set.md 正本修订席·中文内部文书·只许改 " + CI + "/CI_Set.md）。\n" +
  "任务＝①按增量源 D1-D6 施 dated 节（上传端点窗＋RX-12／mac 门 opt-in 律／fp-skip 激活链 Rx-A/B/C／红炉成果保留律新律文＋提取面持久化双块／重件帽族 8 件清单／缓存三面图与移植序）②既有节零破坏（追加形·锚引全带：run id/commit/波卷）③产出 " + RSI + "/findings/rev-ciset.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·新增节清单）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const revCards = await agent("rev-cards-新卡索引").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝rev-cards（新卡＋索引刷新席·只许写 " + CI + "/cards/ 与 INDEX.md/index.json）。\n" +
  "任务＝①铸四新卡（E-CI 卡族体例·title EN＋正文中文内部）：`E-CI-UPLOAD-CREATEARTIFACT-WINDOW-20261220.md`（D1）／`E-CI-MACGATE-OPTOUT-PUSH-20261220.md`（D2）／`E-CI-G7FP-SKIP-ACTIVATION-CHAIN-20261220.md`（D3）／`E-CI-REDBANK-PRESERVE-LAW-20261220.md`（D4 核心律·用户令全引）②INDEX.md 增量行（四卡＋症状表）③index.json 增量记录（id/category/rel_path/md5/keywords/symptoms/skills/mcp_tools）④产出 " + RSI + "/findings/rev-cards.md。\n" +
  "typed 回执＝{ ok, summary（含判定行·四卡 md5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("白皮书附录卡（同步律形）＋镜像同步");
const revWp = await agent("rev-wp-白皮书附录").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝rev-wp（白皮书附录席·同步律形·只许写 " + CI + "/whitepapers/）。\n" +
  "任务＝①铸 dated 附录卡 `whitepaper-addendum-20261220-SETCI-RSI-four-laws.md`（四新律：E13 端点窗＋RX-12／E14 mac opt-in／fp-skip 激活链／红炉成果保留律——每律三段：教训/处方/实证锚·**禁改 v1.14 快照本体**·头注单源声明＋晋升票说明〔四律候 Main 正本 v1.15 吸收〕）②产出 " + RSI + "/findings/rev-wp.md。\n" +
  "typed 回执＝{ ok, summary（含判定行）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const mirror = await agent("mirror-sync-镜像同步").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝mirror-sync（镜像同步席·只许写 " + CI + "/skills/）。\n" +
  "任务＝①等 rev 两活技能修订后（本席自动在 rev-cwsop/rev-netops 之后被调度）②镜像同步：修订后活技能 SKILL.md → " + CI + "/skills/ 同名件（字节 copy·md5 双记）③产出 " + RSI + "/findings/mirror-sync.md（双 md5 表）。\n" +
  "typed 回执＝{ ok, summary（含判定行·双 md5 一致）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("五闸验证（语言＋结构＋对账）");
const verify = await agent("verify-五闸验证").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝verify（五闸验证席·全只读）。\n" +
  "任务＝①语言五闸：MCP ai_flavor_detect＋norm_lint（修订 diff 面·活技能 EN 面 36 闸＋em-dash；CI_Set 中文面 norm 62 条·YELLOW 登记放行）②结构核：活技能标题层级/断链零·CI_Set 追加节锚引全带·四卡体例咬合③对账：bak 原件 vs 现文件 diff 恰落增量面（零越界 hunk）④镜像 md5 双记一致⑤INDEX/index.json 新行对账⑥产出 " + RSI + "/findings/verify-docrev.md（逐闸读数）。\n" +
  "typed 回执＝{ ok, summary（含判定行·逐闸读数）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);

phase("report 盲判（PRM 依附·CP①②④⑤）");
const packer = await agent("pack1-docrev").ask<SeatOut>(
  "波=" + DOMAIN + "·本席＝pack1（CP①组包）。\n" +
  "任务＝①写 spec " + RSI + "/data/pack-spec-docrev.json（evidence≥8 逐字-at-line：增量源 D1-D4 行＋四修订席判定行＋五闸读数行＋镜像 md5 双记行——python 字节定位禁手抄·md5 全 pin）②LocalToolSearch select:mcp__rocqwash__prm_pack → DeferredToolCall 出包 " + RSI + "/data/pack-docrev.json·md5 回填。\n" +
  "typed 回执＝{ ok, summary（含 packMd5）, blockers, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const fcast = await agent("fcast1-docrev").ask<FcOut>(
  "波=" + DOMAIN + "·本席＝fcast1（CP②盲预注册·pack-only 禁读包外）。\n" +
  "唯一许可输入＝" + RSI + "/data/pack-docrev.json\n" +
  "任务＝只读 pack→R-PRM-1.4 判读（主张＝两库逆向修订成立：四修订面落位＋语言五闸过＋镜像一致＋索引刷新）→预注册落 " + RSI + "/findings/prereg-docrev.json（forecast/grade/confidence/pack_md5/judged_at〔席自取〕/ground_truth=null/rationale≤120字）。\n" +
  "typed 回执＝{ ok, forecast, grade, confidence, preregPath, packMd5, prm_feedback={path,count} }＋standards。\n" + ZERO + RULES + RECEIPT
);
const oj = await agent("oj1-docrev").ask<OjOut>(
  "波=" + DOMAIN + "·判定席（CP④⑤）。工单＝增量源文档＋WAVE-ORDER-DOCREV-001。\n" + ZERO +
  "任务＝①时戳核（E8 律）②label 机械裁定＝四修订面 diff 恰落增量面＋五闸读数过＋镜像双 md5 一致＋索引刷新对账③rows " + RSI + "/data/score-rows-docrev.json（单行·取盲判）→ prm_score → prm_route → prm_ledger --append（domain=" + DOMAIN + "·verdict 如实）→ --state 复读自证④GAP-[DOCREV]-[n] 终审。产出 " + RSI + "/findings/_oj-docrev.md。\n" +
  "typed 回执＝{ ok, admitted, ledgerState, summary（含判定行＋PRM 自证读数）, blockers, prm_feedback={path,count} }＋standards。\n" + RULES + RECEIPT
);

phase("交付");
try {
  await artifact.file("docrev-volume", RSI + "/findings/_oj-docrev.md", { title: "DOCREV001 两库逆向修订判定卷", description: "本会话 CI 经验十增量→D:\\CI＋活技能逆向修订·五闸验证·收口卷。", primary: true });
} catch (e) { log("artifact 发布未成：" + String(e).slice(0, 100)); }

const all = [revSop, revNet, revSet, revCards, revWp, mirror, verify, packer, fcast, oj];
const okN = all.filter(a => a && a.ok).length;
return {
  ok: oj.ok && okN >= 9,
  wave: DOMAIN,
  cpuCost: "zero-compile/zero-extract/zero-certify",
  agentsOk: okN + "/" + all.length,
  judge: (oj.summary || "").slice(0, 300),
} as any;
