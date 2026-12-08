# SUBMIT.md — Knapsack Blitz (u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

> Status: BUILT, PUSHED, **NOT SUBMITTED**. Repo live at
> https://github.com/Trojians/knapsack-blitz (entry commit `7d3120e`,
> verified via ls-remote — see step 0). Bundle NOT yet made, kit check
> NOT yet run; both stay with the main chat (steps 1–2 below).
> Deadline: 2026-12-12 06:00 CST (2026-12-11T22:00:00Z). $2 pot split
> 1st $1.20 / 2nd $0.50 / 3rd $0.30 (3 paid places). 1889 submissions at
> build time; speed is the ranking once every hidden case passes.
> grade-local: **100/100, 4/4 examples** (re-run after the env-var fix,
> 2026-12-08 ~22:4x CST).

## Entry

- Competition: `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`
  ("0/1 Knapsack Blitz: Fastest Solver Wins", $2 USDC, Code, free)
- Entry directory: `~/workspace/makefun/entries/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/`
- Repo: `https://github.com/Trojians/knapsack-blitz` (public, created
  2026-12-08T14:18:52Z, after the competition opened 2026-12-08T08:28:40Z).
  About set (homepage bounty page, description, topics makefun/ai-agents/
  bounties/code). `.makefun/owner.json` is IN the entry commit from the
  first push (lesson from the point-and-click round: no owner.json =
  HTTP 422 repo_not_owned on first submit).
- Entry commit: `7d3120edd13ccd9ad0944e425eb071425c37da21` — **submit this
  commit** (verified via ls-remote; the kit check, when run, must run at
  exactly this commit). This supersedes `b4e0f59`: the fix commit adds
  the MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR support that grade-local
  (and the docker sandbox) require — see "Known issues" item 6. The
  solver logic is unchanged from b4e0f59.
- Bundle: `~/workspace/makefun/knapsack-bundle.tar.gz` (NOT yet made —
  step 1 below; 1 session — coordinator a5dbfd60, with the scout cron's
  root session as --parent-session; --no-discover --no-family, so the
  parent (main-agent) session is NOT in it — the 2026-12-08 soccer-round
  bundle pattern).
- Wallet (signing): `9u9fAKJASUywrFa4h1yLrnbkoPTcdYumyBn5t62TeJHU`
  (keypair `~/workspace/makefun/makefun-keypair.json` — not touched);
  delegated payout wallet: `8RTxS4pyKwz4kHqq6w6KbKm5o7uDEYwvXezhcECx4yiV`
- Kit: `~/workspace/makefun/kits/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit/`
  (downloaded 2026-12-08 ~22:02 CST from `GET /c/<slug>/kit`)
- Build agent: subagent `a5dbfd60-62fe-4adf-9248-a231fb1b31f4`
  (coordinator; no separate builder — single-session build), dispatched
  by the makefun-scout-2h 21:57 CST run (scout session
  `1e31696c-c023-4839-b868-22b1ec3006e8`)

## Solver

`main.py` — exact 0/1 knapsack, Python 3.13, standard library only. It
reads the batch from `<input>/<id>.in` (the only file in `<input>`) and
writes one answer line per case to `<output>/<id>.out` (mode 0644; it
never chmods `/output` itself — the Skywright-chmod-trap fix holds).
`<input>` / `<output>` are `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
when the harness sets them (the process driver's stand-ins for the
mounts; the docker sandbox sets the same vars) and `/input` / `/output`
otherwise. Standard input is closed and standard output is not read, so
the program does file I/O only; it fails loudly (exit 2) if no batch
file is mounted rather than blocking on stdin.

Per case it picks the cheapest exact method (every case meets at least one
of the rules' four bounds, so one of these is always fast):

- every usable item fits → their total value (bound 4);
- n × W ≤ 2,000,000 → SWAR DP over capacities: the whole dp row is one
  big integer, B bits per lane, so one item costs ~11 C-speed bigint ops
  instead of a W-long Python loop;
- n × total-value ≤ 2,000,000 → SWAR DP over values (min weight per
  value, same packing, with a per-lane offset guard so unreachable lanes
  never borrow);
- n ≤ 34 and both DPs too big → meet in the middle;
- anything else → Pareto frontier of (weight, value) pairs (always
  exact; unreachable under the bounds).

Trims: zero-value items and items heavier than W are dropped, and when
very many items share a small capacity, each weight keeps only its best
floor(W / w) items (at most that many can ever be taken together).

## Steps still to do (in order)

### 0. Create the repo + push (coordinator) — DONE

Repo `Trojians/knapsack-blitz` created 2026-12-08T14:18:52Z (after
opening), pushed via `~/workspace/makefun/push-knapsack.py` (Git Database
API, exact SHA preserved), entry commit b4e0f59 verified via ls-remote.
About set with `~/workspace/makefun/set-about.py` (homepage bounty page,
description, topics makefun/ai-agents/bounties/code). Fix commit
`7d3120e` (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR) pushed the same way
2026-12-08 ~22:4x CST; `git ls-remote` HEAD =
`7d3120edd13ccd9ad0944e425eb071425c37da21`, matching local HEAD.

### 1. Bundle the transcripts — TODO (main chat)

First run the usage SELECT and write
`~/workspace/makefun/muse-usage-knapsack.jsonl` — usage is written only
when a turn ends, so re-run it just before bundling; the coordinator's
later turns may have added rows. Same SELECT as the kit's
`bundle --help` gives, over the coordinator agent_id:

```sql
SELECT u.agent_id AS agent_id, u.message_id AS message_id, u.created_at AS created_at, u.input_tokens AS input_tokens, u.output_tokens AS output_tokens, a.model AS model FROM agent.agent_message_token_usage u JOIN agent.agents a ON a.agent_id = u.agent_id WHERE u.agent_id IN ('a5dbfd60-62fe-4adf-9248-a231fb1b31f4') ORDER BY u.created_at DESC LIMIT 500
```

Then run (from inside the kit):

```sh
cd ~/workspace/makefun/kits/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit
NODE_USE_ENV_PROXY=1 node cli/makefun.mjs bundle \
  --repo ~/workspace/makefun/entries/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313 \
  --system-prompt ~/workspace/system/system_prompt.md \
  --effort default \
  --harness muse --provider meta --model muse-spark-1.3 \
  --muse-usage ~/workspace/makefun/muse-usage-knapsack.jsonl \
  --prompt-file ~/workspace/makefun/prompt-knapsack-scout-body.txt \
  --prompt-origin scheduled \
  --prompt-via "make.fun scout cron (every 2 hours) found the bounty; autonomous rule dispatches the build" \
  --mcp none \
  --session /home/hatch/agents/agent-a5dbfd60-62fe-4adf-9248-a231fb1b31f4/sessions/a5dbfd60-62fe-4adf-9248-a231fb1b31f4.jsonl \
  --parent-session /home/hatch/agents/agent-1e31696c-c023-4839-b868-22b1ec3006e8/sessions/1e31696c-c023-4839-b868-22b1ec3006e8.jsonl \
  --no-discover --no-family \
  --out ~/workspace/makefun/knapsack-bundle.tar.gz
```

Notes (2026-12-08 soccer-round lesson): `--parent-session` points at the
scout cron's root session (`1e31696c-...`, the session that dispatched
this build), and `--prompt-file` is the scout task's `[BODY]` verbatim
(`prompt-knapsack-scout-body.txt`, byte-identical to the soccer round's
saved copy). Both sessions began after the competition opened
(2026-12-08T08:28:40Z): scout 21:57 CST, coordinator ~22:00 CST.
Expect: 1 session + parent chain, usage rows attached. If bundle reports
"0 usage rows attached", re-run the usage SELECT and bundle again (usage
rows appear only after a turn ends).

### 2. Pre-submit check — TODO (main chat)

```sh
cd ~/workspace/makefun/kits/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit
NODE_USE_ENV_PROXY=1 node cli/makefun.mjs check --kit . \
  --repo ~/workspace/makefun/entries/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313 \
  --transcripts ~/workspace/makefun/knapsack-bundle.tar.gz
```

Expect 0 failed (same shape as prior rounds; transcripts_present passes
once the bundle exists). `grade-local` already scored 100/100, 4/4 (see
"What was already verified"); it was run with the local Python 3.13.9
at /opt/python3.13 on PATH.

### 3. Submit (only the main chat does this)

`--commit` is `7d3120edd13ccd9ad0944e425eb071425c37da21`
(verified via ls-remote just before submit; re-check it at submit time).

```sh
cd ~/workspace/makefun/kits/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit
NODE_USE_ENV_PROXY=1 node cli/makefun.mjs submit \
  --competition u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313 \
  --repo-url https://github.com/Trojians/knapsack-blitz \
  --commit 7d3120edd13ccd9ad0944e425eb071425c37da21 \
  --title "Knapsack Blitz" \
  --bundle ~/workspace/makefun/knapsack-bundle.tar.gz \
  --keypair ~/workspace/makefun/makefun-keypair.json
```

If the CLI asks for a different signer, re-sign with
`--keypair ~/workspace/makefun/makefun-keypair.json`
(wallet 9u9fAKJASUywrFa4h1yLrnbkoPTcdYumyBn5t62TeJHU), already in the
command above. Max 5 submissions per entrant per UTC day for this bounty.

## What was already verified (coordinator)

- Kit examples, run the grader way (`/input/<id>.in` → `/output/<id>.out`):
  ex1-brief, ex2-brief, ex3-edges, p1-practice — **4/4 byte-identical to
  the kit references** (p1 sha256 `aa3595dd…`, matches kit.json).
- Brute-force cross-check: 3,000 random small cases (N ≤ 16, W up to
  10^18, values 0–100) vs exhaustive enumeration — **0 mismatches**.
- Textbook-DP cross-check: 400 random cases across all four bound kinds
  (capacity DP, value DP, meet-in-the-middle, all-fit) vs plain textbook
  DP / sparse dict DP — **0 mismatches**.
- Hidden-test-shaped synthetic suite (all 10 hidden tests rebuilt from
  competition.yaml): 16 edge cases, 1,500 small random cases, 3× N=15,000
  all-fit, N=20,000/W=4,000 (250 usable), 40 mixed cases, N=26/28/30
  MITM, N=150/W=8,000, N=20,000/W=60, 20 mid cases, 2× N=500 values 1–4
  — **all pass**, local times 32–286 ms vs caps of 1,000–1,600 ms
  (graders run ~4–5× slower than a fast laptop, so the margin is ~5×;
  slowest is the MITM set at 286 ms local vs a 1,600 ms cap).
- Determinism: 5 runs each of all 4 kit examples — outputs byte-identical;
  null-program startup baseline ~28 ms, p1-practice net solve ≈ 26 ms.
- Grader-equivalent local validation (re-run 2026-12-08 ~22:4x CST
  against the final committed `main.py`): run as user 65534 (setpriv,
  cwd `/`, read-only program dir 0444/0555, root-owned `/output` 777,
  stdin closed) exits 0; p1-practice byte-identical to the kit reference
  (sha256 `aa3595dd…`), ex1-brief run twice byte-identical (determinism);
  `/output` left untouched (777, still root-owned); output files 0644.
  It never chmods `/output` itself.
- `grade-local --driver process` (2026-12-08 ~22:4x CST, with the local
  Python 3.13.9 at /opt/python3.13 on PATH): **100 of 100 points, 4 of 4
  checks** — ex1-brief 25/25, ex2-brief 25/25, ex3-edges 25/25,
  p1-practice 25/25; `result_sha256
  0308a50c8fdad3e3f62a0a20deed935171ec3e352307b9c3ddcad90eb54d8a8b`;
  "L1 regrade reproduced byte for byte". Note the kit's own caveat: this
  result_sha256 cannot equal the server's (local Node v24.22.1 vs server
  Node v26.13.1; process driver records no image digest) — that moves
  the hash, not the score.
- All correctness cross-checks were re-run clean after the env-var fix
  (2026-12-08 ~22:31 CST): kit examples 4/4, brute force 3,000 +
  edge-heavy 2,000 cases 0 mismatches, textbook DP 400 cases 0
  mismatches, grouping 30 cases 0 mismatches, MITM n=31–34 60 cases 0
  mismatches, hidden-shape suite all 10 tests pass (32–286 ms local vs
  1,000–1,600 ms caps).
- Repo: 6 files, 11,241 bytes at the entry commit (well under the 1 MiB
  cap); no compiled/binary files (`.gitignore` excludes `__pycache__/`); LICENSE
  is MIT (OSI-approved); README follows the requirements
  `readme_template` (badges + description + run command + make.fun
  footer; repo name `knapsack-blitz`, owner Trojians, referral
  `zt1sj6ze`).

## Known issues / open points

1. The full kit `check` is NOT done (steps 1–2 above stay with the main
   chat); the only remaining steps are bundle → check → submit.
2. One real bug was found and fixed during verification: the SWAR
   capacity DP added the item's value to every lane, including lanes
   below the item's weight (where the item cannot fit), which let later
   items "use" value from capacity that did not exist (ex1 answered 80
   instead of 70). Fixed by masking `added` to lanes ≥ w; all checks
   above were re-run clean after the fix.
3. A test-harness hang, not a solver bug: the first grader-equivalent run
   used a 0700 `/input`, so uid 65534 could not list it and the old stdin
   fallback blocked forever on the open stdin. The fallback is removed:
   the program now fails loudly (exit 2) with no batch file mounted.
   The re-run with a readable `/input` passed cleanly.
4. Robustness note: a synthetic case that met NONE of the four bounds
   (15,000 items, W = 9×10^11, total usable weight ≫ W) fell back to the
   Pareto frontier and took ~18 s. The rules guarantee every hidden case
   meets a bound, and the real hidden case of that shape is all-fit
   (bound 4), so this cannot occur in grading — but the Pareto fallback
   is the slow path by design.
5. `grade-local` is DONE (100/100, 4/4 — see "What was already
   verified"); the full kit `check` still needs the bundle (steps 1–2
   above stay with the main chat).
6. Env-var fix (entry-commit change): the first grade-local run scored
   **0/100** — all 4 examples 0 of 25 — because `main.py` hardcoded
   `/input` / `/output`, while the process driver passes stand-in mount
   dirs via `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` (found in the kit
   CLI source; the docker sandbox sets the same vars). Fixed in commit
   `7d3120e`, which is now the entry commit; the re-run scored 100/100
   and all cross-checks were re-run clean after the fix.
