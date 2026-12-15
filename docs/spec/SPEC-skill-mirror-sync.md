---
id: SPEC-skill-mirror-sync
titleZh: skill_mirror_sync 工具契约（技能正本→分发镜像同步·CLI）
titleEn: The skill_mirror_sync tool contract (skill-canon to distribution-mirror sync, CLI)
tags: ["tool:skill_mirror_sync", "spec", "skills", "mirror-sync", "cli", "frontmatter"]
type: spec-card
related-skill: rocqwash-mcp-calling
provenance: ["attn/_skill_mirror_sync_rocqwash.py", "SPEC-repo-sync-apply.md"]
updated: 2026-12-14
status: canon
---

# SPEC：skill_mirror_sync 工具契约（docs/spec/SPEC-skill-mirror-sync.md）
# SPEC: The skill_mirror_sync tool contract (skill-canon to distribution-mirror sync, CLI)

正本声明：本卡是 `skill_mirror_sync` CLI 工具的**契约正本**（contract of record）。工具是纯 CLI 载体（kind cli），零 MCP 面，名册计数不变；实现与验收以 `tools/skill_mirror_sync.py` 为准，本卡不重复名册计数、不写注册行，只钉契约。实现与本卡冲突时，按本卡裁决；勘形分歧以带日期块留痕，禁静默改写。

Purpose.  The contract of record for the `skill_mirror_sync` CLI tool: the
  deterministic frontmatter synthesis rule, the mirror-only write boundary,
  the frozen selftest vector group, and the exit codes the implementation is
  accepted against.
Interface.  Documentation face; frontmatter, six field sections, EN mirror;
  the Chinese surface stays the machine-check carrier (bilingual canon).
Dependencies.  The pinned tool file (`tools/skill_mirror_sync.py`), the
  skill canon (`skills/`), and the two distribution mirror roots.
Evidence.  The tool's own `--selftest` frozen vector group (twelve vectors)
  and `--verify` read-only runs; the live roster (`tools/list`,
  `capability_index`) stays the registration authority, never a count here.
Exit-codes.  None of its own; the tool's four exit codes are pinned in
  field three as the runtime contract, and this card measures nothing of
  its own.

## 字段一：身份与边界

- CLI 工具 `tools/skill_mirror_sync.py`（kind cli）；**零 MCP 面**，注册名册不变。
- 零网络；正本树（`skills/`）是只读输入；一切写入落在分发镜像根之下（镜像只写·正本零写）。
- 用途（测量背景，2026-12-14 第一手）：ZCode 技能装载器只在 SKILL.md frontmatter 带标准 `description:` 键时注册该技能；两条黏性技能只带 descriptionZh/descriptionEn 落被静默弃置。本工具在**镜像侧**确定性合成该键（`descriptionEn` 块折叠一行·缺则回退 `descriptionZh`），使每条正本技能在双镜像落为可注册形；正本侧的根治插键由其自身 changeset 行承载，落键后本工具对正本走零改抄路径。

## 字段二：参数 schema

| Flag | Shape | Meaning |
|---|---|---|
| （无旗标） | mode sync | 复制＋规范化＋md5 校验，幂等；写入仅镜像根 |
| --verify | flag | 只报不写（任何路径零写入）；逐技能行即三向 md5 断言表（canonNormalized 对双镜像副本） |
| --canon DIR | DIR | 正本 skills 目录；缺省由本文件位置解析的仓 `skills/` 目录 |
| --mirror DIR | DIR（可重复） | 镜像根；缺省两个分发镜像根；selftest 与演练经此旗标钉去 temp |
| --json OUT | OUT | 报告 JSON 落此调用方命名路径（单行） |
| --selftest | flag | 冻结向量组离线自检（私有 temp 夹具·夹具外零写） |

## 字段三：出口码

| Code | Meaning |
|---|---|
| 0 | 运行后一致态（含 selftest 全过；verify 模式的 pending 漂移行是数据不是错误） |
| 1 | selftest 红（命名失败向量，fail loud） |
| 2 | 用法错（argparse 未知旗标） |
| 9 | 硬错误（正本目录缺失）；stderr 给原因，禁猜零 |

## 字段四：合成规则（确定性·冻结）

1. 取正本 frontmatter 的 `descriptionEn:` 块，折叠为一行，按词界截断至约 400 字符（后缀 ` ...`）；无 `descriptionEn` 回退 `descriptionZh`。
2. 合成键 `description: >-` 插入于 `name:` 行紧后。
3. 正本 frontmatter 已带 `description:` ＝ 零改抄路径（逐字节复制）；无 frontmatter、或缺 `name:` 行（键无锚位）＝ 同为零改抄。
4. 折叠按键驱动，与内容语言无关。

## 字段五：selftest 冻结向量组（12 向量）

| Vector | Claim |
|---|---|
| V1 | 合成键插于 `name:` 紧后，块折叠一行，Zh/En 块与正文逐字保留，双镜像同字节，patched 行计两名 |
| V2 | 已带 `description:` 的正本走零改抄（不补丁不重写） |
| V3 | 无 frontmatter 逐字保留 |
| V4 | `descriptionZh` 回退（经转义真多语字节实练） |
| V5 | 词界截断（` ...` 后缀·长度上限·头部不损） |
| V6 | 缺 `name:` 行不补丁（无锚位） |
| V7 | 双镜像字节同一＋行内 md5 对（canonNormalized＝镜像副本 md5）＝三向 md5 形 |
| V8 | 镜像陈旧文件双镜像同删、正本零触碰 |
| V9 | 缺 SKILL.md 的正本技能目录不被枚举（镜像侧零建目录）；防御分支行形 `skip-no-canon-skillmd` 钉死 |
| V10 | verify 模式零写入（漂移只报不改） |
| V11 | 幂等二过（第二过全 unchanged·字节不漂） |
| V12 | 报告 JSON 单行形（键集冻结） |

## 字段六：勿扰与消费形

- `--selftest` 夹具全在私有 temp 目录：真仓 `skills/` 与两个分发镜像零触碰。
- 镜像同步（sync 写模式）候令而动；只读断言形 `python -I -B tools/skill_mirror_sync.py --verify --canon <repo>/skills` 随时可跑。
- 对镜像的陈旧删除是单向的（只朝镜像，永不朝正本）。

## EN mirror

Pure mirror of the Chinese body above; the Chinese surface stays the
machine-check carrier (bilingual canon).

**Field 1 (identity and boundary).** CLI tool `tools/skill_mirror_sync.py`
(kind cli); zero MCP faces, roster count unchanged. Zero network; the canon
tree (`skills/`) is read-only input; every write lands under the
distribution mirror roots (mirror-write-only, canon zero-write). Measured
background (first-hand 2026-12-14): the ZCode skill loader registers a skill
only when SKILL.md frontmatter carries the standard `description:` key; the
two sticky entries shipped only descriptionZh/descriptionEn and were
silently dropped. This tool synthesizes the key deterministically on the
MIRROR side (descriptionEn block folded to one line, descriptionZh
fallback) so every canon skill lands registry-eligible on both mirrors; the
canon-side root fix rides its own changeset row, and once the key is present
the tool takes the zero-change copy path.

**Field 2 (parameters).** Bare invocation = sync mode (copy + normalize +
md5 verify, idempotent; mirror-root writes only). `--verify` reports and
writes nothing anywhere; its per-skill rows are the three-way md5 assertion
table (canonNormalized against both mirror copies). `--canon DIR` overrides
the canon (default: the repo `skills/` directory resolved from the file's
own location). `--mirror DIR` (repeatable) overrides the two default
distribution mirror roots; the selftest and drills pin temp roots with it.
`--json OUT` writes one caller-named report line. `--selftest` runs the
frozen vector group offline on private temp fixtures (zero writes outside
the fixtures).

**Field 3 (exit codes).** 0 = consistent post-run state (selftest pass
included; verify-mode pending-drift rows are data, not errors); 1 = selftest
red (failing vectors named, fail loud); 2 = usage error; 9 = hard error
(canon directory missing), reason on stderr, no guessed zeros.

**Field 4 (synthesis rule, deterministic, frozen).** (1) Take the
`descriptionEn:` block, fold to one line, truncate at a word boundary near
400 characters (suffix ` ...`); fall back to `descriptionZh` when absent.
(2) Insert `description: >-` immediately after the `name:` line. (3) A canon
already carrying `description:` takes the zero-change byte-copy path; so do
a file with no frontmatter and a frontmatter without a `name:` line (no
anchor). (4) Folding is key-driven, content-language irrelevant.

**Field 5 (selftest frozen vectors, 12).** V1 synthesis insert-after-name
with verbatim Zh/En blocks and body, dual-mirror byte parity, two
patched-description rows; V2 already-keyed zero-change; V3 no-frontmatter
verbatim; V4 descriptionZh fallback over real multilingual bytes via
escapes; V5 word-boundary truncation (ellipsis suffix, length cap, head
intact); V6 name-less frontmatter unpatched (no anchor); V7 dual-mirror
byte identity plus in-row md5 pair (the three-way md5 form); V8 stale
mirror files removed on both mirrors, canon untouched; V9 a canon directory
without SKILL.md is never enumerated (no mirror dir created) and the
defensive branch row shape `skip-no-canon-skillmd` is pinned; V10 verify
mode zero-write (drift reported, never applied); V11 idempotent second pass
(all unchanged, no byte drift); V12 report JSON one-line shape (frozen key
set).

**Field 6 (hands-off and consumption form).** Selftest fixtures live in
private temp directories: the real `skills/` tree and both distribution
mirrors are never touched by `--selftest`. Mirror sync (sync write mode)
runs on order; the read-only assertion form `python -I -B
tools/skill_mirror_sync.py --verify --canon <repo>/skills` runs at any time.
Stale removal toward mirrors is one-directional (toward mirrors only, never
toward the canon).
