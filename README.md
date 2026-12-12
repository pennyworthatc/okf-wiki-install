# OKF Wiki Install

A reproducible, lightweight installation and operating framework for an OKF-compatible, agent-assisted Markdown knowledge base.

This repository is the **public installer and operational reference**. It contains reusable scripts, skills, reference implementations, and project instructions. It must not contain private knowledge, credentials, or personal configuration.

## 1. Project goal

Build a persistent personal knowledge base that an AI agent can query and maintain while keeping the underlying knowledge human-readable, portable, auditable, and under version control.

The project follows three principles:

1. **Markdown files are the knowledge base.** No proprietary database is required for the canonical content.
2. **The filesystem and Git are authoritative.** Applications and agents operate on the files; they do not replace them.
3. **Knowledge operations must be traceable and recoverable.** Sources, provenance, meaningful changes, and review decisions should remain inspectable in Git history.

The installation is designed to work locally and offline before optional services are introduced.

## 2. Repository architecture

The project is separated into three repositories with different responsibilities.

| Repository | Visibility | Responsibility |
|---|---|---|
| `okf-wiki-install` | Public | Installer, scripts, skills, templates, documentation, reference material |
| `okf-wiki-vault` | Private | Actual knowledge: raw sources, curated pages, indexes, logs, configuration |
| `okf-wiki-infra` | Private | Infrastructure automation, deployment configuration, encrypted secrets, infrastructure backups |

The repositories must remain separate. In particular, private knowledge and secrets must never be copied into the public installer repository.

### 2.1 Installer

The installer is the reusable project implementation. It provides the CLI, operational scripts, agent skill, and documentation required to initialize and maintain a vault.

### 2.2 Vault

The vault is the canonical knowledge store. Its Markdown files and Git history are authoritative.

The current vault structure is:

```text
okf-wiki-vault/
├── AGENTS.md
├── index.md
├── log.md
├── raw/
├── curated/
│   ├── index.md
│   ├── concepts/
│   ├── entities/
│   ├── notes/
│   └── sources/
└── .okf-wiki/
    ├── config.yaml
    └── skill -> installer skill
```

The structure may evolve. Do not assume that every directory must contain files or that the initial directory layout limits future organization.

### 2.3 Infrastructure

Infrastructure is deliberately independent of the vault and installer. Server provisioning, Tailscale configuration, encrypted secrets, and backup automation belong in `okf-wiki-infra`, not in the public installer or knowledge repository.

## 3. Knowledge model

The wiki uses two principal knowledge layers.

### 3.1 `raw/` — immutable source material

The raw layer stores ingested source documents.

Rules:

- Preserve the source content; do not silently rewrite or replace it.
- Use a readable filename plus a short content hash.
- Detect duplicates rather than silently creating or replacing content.
- Preserve source identity and provenance in the wiki log.
- Treat corrections or new versions as new source material, not as silent modifications of an existing source.
- Keep raw ingestion separate from the *writing* of curated knowledge. Ingestion creates a skeleton `sources/<slug>.md` page (a stub with provenance and TODO sections); deciding what the source means is a curation operation. Use `--no-page` to skip the skeleton.

Raw material is evidence and reference material. It is not automatically considered validated knowledge.

### 3.2 `curated/` — interpreted knowledge

The curated layer contains knowledge pages derived from sources, analysis, and explicit editorial decisions.

Rules:

- Preserve provenance to the supporting source material.
- Prefer focused pages with clear titles and useful links.
- Organize pages according to the knowledge itself, not according to a rigid predefined taxonomy.
- Preserve uncertainty and disagreement when evidence conflicts.
- Do not silently resolve contradictions.
- Use the `contradict` tag where appropriate.
- Make substantive revisions explicit and traceable.

Ingestion creates only a skeleton `sources/` page with provenance and TODO sections. Filling it in — and creating any other curated pages — is a separate, intentional operation. Use `okf ingest --no-page` to skip the skeleton entirely.

### 3.3 Provenance and contradictions

A reader or agent should be able to trace a claim back to its source.

Conflicting sources are a legitimate state of knowledge. The system must preserve the disagreement, identify the relevant evidence, and avoid inventing a resolution.

Human review decisions should be represented in Markdown where practical, so that they remain part of the repository and can be inspected later.

## 4. Operational workflow

The intended knowledge lifecycle is:

```text
Source
  ↓
Ingest
  ↓
raw/
  ↓
Search and inspect evidence
  ↓
Curate or update a knowledge page
  ↓
curated/
  ↓
Rebuild indexes
  ↓
Record operation in log
  ↓
Git checkpoint
  ↓
Periodic health checks
```

Not every operation needs to perform every step. In particular, ingestion creates only a skeleton `sources/` page, never interpreted curated knowledge, and does not run health checks.

### 4.1 Ingest

Use ingestion to add a source document to `raw/`.

The operation should:

1. Inspect the source and identify its title or origin.
2. Check for duplicates.
3. Copy the source into `raw/` using a readable name and content hash.
4. Create a skeleton `curated/sources/<slug>.md` page (`--no-page` to skip).
5. Record the operation in `log.md`.
6. Rebuild relevant indexes.
7. Create a Git commit for the completed operation.

Example:

```bash
S=/opt/okf-wiki/okf-wiki-install/skills/okf-wiki/scripts
V=/opt/okf-wiki/okf-wiki-vault

python3 "$S/okf.py" ingest /path/to/source.pdf \
  --vault "$V" \
  --title "Descriptive source title"
```

Useful options:

- `--dry-run`: inspect the proposed operation without performing ingestion.
- `--no-commit`: perform ingestion without creating the automatic commit.
- `--no-page`: skip creating the skeleton `sources/` page.
- `--title`: provide a human-readable source title.
- `--vault`: specify the target vault.

Always inspect the proposed operation when the source, destination, or duplicate status is uncertain.

### 4.2 Search and inspect

Search curated knowledge before consulting raw sources for an ordinary knowledge question.

When the curated material is insufficient, inspect the relevant raw sources and preserve their provenance in any resulting work.

### 4.3 Curate and update

Creating or revising a curated page is an intentional knowledge operation.

The agent should:

1. Inspect the existing page and relevant evidence.
2. Preserve existing provenance and unrelated content.
3. Make the smallest coherent change.
4. Record the operation in the log.
5. Rebuild relevant indexes.
6. Create a meaningful Git checkpoint.

Do not treat source ingestion as permission to rewrite existing curated material.

### 4.4 Indexes

Indexes are navigational aids generated from the vault contents. They are not the canonical knowledge itself.

Rebuild them when relevant content changes, and review the resulting diff before committing unexpected changes.

### 4.5 Health checks

Health checks are separate from normal ingestion and curation.

The planned checks include:

- OKF frontmatter and metadata;
- source provenance;
- broken or suspicious links;
- index consistency;
- orphaned pages;
- stale material;
- contradiction markers;
- review markers;
- repository consistency.

A contradiction is not automatically an error. Health checks should report structural or editorial issues without treating legitimate disagreement as invalid knowledge.

Repairs must be explicit, reviewable, and committed separately from unrelated operations.

## 5. CLI reference

The current CLI entry point is:

```bash
python3 /opt/okf-wiki/okf-wiki-install/skills/okf-wiki/scripts/okf.py
```

The available subcommands reported by the CLI are:

| Command | Purpose |
|---|---|
| `bootstrap` | Bootstrap a local OKF Wiki installation |
| `init` | Initialize a wiki vault |
| `ingest` | Ingest an immutable raw source (then skeleton `sources/` page) |
| `create` | Create a skeleton curated page |
| `update` | Record an intentional page update |
| `search` | Search curated knowledge |
| `status` | Show vault status |
| `index` | Rebuild curated indexes |
| `diff` | Show pending Git changes |
| `lint` | Run health checks |
| `restore` | Restore a vault from its Git remote (or fresh local) |
| `migrate` | Inventory (then, on approval) migrate an explicit legacy knowledge base |

General help:

```bash
python3 /opt/okf-wiki/okf-wiki-install/skills/okf-wiki/scripts/okf.py --help
```

For command-specific options, use:

```bash
python3 /opt/okf-wiki/okf-wiki-install/skills/okf-wiki/scripts/okf.py COMMAND --help
```

The presence of a CLI command does not by itself mean that every workflow has been fully tested. Consult the current project state and verify behavior before relying on a command for a consequential operation.

## 6. Design and safety principles

- Markdown is the canonical knowledge representation.
- OKF provides the metadata and structural conventions.
- Git provides history, rollback, and auditability.
- `raw/` preserves source material; `curated/` contains interpreted knowledge.
- Quartz is a read-oriented WebView, not the canonical knowledge store.
- Obsidian is the intended human editing environment.
- Local operation must not depend on GitHub, Obsidian, or Tailscale.
- Optional integrations must not become prerequisites for the offline core.
- Secrets must not be stored in public repositories.
- The WebView serves a built subset (curated pages only) of the vault, on loopback only. The vault directory itself is never served or modified by the WebView.
- Personal configuration belongs in the private vault or private infrastructure, as appropriate.
- Configuration files containing private information must have restrictive permissions.
- Agents may act autonomously only within the authorization and safety boundaries established by the user.
- Meaningful operations should leave granular Git checkpoints.
- Never overwrite or delete knowledge silently.
- Do not infer personal preferences or populate private configuration without authorization.
- Prefer inspection and dry runs before unfamiliar or consequential changes.

## 7. Current project state

**Last documented checkpoint: 2026-12-12 (Phase 8 merged and pushed — roadmap Phases 0–8 executed)**

Detailed per-phase history, decisions, and operational incidents live in [`ROADMAP.md`](ROADMAP.md). This section lists status only.

This section records the state established during the current implementation session. It must be updated whenever a milestone changes the actual project state.

### 7.1 Installer repository

- Repository: `pennyworthatc/okf-wiki-install`
- Branch: `main`
- `main` head: see `git log` / `origin/main` (commit hashes change with each milestone; ROADMAP.md records them per phase).
- `origin/main` was in sync at `56189ab` before the Phase 4 documentation commit, and at `a0f9084` before the Phase 5 work (Phase 4 close-out).
- Working tree: clean. Phase 5 was developed on the `phase5-quartz` worktree branch, reviewed, merged (fast-forward) and the worktree removed. Phase 6 followed the same convention on the `phase6-sync` worktree (`/opt/okf-wiki/okf-wiki-install-phase6`): reviewed, merged (fast-forward), worktree removed.
- Offline bootstrap and core CLI scripts are present.
- The local OKF Wiki agent skill and reference implementations are present.
- Quartz v5.5.0 is vendored at `quartz/` (see `quartz/PINNED.md` for the pin record; `quartz/tools/` holds the loopback-only static server; `packaging/` holds the systemd user unit).

### 7.2 Vault repository

- Path: `/opt/okf-wiki/okf-wiki-vault`
- Branch: `main`
- Latest commit: see `git log` (Phase 4 commits: `801ac81` create curated pages, `64af07d` update, `29b3f4e` log, `740dff6` skeleton sources)
- Working tree: clean after Phase 4. `lint` reports 0 problems across 11 pages.
- Remote: private `pennyworthatc/okf-wiki-vault` on GitHub, added as `origin` in Phase 6; `main` pushed (at `740dff6`, then the Phase 6 scaffold commit; see ROADMAP.md). Created 2026-12-11 after leak gates.
- Initial vault structure and agent instructions are present.
- `.okf-wiki/config.yaml` has restrictive permissions (`600`).
- Configuration keys `interests`, `contracts`, and `gates` exist but are intentionally unpopulated.
- `.okf-wiki/skill` links to the installer skill.

### 7.3 Ingested reference sources

The following sources have been ingested into `raw/` and committed individually:

| Source | Raw file | Ingestion commit |
|---|---|---|
| Open Knowledge Format v0.3 specification | `okf-spec-v03-a1fcc51b.md` | `c4fcd40` |
| Pi `llm-wiki-okf` README | `readme-a258e732.md` | `d53e832` |
| Pi reference/provenance | `reference-acb7d801.md` | `bdb726b` |
| Hermes LLM-Wiki skill v2.1.0 | `skill-0229e37c.md` | `695ba77` |
| Hermes reference/provenance | `reference-013580de.md` | `9cde26d` |

The canonical OKF specification was downloaded from:

`https://raw.githubusercontent.com/open-knowledge-format/open-knowledge-format/main/SPEC.md`

Its downloaded file had 943 lines and SHA-256:

`a1fcc51be23fce5c1e4e198f0a71af6046a5286503959caa4009311f74fac3f1`

The Pi and Hermes materials are reference implementations, not replacements for the canonical OKF specification or this project's own instructions.

### 7.4 Implemented versus not yet implemented

| Component | State |
|---|---|
| Public installer repository | Implemented |
| Offline vault bootstrap | Implemented |
| `raw/` and `curated/` structure | Implemented |
| Initial vault instructions and configuration skeleton | Implemented |
| CLI scripts and local agent skill | Present; individual workflows require appropriate verification |
| Raw ingestion | Executed successfully for five sources |
| Automatic log updates and index rebuild during ingestion | Verified during the five ingestions |
| Per-ingestion Git checkpoints | Verified |
| CLI workflows (status/search/lint/index/update/diff) | Exercised and verified on a scratch vault and on the real vault (Phase 4) |
| Curated knowledge creation | Complete — 11 curated pages (6 knowledge pages + 5 source skeletons), lint clean |
| Vault GitHub remote | Implemented — private `pennyworthatc/okf-wiki-vault`, `origin` of the vault, `main` pushed (Phase 6) |
| Quartz WebView | Implemented: v5.5.0 vendored at `quartz/`, curated-only build verified, `okf-wiki-quartz.service` user unit active on `127.0.0.1:8080` (loopback-only, verified) |
| Obsidian integration | Partial — committed `.obsidian/` scaffold in the vault; desktop app is user-side (Phase 6) |
| Tailscale access | Implemented — `tailscale serve` publishes the loopback WebView (HTTPS, tailnet-only) at `https://<node>.ts.net` (actual hostname redacted from this public repo; see the private infra repo); leak battery re-verified through the proxy (Phase 7) |
| Infrastructure repository and automation | Implemented — private `pennyworthatc/okf-wiki-infra` (bootstrap, backups, key material) + private `pennyworthatc/okf-wiki-backups` (encrypted archives); nightly `okf-backup.timer` active; restore drill passed (Phase 7) |
| Existing knowledge-base migration | Complete — legacy private `pennyworthatc/llm-wiki` migrated via `okf migrate` (9 raw sources + 12 curated pages + 11 source skeletons curated; lint 0 across 34 pages) |
| Scheduled health checks | Implemented — weekly `okf-health.timer` (lint, index-drift, backup decrypt spot-check; Saturdays 04:00 UTC) + Telegram watcher cronjob |

Do not describe a planned component as installed or operational until it has been implemented and verified.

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

## 9. Agent and conversation handoff standard

This README is the project's shared operational reference. It exists so that a new AI agent, model, or conversation can resume work without relying on conversational memory.

At the beginning of a new work session, the agent must:

1. Read this README in full.
2. Read the root `AGENTS.md` and the relevant skill instructions.
3. Inspect the current Git status of each repository involved.
4. Verify local commits and their relationship to configured remotes.
5. Inspect the actual files and scripts relevant to the proposed task.
6. Compare the live implementation with the status and roadmap recorded here.
7. Identify discrepancies before making changes.

Do not assume that the state recorded in this README is still current. Git and the filesystem are authoritative.

### 9.1 Before making changes

- Identify which repository owns the change.
- Check for uncommitted work.
- Check whether the local branch is ahead of, behind, or divergent from its remote.
- Inspect the relevant implementation before proposing modifications.
- Prefer bounded, read-only inspection first.
- Use dry runs when available.
- Explain any operation that changes files, Git history, remotes, or infrastructure before executing it.

### 9.2 After a milestone

Update this README whenever a meaningful milestone changes:

- implemented functionality;
- repository structure;
- CLI behavior;
- installation or integration status;
- security or recovery procedures;
- completed or deferred roadmap items;
- the recommended next action.

Record actual commit hashes and remote synchronization status. Do not invent or infer them.

### 9.3 Handoff checkpoint

A handoff should include:

```text
Project:
Current date:

Installer:
  branch:
  HEAD:
  working tree:
  remote status:

Vault:
  branch:
  HEAD:
  working tree:
  remote status:

Infrastructure:
  status:

Completed in this session:
  - ...

Changes not yet committed:
  - ...

Known limitations or blockers:
  - ...

Next recommended action:
  - ...

Relevant files:
  - ...
```

Never include passwords, tokens, private keys, decrypted secrets, or private personal configuration in a handoff.

## 10. Recovery and Git safety

Git history is the primary recovery mechanism for knowledge and installer changes.

Before a consequential operation:

1. Inspect `git status`.
2. Inspect the relevant files.
3. Confirm the target repository and branch.
4. Make a checkpoint if appropriate.
5. Perform the operation.
6. Inspect the resulting diff.
7. Verify the resulting state.
8. Commit only the intended changes.

Do not use destructive commands such as `reset --hard`, `clean -fd`, or recursive deletion as routine cleanup. Do not force-push. If a branch has diverged from its remote, stop and inspect the histories before reconciling them.

Vault and infrastructure repositories are private assets. Their remotes, backup destinations, and access controls must be explicitly configured and verified before synchronization or deployment.

## 11. Quartz WebView operations (build / update / recover)

The WebView is a built static copy of the *curated* vault pages, regenerated
from the vault on demand. The vault remains canonical; the build output is
disposable. Serving is loopback-only; access from another machine is via SSH
tunnel (`ssh -L 8080:127.0.0.1:8080 <server>`) — never expose the port
publicly.

Paths (after merge to `main`; in the review worktree substitute
`/opt/okf-wiki/okf-wiki-install-phase5/`):

- Quartz: `/opt/okf-wiki/okf-wiki-install/quartz` (vendored v5.5.0, `PINNED.md`)
- Content source: `/opt/okf-wiki/okf-wiki-vault` (read-only input, never written)
- Build output: `quartz/public/` (gitignored, disposable)
- Service unit: `packaging/okf-wiki-quartz.service` (systemd **user** unit)

### 11.1 Rebuild after vault changes

```bash
cd /opt/okf-wiki/okf-wiki-install/quartz
npx quartz build -d /opt/okf-wiki/okf-wiki-vault -o public
```

The running service serves `public/` from disk, so new content appears
immediately after a rebuild — no restart needed. Rebuild is atomic enough for
single-user use; if it is interrupted, simply rebuild.

**Automatic rebuilds:** the vault's client-side `reference-transaction`
hook (installed from the infra repo's `webview/install-hook.sh`) triggers
this rebuild automatically whenever a push or pull updates `origin/main`
— no manual step needed on this machine. A failed rebuild never blocks
the push; the log is at `~/.local/state/okf-webview/rebuild.log` and the
weekly health check (§15.3) re-verifies the WebView end to end.

**Knowledge graph rebuilds:** the same hook also refreshes a graphify
knowledge graph of the vault (`graphify-out/graph.json`, gitignored) via
`graphify update <vault> --force` — deterministic extraction, no LLM,
~3 s incremental (only changed files re-extracted). Agents query it
*before* reading pages for the peek-first subjects listed in the vault's
`AGENTS.md` (`graphify query|path|explain|section --graph
<vault>/graphify-out/graph.json`). Manual refresh:
`graphify update /opt/okf-wiki/okf-wiki-vault --force`.

### 11.2 Service management (after Phase 5 merge)

```bash
mkdir -p ~/.config/systemd/user
cp packaging/okf-wiki-quartz.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now okf-wiki-quartz.service
systemctl --user status okf-wiki-quartz.service --no-pager
```

The service runs `quartz/tools/serve.mjs` bound to `127.0.0.1:8080`. Verify
exposure after any change:

```bash
ss -ltnp | grep 8080   # must show 127.0.0.1:8080 only
```

Lingering (start at boot without login): `sudo loginctl enable-linger ubuntu`
— opt-in, not enabled by this project.

### 11.3 Recovery

- **Corrupt/missing build output:** delete `quartz/public/` and rebuild
  (§11.1). Nothing else is affected.
- **Broken Quartz install:** re-run `npm ci` in `quartz/`; if the vendored
  tree itself is damaged, restore `quartz/` (minus our files:
  `quartz.config.yaml`, `PINNED.md`, `tools/`) from the pin record in
  `quartz/PINNED.md` and re-apply the config, then `npm ci` and rebuild.
- **Bad config change:** `quartz.config.yaml` is versioned in Git; revert it
  with Git and rebuild. `quartz.config.default.yaml` (upstream) stays
  unmodified.
- **Service fails to start:** `journalctl --user -u okf-wiki-quartz.service`
  for logs. The server refuses non-loopback binds by design; check that
  `OKF_QUARTZ_HOST` is unset or loopback.
- **Privacy re-check after any change:** confirm `public/` contains no
  `raw/`, `log.md`, `AGENTS*`, `.okf-wiki/`, `.obsidian/` content and that the
  listener is loopback-only (§11.2).

### 11.4 Known limitations (accepted)

- Curated pages cite provenance as `/raw/...` paths; those links are
  intentionally dead in the WebView (raw sources are excluded by decision).
- `localhost` remains in a few tag/theme strings generated by Quartz; harmless
  for a loopback-only site.
- `--serve` (Quartz dev server) is not used in production; it is documented by
  upstream as preview-only. The static server + rebuild flow (§11.1–11.2) is
  the supported path.

## 12. Human editing and synchronization (Obsidian, private remote)

The vault is the canonical knowledge. Humans edit it in Obsidian; agents edit
it through the CLI; Git synchronizes both. The private GitHub repository is
the durable copy: if the machine dies, the knowledge base is rebuilt from it.

### 12.1 Layout and sync model

- Vault: `/opt/okf-wiki/okf-wiki-vault` (this machine), `origin` =
  `https://github.com/pennyworthatc/okf-wiki-vault` (**private**).
- The private remote is the single synchronization point and the backup of
  record. One remote, two writers (human in Obsidian, agent via CLI).
- `.okf-wiki/config.yaml` is machine-local (mode 600, gitignored): it is
  never committed, never restored, never synced. Recreate it per machine.
- `.obsidian/` is committed except for device-local state, which
  `.obsidian/gitignore` lists (`workspace.json`, `cache/`) — keep that list
  updated per device if new state files appear.

### 12.2 Daily editing rules (both writers)

1. Before editing: `git -C <vault> pull --ff-only` (or `okf restore`).
2. Edits in Obsidian are ordinary Markdown; commit small and descriptive.
3. Before pushing: `okf lint` must pass; `okf index` if pages were added.
4. Push with normal `git push` only. Never force-push, never rebase shared
   history, never rewrite `main`.
5. If a pull is not a fast-forward, STOP: two writers diverged. Resolve the
   conflict deliberately (inspect both sides, keep provenance), then commit
   the resolution as its own `merge:` commit. Do not pick a side silently.

### 12.3 Obsidian on a desktop

1. Install Obsidian and clone the vault:
   `git clone https://github.com/pennyworthatc/okf-wiki-vault`.
2. Obsidian → *Open folder as vault* → the cloned folder. The committed
   `.obsidian/` scaffold supplies safe defaults (core plugins only, no
   community plugins, no telemetry-ish settings).
3. The vault ships a `.okf-wiki/skill` symlink and expects the installer
   nearby for agent tooling; cloning `okf-wiki-install` next to the vault
   restores the full setup (or run the installer's bootstrap).
4. Recommended community-plugin policy: none. If you later add plugins,
   their config lands in `.obsidian/` — review before committing.

### 12.4 Disaster recovery — rebuild anywhere

On a new machine (or this one, after loss), with Git and Python 3:

```bash
git clone https://github.com/pennyworthatc/okf-wiki-install /opt/okf-wiki/okf-wiki-install
python3 /opt/okf-wiki/okf-wiki-install/skills/okf-wiki/scripts/okf.py \
  restore --remote https://github.com/pennyworthatc/okf-wiki-vault.git \
  /opt/okf-wiki/okf-wiki-vault
```

`okf restore` clones the private vault remote, verifies the checkout with
`okf lint`, and prints the Git state. Without a remote it creates a fresh
local vault instead. It never merges non-fast-forward state and refuses to
touch a non-Git directory that is not empty. Private configuration
(`.okf-wiki/config.yaml`) is not part of the remote and must be recreated
locally.

### 12.5 What is intentionally out of scope

Real-time sync services (Obsidian Sync, Syncthing), mobile, and public
publishing are not part of this design: Git through the private remote is
the only synchronization channel, and the Quartz WebView remains
loopback-only (§11). Publishing the wiki is a separate decision.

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

## 14. Infrastructure and private access (tailscale, backups, rebuild)

Phase 7 moved machine-specific operations into a fourth, **private**
repository: [`okf-wiki-infra`](https://github.com/pennyworthatc/okf-wiki-infra)
(checkout: `/opt/okf-wiki/okf-wiki-infra`). Its README is the operational
source of truth for infra; this section records the design and the verified
procedures.

### 14.1 Repositories and responsibilities

| Repository | Visibility | Holds |
|---|---|---|
| `okf-wiki-install` | public | installer, `okf` CLI, docs, skills (this repo) |
| `okf-wiki-vault` | private | knowledge content — canonical, rebuildable via `okf restore` (§12.4) |
| `okf-wiki-infra` | private | server bootstrap, backup tooling, age public key |
| `okf-wiki-backups` | private | nightly age-encrypted archives of agent/KB secrets & config |

The backup payload is the layer that exists nowhere else: `~/.hermes/.env`
(agent secrets), `~/.hermes/config.yaml` (incl. git-protection rules),
`~/.config/gh/hosts.yml` (GitHub credential for the private remotes),
`~/.gitconfig`, the vault's machine-local `.okf-wiki/config.yaml`, the
`okf-wiki` agent skill, and the age key itself. Vault content is
deliberately **not** in the backup — it is protected by its own private
remote, and duplicating it would double the exposure surface for no gain.

### 14.2 Private access over Tailscale

The WebView keeps its loopback-only bind (§11). Tailnet members get HTTPS:

```bash
sudo tailscale serve --bg --https=443 http://127.0.0.1:8080
# → https://<node>.ts.net/   (tailnet only; hostname = `tailscale dns status`)
```

Verified through the proxy: pages 200; `/log.md`, `/raw/...`,
`/AGENTS.md`, `/.okf-wiki/config.yaml`, traversal → 404 (same battery as
§11.2 — the proxy adds no exposure). Nothing is public: no Funnel, no
routable bind, ever. From other machines on the tailnet, open the ts.net
URL; from anywhere else, the SSH tunnel remains the fallback.

### 14.3 Encrypted off-box backups

- Key: `age` keypair generated on-box. Public key committed in the infra
  repo (`secrets/age.pub`); private key at `~/.config/okf-infra/age.key`
  (mode 600) — **keep an offline copy; without it the backups are
  unrecoverable by design.**
- Schedule: `okf-backup.timer` (systemd user timer, nightly 03:30 UTC,
  `Persistent=true` — catches up after downtime; linger is enabled).
- Run: `okf-backup.sh` tars the manifest, encrypts with the public key
  BEFORE anything leaves the machine, pushes to the private backups repo,
  then decrypt-verifies the pushed archive (round trip). Retention: 30
  days of archives, pruned before each push.
- Manual run / logs: `systemctl --user start okf-backup.service`;
  `journalctl --user -u okf-backup.service`.

### 14.4 Restore procedures (drilled 2026-12-12)

Agent/config layer:

```bash
git clone https://github.com/pennyworthatc/okf-wiki-backups /tmp/backups
LATEST=$(ls -1 /tmp/backups/okf-agent-config-*.age | tail -1)
age -d -i ~/.config/okf-infra/age.key "$LATEST" | tar -tz          # inspect
age -d -i ~/.config/okf-infra/age.key "$LATEST" \
  | tar -xz --absolute-names                                        # real restore (from /)
```

Archives store absolute paths by design; for a TEST extraction rewrite the
root (`--transform 's|^/|/tmp/drill/|'`) — never extract test archives with
`--absolute-names` against the live system. Drill result: fresh clone →
decrypt → all 9 files present and byte-identical to the live originals.

Knowledge layer: §12.4 (`okf restore`) — re-verified during the drill
(lint 0 problems on the restored clone).

Full machine rebuild: `server/bootstrap.sh` in the infra repo (fresh
Ubuntu → Tailscale, installer, vault restore, Quartz service, tailnet
HTTPS, backup timer, prompts for the offline age key and secret restore).

### 14.5 Incident note (2026-12-12, drill)

The first drill extracted with `--absolute-names` and briefly overwrote
live files with byte-identical copies (same content, minutes old — no
damage; permissions re-verified 600). Lesson recorded here and in the infra
README: `--absolute-names` is for real restores only; tests must rewrite
the root.

## 15. Migration and routine maintenance

### 15.1 Migrating an external knowledge base (`okf migrate`)

The installer never scans the host for knowledge bases — migration is
always user-prompted: **you name the source path**. The procedure, tested
against the legacy `pennyworthatc/llm-wiki` (Phase 8):

```bash
# 1. Inventory (read-only; classifies raw-eligible / curated / old-system files)
python3 $S/okf.py migrate /path/to/old-wiki --plan /tmp/plan.json

# 2. Review the JSON plan, then execute the reviewed plan explicitly
python3 $S/okf.py migrate --yes /tmp/plan.json
```

Behavior: files under `raw/`, `sources/`, `attachments/` are ingested as
immutable raw sources (hash-named, duplicate-detected, scoped commits); the
source's own README/SCHEMA/index/log are inventoried but **never converted**
(they describe the old system's behavior, which this project replaces);
every other Markdown page becomes a converted curation skeleton — content
verbatim, REVIEW marker set, unmappable old metadata preserved under
`legacy:` in frontmatter. Curation then proceeds as normal (§4.3): re-key
footnotes to `sources[].id`, link `/raw/...` provenance, normalize
`[[wikilinks]]` to absolute `/curated/...` paths, `okf index && okf lint`
(must be 0) before committing. Lint intentionally fails on un-curated
migrated pages — that is the curation gate, not a bug.

`migrate` vs `restore` — decision rule: if the foreign source *is* your KB
(same wiki revived, OKF-shaped, Git-hosted), **adopt** it with `okf
restore --remote` (it becomes the vault, history preserved). If it is *a
different* KB merging into yours, **absorb** it with `okf migrate` (its
pages become new raw + curation skeletons inside the current vault).
Restore replays this project's own Git history; migrate adds foreign
content as new, flagged material.

### 15.2 Rollback of a bad edit

The vault's Git history is the rollback mechanism:

```bash
cd /opt/okf-wiki/okf-wiki-vault
git log --oneline -- <page>            # find the last good commit
git revert --no-edit <bad-commit>      # creates an inverse commit (safe)
okf index && okf lint && git push      # verify, then push the revert
```

`git revert` (never `reset --hard`) keeps history append-only and
sync-safe: both writers pull the revert as an ordinary commit. If the bad
change is the working tree and uncommitted: `git checkout -- <page>` (or
`git restore <page>`), then `okf lint`. Recovery from a broken machine is
not rollback at all — it is §12.4 (`okf restore`).

### 15.3 Maintenance cadence (automated)

| Check | Schedule | Mechanism |
|---|---|---|
| Encrypted agent/KB config backup | nightly 03:30 UTC | `okf-backup.timer` (§14.3) |
| Vault health (lint, index-drift, backup decrypt + freshness) | Saturdays 04:00 UTC | `okf-health.timer` → `okf-health.sh` (infra repo) |
| Failure notification | Saturdays 05:00 UTC | Hermes cronjob `okf-health-watcher` (job `9805e3a08dd4`, **script-only `no_agent`** — `~/.hermes/scripts/okf-health-watch.sh`, no LLM in the loop) reads the service result and reports to this chat |

Manual run: `systemctl --user start okf-health.service` (logs:
`journalctl --user -u okf-health.service`). The health check exits
non-zero on any problem — lint failures, index drift (a no-op rebuild that
changes indexes), undecryptable backup archives, or a newest archive older
than 3 days — which is what the watcher reports. Lint on the migrated
corpus is deliberately strict: every curated page must carry provenance.

The watcher is intentionally script-only (`no_agent`): an LLM in the loop
adds a 503/timeout failure mode under provider congestion (observed
2026-12-12: two test fires died on `HTTP 503` before making a single API
call, while the same check via script reported instantly). Report-only
jobs need no reasoning — keep them LLM-free.

---

**Project rule:** When implementation and documentation disagree, inspect the implementation, establish the actual state, and update the documentation. Never make the project appear more complete than it is.
