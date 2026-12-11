# tools/

Project additions to the vendored Quartz tree (not upstream files).

## serve.mjs

Minimal static file server for `quartz/public/`. Dependency-free (Node >= 22
stdlib only).

Security properties:

- Binds `127.0.0.1` by default (`OKF_QUARTZ_HOST` may only be `127.0.0.1`,
  `localhost`, or `::1` — any other value aborts at startup). The wiki vault is
  private; this server must never bind a routable interface.
- Resolves paths under the served root only; rejects `..` traversal and
  NUL bytes; falls back to `404.html` per Quartz's static-link conventions
  (`/path` serves `path.html` or `path/index.html`).

Environment:

| Variable | Default | Notes |
|---|---|---|
| `OKF_QUARTZ_HOST` | `127.0.0.1` | non-loopback values are refused |
| `OKF_QUARTZ_PORT` | `8080` | |

Run:

```bash
node /opt/okf-wiki/okf-wiki-install/quartz/tools/serve.mjs
```

In normal operation this is managed by the `okf-wiki-quartz.service` systemd
user unit (see `../../packaging/okf-wiki-quartz.service`); run it by hand only
for testing.
