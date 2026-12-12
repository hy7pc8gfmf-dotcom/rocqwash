# INSTALL

> Scope note (2026-12-12): this file did not exist in the repository and was
> minted by the install/hooks seat carrying the **hooks chapter only**
> (bak-first registered as a new-file mint: no prior object to back up).
> Other installation chapters belong to their owning seats and are out of
> this chapter's scope.

---

## Chapter: Hooks — `#token` live coordination hook (UserPromptSubmit)

What it does: on every submitted prompt that starts with a `#token`, the hook
emits the coordination context block (task card + `mcp__rocqwash__task_intake`
call instruction + zeroth-step four gates + channel proposal + human-stamp
flags) into the conversation. No token -> passthrough, zero mutation.
Unknown token -> non-blocking WARN with the closest token names. The hook
never blocks a prompt and never exits 2; on internal error it downgrades to a
WARN (fail-open). Details and behavior contract:
`install/hooks/README-hooks.md`.

Files involved:

- `install/hooks/rwf_live_hook.py` — hook script (pure stdlib, zero network)
- `install/hooks/tokens.json` — token registry (regenerate with
  `python -I install/hooks/emit_tokens_registry.py`)

### Registration snippet (workspace scope: `<repo>/.zcode/config.json`)

Configuration-file hooks are disabled by default; `hooks.enabled: true` is
required or nothing fires. `type: "process"` runs an argument vector without
a shell, which is the portable choice on Windows.

```json
{
  "hooks": {
    "enabled": true,
    "events": {
      "UserPromptSubmit": [
        {
          "matcher": "^\\s*#",
          "hooks": [
            {
              "type": "process",
              "command": "python",
              "args": ["-I", "D:/ComplexAnalysis/rocqwash/install/hooks/rwf_live_hook.py"],
              "timeoutMs": 10000,
              "statusMessage": "rwf live token hook"
            }
          ]
        }
      ]
    }
  }
}
```

Notes on the snippet:

- The matcher is a case-sensitive regex against the prompt text. `^\s*#`
  fires on any leading `#`, so misspelled tokens also reach the script and
  get the WARN + suggestion list (decision point
  `token-unknown-or-misspelled=warn`). Omitting the matcher entirely also
  works (fires on every prompt; the script itself passes token-less prompts
  through with zero output, at the cost of one process spawn per prompt).
- User scope alternative: the same `hooks` block inside
  `~/.zcode/cli/config.json` (applies to every workspace).
- Adjust the absolute script path to your checkout.
- The hook emits strict single-key JSON (`additionalContext`); empty output
  on the passthrough path is valid.

### Verify the installation

```
python -I install/hooks/rwf_live_hook.py --selftest        # 10 vectors, rc0
printf '{"prompt":"#live CI went red again"}' | python -I install/hooks/rwf_live_hook.py
printf '{"prompt":"no token here"}' | python -I install/hooks/rwf_live_hook.py   # expect 0 bytes, rc0
```

Then fire one `#token` prompt in a live session and read the hook record in
the ZCode log (source, outcome, duration) to confirm the event fired and the
output passed schema validation.

### Lane-host degraded mode (token resolved by the host)

When the prompt is dispatched by a lane host (dispatcher seat, workflow
shell) that already consumes and resolves the leading `#token` itself, do
**not** install this hook on that lane: the host parses the token and injects
the coordination context directly, and a second resolution layer would be
redundant. Compatibility is preserved either way:

- the host strips or keeps the token — if a prompt still reaches the hook
  with a leading token, the hook answers from the same `tokens.json`
  registry, so host and hook never disagree about the token table;
- the hook also accepts plain (non-JSON) stdin, so a host that pipes the raw
  prompt text gets identical behavior;
- token-less prompts pass through untouched (zero stdout, exit 0), so lanes
  without tokens pay nothing.

This degraded-mode agreement ("the token is resolved by the host") is the
supported configuration for lane-hosted runs; the hook registration above is
the supported configuration for interactive sessions.
