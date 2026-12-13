# prm-anchor-external-v1 - the PRM scorer's external-anchor face (review recommendation #2).

Ticket: review recommendation #2: PRM self-hosting results cite in-repo ledgers only; unit u3 ships the minimal external-anchor face.
Statement faces: tools/prm_score.py (the `--anchor-source` option family and the additive `anchor` block); this doc; NETRED backoff shared from tools/_http_backoff.py; netrc/redirect conventions parallel to tools/ci_triage.py.
Command: python3 -I tools/prm_score.py --selftest (entry gate; anchor vectors VA1-VA12 are canned-payload only, zero live calls)
Registry: none (no new tool file; the count_guard 94-pinned tools/ count is untouched)

> Purpose.  One objective outside referent so self-hosting results are no
>   longer certified only by the same in-repo ledgers that produced them:
>   with `--anchor-source gh-actions`, ONE score dimension (agreement) is
>   re-derived for decided rows carrying `run_id` from this repository's
>   GitHub Actions run conclusions, with full provenance in an additive
>   `anchor` block.  On any API failure: anchor-unavailable, never an
>   invented number.
> Interface.  `--anchor-source gh-actions` (only family member v1) +
>   `--anchor-repo` / `--netrc` / `--anchor-timeout` / `--anchor-retry-max`
>   / `--anchor-max-runs`; all prior flags keep their exact semantics;
>   without `--anchor-source` the output bytes are unchanged.
> Dependencies.  Python 3 stdlib; tools/_http_backoff.py pure functions;
>   the netrc machine github.com token; one `git remote get-url origin`
>   query for repo resolution.  Opt-in path only.
> Evidence.  VA1-VA12 canned vectors: anchored agreement exact + sum identity;
>   unavailable-on-404 with pure counts untouched; credential-free two-hop
>   redirect; 429+Retry-After backoff; unjudgeable conclusions named; rc2
>   usage; byte-determinism; request cap; zero-run-id null; repo/netrc
>   failures at rc0.
> Exit-codes.  0 score emitted (anchor-unavailable is data: status unavailable
>   + reason + null dimension, rc stays 0); 9 input red (unchanged rows
>   validation); 2 usage error (unknown family value, --anchor-source without
>   --rows, negative retry cap / non-positive timeout / cap below 1).

## Problem

Review recommendation #2: every number the PRM self-hosting workflow produced
was certified by in-repo ledgers only - the scorer, router, packer and ledger
form a closed reference loop. The minimal honest fix is one outside anchor:
GitHub Actions run conclusions and durations are objective facts about the
repository that no PRM face produces.

## Option family (v1)

    --anchor-source gh-actions      the only family member in v1 (unknown values are rc2)
    --anchor-repo OWNER/REPO        default resolution: flag, then the
                                    GITHUB_REPOSITORY env (set automatically
                                    inside Actions), then `git remote
                                    get-url origin` parsed by shape
    --netrc P                       machine github.com password token
                                    (default ~/.netrc; the value is never
                                    echoed anywhere)
    --anchor-timeout S              per-request seconds (default 30)
    --anchor-retry-max N            403/429/5xx backoff cap (default 3)
    --anchor-max-runs N             distinct-run request cap (default 50)

Rows may carry an optional `run_id` (positive int or non-empty string). The
pure path ignores it; the anchor path fetches
`GET /repos/{repo}/actions/runs/{run_id}` for the distinct run ids of DECIDED
rows only (a refusal has no objective direction to check).

## NETRED rules honored

- Rate limits: 403/429/5xx retry with exponential backoff through the shared
  tools/_http_backoff.py pure functions (base 2s, cap --anchor-retry-max; a
  parseable Retry-After second count replaces the delay; HTTP-date is not
  guessed). Exhaustion or a 4xx semantic error lands anchor-unavailable.
- Two-hop redirects: automatic redirects are disabled; a 30x Location is
  re-GET manually as hop 2 with NO Authorization header (forwarding the token
  to a redirect target is the credential-leak face tools/ci_triage.py
  live-probed on the logs endpoint). A hop-2 redirect or a missing Location
  lands anchor-unavailable - no unbounded chase.
- Request economy: one GET per distinct run id, capped by --anchor-max-runs;
  over-cap runs are named in anchor.notes, never fetched silently.

## Objective mapping (frozen)

| conclusion | objective label |
|-----------------------------------|------------------|
| success | true |
| failure / timed_out / startup_failure / action_required / cancelled | false |
| neutral / skipped / stale / null (in-flight) / unknown string | unjudgeable |

Unjudgeable runs shrink the anchored denominator BY NAME (each literal
conclusion is named in anchor.notes); objective truth is never guessed.
Durations are recorded per run (`duration_seconds` from started_at/completed_at,
missing/unfinished -> null, negatives clamp to 0 - the ci_triage convention).

## The wired dimension

`anchor.counts.agreement` re-derives the agreement dimension for anchored rows
from the run's objective conclusion instead of the stated label: MATCH on an
objectively-true run or MISMATCH on an objectively-false run agree; the other
two cells are anchor.counts.false_green / false_cut. All pre-existing keys
(counts, per_label, summary, per_route) keep their exact stated-label
semantics; the summary shape is frozen.

## Provenance block shape

    "anchor": {source, family_version, repo, repo_source (flag|env|git-origin),
               endpoint, token_source ("netrc:github.com@<path>", no value),
               status (anchored|unavailable), reason, dimension ("agreement"),
               agreement, counts {rows_with_run_id, anchored_rows, agree,
               false_green, false_cut, agreement, unjudgeable_rows,
               malformed_run_id_rows, non_decided_rows},
               api {requests, redirect_hops, backoffs, runs_requested,
               runs_unfetched_cap, retry_max, timeout_s, max_runs},
               runs {<run_id>: {status, conclusion, judgeable, objective_label,
               duration_seconds, rows_anchored}}, notes [sorted]}

Counts of the caller's own input (rows_with_run_id, malformed_run_id_rows,
non_decided_rows) stay real even when the API never answers; every
API-derived number goes null on unavailable. The `anchor` key exists only
when --anchor-source is given.

## Determinism law

The default path remains a pure function of the rows bytes (no network, no
subprocess, no wall clock) - existing byte-contracts are unchanged. The
anchor path is opt-in; its output is a pure function of rows bytes + anchor
payload bytes at run time (VA8 pins byte-determinism on identical canned
payloads). time.sleep runs only inside backoff waits, never in the output.
