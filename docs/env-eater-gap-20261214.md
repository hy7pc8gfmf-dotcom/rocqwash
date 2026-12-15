# env-eater GAP 卷 · env-eater GAP Dossier

> Purpose. Register the env-eater finding (Popen `env=`-delivered gate variables read empty at banner and gate time inside a spawned `tools/mcp_server.py`), pin the measured bypass contract (banner-phase reset plus HOME-gate fallback plus anchor-drift fail-loud), and hand the mechanism question to a separate root-cause ticket.
> Interface. Documentation face (data, not executable); consumed by the shadow-client ticket, the cross-reference audit, and the root-cause ticket; carries no process exit code of its own.
> Dependencies. `tools/mcp_server.py` anchor lines (:178, :180, :6038, :6051, :7657); the align probe volume `attn/work/align-20261214/` (prior evidence); the probe suite and its outputs under `work/pr-skill-mirror-20261214/` (this ticket's live re-run).
> Evidence. Five probe sets, twelve live artifacts, ALLOW and HOME dual legs, repo zero-write verified by porcelain before-and-after identity; full inventory in section 8.
> Exit-codes. Not applicable (data face); consumers keep their own contracts.

> 票面（ticket）：`SHARED-pr-skill-mirror-20261214.md` §1 s03。交付形＝changeset 新文件提案（本卷落地路径 `docs/env-eater-gap-20261214.md`），零直接写仓；基线以 SHARED §0 为准，HEAD＝`49f24db2c6843f4b6c7e1369a3b3f95d1105919f`。
> 证据源（sources）：先证＝`attn/work/align-20261214/` 探针卷（对齐波实测·时戳以该卷回执为准）；实证＝本 agent 于同一 HEAD 全套探针复跑（12 件 artifacts，清单见 §8，复跑时点记录于本 changeset 的 receipt 卷）。

## 1. 发现陈述（finding）

`subprocess.Popen(env=...)` 交付的 `ROCWASH_MCP_ALLOW_NET` 与 `ROCWASH_HOME` 两个门闸变量，在 `python -I` spawn 本仓 `tools/mcp_server.py` 后的「模块执行期至 banner／门闸读取期」之间按名失效（named read turns empty）。门闸面表现为两类 typed 拒答：

1. 网闸腿（ALLOW leg）：`tools/mcp_server.py:6038` 的 `if spec["net_gated"] and os.environ.get(ALLOW_NET_ENV) != "1"` 读不到交付值，net-gated 面（如 `repo_sync_apply`）在请求期收到 `denied by default security face` typed 拒答（先证全文＝align 探针卷 `transcript2.log:7`；实证＝§2 组 A）。
2. home 闸腿（HOME leg）：`tools/mcp_server.py:6051` 起的 `home = os.environ.get(HOME_ENV, "")` 读空，面调用沿 `:6053-6056` 收到 `environment variable ROCWASH_HOME is not set` 类 typed 拒答。

两腿同病（同一 spawn、同一时刻、两变量同失），证明现象按变量名族发生，非单变量特例。发现时点＝对齐波当轮（align-verify 卷任务④已记先证·时戳以该卷回执为准）；本卷只固化证据＋绕行契约＋登记，机制定位另票（§7 TODO）。

## 2. 五套探针证据链（five probe sets，HEAD `49f24db` 上实弹复跑）

探针脚本均以「补丁拷贝 spawn」承载：原仓文件零触碰，补丁写入 agent 工作目录后 spawn 拷贝。先证组与实证组结论一致。

| Set | Probe script | Live artifact | Key observed line(s) | Establishes |
|---|---|---|---|---|
| A entry/banner contrast | `run_probe.py` | `01-run-probe.txt` | `PROBE-ENTRY NET='1' HOME='D:/ComplexAnalysis/rocqwash'` then banner `allow-net=False` | env= delivery lands at interpreter entry; both variables read empty at banner |
| A dual-variable contrast | `home_dual_probe.py` | `10-home-dual-probe.txt` | banner `allow-net=False NETraw=None HOMEraw=None envlen=81` | ALLOW and HOME lost together at one banner moment (the dual-evidence leg) |
| B process identity | `pid_probe.py` | `02-pid-probe.txt` | `ENTRY pid=16288 NET='1'` / banner `pid=16288 envtype=_Environ rawget=None` | same pid (no re-exec); mapping still reports type `_Environ` while named read is None |
| C import-window stream | `imp_probe.py` | `07-imp-probe.txt` | all 16 import checkpoints `raw='1' len=81` | the whole top-level import stretch keeps the delivered values |
| C coarse checkpoints | `ckpt_probe.py` | `06-ckpt-probe.txt` | `CKPT 0 pid=7788 raw='1' NETLEN=81` then banner `allow-net=False` | the loss sits in the post-import, pre-or-serve region, not in imports |
| D 2ms sampler | `timeline_probe.py` | `03-timeline-probe.txt` | `WATCH-START NET='1'`, zero `FLIP` lines | no Python-visible value flip of the literal key across import and serve start (2ms sampling) |
| D rebind hunter | `trace_probe.py` | `04-trace-probe.txt` | no `REBIND-AT` line | main-thread line-event tracing reports no `os.environ` object rebind |
| D content tracer | `content_probe.py` | `05-content-probe.txt` | no `CONTENT-CHANGE` line | main-thread line-event tracing reports no value change and no keyset diff |
| D read-path logger | `proxy_probe.py` | `08-proxy-probe.txt` | banner `allow-net=False`, zero `GET-ALLOW` log lines | the banner read does not traverse an entry-time replacement of `os.environ`; banner-time lookup resolves a different lookup path than the entry-time attribute |
| E same-line discriminator | `disc_probe.py` | `09-disc-probe.txt` | `SAMEMOD=True bget=None eget=None blen=81 elen=81 bid=eid` | at banner both aliases read None and length is unchanged (the alias identity half is trivially true: both sides evaluated at banner) |
| E same-line envelope | `env_envelope_probe.py` | `12-env-envelope.txt` | `GLOB='ROCQWASH_MCP_ALLOW_NET'/'ROCWASH_HOME' named=None literal='1' haskey=True` | inside one banner `format()` call the named get returns None while the byte-identical literal get returns `'1'` and the key tests present; both gate-name globals intact |
| E end-to-end bypass | `fix_probe.py verify` | `11-fix-verify-e2e.txt` | challenge, then verbatim release, then `exit code: 0` with `healthy: true` and `COUNT-GUARD PASS (6/6)` | the bypass contract restores full gate behavior across the live face chain |

## 3. ALLOW／HOME 双证（dual evidence）

- ALLOW 腿：先证＝`transcript2.log`、`transcript3.log`（`env["ROCWASH_MCP_ALLOW_NET"]="1"` 已由 `align_driver.py:39` 设定，banner 仍印 `allow-net=False`，`repo_sync_apply` check 请求吃 typed 拒答全文）；实证＝§2 组 A／B／E（`01`、`02`、`09`、`12`）。
- HOME 腿：先证＝`receipt/wave-receipt.md` 任务④（home 闸空腿记名）；实证＝§2 组 A（`10-home-dual-probe.txt`：`HOMEraw=None` 同时刻同 spawn）与组 E 端到端（补丁含 `HOME_ENV` 重设与回退后 `home='D:/ComplexAnalysis/rocqwash'`，`11-fix-verify-e2e.txt` 沿 `verify-run.log:1` 同形复现）。
- 伴生观察（如实，不计双证）：spawn stderr 两行 `elicitation audit dropped (no ledger path)`（`11-fix-verify-e2e.txt`）系 `ROCWASH_ELICITATION_LOG` 未随 env= 交付所致的探针形审计缺口，父 shell 本不带该变量，不构成吞食的独立第三证（align-verify 卷任务④诚实框定沿用）。

## 4. 约束面（constraint set，交根因票的原始观察·断言全英文）

| # | Assertion (English, evidence-backed) |
|---|---|
| C1 | Popen `env=` delivery works: the fresh interpreter reads `ROCWASH_MCP_ALLOW_NET='1'` and `ROCWASH_HOME=<repo>` at entry (01, 02, 10, 12). |
| C2 | At banner and gate time the named lookups `os.environ.get(ALLOW_NET_ENV)` and `os.environ.get(HOME_ENV)` return None/empty, and the net gate refuses with a typed denial (01, 02, 10; transcript2.log prior). |
| C3 | Inside one banner `format()` call the named get returns None while the byte-identical literal get returns `'1'` and `'ROCWASH_MCP_ALLOW_NET' in os.environ` is True, with both gate-name globals printed intact (12). Under plain-str, plain-get, same-object semantics these three reads cannot diverge; at least one sameness premise is false at banner time. Resolving which premise fails is the root-cause ticket's first question; this dossier asserts no mechanism. |
| C4 | `len(os.environ)` is 81 at entry checkpoints and 81 at banner (06, 09, 10, 12): any loss is length-preserving on that mapping, or the banner reads a mapping other than the entry one. |
| C5 | Same pid at entry and banner (16288 in 02), and `type(os.environ).__name__` still reports `_Environ` at banner (02): no re-exec; the type label alone does not prove object identity. |
| C6 | Import time is clean: every top-level import checkpoint still reads `'1'` (07); the coarse checkpoint before the import stretch reads `'1'` (06). |
| C7 | Main-thread observation nets report nothing: zero FLIP at 2ms sampling (03), zero REBIND-AT under settrace (04), zero CONTENT-CHANGE under settrace (05). The named loss escapes main-thread line-event observation (candidate loci: a C-level call or a non-main thread; both belong to the root-cause ticket). |
| C8 | With `os.environ` replaced by a logging proxy before module exec, the banner read logs zero GET-ALLOW lines yet still prints `allow-net=False` (08): the banner-time lookup path is not the entry-time `os.environ` attribute. |
| C9 | The HOME variable exhibits the same named loss in the same spawn (10): the phenomenon is name-family-wide, not ALLOW-specific. |
| C10 | Static face at this HEAD: the names `ALLOW_NET_ENV` and `HOME_ENV` have exactly one assignment site each (`tools/mcp_server.py:178`, `:180`); all `os.environ` mutation sites found by grep live in selftest fixture functions from `:6550` onward, none on the import-to-serve path. |
| C11 | The bypass (banner-phase reset plus HOME-gate fallback) demonstrably restores full behavior end to end: challenge, verbatim release, `exit code: 0`, `healthy: true`, COUNT-GUARD 6/6 (11; prior `verify-run.log`). The reset is effective even under C3 because the reset write and the gate read route through the same divergent lookup path. |

## 5. 绕行契约（bypass contract）

已证可行的绕行由三件组成，载体＝补丁拷贝 spawn（`fix_probe.py:16-38` 实测形；影子客户端 `_mcp_shadow_rocqwash.py` 已固化为可复用件，见下）：

1. **banner 期重设（banner-phase reset）**：在 banner `format()` 调用内先 `os.environ.__setitem__` 重设两变量再读（`fix_probe.py:17-22`；影子客户端锚串 `BANNER_OLD`→`BANNER_NEW` 同形，`_mcp_shadow_rocqwash.py:58-63`）。
2. **HOME 闸回退（HOME-gate fallback）**：home 闸读取行改为 `os.environ.get(HOME_ENV, "") or <repo>`（`fix_probe.py:27-30`；影子客户端 `HOME_OLD`→`HOME_NEW` 同形，`:64-65`）。
3. **锚漂移 fail-loud（anchor-drift fail-loud）**：契约依赖四个锚（§6 锚表）。任一锚 miss＝typed warning 记名＋依赖该锚的补丁不放行，禁静默降级（影子客户端 `build_shadow` 容忍补丁的 warnings 形，`_mcp_shadow_rocqwash.py:76-89`：`banner-anchor ALLOW_NET_ENV def missing`、`banner-line anchor drifted`、`home-gate anchor drifted` 逐锚报名）。

仓侧化路径：影子客户端仓面化（`tools/mcp_shadow_client.py` 提案、spec 段）由本波 s04 票承载；本卷只钉契约与锚表，不提案代码面。`git commit`／push 仍零执行（changeset 模式，提交另票）。

消费断言（英文，gate ⑤ 同步形）：

- ASSERTION B1: a caller that needs net-gated or home-gated faces over a spawn must go through the patched-copy shape (banner-phase reset plus HOME-gate fallback); a bare `Popen(env=...)` against `tools/mcp_server.py` at this HEAD silently loses both gate variables at gate time.
- ASSERTION B2: an anchor miss is fail-loud: the patched build names the drifted anchor in its warnings and the run path that depends on it is not entered.
- ASSERTION B3: the reset and the fallback live only inside the spawned copy; the in-repo `tools/mcp_server.py` is never modified by the bypass (repo zero-write verified, §8).

## 6. 锚漂移报警（anchor-drift alarm，锚表）

| Anchor | Site at HEAD `49f24db` | Literal anchor form | Drift detection |
|---|---|---|---|
| ALLOW gate-name constant | `tools/mcp_server.py:178` | `ALLOW_NET_ENV = "ROCQWASH_MCP_ALLOW_NET"` | patch-time string search; miss = `banner-anchor ALLOW_NET_ENV def missing` warning |
| HOME gate-name constant | `tools/mcp_server.py:180` | `HOME_ENV = "ROCWASH_HOME"` | same patch-time search family |
| banner format line | `tools/mcp_server.py:7657`（`_serve()` 内） | `"allow-net={0}".format(os.environ.get(ALLOW_NET_ENV) == "1")` | patch-time replace; miss = `banner-line anchor drifted` warning |
| home-gate read line | `tools/mcp_server.py:6051` | `    home = os.environ.get(HOME_ENV, "")\n    if not home:` | patch-time replace; miss = `home-gate anchor drifted` warning |

报警登记：影子客户端每次 build 即自检四锚（warnings 面）；本卷同时登记给名册守卫侧（roster/regen watcher 候令项）＝上游 `tools/mcp_server.py` 任何触及上述四行的变更，应在变更说明里显式声明锚位迁移，否则消费方 fail-loud。静态复核命令形：`grep -n 'ALLOW_NET_ENV = \|HOME_ENV = \|allow-net={0}\|home = os.environ.get(HOME_ENV' tools/mcp_server.py`。

## 7. 根因诊断 TODO（另票登记）

**GAP-[env-eater]-[1]（mechanism root cause；owner＝独立后续票）**：机制定位不在本票范围。第一问序（由 §4 约束面直接给出）：

1. C3 三前提（same object／plain get／plain-str global）哪一破：判别实验＝banner 期取 `id(os.environ)` 与 entry 期实测对比（注意 C5：type 名相同不证同对象），并检查 banner 期 `os.environ.get` 是否仍为 `_Environ.get` 本尊。
2. C8 查名路径 locus：entry 期替换 `os.environ` 后 banner 读零日志，说明 banner 期查名走的是另一条属性/对象路径；定位该路径成立于何处（C 级调用、非主线程、还是别的对象）。
3. C4 长度恒 81 与「换映射 vs 长度保持的原映射」两形择一：banner 期逐键 diff entry 快照可一步定谳。
4. C10 静态面已排除「模块级再赋值/模块级 pop」；任何动态机制必须与 C6（import 期干净）＋C7（主线程观测网全盲）＋C10 同时相容。

本卷对机制零断言；以上为待诊问题序，不是结论。

## 8. 证据清单与出处（evidence inventory）

先证（对齐波实测·时戳以该卷回执为准，`D:/ComplexAnalysis/attn/work/align-20261214/`）：

| Artifact | Content carried |
|---|---|
| `transcript2.log`, `transcript3.log` | typed denial full text with `allow-net=False` banner despite `env=` delivery |
| `verify-run.log` | bypass end-to-end prior: `allow-net=True home='D:/ComplexAnalysis/rocqwash'`, challenge/release, `exit code: 0` |
| `receipt/wave-receipt.md` 任务④ | the GAP discovery account and its honest scoping |
| `fix_probe.py`（原件） | the measured bypass shape (three patches) |
| `run/pid/timeline/trace/content/ckpt/imp/proxy/disc_probe.py`（原件） | probe scripts this dossier re-ran byte-identical copies of |

实证（本 agent 复跑，写域 `work/pr-skill-mirror-20261214/`，HEAD `49f24db`）：

- 探针脚本：`probes/`（与原件同源拷贝 10 件＋本卷新增 `home_dual_probe.py`、`env_envelope_probe.py`，两件均为纯 ASCII 英文头）。
- 探针输出：`changeset/data/probe-outputs/01-run-probe.txt` 至 `12-env-envelope.txt`（12 件，逐件对应 §2 表）。
- 复跑前快照：`changeset/before/BEFORE-snapshot.md`（HEAD、目标文件在 HEAD 缺席存照、porcelain 起始态）。
- 零写仓核销：复跑前后 `git status --porcelain` 均恰 1 行既有 ` M docs/exp-ledger.jsonl`（他 lane 工作数据，先于本 agent 存在），无本 agent 新增行；探针以补丁拷贝 spawn，`tools/mcp_server.py` 零触碰。

（卷尾）本卷归 changeset `pr-skill-mirror-20261214` · 承载 agent `s03-enveater-gap`（时戳记录于 changeset 的 receipt 卷）。
