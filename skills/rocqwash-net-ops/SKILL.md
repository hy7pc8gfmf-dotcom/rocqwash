---
name: rocqwash-net-ops
description: >-
  Entry skill for rocqwash network operations (dual-pin hosts distillation, sticky entry). Any session hitting a network red - ls-remote red, API 000, HTTP 500, checkout not-our-ref - loads this skill before acting: (1) symptom-to-action routing on the net_diag face, diagnose first then prescribe (the network-domain shape of "diagnose before firing"; net-gated faces follow the ROCWASH_MCP_ALLOW_NET ...
descriptionZh: >-
  rocqwash 网络运维入口技能（双钉 hosts 蒸馏·黏性②入口）。凡会话撞网络红——ls-remote failing／API 000／HTTP 500／checkout not-our-ref——先加载本技能再动手：①症状→动作路由（面名 net_diag·先 diagnose 后 prescribe＝网络域「先诊后炮」正形·net-gated 照 ROCQWASH_MCP_ALLOW_NET 惯例）；②五族判别表（dead-pin／bridge-hijacked／probe-masked／deep-window／WAF-异网 各一行·治法与不可行项如实）；③三路判别式蒸馏五律（桥劫检查先行／ghproxy 掩盖律／MinGW curl 不读 hosts／PowerShell 真读／DNS 勿作判据）；④repin elicitation 纪律（identifier=目标 IP 逐字·平台自动提权·ROCWASH_NET_LOG 审计账·ROCWASH_HOSTS_PATH 重定向 temp·real hosts 零触碰）；⑤喂镜联动（镜面滞后族→attn/_feed_mirror_rocqwash.py 指路·rc 0/9 幂等）；⑥自检句三点（面在册／五族五行齐／md5 三点一致）。触发词：ls-remote failing／API 000／HTTP 500／hosts 死钉／双钉／桥劫／ghproxy／深窗／repin／喂镜／not-our-ref。
descriptionEn: >-
  Entry skill for rocqwash network operations (dual-pin hosts distillation, sticky entry). Any session hitting a network red - ls-remote red, API 000, HTTP 500, checkout not-our-ref - loads this skill before acting: (1) symptom-to-action routing on the net_diag face, diagnose first then prescribe (the network-domain shape of "diagnose before firing"; net-gated faces follow the ROCWASH_MCP_ALLOW_NET convention); (2) a five-family discriminating table (dead-pin / bridge-hijacked / probe-masked / deep-window / WAF-offnet) with cures and honestly registered infeasibles; (3) three-path discriminant distilled into five laws (bridge-hijack check first, ghproxy masking law, MinGW curl ignores hosts, PowerShell really reads hosts, DNS is never a verdict); (4) repin elicitation discipline (identifier equals the target IP verbatim, platform-side auto-elevation, ROCWASH_NET_LOG audit lines, ROCWASH_HOSTS_PATH temp redirect, real hosts never touched); (5) feed-mirror linkage (mirror-lag family routed to attn/_feed_mirror_rocqwash.py, rc 0/9, idempotent); (6) a three-point self-check (face registered, five families five rows, md5 three-way identical). Triggers: ls-remote red, API 000, HTTP 500, hosts dead pin, dual pin, bridge hijack, ghproxy, deep window, repin, feed mirror, not-our-ref.
tags: ["face:net_diag", "face:net_probe", "net:red", "hosts:pin", "elicitation", "mirror:feed"]
---

# rocqwash 网络运维入口技能（rocqwash-net-ops）

本技能是网络自感知与受控修复的**黏性②入口**（黏性①＝`rocqwash-mcp-calling`）：任何会话撞网络红，先经本技能对表再动手。蒸馏源与正本链：NETRED 卡族（`D:/ComplexAnalysis/ConstructiveWorld/演变/经验/cards/E-STAGING-NETRED-*.md`，含 E-STAGING-2006-NETRED-REPIN 与 E-STAGING-NETRED-ROOTCAUSE-HOSTS-PIN-20261015）＋`skills/cw-ci-sop/SKILL.md` §5 网络红／NETRED 配方 v2／CI 操作时机律＋喂镜回执（`attn/跨线资产/分析与工单/回执-喂镜根治并入巡检波-20261129.md`）。本文件＝入口与判别面，处置全文以卡族为正本，此处只给指针不抄全文。正本在仓 `skills/rocqwash-net-ops/SKILL.md`（机检承载面）；`C:/Users/Live/.zcode/skills/` 与 `D:/ComplexAnalysis/knowledge/skills/` 两处为分发镜像，md5 必须与正本一致（双宿主纪律）。零网络、纯 stdlib；本文件不写任何名册计数。探针面 net-gated 照 `ROCWASH_MCP_ALLOW_NET` 惯例（`tools/mcp_server.py` 闸形：离线 env 缺＝typed refusal，闸是工具级，禁绕行）。real hosts 零触碰——一切 hosts 写测走 env `ROCWASH_HOSTS_PATH` 重定向 temp。

Purpose.  The network operations entry skill: symptom-to-action routing on the
  net_diag face, the five-family discriminating table, and the repin discipline.
Interface.  Skill-package documentation face; the Skill tool loads it by name
  `rocqwash-net-ops` on any network red before acting, diagnose first then prescribe.
Dependencies.  The MCP calling entry skill `rocqwash-mcp-calling` and the NETRED
  experience-card family it distills.
Evidence.  The three-point self-check (face registered, five families five rows, md5
  three-way identical) and the dual-host mirror discipline carry verification.
Exit-codes.  None of its own; this file is an instruction face and defines no process
  exit code, and every command it cites keeps the codes declared by its owning tool.

## 一、症状→动作路由（先 diagnose 后 prescribe）

| 症状 | 首动作 | 次动作 |
|---|---|---|
| `git ls-remote` failing（443 超时／reset） | net_diag diagnose（git 面·桥劫检查先行） | 按 verdict 入 §二表取治法 |
| API 000（api.github.com 面 000） | net_diag diagnose（api 面·curl --resolve 逐候选） | dead-pin→repin；其余族照表 |
| HTTP 500（ghproxy 兜底面偶发） | 先读 §三律②ghproxy 掩盖律——探活以 direct 为准 | deep-window→窗处置；禁硬撞重发 |
| checkout not-our-ref／file:// 镜桥落后 | §五喂镜联动（先勘 insteadOf 表） | `_feed_mirror_rocqwash.py` rc 0/9 |
| 死窗内一切 rerun/push 冲动 | 停——CI 操作时机律：双探活任一不绿即禁触发 | 窗探针制导后 rerun-failed-jobs |

面名正典＝**net_diag**（MCP 面·actions＝diagnose/prescribe/pool/repin）。消费前置：`capability_index mode=summary` 中面在册才调；未在册＝铸造面未落岸→登记不适用等落岸，禁猜面参。diagnose 为 net-gated 探针面；prescribe/pool 离线纯决策树。**先 diagnose 后 prescribe＝「先诊后炮」在网络域的正形——禁无 verdict 直改 hosts。**

## 二、五族判别表（治法与不可行项如实）

| 族 | 症状签名 | 治法 | 不可行项（如实） |
|---|---|---|---|
| dead-pin（hosts 死钉） | 钉 IP curl 000×复探；api 面活而 git 面挂＝分裂现象；CI gate 全 skipped（环境红非审校红） | repin：curl --resolve 候选池逐个实测（200 连发≥3 才取）→双行同钉→flushdns→direct ls-remote 连 2 过→rerun-failed-jobs（HTTP 201=受理） | ①新钉 IP 禁信（140.82.113.3 换钉当夜又死判例）②单行改钉（GitHub520 双行残留解析器择行翻车）③curloptResolve 救不了 runner 拉取（分界线=只推不拉选绕行·涉 runner 拉取必外科）④钉寿命小时级·自动换钉长治=未竟项 |
| bridge-hijacked（桥劫） | 各面网络皆活而 git failing；全局 insteadOf 把 github.com 改写 file:// 镜像；镜落后一档→checkout not-our-ref | 命中 feed 镜桥→喂镜件指路（§五）；异常劫持→外科撤行后复探 | ①网络侧处置（repin/换钉）对桥劫无效——流量仍走 file:// ②「object missing」假报禁信 cat-file 语法错面（cmd.exe 吃 `^` 判例·以纯 sha 存在性检查复核） |
| probe-masked（探针掩盖） | 探针说活实际红／说死实际活：ghproxy CDN 旧快照挂起迟滞而 direct 正常；api 200 推及 git；单次侥幸通过 | 判活唯一探针＝direct ls-remote（20s timeout·裸取真码·连 2 过）；ghproxy 只作 fetch 侧兜底·完整性锚＝字节+unzip -t+sha256 对钉定清单·永不信代理 | ①管道取码（`ls-remote \| head` 的 $? 是 head 的 0）②DNS 应答作判据 ③跨域推及（api 活≠git 活·分域各证） |
| deep-window（深窗） | 半小时级 200↔000 两变（140.82.116.3 判例）；密窗期 rc=16/28/52 确定性失败；死窗内 rerun 全灭于 checkout | 窗探针制导（net_probe --stable-window 连轮全通才动手）+两发式（direct 失败→实测退避→ghproxy 一次·partial 先改名保全）；死窗禁一切 rerun/push；镜面窗间滞后→喂镜件补 | ①repin 不治窗（窗非钉）②死窗内触发 rerun/push＝attempt 连坐污染（#291 attempt2 判例）③窗间实时喂镜=候令（schtasks）未自主加 |
| WAF-异网（异网域/路径级池） | 非 GitHub 域（figshare 族）全灭或路径级红：/account/* 浏览器流挂而下载流活 | 同配方但候选池逐路径专测（DoH 新池逐 IP 探活重钉·专测该路径）；ndownloader 独立池 | ①跨域错钉（ndownloader 勿钉 api IP）②GitHub 候选池禁钉 20.x 段（配方 v2 现行律；历史卡曾钉 20.x 系判例时点差异，勿回采） |

## 三、三路判别式蒸馏（五律）

三路探针＝git 面（清 `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` 直连 ls-remote）·api 面（curl --resolve 逐候选 IP·IP 字面绕开解析器）·浏览器路（PowerShell Invoke-WebRequest——.NET 真读 hosts）。判别式五律：

1. **桥劫检查先行**：任何「网络红」定谳前先读 git 全局 insteadOf 表——命中 file:// 镜桥即 bridge-hijacked 族，与网络无关；不先勘桥即探针，判据从头就错。
2. **ghproxy 掩盖律**：双向掩盖——CDN 旧快照把「已死」盖成「挂起迟滞」（探活判活以 direct 为准·喂镜回执复证判例），偶发 HTTP 500 把「已愈」盖成「仍红」（非银弹）；只许 fetch 侧兜底，push 走直连。
3. **MinGW curl 不读 hosts**：MinGW 系 curl 不读 Windows hosts 表——钉位对它不可见，其探针结论只证自身解析路径，不证钉位成败。
4. **PowerShell 真读**：PowerShell（.NET 解析器）真读 hosts——它是浏览器路真值探针。与律③合读：同一钉位两路探针结论可相反，差异是探针路径的证据，不是目标的证据。
5. **DNS 勿作判据**：DNS 应答绕开 hosts，对 git/curl 实走路径零证据力；DNS 真解只许作候选池来源（择优仍须 curl --resolve 实测·勿信「真解优先」教条——候选优劣随时态翻转判例）；「DNS 真解探针误记为钉位」失真判例在案——钉位以盘面物证（hosts 文件行）为准。

## 四、repin elicitation 纪律

1. **闸形**：repin 在 elicitation 确认闸后（照 `tools/mcp_server.py` 既有机制声明策略）——identifierParam=target_ip，challenge 弹回后 identifier 必须与目标 IP **逐字相等**才执行，差一字符＝typed 拒答（照 ROCQWASH_HOME 一字母错判例精神·禁自行放宽闸）。
2. **提权**：写 hosts 需管理员；**平台自动提权由环境负责**——工具面不自提权，EACCES＝typed error 指引提权后重发（禁静默降级）。
3. **落盘面与审计账**：hosts 写测一律 env `ROCWASH_HOSTS_PATH` 重定向（缺省真路径·测试/演练全走 temp——real hosts 零触碰铁律）；每动作审计行落 `ROCWASH_NET_LOG`（env 可指 temp）；候选表可 env `ROCWASH_NET_POOL` 覆盖。
4. **后验三件**：双行同改＋flushdns＋direct ls-remote 连 2 过；候选来源＝curl --resolve 实测择优（200 连发≥3）——禁信任何「刚换入的活 IP」（REPIN 卡律一）。

## 五、喂镜联动（镜面滞后族指路）

- **签名**：file:// 镜桥在册且镜落后 live tip 一档→dispatch 类 CI 全红于 checkout（not-our-ref·20261129 红案）。
- **动作**：`python -I -X utf8 D:/ComplexAnalysis/attn/_feed_mirror_rocqwash.py`——六步单行 JSON（live tip 3 重试+ghproxy 兜底→pin 判读→fetch→对象断言→update-ref mirror-feed→file:// 按 sha probe=runner 精确操作复演）；rc 0＝fed-and-pinned／already-current+probe served（幂等·二发实证）·rc 9＝fail-loud 自产票+原文转报。
- **接线与边界（如实）**：并入 desk-offpeak 驱动器巡检波探头 8；驱动器轮外深窗期仍可能滞后数小时——窗间实时＝候令（schtasks 同脚本）**未自主加**，候用户令。

## 六、自检句

消费前三读：①`capability_index mode=summary` 中 **net_diag 面在册**才消费（未在册＝铸造面未落岸→登记不适用等落岸·禁猜面参）；②本文五族判别表**五行齐**（dead-pin/bridge-hijacked/probe-masked/deep-window/WAF-异网）缺一即红停；③正本与双宿主镜像 **md5 三点一致**（`C:/Users/Live/.zcode/skills/rocqwash-net-ops/SKILL.md`、`D:/ComplexAnalysis/knowledge/skills/rocqwash-net-ops/SKILL.md`）不一致即停用镜像、以仓正本为准。本文件零名册计数、零真实 hosts 写入——一切 hosts 写测走 `ROCWASH_HOSTS_PATH` 重定向 temp。

## EN mirror

Pure mirror of the Chinese body above; the Chinese surface stays the machine-check carrier (bilingual canon, `skills/_index.json`).

**Position.** Sticky entry no. 2 for network operations (sticky no. 1 is `rocqwash-mcp-calling`): any session hitting a network red routes through this skill before acting. Distillation sources and the canon chain: the NETRED card family (`D:/ComplexAnalysis/ConstructiveWorld/演变/经验/cards/E-STAGING-NETRED-*.md`, including E-STAGING-2006-NETRED-REPIN and E-STAGING-NETRED-ROOTCAUSE-HOSTS-PIN-20261015) plus `skills/cw-ci-sop/SKILL.md` section 5 (network red / NETRED recipe v2 / CI-operation timing law) plus the feed-mirror receipt (`attn/跨线资产/分析与工单/回执-喂镜根治并入巡检波-20261129.md`). This file is the entry and discrimination face; the full treatment canon stays in the card family and is only pointed at here. Canon lives in-repo; the two distribution mirrors must stay md5-identical to it. Zero network, stdlib only; no roster count in this file. Probe faces are net-gated per the `ROCWASH_MCP_ALLOW_NET` convention (offline missing env = typed refusal, tool-level gate, no bypass). Real hosts are never touched - every hosts write or test goes through the env `ROCWASH_HOSTS_PATH` redirect to temp.

**1. Symptom-to-action routing (diagnose first, prescribe second).** ls-remote red -> net_diag diagnose on the git path with the bridge-hijack check first; API 000 -> diagnose on the api path with per-candidate curl --resolve; HTTP 500 on the ghproxy fallback -> read the ghproxy masking law first, liveness judged by the direct channel; checkout not-our-ref / lagging file:// bridge -> the feed-mirror linkage (section 5); any rerun/push impulse inside a dead window -> stop (CI-operation timing law: any of the two liveness probes red forbids triggering). Canonical face name: **net_diag** (actions diagnose/prescribe/pool/repin). Consume only when the face is registered in `capability_index mode=summary`; if absent the minting face has not landed - register non-applicable and wait, never guess parameters. diagnose is the net-gated probe face; prescribe/pool are offline pure decision trees. Diagnose first, prescribe second is the network-domain shape of "diagnose before firing" - never edit hosts without a verdict.

**2. Five-family discriminating table (cures and infeasibles, honest).** dead-pin: pinned IP curl 000 on re-probes, api-face alive while git-face dead (split signature), CI gates all skipped = environment red; cure = repin via curl --resolve per-candidate measurement (take only a >=3-streak 200), both lines pinned together, flushdns, direct ls-remote passing twice, rerun-failed-jobs (HTTP 201 = accepted); infeasible: never trust a freshly swapped-in IP, never pin one of two residual lines (the resolver may pick the stale one), curloptResolve cannot save a runner checkout (boundary: push-only may bypass, any runner pull must have surgery), pin lifetime is hours and no long-term auto-repin exists yet. bridge-hijacked: all network faces alive while git is red; the global insteadOf table rewrites github.com to a file:// mirror; a mirror one commit behind turns checkout into not-our-ref; cure = feed-mirror linkage for the feed bridge, surgical line removal for a foreign hijack; infeasible: any network-side fix (repin) cannot help a bridge (traffic still rides file://), and an "object missing" report must not be trusted off a cat-file syntax error (the cmd.exe caret-eating precedent; re-check with a plain sha-existence probe). probe-masked: the probe lies in either direction - ghproxy CDN stale snapshots hang while direct is fine, api 200 extrapolated onto git, a single lucky pass; cure = the direct ls-remote probe is the only liveness judge (20s timeout, take the bare exit code, pass twice); ghproxy is a fetch-side fallback only with integrity anchored in byte count + unzip -t + sha256 against a pinned manifest, never trust the proxy; infeasible: piped exit codes (`ls-remote | head` yields head's 0), DNS answers as a verdict, cross-domain extrapolation. deep-window: half-hour-scale 200-000 flips, dense-window deterministic failures rc=16/28/52, reruns inside a dead window all die at checkout; cure = probe-guided windowing (net_probe --stable-window, act only when every round holds), the two-shot shape (direct fail -> measured backoff -> ghproxy once, partial saved under a new name first), dead windows forbid every rerun/push, mirror lag between windows goes to the feed script; infeasible: repin does not cure a window (a window is not a pin), triggering rerun/push in a dead window pollutes run-level conclusions (the #291 attempt-2 precedent), real-time between-window feeding stays a candidate (schtasks) not self-added. WAF-offnet: non-GitHub domains (the figshare family) dying wholesale or path-level (the /account/* browser flow down while downloads work); cure = the same recipe with per-path candidate pools (DoH pools re-probed per IP for that path); infeasible: cross-domain mispinning (never pin an api IP onto ndownloader), and inside the GitHub candidate pool the 20.x range is pinned never (recipe v2 standing law; older cards pinning 20.x are period pieces, do not re-adopt).

**3. Three-path discriminant, five laws.** The three probe paths: the git path (GIT_CONFIG_GLOBAL/SYSTEM cleared, direct ls-remote), the api path (curl --resolve per candidate - an IP literal bypasses the resolver), the browser path (PowerShell Invoke-WebRequest - .NET really reads hosts). Laws: (1) the bridge-hijack check comes first - read the global insteadOf table before any network-red verdict; a file:// feed-bridge hit is the bridge-hijacked family and has nothing to do with the network. (2) the ghproxy masking law - it masks in both directions: stale CDN snapshots dress a dead channel as a hang (liveness is judged on direct), and sporadic HTTP 500 dresses a cured channel as still red (not a silver bullet); fetch-side fallback only, pushes go direct. (3) MinGW curl does not read hosts - the pin is invisible to it, so its verdict speaks only for its own resolver path. (4) PowerShell really reads hosts - it is the browser-path truth probe; read with law 3: the same pin can split the two probes, and the split is evidence about the probe path, not the target. (5) DNS is never a verdict - a DNS answer bypasses hosts and carries zero evidence about the path git/curl will actually take; true resolution may only seed the candidate pool (the pick still needs curl --resolve measurement; never trust a "true resolution first" doctrine - candidate quality flips with the hour), and the recorded distortion case of a DNS-resolution probe misremembered as the pin position binds pins to the on-disk evidence (hosts file lines).

**4. repin elicitation discipline.** Gate shape: repin sits behind the elicitation confirm gate (the standing mechanism declared in `tools/mcp_server.py`) - identifierParam=target_ip, and after the challenge the identifier must equal the target IP verbatim or the answer is a typed refusal (the ROCQWASH_HOME one-letter-mistake precedent; never loosen the gate). Elevation: writing hosts needs an administrator; platform-side auto-elevation is the environment's job - the tool never elevates itself, and EACCES returns a typed error pointing at elevation (no silent downgrade). Landing and audit: every hosts write or test goes through env `ROCWASH_HOSTS_PATH` (default the real path; tests and drills always via temp - the real-hosts zero-touch law), each action writes an audit line to `ROCWASH_NET_LOG` (env may point at temp), and the candidate pool may be overridden via `ROCWASH_NET_POOL`. Post-conditions: both lines repinned together + flushdns + direct ls-remote passing twice; candidates come from curl --resolve measurement (a >=3-streak 200) - never trust a "just swapped-in live IP" (REPIN card law 1).

**5. Feed-mirror linkage (the mirror-lag family).** Signature: a file:// bridge on record and the mirror one commit behind the live tip -> dispatch-class CI reds at checkout (not-our-ref, the 20261129 red case). Action: `python -I -X utf8 D:/ComplexAnalysis/attn/_feed_mirror_rocqwash.py` - a six-step single-line JSON (live tip with 3 retries plus ghproxy fallback, pin verdict, fetch, object assertion, update-ref mirror-feed, file:// per-sha probe replaying the runner's exact operation); rc 0 = fed-and-pinned / already-current + probe served (idempotent, second-shot proven), rc 9 = fail-loud self-ticket with the raw output forwarded. Wiring and boundary (honest): merged into the desk-offpeak drive inspection wave as probe 8; outside inspection rounds a deep window can still lag hours - real-time between-window feeding stays a candidate (schtasks running the same script), not self-added, awaiting the user's order.

**6. Self-check.** Read three things before consuming: (1) the **net_diag face is registered** in `capability_index mode=summary` (absent = the minting face has not landed - register non-applicable and wait, never guess parameters); (2) the five-family table carries **all five rows** (dead-pin/bridge-hijacked/probe-masked/deep-window/WAF-offnet) - any missing row is a red stop; (3) canon and dual-host mirrors are **md5 three-way identical** (`C:/Users/Live/.zcode/skills/rocqwash-net-ops/SKILL.md`, `D:/ComplexAnalysis/knowledge/skills/rocqwash-net-ops/SKILL.md`) - on mismatch retire the mirror and trust the in-repo canon. This file carries no roster count and never writes a real hosts file - every hosts write or test goes through the `ROCWASH_HOSTS_PATH` redirect to temp.
