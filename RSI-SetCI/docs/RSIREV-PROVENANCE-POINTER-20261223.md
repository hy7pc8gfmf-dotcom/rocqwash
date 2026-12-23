# RSIREV provenance pointer (2026-12-23 · GAP-[RWUPG4]-[15] closure)

Purpose.  Closes the gap that the RSIREV diff self-attestation cited in
  `RSI-SetCI/docs/CANON.md` (the 20261222 RSIREV revision block) dangles
  out of the repository: from inside the clone, that append was verifiable
  only by the md5 delta of the canon face, not by the cited receipt.  This
  file is the dated pointer note; it changes no pinned byte (the canon
  face stays at its re-pinned value, see the anchors.json 2026-12-23
  amendment).

The two cited out-of-repo facts, named at their real on-disk paths:

1. Content-unique source: `D:/CI/RSI-SetCI/waves/SHARED-BRIEF-RSIREV-20261222.md`
   (the craft library outside the repository; presence re-verified on
   2026-12-23, byte-level read, zero network).
2. The wave receipts the canon block cites live in the living home
   `D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/rsirev-20261222/`
   (`R3-canon-append.md` is the R3 canon-append receipt the block's
   "receipt-R3-canon.md" wording points at; the directory also carries
   `R2-rx192021-append.md`, `R5-handoff-append.md`, `R5-usage-append.md`,
   and `R3-canon-append-verify.py`).  The living home is read-only
   forever for the repository (home↔repo precedence, GAP-[RWUPG4]-[19]);
   it is never edited from a repository seat.

The in-repo verification basis (what the clone can check without either
external path): the canon append is the md5 delta of
`RSI-SetCI/docs/CANON.md` from the pre-append value `164d48ef`
(self-recorded in the block) to the live re-pinned value `32eb02dd`
(the anchors.json 2026-12-23 amendment re-pins `docs/CANON.md` to the
live bytes and thereby clears the block's own "recompute deferred"
record: the re-measured pin and the live face now agree).

Owner: impl4-batchD-rsi (RW-UPG4-20261223 wave).  Registry reference:
`design/gaps.md` GAP-[RWUPG4]-[15] (recon rec4-rsi.json rsi-[1]).
