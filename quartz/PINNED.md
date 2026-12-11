# Quartz pin record

This directory vendors Quartz v5.5.0 exactly as released upstream. Do not edit
vendored files except `quartz.config.yaml` (our local configuration) and the
files this project adds (`PINNED.md`, `tools/serve.mjs`).

| Field | Value |
|---|---|
| Project | Quartz (jackyzha0/quartz) |
| Version | v5.5.0 |
| Tag | `v5.5.0` |
| Commit | `ec55051880c91264d6fa1627448aee2d827b83e8` |
| Source | https://codeload.github.com/jackyzha0/quartz/tar.gz/refs/tags/v5.5.0 |
| Tarball SHA-256 | `165c81c35d4ec9c3a163ccce1aada77a8e0f239a8eb49ca46d8dc8f35f3a7c48` |
| Vendored | 2026-12-11 |
| License | MIT (`LICENSE.txt` preserved from upstream) |

Rationale for vendoring instead of a git submodule: the installer must stay
offline-capable; a submodule would make every fresh install depend on network
access to GitHub. `npm ci` still needs the network once per machine (378
packages, ~416 MB in `node_modules/`), but the pinned source itself is in-repo.

Upgrade procedure: download the new release tarball, verify its SHA-256 against
the upstream release page, replace the contents of this directory (keeping
`quartz.config.yaml`, `PINNED.md`, `tools/`), re-run `npm ci`, rebuild, and
update this file with the new tag/commit/hash.

Our files (not upstream):

- `quartz.config.yaml` — OKF Wiki configuration (extends the upstream default
  at `quartz.config.default.yaml`, which is unmodified).
- `tools/serve.mjs` — dependency-free static file server, loopback-only by
  design; refuses to bind any non-loopback address.
