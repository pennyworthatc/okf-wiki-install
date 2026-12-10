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
- Personal configuration belongs in the private vault or private infrastructure, as appropriate.
- Configuration files containing private information must have restrictive permissions.
- Agents may act autonomously only within the authorization and safety boundaries established by the user.
- Meaningful operations should leave granular Git checkpoints.
- Never overwrite or delete knowledge silently.
- Do not infer personal preferences or populate private configuration without authorization.
- Prefer inspection and dry runs before unfamiliar or consequential changes.

## 7. Current project state

**Last documented checkpoint: 2026-12-10**

Detailed per-phase history, decisions, and operational incidents live in [`ROADMAP.md`](ROADMAP.md). This section lists status only.

This section records the state established during the current implementation session. It must be updated whenever a milestone changes the actual project state.

### 7.1 Installer repository

- Repository: `pennyworthatc/okf-wiki-install`
- Branch: `main`
- `main` head: see `git log` / `origin/main` (commit hashes change with each milestone; ROADMAP.md records them per phase).
- `origin/main` was in sync at `56189ab` before the Phase 4 documentation commit.
- Working tree: clean at the last check, apart from the untracked `graphify-out/` directory, which is now gitignored.
- Offline bootstrap and core CLI scripts are present.
- The local OKF Wiki agent skill and reference implementations are present.

### 7.2 Vault repository

- Path: `/opt/okf-wiki/okf-wiki-vault`
- Branch: `main`
- Latest commit: see `git log` (Phase 4 commits: `801ac81` create curated pages, `64af07d` update, `29b3f4e` log)
- Working tree: clean after Phase 4.
- No Git remote is configured.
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
| Curated knowledge creation | Phase 4: 6 pages authored and linked (concepts ×3, entities ×2, notes ×1) |
| Vault GitHub remote | Not configured |
| Quartz WebView | Not installed |
| Obsidian integration | Not configured |
| Tailscale access | Not configured |
| Infrastructure repository and automation | Not created/configured |
| Existing knowledge-base migration | Not started |
| Scheduled health checks | Not configured |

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

**Status: In progress (initial pass complete)**

- Inspect the ingested OKF and implementation references. — done
- Define and test the first curated pages. — done (6 pages)
- Verify provenance conventions. — done (footnote-keyed-to-`sources[].id`, `/raw/` resources)
- Exercise intentional page updates. — done (`okf update --touch-generated`)
- Verify search and index behavior. — done
- Test lint/health checks and document their actual behavior. — done (see ROADMAP.md; known gaps logged)

Known gaps are tracked in ROADMAP.md ("Phase 4") and `curated/notes/phase4-open-questions.md` in the vault. Fixed in the 2026-12-10 follow-up: scoped `git add` in ingest/update (no more `-A` sweep), lint now flags pages with no `sources` key, `--touch-generated` warns when `generated` is absent, lint ignores links inside code spans/fenced blocks, and `okf create` / ingest→skeleton-page wiring exists. `search` deliberately has no ranking — the calling model re-ranks the hits from title/description, which is sufficient at this corpus size; revisit if the vault grows past a few hundred pages. Frontmatter re-serialization drift on `update` is accepted as-is (values preserved, only formatting normalized).

### Phase 5 — Quartz WebView

**Status: Pending**

- Select and pin a Quartz version.
- Configure a local, read-oriented view of the vault.
- Keep the Markdown vault as the canonical source.
- Verify that the WebView does not expose the vault publicly.
- Document build, update, and recovery procedures.

### Phase 6 — Human editing and private synchronization

**Status: Pending**

- Configure Obsidian against the vault.
- Decide and document the private vault GitHub remote.
- Establish a safe synchronization workflow.
- Verify conflict handling and recovery.
- Keep credentials outside the public installer.

### Phase 7 — Infrastructure and remote access

**Status: Pending**

- Create/configure `okf-wiki-infra`.
- Add reproducible server configuration and deployment automation.
- Configure Tailscale for private access.
- Establish encrypted secrets and separate backups.
- Verify restore procedures.

### Phase 8 — Migration and routine maintenance

**Status: Pending**

- Inspect any existing knowledge base before migration.
- Define a non-destructive migration procedure.
- Preserve provenance and source material.
- Test health checks and periodic maintenance.
- Document backup, restore, and rollback.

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

## 11. Immediate next action

Phase 4's initial pass is done: curated pages are authored, provenance conventions are exercised, and the core CLI paths have been verified end to end (see ROADMAP.md). Remaining Phase 4 work is closing the known gaps listed in ROADMAP.md and in the vault's `curated/notes/phase4-open-questions.md`.

Next action: decide whether to fix the known CLI/lint gaps (git add -A scope, lint missing-provenance blind spot, `--touch-generated` silent no-op) or defer them, and then close Phase 4. Quartz should follow only after the vault's basic knowledge operations, provenance, indexing, and health checks have been adequately tested.

---

**Project rule:** When implementation and documentation disagree, inspect the implementation, establish the actual state, and update the documentation. Never make the project appear more complete than it is.
