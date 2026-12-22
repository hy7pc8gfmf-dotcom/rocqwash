# stable tag read-only verification record - 2026-12-23

Item U-6 (stable tag advancement closed loop, P2), wave RW-UPG5-20261223, seat
impl5-stablelog. Scope of this note: the verification-and-record leg only.
The tag itself was not written (INPUT U-6 Exclusion; SHARED section 0.2: the
in-wave rule is verify and record, never hand-edit; the advancement body
itself belongs to the selfheal mover after #260). The structured-log
increment on `.github/scripts/stable_channel.py` (three-cause refusal and
plan split, selftest 8 to 12 vectors) lands in the same lane commit.

## Baseline

Clone `D:/ComplexAnalysis/attn/_rw-upg5-20261223/clone`, branch
`feat/rw-upg5-20261223`, pinned head `2fd47095b002b9f44f7146b383bbc38d6db8a7b4`,
working tree clean at seat start. Liveness and values below are fresh
readings taken during this verification, not cached replays.

## The bridge fact that forces the bypass form

`git config --get-regexp 'url\..*\.insteadof'` reports, among others:

```
url.file:///D:/ComplexAnalysis/rocqwash.insteadof https://github.com/hy7pc8gfmf-dotcom/rocqwash.git
url.file:///D:/ComplexAnalysis/rocqwash.insteadof https://github.com/hy7pc8gfmf-dotcom/rocqwash
```

A bare `git ls-remote origin` from this machine therefore rides the local
file:// mirror, not the network. The mirror's own view right now:

```
git ls-remote file:///D:/ComplexAnalysis/rocqwash
2fd47095b002b9f44f7146b383bbc38d6db8a7b4  refs/heads/main
2e912fcc995a6196b50d68968f3631eba4baac18  refs/tags/stable
```

`2e912fc` is exactly the stale value the INPUT item cites as its original
evidence - the mirror lag is live and is the reason the verification below
clears `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` (the insteadOf table is
global) and rides the credential-embedded URL taken from the Set repo
remote at runtime. The token never touched disk and is redacted in every
line quoted here.

## git-face direct readings (red window at verify time)

Command form (credential URL held in a shell variable, never printed):

```
timeout 30 env GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null \
  git ls-remote --tags "$URL"
```

- Passes 1-2 (20 s cap, `--tags`): the pipeline reported rc 0 with zero
  refs. This was a piping artifact - the exit code captured was sed's, not
  git's; recorded here as corrected. Un-piped recapture shows the true
  state.
- Pass 3 (all refs, 20 s cap): same artifact, corrected below.
- Pass 4 (packet trace, 25 s cap) and pass 5 (final, 30 s cap, exit code
  captured before any pipe):

```
rc=128
fatal: unable to access 'https://github.com/hy7pc8gfmf-dotcom/rocqwash.git/':
Failed to connect to github.com port 443 after 21110 ms: Could not connect to server
```

Five direct attempts across the verification window, all connection
failures on 443 at about 21 s: the direct git face sits in a red window at
verify time. Per the network-operations discipline, liveness is judged on
the direct channel only, ghproxy is a fetch-side fallback and was not
used for a value verdict, and no pin or hosts surgery is performed from a
read-only verification seat.

## api-face readings (green throughout)

Token from the Set repo remote URL, read-only GETs, `Authorization` header
only:

| GET | HTTP | payload (fields quoted verbatim) |
|---|---|---|
| `/repos/hy7pc8gfmf-dotcom/rocqwash` | 200 | `full_name hy7pc8gfmf-dotcom/rocqwash`, `default_branch main`, `private false`, permissions `admin/maintain/push/triage/pull` all true |
| `/repos/hy7pc8gfmf-dotcom/rocqwash/git/ref/tags/stable` | 200 | `ref refs/tags/stable`, `object.sha 2fd47095b002b9f44f7146b383bbc38d6db8a7b4`, `object.type commit` |
| `/repos/hy7pc8gfmf-dotcom/rocqwash/git/ref/heads/main` | 200 | `object.sha 2fd47095b002b9f44f7146b383bbc38d6db8a7b4` |
| `/repos/hy7pc8gfmf-dotcom/rocqwash/actions/workflows/ci.yml/runs?branch=main&status=success&per_page=1` | 200 | run id `51137217300`, run number `772`, `head_sha 2fd47095b002b9f44f7146b383bbc38d6db8a7b4`, `conclusion success`, created `2026-12-22T18:32:38Z` |

The api face and the git face disagree about reachability while agreeing
about nothing else: the split signature (api alive, git connection-dead)
is the documented discriminator, and each face's verdict speaks only for
its own path.

## Verdict

1. The live current value of `refs/tags/stable` is
   `2fd47095b002b9f44f7146b383bbc38d6db8a7b4` (lightweight tag at a
   commit; api face HTTP 200). It equals live `heads/main` and the head of
   the newest successful main-branch CI run (number 772). The INPUT-era
   drift - stable far behind main - is closed on the live remote; the
   mover's own landing rule currently reads hold, and this value is a
   point-in-time reading (volatile by the wave law; re-read at use).
2. The `2e912fc` value cited in the INPUT evidence survives only on the
   local file:// mirror, which is one state behind on the tag. Any future
   verification on this machine must keep the bypass form or it will
   re-read the mirror.
3. The direct git-face leg of the prescribed `git ls-remote --tags`
   command was executed five times and sat in a red window throughout;
   the value verdict rides the api face (the same REST channel the mover
   itself uses). This is the explicit failure cause the INPUT acceptance
   asks the output to carry when the gate cannot be shown green from one
   channel alone.
4. Attribution limit, stated honestly: these reads cannot prove which
   writer moved the tag to its current value. The value coincides exactly
   with the mover's hold rule; in-run attribution is what the structured
   refusal/plan logging added this wave makes readable on the next move.

## What landed in the mover (same lane commit)

`_api` preserves the true HTTP status and keeps a bounded 500-character
response-body excerpt; `classify` names one of `no-permission` (401/403),
`condition-not-met` (422), `path-still-wrong` (404, the exact regression
RED-CI-04 guarded against) or `other`; the refusal JSON carries the closed
key set `action/reason/http_status/cause/api_message/schema`
(`rocqwash-stable-channel-refusal/1`) and every plan emission carries
`http_status/cause/api_message` inside the extended plan closed key set
(`rocqwash-stable-channel-plan/1`). The single-JSON stdout contract and
exit codes 0/1/2 are unchanged. Selftest: 12 vectors, 0 FAIL, rc 0
(`'/c/Program Files/Python313/python' -I -B .github/scripts/stable_channel.py
--selftest`), zero network, zero writes outside the process.
