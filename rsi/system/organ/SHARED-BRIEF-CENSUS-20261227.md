# SHARED-BRIEF-CENSUS-20261227 · repo-census 全维度现势普查库正典（唯一内容源·schema/算法逐字钉死）

> 波=SETCI-RSI-ORGAN-001 P4/P5 追加相位（Amend 热修）·域不变。
> 用户令：对当前代码库现势做全面普查的开放性数据库——天然快速检索·全维度覆盖所有模块·含向量检索与纵横关联索引·让任何代理读写仓库前可快速以全局视角掌控仓库全部。

## 0 · 设计定谳（接管席裁·实现席遵）

- **普查单元=模块（.v 文件）**，与注册宇宙（order.txt/_CoqProject）对齐；untracked 件同样入库（`registered:false` 维度）。
- **五面一炉**：records（逐模块全维度记录）+graph（纵横关联：Require 边+度+Kahn 层）+inverted（词→模块倒排）+vectors（本地确定性稀疏向量）+meta（普查头+增量账）。
- **开放性**：schema=`repo-census/1` 加法演化（新维度=builder 版本进位+meta.dims 追加行）；消费端必须忽略未知字段；embedding_kind 可换制（换制=kind 进位，禁无声换）。
- **纵横关联索引**：纵=依赖链（直接边+闭包+Kahn 层+impact 下游闭包）；横=同族词头桶（family=stem 首段）+注册行序邻接+co-change（git last commit 同窗件）。
- **新鲜度律（四律① census 形）**：meta.census_head 钉 `git rev-parse HEAD`；query 每次首行输出 `CENSUS-HEAD <sha8> fresh=<true|false>`——stale 不阻查询但必须披露（只呈不判）；写动作依赖普查前 stale 必重建。

## 1 · 现势事实（2026-12-27 03:0x）

树 .v=1973·order=1932·copj=2026（spread=94·只呈不判）·untracked_v=43·HEAD=dc90356c·anchor=0f520d37(run 51869279871)。普查预期 modules≈1973。

## 2 · 铁律（普查面）

零编译（禁 coqc/rocqworker·依赖面=纯文本正则解析——coqdep 裸调无 -Q 退化判例=本地 Require 正则+Kahn 自算为正形）·Set 仓只读·纯 python stdlib（禁 numpy/网络）·增量重建（src_md5 未变件跳过·索引每轮重建）·判词禁入库（库=事实面）。

## 3 · builder 合同（census_build.py）

- argv：`census_build.py --repo <repo> --live <live> --out <census_dir> [--incremental]`
- 产出五件（全 JSON·utf-8·ensure_ascii=False·indent=1）：
  - `census-meta.json`：
    ```json
    {"schema":"repo-census/1","census_head":"<sha 全串>","built":"<ISO>","modules":1973,
     "embedding":{"kind":"crc32-feature-hash-tfidf/1","dim":4096,"avg_nonzero":<n>},
     "dims":["identity","status","deps","statements","transparency","grade","header","identifiers","git","family"],
     "prev_md5":{"<stem>":"<src md5·增量账>"}}
    ```
  - `census-records.json`：`{"<stem>":{...record...}}`，record schema（逐字·开放加法）：
    ```json
    {"stem":"cwb_wall_rs12","path":"ConstructiveWorld_Live/cwb_wall_rs12.v",
     "registered":true,"order_row":"<order.txt 原行·无则 null>","family":"cwb",
     "bytes":12345,"mtime":"<ISO>","src_md5":"<md5>",
     "vo":{"exists":true,"mtime":"<ISO|null>","newer_than_src":true,"sidecar":true},
     "requires":[{"name":"C0_SetOrderQ","from":null}],"required_by":["<stems>"],
     "statements":{"thm_like":15,"def_like":45,"inductive":2},
     "transparency":{"qed_lines":52,"defined_lines":8},
     "grade":{"C":0,"M":2,"T":10,"unmarked":58},
     "header":{"five_field":5,"lines_total":9},
     "identifiers":["<定义标识符·cap 40>"],
     "git":{"birth":"<sha8>","last":"<sha8>","last_subj":"<首行·cap 90>"}}
    ```
  - `census-graph.json`：`{"edges":[["a","b"],...],"out_degree":{},"in_degree":{},"layers":[["<stems 第0层>"],...]}`
  - `census-inverted.json`：`{"<term>":["<stems·每 term cap 50·按 df 升序截断>"]}`
  - `census-vectors.json`：`{"idf":{"<term>":<idf>},"norm":{},"vectors":{"<stem>":{"i":[<bucket>],"v":[<val round4>]}}}`
- 解析正则（逐字·全席同源）：
  - Require：`^\s*(?:From\s+([\w.]+)\s+)?Require(?:\s+Import|\s+Export)?\s+(.+?)\.?\s*$`（逐行·names=group(2) split 空白）
  - thm_like：`^\s*(Theorem|Lemma|Corollary|Proposition|Example)\s`；def_like：`^\s*(Definition|Fixpoint|Function|Instance)\s`；inductive：`^\s*(Inductive|Record)\s`（均行首计）
  - transparency：`^\s*Qed\.` / `^\s*Defined\.` 行计数（不做逐语句配对·诚实简面）
  - grade：`GRADE:\s*([CMT])` 计数
  - header 五字段：前 30 行内 `Mission\s*\.` `Dependencies\s*\.` `Constructivity\s*\.` `Build\s*\.` `References\s*\.`（句点形正典·计数 present 0..5）
  - identifiers：`^\s*(?:Theorem|Lemma|Definition|Fixpoint|Corollary|Proposition|Instance|Record|Inductive|Function|Example)\s+([A-Za-z_][A-Za-z0-9_']*)`
- 终行（机械凭据）：`CENSUS-BUILT modules=%d edges=%d terms=%d secs=%.1f`
- 增量：`--incremental` 时 prev_md5 命中且现 md5 同→record 原样复用；graph/inverted/vectors 每轮重建（纯计算秒级）。

## 4 · query 合同（census_query.py）

- argv：`census_query.py --census <dir> [--k 8] <cmd> ...`
- 命令：`info <stem>`｜`deps <stem> [--closure]`｜`rdeps <stem> [--closure]`｜`impact <stem>`（下游闭包计数+样例≤50）｜`search <term...>`（倒排并集按 df 升序排）｜`family <prefix>`｜`vector <stem|带引号文本>`（cosine top-k）｜`stats`（全库卷：透明度/分级/认证覆盖 vo newer/族谱/无头件数）｜`--selftest`
- **每次调用首行**：`CENSUS-HEAD <sha8> fresh=<true|false>`（vs live HEAD·stale 披露不阻查询）
- `--selftest`：对每命令各≥1 机械断言（info 命中件有 requires 字段；impact 取 required_by≥1 的件计数≥1；search wall ≥1 命中；vector 查询返回 k 条带分数且分数∈[0,1]；stats 各计数≥0）；终行 `QUERY-SELFTEST pass=%d fail=%d`；**exit 0 当且仅当 fail=0**；纯 stdlib。

## 5 · 向量算法（逐字·全席同源·确定性跨运行）

1. tokenize=identifiers+family 词段：`_` 切分+camel 边界切分→lower→len≥3→停用词表 {require,import,theorem,lemma,definition,proof,qed,section,module,from,export,end,the,and,for,with} 剔除
2. tf=模块内词频；`idf=ln((N+1)/(df+1))+1`（N=modules·df=词的模块文档频）
3. 特征哈希：`h=zlib.crc32(token.encode('utf-8'))`；`bucket=h%4096`；`sign=+1 if ((h>>31)&1)==0 else -1`（**禁 python 内建 hash**——跨运行随机化）
4. `vec[bucket]+=sign*tf*idf`→L2 归一→稀疏存 `{i:[...],v:[...round4]}`
5. 查询文本同管线（tf=1·未见词丢弃）→稀疏 cosine∈[0,1]（负内积截 0）
6. embedding_kind 进位制：换制必须 meta.embedding.kind 升位+全量重嵌。

## 6 · 约束追加（OC-08..11·dated 追加进 constraints.json+check_organ.py·禁改 OC-01..07 现役形）

```json
{"id":"OC-08","name":"census-head-recorded","kind":"census","statement":"census-meta.json census_head is a full 40-hex sha equal to a commit in repo history"},
{"id":"OC-09","name":"census-coverage","kind":"census","statement":"records keys == live tree *.v stems (both directions zero delta) and modules count matches"},
{"id":"OC-10","name":"census-edge-symmetry","kind":"census","statement":"graph edges consistent: b in records[a].requires implies a in records[b].required_by, and out/in degrees match edge list"},
{"id":"OC-11","name":"census-vector-form","kind":"census","statement":"all vector buckets < meta.embedding.dim, L2 norms within 0.05 of 1, embedding.kind == meta declared"}
```
- **STALE 判词（census 类专用·新增第四判词）**：OC-08 检查 census_head==当下 HEAD 时不等→判 `STALE`（非 FAIL）——stale=披露态非违约态（动态仓现实）；exit 0 仍 ⟺ fail=0。checker 输出格式不变 `CONSTRAINTS pass=%d fail=%d pend=%d stale=%d`。

## 7 · 册档义务（普查席·册档）

- CHARTER dated 追加块：census 面登记（五面一炉+STALE 判词+pending 4 划完成）
- README：补 census_build/census_query/census/ 五数据件注记
- repo_pulse.py act 区增 `census_facts`：`{meta:<file_facts>, modules:<meta.modules 或 null>, fresh:<head==live head>}`——缺文件优雅降级；禁改本波已冻结形（stamp/probe_anchor/rx_index_facts）

## 8 · 纪律（承 RULES 全文+普查附加）

- 普查库=数据面：organ/census/ 五件不入 MANIFEST（craft 面=builder/query 两 py+本正典）
- 全库实建目标 <60s（1973 件纯文本解析预算）；超时=报告真实 secs 禁谎报
- 对外宣称面：modules/edges/terms 数以 CENSUS-BUILT 终行为准（机械凭据·禁自报另数）

—— SHARED-BRIEF-CENSUS-20261227 落盘 2026-12-27 · 接管席铸 · 全席唯一内容源 ——

## dated-correction 2026-12-27（checker#3 首轮两 FAIL 修补·append-only）

- **§5 tokenize 升 kind/2**：token 源=identifiers∪family∪**全文件标识符扫描 top-30**（`[A-Za-z_][A-Za-z0-9_']{2,}`·VERNAC 词表滤除）∪**stem 词段**；终备=非空兜底（空集注入 stem 本字）。动因=纯接口/驱动件（GaC*_Iface_*「zero proofs and zero definitions」、_drv_* 纯驱动）零语句→零标识符→零向量→OC-11 首轮真 FAIL。embedding.kind=`crc32-feature-hash-tfidf/2`（开放 schema 换制升位律遵行·全量重嵌）。
- **§6 OC-09 checker 域勘定**：对账域=Live 树（`<repo>/ConstructiveWorld_Live`）非仓根——首轮 checker#3 假 FAIL 根因=仓根杂散 .v（`releases/_mc2_close/base_probe/CW219probe.v`、`_gate7_work/*.v`）被扫入 live-only；builder 域（--live）与 checker 域必须同域。builder 侧零缺陷（records=1973==tree=1973 实证）。
- 判例蒸馏：**静态闸首红≠库伤——先验 checker 自身枚举域再动库**（判例 5「CI 错头≠实错」的 checker 形）；零语句件=向量检索天然盲区，token 源必须含全文件面。
