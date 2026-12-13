# OKF Wiki Roadmap

Project history, plan, and operational log. README carries the short phase list and status; this file carries the detail: events, bugs, conflicts, decisions, and their resolutions.

## Phase status (mirror of README)

- Phase 0 — Project foundation — done
- Phase 1 — Offline core — done
- Phase 2 — Initial vault bootstrap and reference ingestion — done
- Phase 3 — Project documentation and handoff standard — done
- Phase 4 — Curated knowledge workflow — done
- Phase 5 — Quartz WebView — done (merged, pushed, service active)
- Phase 6 — Human editing and private sync (Obsidian, vault remote) — done (merged, pushed)
- Phase 7 — Infrastructure and remote access — done (merged, pushed; timer + serve live)
- Phase 8 — Migration and routine maintenance — done (merged, pushed; migration executed, timers + watcher live)

## Phase 4 plan (approved 2026-12-10)

Scope: exercise the curated knowledge workflow end to end on the real vault.
Constraint: curated pages must be extensive, well-documented wiki pages with interlinks, sufficient for future use.

Steps:
1. Installer hygiene — ignore `graphify-out/`, create this ROADMAP.md, fix README drift.
2. Baseline CLI verification in a scratch vault copy (/tmp, not the real vault).
3. Define curated page conventions (frontmatter, layout, links, naming).
4. Author 6 curated pages:
   - concepts/open-knowledge-format.md
   - concepts/knowledge-provenance.md
   - concepts/raw-vs-curated.md
   - entities/pi-llm-wiki-okf.md
   - entities/hermes-llm-wiki-skill.md
   - notes/phase4-open-questions.md
5. Exercise write path: index rebuild, `update --touch-generated`, `update --dry-run`.
6. Verify search/index/lint/provenance; fix bugs found; raise improvements/conflicts separately.
7. Update README (short status + pointer to this file), commit, handoff.

Decisions (from review):
- Installer changes committed directly to `main` after approval.
- `graphify-out/` added to `.gitignore`.
- ROADMAP.md holds detailed history; README keeps a simple phase/status list.
- Bugs found during verification: fix in installer. Improvements/conflicts: raise and resolve later, not silently.
- Commit to `main` directly (no worktree) for this phase.

## Operational log

### 2026-12-10 — Phase 4 kickoff

State observed at start:
- installer `main` @ `56189ab`, `origin/main` at same hash, working tree had untracked `graphify-out/` (generated locally 2026-12-09, 419 nodes / 699 edges).
- README §7.1 recorded `origin/main` as `93b7426` — stale by one commit.
- vault `main` @ `9cde26d`, clean, no remote, `raw/` 5 sources, `curated/` empty.
- Graphify run exists but is not part of the install path.

Action: created this ROADMAP.md; proceeding with Step 1 (scratch verification).

### 2026-12-10 — Step 1: baseline CLI verification (scratch copy)

Method: `cp -a` of the vault to `/tmp/okf-verify-vault`, `git init` there, ran the CLI against it with `OKF_WIKI_VAULT`. Real vault untouched.

Verified working:
- `status` — reports raw/curated counts and git branch correctly (branch shown as `master` in scratch).
- `search okf` — returns the 5 auto-generated curated index files; `search "Test Page"` returns page path, title, description. Search indexes `index.md` files too (they contain the query term); no ranking, plain substring match, path-sorted.
- `lint` on empty vault → 0 problems, exit 0. With a deliberately bad page (broken link + nonexistent provenance + REVIEW marker): reports all three, exit 1. Frontmatter `type` check exists; `index.md` files are treated as concepts by `load_bundle`? — no: lint said "Curated pages checked: 1" with only the test page present, so index files are excluded as reserved. Good.
- `index` rebuild — regenerated `curated/<dir>/index.md` preserving manual content outside the `okf:auto-index` marker block; added the page to auto-index. `Changed: 0` on no-op rerun, `Changed: 1` after adding a page.
- `update --dry-run` — prints planned steps, touches nothing.
- `update --touch-generated --message ...` — commits (`git add -A`) with the message, updates log, rebuilt indexes, `generated.at` bumped.
- `diff` — read-only, correct.

Bugs / sharp edges found (none blocking Phase 4 content work):
1. `okf_update.py` (and `okf_ingest.py`) commit with `git add -A` — any unrelated uncommitted files in the vault get swept into the ingest/update commit. For the vault flow this is probably intended, but it is wider than "the complete operation" the README claims. Candidate fix: `git add` only the paths the operation touched, or document the behavior. Logged as an improvement, NOT fixed yet (per decision: fix bugs that break the workflow; raise the rest).
2. `update --touch-generated` only bumps `generated.at` if the `generated` mapping already exists — silent no-op otherwise (no warning). Minor.
3. `okf index` output is not idempotent w.r.t. leading blank lines — the auto-index block starts with a blank line after the marker; reruns are stable (`Changed: 0`), so cosmetic only.
4. `search` matches against `path + title + description + body + tags` but returns no line/context and no ranking — fine at this scale.
5. `git add -A` in ingest/update also means `.okf-wiki/config.yaml` (mode 600) would be committed if it were ever modified — it is already tracked? No: vault `.gitignore` contains `.okf-wiki/config.yaml` (created by init presumably) — verify before relying. ACTION: check vault `.gitignore`.
6. lint does NOT flag a curated page with no `sources` at all (provenance check only fires when `sources` is present but malformed/missing). Pages without provenance pass silently. This is a real gap vs. the README claim "missing or unresolved provenance". For Phase 4 pages I will always set `sources`, and lint's blind spot goes on the known-issues list.
7. `okf status` prints branch but not ahead/behind vs remote (vault has no remote — expected).
8. `lint` counts curated pages as files under `curated/` that are not reserved; the scratch run showed `Curated pages checked: 1` for one test page — OK.

Decisions:
- No installer code changes for this phase unless a later step hits a hard blocker.
- The `git add -A` behavior and lint provenance gap get raised with the user after Phase 4 completes; not silently changed.

### 2026-12-10 — .gitignore check (vault)

Vault `.gitignore` already contains `.okf-wiki/config.yaml`; `git check-ignore -v` confirms `.okf-wiki/config.yaml` is ignored, so `git add -A` in ingest/update will not publish private config. Remaining `git add -A` sharp edge is limited to untracked non-ignored files created in the vault between operations.

### 2026-12-10 — Steps 2–5: curated pages authored and verified (vault)

Pages created in `okf-wiki-vault` (commit `801ac81`, 6 principles/pages, 563 insertions):
- concepts/open-knowledge-format.md — OKF v0.3 summary: bundle model, frontmatter, provenance families, links/paths, indexes, attested computations, versioning.
- concepts/knowledge-provenance.md — `sources` family, credibility signals, `generated`/`verified`, trust tiers, footnote convention, vault rules.
- concepts/raw-vs-curated.md — two-layer model, rules, crossing the boundary, directory roles, failure modes.
- entities/pi-llm-wiki-okf.md — upstream reference implementation (Pi coding agent).
- entities/hermes-llm-wiki-skill.md — Hermes `llm-wiki` skill v2.1.0 reference.
- notes/phase4-open-questions.md — known issues, deferred decisions, spec/impl divergences.

All pages: `sources` → `/raw/*.md` with `id`, footnote attribution, `generated.by = agent/alfred`, `status: stable` (notes page `draft`).

Verification:
- `okf index` — regenerated 3 sub-indexes; `Lint` initially flagged a false positive: the OKF page contained the literal `[text](target)` inside prose, which the link regex matched as a broken link. Reworded the sentence (no `[...](...)` literal). After fix: **0 problems, 6 pages checked, rc=0**.
- `okf search "provenance"` and `okf search "OKF"` — all six pages and indexes are discoverable.
- `okf update curated/notes/phase4-open-questions.md --touch-generated --message "update: phase4 notes - verified update path"` — commit `64af07d`; log.md updated; indexes rebuilt (no change); **observed defect:** frontmatter re-serialization expanded `tags` to block list, unquoted the timestamp, and dropped quoting on `description`. Content preserved; purely cosmetic.
- Curated creation was committed with a single manual `git add curated && git commit` (not via `okf update`), because `okf update` requires an existing page and there is no `okf create` command — new pages are added by hand. Gap noted.

Vault commits so far: `9cde26d` (start) → `801ac81` (create) → `64af07d` (update).
Still pending: log entry for the curated creation (blocked mid-write when the approval prompt timed out; log.md currently has no entry for `801ac81`), README/ROADMAP status update, commit of installer changes.

### 2026-12-10 — README progress snapshot (superseded by close-out below)

README changes:
- §7 header now points to ROADMAP.md for detail; checkpoint date 2026-12-10.
- §7.1 origin/main note corrected (was stale `93b7426`; now records `56189ab` as the pre-Phase-4 synced point).
- §7.2 vault commits recorded (`801ac81`, `64af07d`, `29b3f4e`).
- §7.4: CLI workflows marked verified; curated knowledge marked as Phase 4 initial pass (6 pages).
- §8 Phase 4 marked "In progress (initial pass complete)" with per-item status.
- §11 next action updated.

Open items for Phase 4 close-out (owner decision pending):
1. `git add -A` scope in `okf_update.py` / `okf_ingest.py` — fix or document.
2. `okf lint` missing-provenance blind spot (page without any `sources` passes silently).
3. `okf update --touch-generated` silent no-op when `generated` absent — warn.
4. `search` ranking/context; `index.md` files appear in search hits.
5. `okf update` re-serializes frontmatter (style drift only; values preserved).
6. lint false positive when prose contains a literal `[x](y)` pattern — workaround is to avoid the pattern in prose; a real fix would exclude code spans.
7. No `okf create` command — new pages are added by hand.

Vault commits this phase: `801ac81` (create), `64af07d` (update), `29b3f4e` (log).

### 2026-12-10 — Fixes for items 1, 2, 3, 7

- **(1) Scoped git staging.** `git add -A` replaced with `git_commit_paths()` in okf_common: stages exactly the paths the operation touched (page, log.md, and only index.md files whose mtime changed during the index rebuild). `git add -A` no longer sweeps stray vault files into ingest/update commits. Verified: pre-existing untracked files stay untracked after an ingest/update.
- **(2) Lint provenance gap closed.** `okf_lint.py` now reports `missing provenance: <page> (no sources key)` for pages with no `sources` at all. Verified: page without `sources` → lint rc=1; vault with 6 proper pages → rc=0.
- **(3) `--touch-generated` no-op now warns.** Prints `WARNING: ... no \`generated\` mapping; nothing was bumped` to stderr instead of silently doing nothing.
- **(6→7) New `okf create` command** (`okf_create.py`): creates skeleton curated pages (`curated/<dir>/<slug>.md`) with `type`, `title`, `description`, `tags`, `sources` (with `--from-raw`), `generated`, TODO body sections; refuses to overwrite; wired as `okf create`. `okf ingest` now creates a skeleton `sources/<slug>.md` page after ingesting raw (chained, mirrors upstream llm-wiki-okf behavior); `--no-page` opts out. Committed atomically with the ingest. Docs updated (README, SKILL.md; ingest = raw + skeleton only, never interpreted knowledge).
- **(item 7, lint false positive)** Lint now strips fenced code blocks and inline code spans before scanning links, so prose like `` `[text](target)` `` no longer trips broken-link detection.

Verified end-to-end on a scratch vault copy: ingest (fresh/duplicate/no-page/dry-run) creates skeleton + commits exactly raw+log+skeleton+changed indexes; scoped commit leaves unrelated untracked files alone; lint catches missing provenance; code-span links ignored; warning printed for missing `generated`.

Remaining open: `search` ranking (item 4 — explained, not implemented by decision), frontmatter re-serialization style drift (item 5 — explained, not implemented by decision).

### 2026-12-10 — Backfill skeleton source pages (vault)

Created skeleton `curated/sources/*.md` for the five already-ingested raw sources via `okf create --from-raw` (`okf-spec-v03`, `pi-readme`, `pi-reference`, `hermes-skill`, `hermes-reference`), committed as vault `740dff6`. `okf lint` → 11 pages, 0 problems. Skeletons carry TODO placeholders and are meant to be filled in during curation passes.

### 2026-12-10 — Decisions on items 4 and 5

- **(4) search ranking — closed, won't fix (for now).** The CLI returns path-sorted substring matches with title/description. The calling model re-ranks from that output; adding BM25/ranking to the script is duplicated effort at this corpus size. Revisit if the vault grows past a few hundred pages or if non-agent consumers (scripts, hooks) start depending on ordering.
- **(5) frontmatter re-serialization drift — accepted as-is.** `okf update` round-trips YAML through the internal parser/serializer; values are preserved, formatting normalizes (block lists, unquoted timestamps). Not worth a surgical YAML editor or a heavier dependency for a cosmetic diff.

### 2026-12-10 — Phase 4 close-out

Phase 4 is complete and pushed.

Final state:
- Installer `main` clean, pushed; HEAD records the Phase 4 fix (`d662274`) and the docs/decisions commits.
- Vault `main` at `740dff6`: 11 curated pages, `okf lint` → 0 problems. Working tree clean.
- 6 authored knowledge pages; 5 skeleton `sources/` pages backfilled from the ingested raw files (TODO bodies, pending curation).

Closed gaps (all verified on a scratch vault before landing):
- Scoped git staging (no more `-A` sweep) — ingest/update/create commit exactly the touched paths.
- Lint flags pages with no `sources` key (previously silent).
- `--touch-generated` warns when the page has no `generated` mapping.
- Lint ignores links inside code spans/fenced blocks.
- `okf create` command added; `okf ingest` creates a skeleton `sources/<slug>.md` page (`--no-page` opts out).

Accepted as-is (recorded, not defects):
- `search` has no ranking; the calling model re-ranks. Revisit at a few hundred pages.
- `okf update` re-serializes frontmatter (values preserved, formatting normalized).
- 5 skeleton source pages are TODO stubs; filling them in is routine curation, not Phase 4 scope.

Out of scope / next: Phase 5 (Quartz WebView). Vault still has no git remote.

## Phase 5 plan (approved 2026-12-11, with amendments)

Scope: vendored Quartz WebView inside the installer repository, built read-only
from the vault, served loopback-only.

User decisions / amendments:
- Quartz lives as a subfolder of the installer repo (`quartz/`), not a separate
  top-level directory — "I want the installer to include the quartz
  installation".
- Develop in a separate git worktree; show the diff for review before any
  commit.
- Serving: persistent systemd **user** service on `127.0.0.1:8080`.
- Content: **curated only** — exclude `raw/` and `log.md` from the build (in
  addition to `.okf-wiki/`, `.git/`, `.obsidian/`, `AGENTS.md`).
- Service activates only after merge to `main` (unit points at the main
  checkout path, not the worktree).

Vendoring decision: full source tarball vendored at `quartz/` (matches the
existing `references/` pattern of vendoring upstream code; offline-capable;
MIT license preserved) rather than a git submodule, which would add a network
dependency to fresh installs. Pin record with tag/commit/SHA-256 in
`quartz/PINNED.md`.

## Phase 6 plan (approved 2026-12-11, with amendments)

Scope: human editing and private synchronization — make the knowledge base
rebuildable on any machine and sync-ready between human (Obsidian) and
agent (CLI) writers.

User decisions / amendments (from plan review):

- Original motivation: a previous personal knowledge base was lost when the
  machine died. The installer must allow rebuilding the knowledge base on a
  new setup with "an easy connection to GitHub": clone the installer, pull
  the vault. Headless-only GUI automation is out; the Obsidian/desktop path
  stays as an optional, documented setup for a future desktop install.
- Vault remote: create **private** `pennyworthatc/okf-wiki-vault` on GitHub
  and push `main` (user approved explicitly).
- `.obsidian/` scaffold: minimal defaults, **committed** to the vault so a
  desktop clone opens ready-to-use (user approved).
- The `OBSIDIAN_*` variables in `~/.hermes/.env` (stale: they point at the
  empty `/home/ubuntu/obsidian-vault`, not the OKF vault) are left alone
  this phase, per user decision.
- Workflow: work in a git worktree (`phase6-sync` at
  `/opt/okf-wiki/okf-wiki-install-phase6`), uncommitted, and present the
  diff for review before any merge/commit/push — same convention as
  Phase 5. (The vault remote creation/push was explicitly approved as part
  of the plan, so it happened before the worktree review.)
- New installer capability `okf restore` ships following the standing
  pattern: `okf.py` subcommand + `okf_restore.py` + scratch-vault
  verification + README/SKILL.md updates + ROADMAP entry.

## Operational log (Phase 6)

### 2026-12-11 — Private vault remote created and pushed

- Leak gates checked before push, all passed:
  1. only `.okf-wiki/skill` tracked under `.okf-wiki/` (config.yaml never
     committed in any commit — verified via `git log --all --name-only`);
  2. `git check-ignore -v` confirms `.okf-wiki/config.yaml` ignored;
  3. working tree clean;
  4. no credential-named files anywhere in history;
  5. push `main` → new private repo; 6. remote state verified:
     `ls-remote` HEAD = `740dff6`, `gh api` confirms `private: true`,
     default branch `main`.
- `gh repo create okf-wiki-vault --private`; visibility verified
  `PRIVATE`. Auth rides the existing gh credential helper; nothing
  credential-shaped was written to either repository.
- Vault `origin` = `https://github.com/pennyworthatc/okf-wiki-vault.git`;
  `main` pushed and tracking. This is the backup of record and the single
  synchronization point.

### 2026-12-11 — `okf restore` implemented and verified

- New `skills/okf-wiki/scripts/okf_restore.py`, wired as `okf restore`
  (`SUBCOMMAND_MAP` + HELP). Stdlib only, follows `okf_status.py` patterns.
- Behavior: absent target + remote → `git clone`; absent/empty target
  without remote → fresh `okf_init.py`; empty dir + remote → init + fetch +
  `checkout -B main origin/main`; existing clone → `fetch --prune` +
  `merge --ff-only` (falls back to `checkout -B` only when no upstream);
  repo without origin → wire `origin` from `--remote` then checkout.
  Refuses: non-git non-empty target; missing git binary; non-ff state is
  left to the user (merge step fails, nothing forced). `--dry-run` prints
  the plan. Ends with `okf lint` on the restored vault + Git status +
  desktop next-steps guidance.
- Verified on `/tmp` scratch targets only (real vault untouched):
  help listing; dry-run (no writes); refusal of non-git non-empty; full
  clone from the real private remote → 11 pages, lint 0 problems,
  `main...origin/main`, content byte-identical to the live vault except the
  gitignored machine-local `config.yaml` (exactly right); update path
  (no-op ff); fresh no-remote init; empty-dir fetch path; repo-without-
  origin rewire; divergence refusal observed (hint: "Diverging branches
  can't be fast-forwarded"). Scratch copies deleted afterwards.

### 2026-12-11 — Obsidian scaffold staged in the vault (uncommitted)

- `.obsidian/app.json` — safe editing defaults (link auto-update, new-file
  in current folder, attachments folder, line numbers, no delete prompt).
- `.obsidian/appearance.json` — base font size only.
- `.obsidian/core-plugins.json` — core plugins only, no community plugins.
- `.obsidian/gitignore` — device-local state never to commit
  (`workspace.json`, `workspace-mobile.json`, `cache/`).
- No device state files were created (Obsidian has never run here).
- Leak check: `quartz.config.yaml` already lists `.obsidian` in
  `ignorePatterns`, so the scaffold cannot reach the WebView build.
- Committed after user review as vault `0663426` and pushed to the private
  remote (`740dff6..0663426 main -> main`; verified via `ls-remote`).

### 2026-12-11 — Documentation (on the worktree)

- README: CLI table gains `restore`; §7.1/§7.2/§7.4 status (remote
  implemented, Obsidian partial, worktree note); Phase 6 marked complete
  pending review; new §12 "Human editing and synchronization" (layout/sync
  model, daily editing rules, desktop Obsidian setup, disaster-recovery
  procedure, out-of-scope note); former §12 next-action renumbered §13.
- SKILL.md: RESTORE operation section added; `.obsidian/` documented in
  Structure.
- ROADMAP: this plan + log.

### 2026-12-11 — Phase 6 close-out

- User reviewed the worktree diff and approved. Committed on `phase6-sync`,
  merged fast-forward to `main`, pushed to `origin/main`, worktree and
  branch removed (same convention as Phase 5).
- Vault scaffold committed as `0663426` and pushed before the installer
  merge so its hash is recorded here.
- Final state: installer `main` pushed with `okf restore` + docs; vault
  `main` = `0663426` on private `origin`; lint 0 problems across 11 pages;
  no scratch copies left behind.

## Phase 7 plan (approved 2026-12-12, with amendments)

Scope: infrastructure and private access — the three-repo architecture gains
its infra layer; the stack becomes rebuildable by script; secrets gain an
encrypted off-box backup; the WebView gains private tailnet access.

User decisions / amendments (from plan review):

- **Backup purpose correction (user):** the backup exists for the agent /
  infrastructure layer — Hermes secrets, keys, and KB-related configuration
  that lives nowhere else — NOT for vault content. Vault install + content
  are already protected by the installer + vault repos (`okf restore` is
  the rebuild path). Payload: `~/.hermes/.env`, `~/.hermes/config.yaml`,
  `~/.config/gh/hosts.yml`, `~/.gitconfig`, the vault's machine-local
  `.okf-wiki/config.yaml`, `~/.hermes/skills/okf-wiki/`, and the age key
  itself.
- Destination: private GitHub `okf-wiki-backups` (git-based, versioned).
- Tailscale: publish the loopback WebView via `tailscale serve --bg
  --https=443` on the node's ts.net name, tailnet-only. Never Funnel.
- Secrets policy: minimal — age key handling only; no Tailscale auth key.
- Worktree convention: `phase7-infra`, review before merge/push.
- Infra repo is created locally and reviewed BEFORE any push.

## Operational log (Phase 7)

### 2026-12-12 — Environment scout

- Tailscale 1.104.6 present + authenticated: self = `<node>` (hostname redacted from this public repo;
  100.x CGNAT IP), MagicDNS `<tailnet>.ts.net`, desktop node on same
  tailnet; `tailscale serve` had no config.
- No age/restic/rclone; `age` 1.2.1 in apt (installed). No crontab binary —
  systemd **user** timers are the scheduler; linger already enabled
  (Phase 5 note was stale: linger IS on).
- gh token: `repo` scope present (can create private repos; `read:org`
  missing, irrelevant). Box: 951 MB RAM, 34 GB free — age+git chosen over
  restic.

### 2026-12-12 — Key material

- `age` 1.2.1 via apt. Keypair generated on-box: private
  `~/.config/okf-infra/age.key` (mode 600, dir 700), public
  `~/.config/okf-infra/age.pub`; public key copied into the infra repo
  (`secrets/age.pub` + `age.pub`). Private key never enters any repo and
  was never printed to chat.

### 2026-12-12 — Infra repo authored (uncommitted → reviewed)

`/opt/okf-wiki/okf-wiki-infra` (branch `main`, no remote yet):

- `README.md` — layout, rebuild-from-nothing runbook, access model,
  operations (timer, rotation, retention).
- `server/bootstrap.sh` — idempotent fresh-box rebuild: apt (tailscale,
  age), tailscale up, installer clone, `okf restore` from the vault
  remote, `npm ci` + Quartz build, quartz systemd unit + linger,
  `sudo tailscale serve`, backup timer install, prompts for offline age
  key + encrypted secret restore, final `okf lint`/`status`.
- `backup/okf-backup.sh` — manifest → tar → `age -r` encrypt → push to
  backups repo → decrypt-verify the pushed archive (round trip);
  retention pruning (30d); env-var overridable paths.
- `backup/okf-backup.{service,timer}` — oneshot + nightly 03:30 UTC
  timer, `Persistent=true`.
- `secrets/README.md`, `age.pub` — key rules, decrypt commands, drill
  warning (below).

### 2026-12-12 — Backups repo + first backups (live)

- Private `pennyworthatc/okf-wiki-backups` created via gh; visibility
  verified `PRIVATE`.
- First run bug: empty backups repo → `git pull --ff-only` failed on
  unborn HEAD; fixed by skipping the pull when `rev-parse HEAD` fails.
- Two successful runs: `42a7b8b` (manual) and `28aa3d5` (via the systemd
  unit). Each run logs `backup OK … pushed and decrypt-verified (11
  paths)`. Archive file list audited — exactly the 7-item manifest, no
  strays. Repo confirmed private (`gh api`).
- Second bug: the service unit used `%h/opt/...`; the infra checkout is
  at absolute `/opt/okf-wiki/...` → 203/EXEC. Fixed to the absolute path,
  re-verified: unit runs clean end-to-end.
- Timer active: next fire 03:30 UTC (verified via `list-timers`).

### 2026-12-12 — Tailscale serve (live)

- `sudo tailscale serve --bg --https=443 http://127.0.0.1:8080` →
  `https://<node>.ts.net/` (tailnet only; hostname redacted from this public repo).
- Leak battery re-run THROUGH the proxy: `/` and a curated page → 200;
  `/log.md`, `/raw/…`, `/.okf-wiki/config.yaml`, encoded traversal → 404.
- `ss` re-check: quartz still binds `127.0.0.1:8080` only — the tailnet
  path is the proxy, not a new listener. No Funnel anywhere.

### 2026-12-12 — Restore drill + incident note

- Drill from a FRESH clone of the backups repo: latest archive decrypted
  with the on-box key, all 9 files present and non-empty, spot checks
  byte-identical (gitconfig, vault machine-local config, age key).
  `okf restore` path re-verified in the same drill (clone from vault
  remote, lint 0 problems).
- **Incident:** the first drill extracted with `--absolute-names`,
  overwriting the live files with the archived (byte-identical, minutes
  old) copies — no damage, perms re-verified (600), but a real foot-gun.
  Recorded in installer README §14.5 and infra `secrets/README.md`:
  `--absolute-names` is for real restores (run from `/`); tests must
  rewrite the root with `--transform 's|^/|/tmp/drill/|'`.

### 2026-12-12 — Docs (on the worktree)

- Installer README: §7.4 statuses (Tailscale/infra/scheduled checks),
  Phase 7 items, new §14 (repos table, tailnet access, backup design,
  restore procedures incl. the drill lesson, incident note), §13 next
  action, checkpoint date.
- ROADMAP: this plan + log.
- Infra repo: authored (see above), reviewed by the user together with the
  installer diff.

### 2026-12-12 — Phase 8 close-out

- User reviewed the worktree diff + infra health files and approved (and
  asked for the migrate-vs-restore boundary to be spelled out — added the
  adopt/absorb decision rule to README §15.1). Committed on
  `phase8-maintenance`, merged fast-forward to `main`, pushed to
  `origin/main`, worktree and branch removed.
- Infra repo committed (health check + docs) and pushed to its private
  remote.
- Post-merge verification: `okf lint` 34 pages 0 problems; `okf migrate
  --help` clean; `okf-health.sh` run from merged tree: HEALTH OK.
- Final live state: nightly backup timer + weekly health timer + script-only
  Telegram watcher; vault 34 curated pages in sync with the private remote
  (including the migrated llm-wiki knowledge); Phases 0–8 executed.

### 2026-12-12 — Phase 7 close-out

- User reviewed the worktree diff + infra tree and approved (age key
  already stored offline by the user at review time). Committed on
  `phase7-infra`, merged fast-forward to `main`, pushed to `origin/main`,
  worktree and branch removed.
- Infra repo committed as `7db230f`, private GitHub remote
  `pennyworthatc/okf-wiki-infra` created, pushed, visibility verified
  `PRIVATE`.
- Final live state: `okf-wiki-quartz.service` active; `okf-backup.timer`
  armed (03:30 UTC nightly, Persistent); `tailscale serve` tailnet-only
  HTTPS proxy to 127.0.0.1:8080; two backup archives in the backups repo;
  age private key on-box (600) + user's offline copy.

## Phase 8 plan (approved 2026-12-12, with amendments)

Scope: migration and routine maintenance — close out the roadmap.

User decisions / amendments (from plan review):

- **Migration must be prompted (user):** the installer must never scan the
  PC for knowledge bases ("invasive") — the user names the source.
- **Migration source named by the user:** `pennyworthatc/llm-wiki` (private
  GitHub; the initial setup of the lost PKB). Extract the KNOWLEDGE only —
  not the old system's configuration or behavior ("we are building an
  improved version").
- Health checks: weekly; failures surfaced via journald AND a Telegram
  ping (Hermes cronjob watching the timer).
- Migration path ships as `okf migrate` following the standing pattern
  (explicit source, inventory/plan → review → `--yes` executes).
- Worktree convention: `phase8-maintenance`, review before merge/push.

## Operational log (Phase 8)

### 2026-12-12 — Migration-source audit

- No legacy KB on this box: no markdown corpora outside the known stack, no
  other `.obsidian` vaults; `/home/ubuntu/obsidian-vault` remains the known
  empty decoy. The pre-project PKB died with the old machine (project
  origin).
- User supplied the real source: private `pennyworthatc/llm-wiki` (the lost
  PKB's initial setup, auto-committed to GitHub daily until 2026-08-13).
  Inventoried: 9 raw sources (3 UESP articles, 6 YouTube transcripts with
  source_url/channel/sha256 provenance), 12 knowledge pages (7 concepts —
  Skyrim ×3, PT-BR derivatives ×4 — 3 game builds, 2 web-clip notes), 4
  old-system files (README/SCHEMA/index/log — excluded per user decision).

### 2026-12-12 — `okf migrate` implemented and verified

- New `skills/okf-wiki/scripts/okf_migrate.py`, wired as `okf migrate`.
  Modes: bare source path → read-only inventory; `--plan <file>` → writes
  the classification as JSON; `--yes <plan>` → executes the reviewed plan
  only (raw files via okf_ingest; curated candidates converted to
  REVIEW-marked skeletons with legacy metadata under `legacy:`;
  old-system files never converted). Classification: `raw|sources|
  attachments` dirs → raw-eligible; README/SCHEMA/index/log → system;
  everything else → curated. `games/` maps to `curated/notes/`.
- Verified on a scratch vault clone: inventory correct (9/12/4); plan
  execute → 9 ingest commits + 1 conversion commit; converted page shows
  verbatim body + legacy frontmatter + REVIEW marker; lint flags the 12
  migrated pages (missing provenance + review marker) — designed gate.
- Refusals honored: source path required; plan JSON validated; missing
  plan source aborts; per-file errors reported without aborting the batch.

### 2026-12-12 — Legacy knowledge migrated into the real vault

- 9 raw sources ingested (`83f5702`…`237d119`), 12 curated skeletons
  committed (`acb749d`), 2 web-clip notes additionally ingested as raw
  sources (they are capture artifacts/evidence: `09752f9`, `d5ec706`).
- Curation pass (hand-authored, content preserved, provenance re-keyed):
  3 Skyrim concepts, 4 PT-BR derivatives concepts (PT content verbatim,
  `legacy.source_url/channel/sha256` kept), playthrough note, 2 GoW build
  notes, 2 web-clip notes, 11 source skeletons filled (summary + key
  points + raw link). Committed `b449cbd`, pushed `0663426..b449cbd`.
- `okf index` (3 index files updated), **`okf lint`: 34 pages, 0
  problems**. Vault clean, in sync.

### 2026-12-12 — Weekly health check (infra, live)

- `backup/okf-health.sh` + `okf-health.{service,timer}` in the infra repo.
  Checks: vault lint, vault status, index no-op (drift), decrypt
  spot-check of the newest backup archive + freshness (<3 days).
- Live run: HEALTH OK (34 pages lint 0, index no-op, archive decrypts).
  Negative test: corrupted archive → `FAIL: cannot decrypt`, exit 1.
- Timer armed: Saturdays 04:00 UTC (30 min after that morning's backup so
  the spot-check always sees a fresh archive), Persistent=true.
  Also observed: the nightly backup fired on its own at 03:31 UTC — timer
  pipeline confirmed working end to end.
- Telegram watcher: Hermes cronjob `okf-health-watcher`
  (job `9805e3a08dd4`), Saturdays 05:00 UTC, deliver origin (this chat);
  reports pass/fail from `systemctl show` + `journalctl`; report-only
  (never repairs).
- Watcher design evolution: first implemented as an LLM cron prompt — two
  test fires failed with `HTTP 503: Service temporarily overloaded`
  (provider endpoint congestion; a 5-token probe to the default model took
  72s, `nvidia/nemotron-3.5-super-vl-120b-a12b` answered in 0.8s, but the
  cron schema has no per-job model pin). Converted to `no_agent`
  script-only mode (`~/.hermes/scripts/okf-health-watch.sh`, bash reading
  systemctl/journalctl, no LLM): test fire passed and delivered. Lesson:
  mechanical report-only cron jobs should not route through an LLM on this
  host.

### 2026-12-12 — Docs (on the worktree)

- README: CLI table + SKILL.md MIGRATE section, §7.4 statuses (migration
  complete, health checks implemented), Phase 8 items, new §15 (migration
  procedure with the prompted-source rule, rollback runbook via `git
  revert`, maintenance cadence table), §13 next action.
- ROADMAP: this plan + log.
- Pending review: installer diff + infra health files. Vault-side
  migration + curation already pushed (approved in plan).

## Operational log (Phase 5)

### 2026-12-11 — Setup and pin

- Worktree `phase5-quartz` created from `main` @ `a0f9084` at
  `/opt/okf-wiki/okf-wiki-install-phase5`.
- Quartz v5.5.0 tarball downloaded from
  `codeload.github.com/jackyzha0/quartz/tar.gz/refs/tags/v5.5.0`
  (SHA-256 `165c81c3…7c48`, verified before extraction) and vendored to
  `quartz/` (18.9 MB source; tag commit `ec55051880c91264d6fa1627448aee2d827b83e8`).
- npm note: the `quartz` package on npm is an abandoned 0.0.1 placeholder —
  installs must come from the GitHub tag, never `npm install quartz`.
- `npm ci`: 378 packages. npm's `allowScripts` policy deferred install scripts
  for `esbuild` and `@parcel/watcher`; verified harmless (esbuild binary
  loads and runs; neither is needed for the offline build path).

### 2026-12-11 — Configuration and build

- `quartz.config.yaml` (extends the unmodified upstream default):
  `pageTitle: OKF Wiki`, `baseUrl: localhost:8080`, `analytics: null`,
  `publishAssets: referenced`, `ignorePatterns` += `.git`, `.okf-wiki`,
  `raw`, `raw/**`, `log.md`, `AGENTS.md`, sitemap/RSS off, cname plugin off.
- First build exposed two leaks, both fixed and re-verified absent:
  `AGENTS.html` (agent instructions are internal) and `CNAME` containing
  `localhost` (from the default-enabled cname plugin).
- Build verified: 17 vault Markdown files in → 234 files out; exit 0;
  vault `git status` clean before and after (vault is read-only input).
- The 14 "links to pages not on the site" are curated→`/raw/...` provenance
  links — expected consequence of the curated-only decision, accepted.

### 2026-12-11 — Serving and exposure verification

- `quartz/tools/serve.mjs`: dependency-free static server. Refuses
  non-loopback `OKF_QUARTZ_HOST` values at startup (verified: `0.0.0.0` →
  refused, exit 1). Resolves only under the served root; `..` traversal and
  encoded traversal return 404.
- HTTP verification (server under a transient `systemd-run --user` unit,
  127.0.0.1:8099): `/`, curated concept/source pages, `/tags` → 200;
  `HEAD` → 200; `/raw/...`, `/log.md`, `/AGENTS.md`, `/AGENTS.html`,
  `/CNAME`, `/.okf-wiki/config.yaml`, nonexistent paths, plain and encoded
  `..` traversal → 404. Listener bound to `127.0.0.1` only.
- File-level leak audit of `public/`: no config/log/raw/okf-wiki/obsidian
  content (the `tags/raw.html` page is Quartz's tag index for the `#raw`
  tag used by curated pages, not raw source content — verified by content
  grep).
- Process-management incident: the test server was repeatedly launched in the
  foreground and killed by the tool timeout (exit 124), which is a
  long-running-process misuse, not a Quartz failure; diagnosed in the user's
  log review, corrected by running the server under `systemd-run`/background
  and probing in separate calls. Recorded so the pattern isn't repeated.

### 2026-12-11 — Docs and review state

- README: design principle added (loopback-only, vault never served/written),
  §7.1/§7.4 status, Phase 5 marked done on branch, new §11 operations
  (build/update/recover/service), §12 next action.
- `quartz/PINNED.md`, `quartz/tools/README.md`,
  `packaging/okf-wiki-quartz.service` (unit paths point at the post-merge
  location `/opt/okf-wiki/okf-wiki-install/quartz`; intentionally not
  installed while work is on the branch).
- Pending user review of the full diff; nothing committed. After approval:
  merge `phase5-quartz` → `main`, push, then install/enable the service and
  re-verify listener + leaks against the merged tree.

### 2026-12-11 — Phase 5 close-out

- User reviewed the worktree diff and approved. Committed on `phase5-quartz`
  in three commits (`493d8d5` vendor, `4e89545` config/server/unit,
  `f96a208` docs), merged fast-forward to `main` → `f96a208`, worktree and
  branch removed.
- Fresh install in the main checkout: `npm ci` (378 packages), rebuild
  verified (17 files → 234 outputs, vault clean, leak check 0).
- Service installed at `~/.config/systemd/user/okf-wiki-quartz.service`,
  `enable --now` succeeded; serving `127.0.0.1:8080` only (verified via `ss`:
  nothing bound on `ens3`/Tailscale addresses by this service). HTTP smoke
  test through the service: pages 200; `/log.md`, `/raw/`, `/AGENTS.md`,
  `/.okf-wiki/config.yaml`, traversal → 404.
- **Push**: initially blocked by the user's `approvals.deny` rule
  (`*git push*:*`). The user then whitelisted normal pushes in
  `~/.hermes/config.yaml` (force-push/mirror/delete remain denied) and the
  agent pushed: `origin/main` = `main` @ `bcd95d7`. Normal `git push origin
  main` is now part of the standard close-out.

### 2026-12-11 — Handoff checkpoint (Phase 5 closed → Phase 6 next)

```text
Project: OKF Wiki (installer + vault + Quartz WebView)
Current date: 2026-12-11

Installer:
  branch: main
  HEAD: see git log (push-policy docs commit after bcd95d7)
  working tree: clean (quartz/node_modules/ untracked, gitignored)
  remote status: origin/main in sync
  new since Phase 4: quartz/ (vendored v5.5.0, PINNED.md, tools/serve.mjs),
  packaging/okf-wiki-quartz.service, README §11 ops guide

Vault:
  branch: main
  HEAD: 740dff6 (unchanged this phase — vault was read-only input)
  working tree: clean
  remote status: none (deliberate; Phase 6 decision)

WebView service:
  okf-wiki-quartz.service — systemd user unit, enabled, active
  serves /opt/okf-wiki/okf-wiki-install/quartz/public on 127.0.0.1:8080 only
  rebuild: npx quartz build -d /opt/okf-wiki/okf-wiki-vault -o public (no restart needed)
  linger NOT enabled (boot-start without login needs: sudo loginctl enable-linger ubuntu)

Completed in Phase 5:
  - Quartz v5.5.0 vendored + pinned (tag, commit, tarball SHA-256 in quartz/PINNED.md)
  - Curated-only build (raw/, log.md, AGENTS.md, .okf-wiki/, .obsidian/ excluded)
  - Loopback-only serving verified (bind refusal, ss, HTTP battery, traversal 404s)
  - Build/update/recovery documented (README §11)
  - Push policy: normal git push whitelisted by user; force-push still denied

Known limitations / accepted:
  - curated→/raw/ provenance links are dead in the WebView (by decision)
  - 5 curated/sources/ pages are TODO stubs (routine curation)
  - Obsidian not configured; vault has no remote (both are Phase 6)

Changes not yet committed: none

Next recommended action:
  - Phase 6 — Human editing and private synchronization:
    Obsidian against the vault, private vault Git remote decision,
    sync workflow + conflict handling, credentials outside the installer.

Relevant files:
  - README.md (§7 status, §11 Quartz ops, §12 next action)
  - ROADMAP.md (Phase 5 plan + operational log + this checkpoint)
  - quartz/PINNED.md, quartz/tools/README.md
  - packaging/okf-wiki-quartz.service
```

## README restructure (2026-12-12)

User decision: the installer README should be a clean operational reference —
the per-phase **Roadmap section (former §8)** and the **Immediate-next-action
section (former §13)** moved out of README.md into this file (below). README
sections renumbered 1–13; all cross-references (§N and §N.M) updated and
audited (no dangling refs). This file is now the single home for phase
status/history.

## 8. Roadmap

The roadmap is a record of implementation status, not a guarantee that every future component must be installed.

### Phase 0 — Project foundation

**Status: Complete**

- Establish the three-repository architecture.
- Define the separation between public installer, private vault, and private infrastructure.
- Establish the local installer working copy and GitHub repository.
- Document the design principles and operational constraints.

### Phase 1 — Offline core

**Status: Complete for the initial implementation**

- Create the reusable local installer and bootstrap workflow.
- Establish the OKF-compatible vault structure.
- Add the agent skill and operational scripts.
- Establish Git-based checkpoints.
- Keep the core independent of external integrations.

### Phase 2 — Initial vault bootstrap and reference ingestion

**Status: Complete for the initial implementation**

- Initialize the private vault locally.
- Create the initial directory structure, instructions, and configuration skeleton.
- Verify the vault's initial Git history.
- Ingest the canonical OKF specification.
- Ingest the Pi and Hermes reference materials.
- Verify raw files, logs, indexes, and ingestion commits.

### Phase 3 — Project documentation and handoff standard

**Status: Complete**

- Rewrite this README to reflect actual functionality.
- Document the operational workflow and CLI.
- Record completed milestones and verified repository state.
- Establish a repeatable handoff procedure.
- Commit and publish the documentation update.

### Phase 4 — Curated knowledge workflow

**Status: Complete**

- Inspect the ingested OKF and implementation references. — done
- Define and test the first curated pages. — done (6 pages)
- Verify provenance conventions. — done (footnote-keyed-to-`sources[].id`, `/raw/` resources)
- Exercise intentional page updates. — done (`okf update --touch-generated`)
- Verify search and index behavior. — done
- Test lint/health checks and document their actual behavior. — done (see ROADMAP.md)
- Close out known CLI/lint gaps. — done (scoped `git add`, lint provenance check, `--touch-generated` warning, link-check skips code spans/fences, `okf create` + ingest→skeleton wiring)

Accepted as-is (documented, not defects to fix now): `search` has no ranking — the calling model re-ranks hits from title/description, sufficient at this corpus size; `okf update` re-serializes frontmatter (values preserved, formatting normalized). Known gaps and decisions are tracked in ROADMAP.md ("Phase 4") and `curated/notes/phase4-open-questions.md` in the vault.

### Phase 5 — Quartz WebView

**Status: Complete (merged to `main`, pushed, service active)**

- Select and pin a Quartz version. — done (v5.5.0 vendored; see `quartz/PINNED.md`)
- Configure a local, read-oriented view of the vault. — done (curated pages only; `raw/`, `log.md`, `AGENTS.md`, `.okf-wiki/`, `.obsidian/` excluded)
- Keep the Markdown vault as the canonical source. — done (build reads the vault read-only; `git status` stays clean; verified)
- Verify that the WebView does not expose the vault publicly. — done (loopback-only listener; leak audit of `public/` clean; non-loopback bind refused by the server; see §11 for procedures)
- Document build, update, and recovery procedures. — done (§11 below; `quartz/PINNED.md`, `quartz/tools/README.md`, `packaging/okf-wiki-quartz.service`)

### Phase 6 — Human editing and private synchronization

**Status: Complete (merged to `main`, pushed)**

- Configure Obsidian against the vault. — done (committed `.obsidian/` scaffold: core plugins, safe defaults; device-local state gitignored inside `.obsidian/`)
- Decide and document the private vault GitHub remote. — done (private `pennyworthatc/okf-wiki-vault`; created and `main` pushed 2026-12-11 after leak gates)
- Establish a safe synchronization workflow. — done (§12; private remote is the sync hub, single remote, two-writer rules)
- Verify conflict handling and recovery. — done (`okf restore` verified across clone/update/fresh/no-origin/refusal paths; `--ff-only` only; divergence simulation refused; scratch copies only)
- Keep credentials outside the public installer. — done (remote auth rides the machine's gh credential helper; nothing credential-shaped in the installer or vault)
- Rebuild-anywhere capability. — done (`okf restore` subcommand: clone from private remote, or fresh local vault without one; lint-verified; §12.4)

### Phase 7 — Infrastructure and remote access

**Status: Complete (merged to `main`, pushed)**

- Create/configure `okf-wiki-infra`. — done (private repo, local at `/opt/okf-wiki/okf-wiki-infra`: bootstrap, backup tooling, age public key; GitHub private remote)
- Add reproducible server configuration and deployment automation. — done (`server/bootstrap.sh`: fresh-box → Tailscale, installer clone, `okf restore` vault, Quartz build + service, tailnet HTTPS, backup timer; idempotent, documented prompts)
- Configure Tailscale for private access. — done (`tailscale serve --bg --https=443 → 127.0.0.1:8080`; tailnet-only; HTTPS leak battery re-run through the proxy: pages 200, raw/log/AGENTS/config/traversal 404; loopback bind unchanged)
- Establish encrypted secrets and separate backups. — done (age keypair on-box, public key committed; nightly `okf-backup.timer` tars the agent/KB secret+config manifest, encrypts BEFORE exfiltration, pushes to private `okf-wiki-backups`; decrypt-verified each run; retention 30d)
- Verify restore procedures. — done (drill from a fresh clone of the backups repo: decrypt, sandboxed extraction with path rewrite, all 9 files present and byte-identical; `okf restore` path re-verified; see ROADMAP for the absolute-names lesson)

### Phase 8 — Migration and routine maintenance

**Status: Complete (merged to `main`, pushed)**

- Inspect any existing knowledge base before migration. — done (audit: no legacy KB on this box; user named `pennyworthatc/llm-wiki` — the initial setup of the lost PKB — as the migration source; inventoried: 9 raw-eligible + 12 curated candidates + 4 old-system files)
- Define a non-destructive migration procedure. — done (`okf migrate`: explicit user-named source only — never scans the host; inventory/plan → user review → `--yes` executes; raw ingested immutably, curated pages converted to REVIEW-marked skeletons with legacy metadata preserved)
- Preserve provenance and source material. — done (all 9 raw sources ingested hash-named with old metadata carried into `legacy:` frontmatter; 11 knowledge pages + 11 source skeletons hand-curated: footnotes keyed to `sources[].id`, `/raw/...` links, wikilinks normalized; lint 0 across 34 pages)
- Test health checks and periodic maintenance. — done (`okf-health.sh` + weekly `okf-health.timer` in the infra repo: lint, index-drift, backup decrypt spot-check + freshness; negative test verified; Telegram watcher via Hermes cronjob fires Saturdays 05:00 UTC)
- Document backup, restore, and rollback. — done (§15: migration procedure, rollback of a bad edit, maintenance cadence)


## 13. Immediate next action

Phase 6 is closed: private vault remote `pennyworthatc/okf-wiki-vault`
created and pushed (leak gates passed), `okf restore` added and verified
across clone/update/fresh/no-origin/refusal paths on scratch copies,
`.obsidian/` scaffold committed to the vault, sync and disaster-recovery
procedures documented in §12. Installer merged to `main` and pushed; the
worktree and branch were removed.

Phase 7 is closed: private `okf-wiki-infra` created and pushed (`7db230f`,
visibility verified `PRIVATE`), private `okf-wiki-backups` receiving
nightly age-encrypted agent/KB config archives (decrypt-verified on every
run, retention 30d), `tailscale serve` publishing the WebView tailnet-only
with the leak battery re-verified through the proxy, restore drill passed
(9/9 files byte-identical; the `--absolute-names` drill lesson is recorded
in §14.5). Installer docs merged to `main` and pushed; worktree and branch
removed.

Phase 8 is closed, and with it the roadmap: `okf migrate` shipped
(prompted, explicit-source migration with the restore-vs-migrate decision
rule in §15.1), the legacy `llm-wiki` knowledge migrated and curated into
the vault (34 pages, lint 0), weekly `okf-health.timer` active, Telegram
watcher running script-only (`no_agent` — no LLM failure mode), §15
procedures documented. Installer and infra changes merged and pushed;
worktree and branch removed.

Next action: none scheduled — Phases 0–8 are executed. Ongoing work is
routine: curation passes (the vault now also carries the migrated Skyrim /
GoW / derivatives knowledge), monthly review of the maintenance cadence
(§15.3), and any new phase the user defines.


Renumbering note (for tracing old references): former README §9 Handoff→§8,
§10 Recovery→§9, §11 Quartz→§10, §12 Editing/sync→§11, §13 Next-action→(moved
here, above), §14 Infra→§12, §15 Migration→§13. Old external references to
"README §11 (Quartz)" etc. map via that table.
