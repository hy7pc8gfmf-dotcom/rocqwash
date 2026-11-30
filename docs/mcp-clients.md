# rocqwash MCP client wiring guide (docs/mcp-clients.md)

> Purpose.  A wiring walkthrough for any client that spawns or reaches the rocqwash MCP server (`tools/mcp_server.py`): the stdio spawn recipe, the HTTP transport face, the environment gate table, the restart-after-pull rule, the error-face quick reference, and the self-check anchors.
> Interface.  Document face. It walks the wire behavior that `docs/mcp.md` specifies; `docs/mcp.md` stays the single contract authority and the two documents are kept conflict-free by review. Capability true names take `docs/CAPABILITY-INDEX.md` as the single authority.
> Dependencies.  `tools/mcp_server.py`, `docs/mcp.md`, `tests/t_mcp_face.py`, `docs/CAPABILITY-INDEX.md`. No runtime dependency of its own (a document face).
> Evidence.  Every command in this guide was reproduced once in a clean shallow clone of main `f6e21073` (zero dirty files) on December 1, 2026; the transcripts quoted below are first-hand captures from that clone, including the ready lines, the error refusals, and the two self-check PASS verdicts.
> Exit-codes.  Not applicable to a document face; the rc values quoted are the observed exit codes of the commands shown.

## 1. Positioning

`docs/mcp.md` specifies the protocol contract: the wire format, the 74-capability schema table, and the security face. This guide is the wiring walkthrough that starts from an empty directory and ends with a serving server and a green self-check. It adds no contract of its own; where this text and `docs/mcp.md` appear to differ, `docs/mcp.md` governs.

The server is a single standard-library Python file with zero package dependencies. It serves one tool roster, loaded once at startup, over one of two transports (stdio by default, HTTP on demand, both in one process when combined).

## 2. The stdio spawn recipe

The default face is line-delimited JSON-RPC 2.0 on stdin and stdout. Spawn it and speak the three-method handshake:

```console
$ python tools/mcp_server.py
```

A client sends exactly one JSON object per line: `initialize`, then the `notifications/initialized` notification (no response), then `tools/list`. The three request lines, as sent in the clean-clone session:

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"wiring-guide-repro","version":"1.0"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
```

- `initialize` answers with `protocolVersion` (the server echoes the client-reported value; default `2024-11-05`), `capabilities.tools`, and a `serverInfo` block whose `repository` face carries `{value, basis}` fields measured at initialize time.
- `tools/list` answers with the full roster: **74 entries** at the measured HEAD, no pagination cursor.
- Diagnostics go to stderr only; stdout carries protocol lines. The ready line on stderr reads:

```text
rocqwash MCP stdio server ready: methods initialize/tools/list/tools/call; allow-net=False
```

stdin EOF exits the process with code 0, so a bounded client can drive one session per spawn.

## 3. The HTTP transport face

The `--http PORT` flag serves the same dispatcher over HTTP POST at `/mcp`:

```console
$ python tools/mcp_server.py --http 0
```

`0` binds an OS-assigned ephemeral port; the bound port is printed on the ready line. Captured ready line from the clean clone:

```text
WARNING auth-disabled: ROCWASH_MCP_TOKEN unset - the HTTP face answers unauthenticated POSTs (trusted-network-only binding; set the token to require X-ROCQWASH-TOKEN on every POST)
rocqwash MCP http server ready: POST http://127.0.0.1:61703/mcp (application/json, Mcp-Session-Id header per response); upload intake POST http://127.0.0.1:61703/upload (M-U11); stdio face not served; allow-net=False
```

A wire sample (the same JSON-RPC objects as the stdio face, one POST per call):

```console
$ curl -s -X POST -H 'Content-Type: application/json' \
    -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
    "http://127.0.0.1:61703/mcp"
```

The captured answer carried the same **74 entries** as the stdio face. Each response carries a `Mcp-Session-Id` header. The default listener address is `127.0.0.1` (local only); `--http-host` can widen it, and the help text warns that the endpoint performs no authentication, so it must never be exposed to an untrusted network - set `ROCWASH_MCP_TOKEN` and send `X-ROCQWASH-TOKEN` on every POST when any other host can reach the port. The HTTP-only upload intake at `/upload` is specified in `docs/mcp.md` section 5c (M-U11) and is not part of the MCP protocol face.

## 4. The environment gate table

The server reads these environment variables; every default denies or degrades honestly, nothing defaults to permissive.

| Variable | Default | Semantics (as implemented; `docs/mcp.md` is the authority) |
|---|---|---|
| `ROCWASH_MCP_ALLOW_NET` | unset = deny | The single network opt-in. Net-gated capabilities (`net_probe`, `ci_triage`, `pushci_status`, `sentinel_status`, the `claim_watch` live face, `source_fetch`, the `release_chain` publish faces, `net_diag`) answer a typed refusal unless it is `1`. The stdio ready line and the HTTP ready line both report `allow-net=False`/`True`. |
| `ROCWASH_HOME` | unset = unresolved | The pinned repository root: underlying CLIs resolve under it and the initialize `repository` version face measures against it. Unset, the execution faces answer a typed refusal naming the variable and the restart remedy (section 6), and the version fields carry the honest empty value with the basis naming the variable - never a guessed root. |
| `ROCWASH_MCP_TIMEOUT` | unset = the documented default | Per-call timeout for CLI-dispatching capabilities. |
| `ROCWASH_MCP_TASKS_TIMEOUT` | 1800 s | Default deadline for async task lanes (`tasks_*`); a timed-out task fails with the reason naming timeout. |
| `ROCWASH_MCP_HTTP_SMOKE` | unset = no socket | With `--selftest`, `1` lets the selftest ride one ephemeral loopback HTTP server for its smoke vector; unset, the selftest never opens a socket. |
| `ROCWASH_MCP_TOKEN` | unset = unauthenticated | The HTTP auth face: set, every POST must carry `X-ROCQWASH-TOKEN`; unset, the ready line prints the `WARNING auth-disabled` line and the binding stays trusted-network-only. |
| `ROCWASH_UPLOAD_DIR` / `ROCWASH_UPLOAD_LEDGER` / `ROCWASH_UPLOAD_MAX_BYTES` | `<ROCWASH_HOME>/uploads` on demand | The HTTP upload intake (M-U11) pin faces: directory, append-only ledger, byte cap. With no intake directory resolvable the server refuses loudly (the typed upload-dir-unresolved refusal), never guessing a write root. |
| `ROCQWASH_MEMORY_ROOT` | the CI-testable fixture default | Root of the `memory_list`/`memory_get` builtin read faces. |
| `ROCWASH_ROCQ` / `ROCWASH_COQCHK` | unset = PATH probe | The registered toolchain form for the proof-checking faces (`axiom_guard` and friends); without a resolvable toolchain they answer the honest typed skip (rc 111), judging nothing. |
| `ROCQWASH_ELICITATION_LOG` | `docs/elicitations.jsonl` under `ROCWASH_HOME` | Append-only log for elicitation outcomes. |

Two wiring consequences follow from this table. First, a fresh clone that spawns the server without `ROCWASH_HOME` still serves the full roster and the read faces that take explicit arguments; the faces that need a repository root say so in their typed refusals. Second, `allow-net=False` is the shipped posture: a client that needs a net-gated capability must set the opt-in deliberately, and the denial names the variable, so the gate is visible on the wire.

## 5. Restart after pull

The tool roster (`TOOL_SPECS`) is loaded once at process startup: `tools/list` is a static listing of those specs (no pagination, no re-read), and the `serverInfo.repository` face is measured at initialize time. A server process that stays up across a `git pull` therefore keeps serving the old roster and the old selftest digest even though the tree on disk has moved.

The rule: **after pulling new commits, restart the server process** before trusting `tools/list`, the schema faces, or the version face. A stale process is visible, not silent: its initialize-time `head_sha` basis names the measured commit, so a client that pins the version face can detect the stale pin.

For callers that want the staleness check enforced rather than observed, `--require-fresh` refuses to serve when the repository is behind the last fetched `origin/main` (or when the offset cannot be measured), exiting 1 with the refresh command; it is opt-in and default off.

## 6. Error-face quick reference

The JSON-RPC error codes, with the verbatim captured samples from the clean clone:

| Code | Meaning | Captured wire sample (trigger) |
|---|---|---|
| -32700 | Parse error | a line that is not valid JSON answers `{"code":-32700,"message":"Parse error: line is not valid JSON"}` with `id=null`; the loop keeps serving |
| -32600 | Invalid request | a line that is not an object or lacks a string `method` |
| -32601 | Method not found | `{"method":"resources/list"}` answers `{"code":-32601,"message":"Method not found: resources/list"}` - only the three methods exist |
| -32602 | Invalid params | `{"name":"no_such_tool"}` answers `{"code":-32602,"message":"Unknown tool: no_such_tool"}`; schema violations (missing required, wrong type, unknown key, a value starting with `-`) ride the same code |
| -32603 | Internal error | an unexpected server exception, traced on stderr; the loop continues |

Execution-level failures are not protocol errors: they answer `isError:true` results. The two most useful captured samples:

```json
{"isError": true, "text": "denied by default security face: capability 'net_probe' drives network or heavy tooling and is disabled unless the environment variable ROCWASH_MCP_ALLOW_NET=1 is set. See docs/mcp.md section 5 for the security face."}
```

```json
{"isError": true, "text": "capability 'doc_lint' cannot run: environment variable ROCQWASH_HOME is not set; set it to the rocqwash repository root and restart the server (docs/mcp.md section 4)."}
```

The first is the default-deny face of section 4; the second is the unresolved-home face. Both name their remedy on the wire, so a wiring fault is readable from the client without reading the server logs.

## 7. The self-check anchors

Two commands, both reproduced green in the clean clone, anchor the wiring:

```console
$ python -I -B tests/t_mcp_face.py
T-MCP-FACE SUITE SHELL PASS (18 probe groups, 74 capabilities, 37 live-call spot checks)
$ python tools/mcp_server.py --selftest
MCP-SERVER-SELFTEST PASS (roster 74 specs, name map complete, schema validation green)
```

`t_mcp_face.py` asserts the wire face end to end (the roster name map, the argument guard, the deny faces, live-call spot checks) and is the wiring correctness anchor: if a client can run this suite green in its own checkout, the checkout wires. The suite degrades honestly where a face cannot run: on the measured host the Rocq toolchain tier answered its typed honest-skip refusal (the negative vectors carried the assertion; the skipped leg is reported, never passed silently). `--selftest` runs the frozen interface-shape vectors and the dispatcher round-trip vectors with no service loop and no socket (unless `ROCWASH_MCP_HTTP_SMOKE=1`).

A green pair of anchors plus a 74-entry `tools/list` is the complete wiring receipt.