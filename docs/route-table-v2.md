# route-table-v2 (20261212)

skill_query NOT registered yet (roster=78, tools/mcp_server.py:288; reg steps in docs/skillmcp-derivations/decision.json). manifest md5 mismatch = stale = never served.
Call: skill_query(skill_id?|null=family-wide,mode? symptom-search|section-fetch|list|batch,query?,queries?<=8);unknown=SKILL-ID-UNKNOWN;zero-hit=NOT_FOUND;over-cap=CAP-EXCEEDED(8q*8hits*8lines=64).

## routes (top symptom route per skill; symptoms verbatim from manifests' symptoms fields; anchors=query_examples; fetch=manifest sections[].lines -> SKILL.md L-range)

1 coq-toy-replacement: 玩具证明要换成非平凡证明 -> s01
2 cw-ci-sop: 编译绿但提取爆·runner 掉线 -> s09 s02
3 cw-crossline-assets: 跨线资产区在哪 -> s01
4 cw-deep-mining: 旧难度判定还作数吗 -> s01
5 cw-dispatch-protocol: 任务书模板在哪复制 -> s30
6 cw-heavy-piece-joint: 这个 .v 要不要拆·首编太慢撞帽 -> s03 s05
7 cw-leafification: 文件太大要不要拆·拆完一叶还是红 -> s01 s02
8 cw-paper-sop: 论文语句能不能自己改写 -> s02
9 cw-recursive-sop: 跑完一票不停 -> s01
10 cw-tail-supply: vm_compute 编译爆炸 -> s06
11 cw-wf-dispatch: 外发包有哪几件 -> s01
12 rocqwash-mcp-calling: 要调 rocqwash 工具面从哪开始 -> s01
13 rocqwash-net-ops: git ls-remote failing·API 000·hosts 死钉 -> s01 s02

## batch (<=8)

`skill_query(mode:"batch",queries:[{q:"这个 .v 要不要拆"},{skill_id:"cw-ci-sop",q:"编译绿但提取爆"},{skill_id:"rocqwash-net-ops",q:"API 000"},{q:"拆完一叶还是红"}])`

## frozen head

S1-S13: docs/skillmcp-derivations/ADJUDICATION-skillmcp.md L125-166 + behavioral_lines[] per manifest. Read before acting.
