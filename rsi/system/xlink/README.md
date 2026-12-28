# xlink/ · 文档交联系统（机械面正本收编·2026-12-29）

**家址注**：数据面家址＝`knowledge:xlink/`（`registry.jsonl`/`index.json`/`vectors.json`/`INDEX.md`/`ptree.jsonl` 五面·`knowledge` 别名见 `roots.json`）。`index.json`/`vectors.json`/`INDEX.md` 为**运行时生成面·不入 repo**——克隆后由 `xlink_build.py` 就地重铸（幂等自证：连跑两次 emitted 字节全同）。本目录收编机械面正本四件＋两数据面快照。

**文件**：

- `roots.json`——根别名注册七键（knowledge/pkg/vlt/skl/repo/attnexp/ciroot）；一切坐标一律 `alias:relpath` 形（如 `knowledge:cards/E-CI-xxx.md`）；解析唯一入口＝`xlink_query.py`（读 `roots.json`）；禁硬地址。
- `xlink_build.py`——builder：扫 scope→种子 registry＋L1 余弦（向量配方＝crc32 特征哈希 TF-IDF 稀疏·dim=2048·与 organ census 同源·禁 python 内建 hash）→发 `INDEX.md`/`index.json`/`vectors.json`＋尾块注入/置换（幂等）；终行 `XLINK-BUILT docs=%d edges=%d seed=%d inferred=%d secs=%.1f`＝机械凭据。
- `xlink_query.py`——CLI：`--search`/`--related`/`--backlinks`/`--hotspots`/`--tree`/`--selftest`/`--tree-selftest`；首行 `XLINK-HEAD builder=xlink_build/1 docs=<n>`；`--selftest` exit 0 当且仅当 fail=0。
- `SHARED-BRIEF-XLINK-20261228.md`——设计卷＋实施合同（§1-§7 基础契约·§8 v2＝数据库锚与别名系·§9 v3＝ptree 问题树子系统）。
- `registry.jsonl`——种子边注册表**快照**（append-only dated·行形 `ts/from/to/kind/note`·from/to 用根别名短坐标）。权威面＝`knowledge:xlink/registry.jsonl`（权威面持续 dated append，快照不回写）。快照时点＝2026-12-29 落岸装配·102 边。
- `ptree.jsonl`——问题树**快照**（append-only·每行一节点·`(id,rev)` 取最新 rev 生效）。权威面＝`knowledge:xlink/ptree.jsonl`。快照时点＝2026-12-29 落岸装配·144 节点。

**恢复注**：机械四件经 journal db 三源律恢复（db-recovered·sha256 逐件钉死·头行验尸防压缩摘要假阳性）于 2026-12-29 落盘 `vlt:xlink/`；`xlink_query.py` 另承 GBK 三层补丁（`sys.stdout.reconfigure(errors='replace')` 顶置＋`--out <file>` UTF-8 全量落文件＋ptree 新 fill 增 ASCII `sig` 伴随键·存量不回改）。回指针＝`vlt:xlink/POINTER.md`（机械面正本＝本目录·数据面＝`knowledge:xlink/`）。

**快速开始**：

```
python -I xlink_query.py --selftest
python -I xlink_query.py --search "<关键词>"
python -I xlink_query.py --tree "<症状文本>"
python -I xlink_build.py    # 重铸运行时三面＋尾块注入（幂等·约 183s 级）
```

source：`vlt:xlink/SHARED-BRIEF-XLINK-20261228.md` · updated：2026-12-29
