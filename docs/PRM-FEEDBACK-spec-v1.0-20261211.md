# PRM 反馈登记规范 v1.0（20261211·用户令：调用 PRM 好用/不好用/功能缺失/增订诉求 全部登记·随回传包回流·供 PRM 升级参考）

## 1 登记律（缺一=回执 PRM 面不全）

1. **每次 PRM 调用必留一行反馈**—— prm_pack／prm_route／prm_score／prm_ledger／盲评判读／L0 机械等价面（无 MCP 时的机械替代），**好用也要登记**（worked 行·防过修），坏用必附逐字证据（fail-loud 输出原样）。
2. **五类判定词**：`worked`（按设计生效）｜`broken`（按设计应生效而未生效·必附证据）｜`doc-gap`（行为正确但文档/报错误导）｜`missing-feature`（需要而未有）｜`feature-request`（增订诉求）。
3. **随回传包回流**：`PRM/feedback/feedback.jsonl`（一行一 JSON·schema 见 §2）——回传前 `python3 -I` 逐行 json.load 自验（坏行修后回流）。
4. **盲评律不因反馈破**：反馈只登记调用体验与诉求·禁在 feedback 行内写判读结论预期（ground truth 守恒）。
5. **工具缺失同律登记**：rocqwash MCP 78 面安装/调用中任何缺失/报错/版本漂移＝`missing-feature` 行（call_point 填 `mcp-install`）。

## 2 行 schema（九字段·严格）

```json
{"call_point":"prm_pack|prm_route|prm_score|prm_ledger|blind-judge|L0-mechanical|mcp-install|other",
 "rubric_ver":"R-PRM-1.2",
 "kind":"worked|broken|doc-gap|missing-feature|feature-request",
 "what":"一句话",
 "evidence":"path:line 或 命令+输出逐字",
 "suggestion":"增订/修改建议（worked 行可空串）",
 "seat":"席名",
 "actor":"线名-zt20e|zb21",
 "batch":"20261211"}
```

## 3 种子账（派发方已知十行·随包同源·贵侧可复用可补正）

见同目录 `seed-feedback.jsonl`——含：fail-loud 双实弹命中（worked）·evidence.file 契约病（doc-gap·报错措辞建议）·post_deltas 标量静默派生（doc-gap）·grade 高方差（missing-feature·候 v1.3）·Coq 语句面判读通道缺失（missing-feature·statement_probes Lean 门 19/19 UNPARSED 三雪见）·零申报毕业律命中（worked）·批量组包诉求（feature-request）·L2 升级件自动摘要（feature-request）·ledger 幂等（worked）·安装面待贵侧实装反馈（留白）。

## 4 与校准台账的分工

- `prm_ledger` 校准台账＝判读**准确率**数据（一致率/假绿/拒判）——不因本规范改变
- 本反馈账＝调用**体验与诉求**数据（好用/坏用/缺什么/要什么）——升级 PRM（v1.3/v1.4）时与校准三数并读
