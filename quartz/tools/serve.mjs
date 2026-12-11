// Minimal static file server for the OKF Wiki Quartz build output.
// Loopback-only by design: the vault is private and this must never bind a
// routable address. No dependencies beyond Node >= 22.
import http from 'node:http'
import { createReadStream, existsSync, statSync } from 'node:fs'
import { extname, join, normalize, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(fileURLToPath(new URL('../public', import.meta.url)))
const host = process.env.OKF_QUARTZ_HOST ?? '127.0.0.1'
const port = Number(process.env.OKF_QUARTZ_PORT ?? 8080)

if (host !== '127.0.0.1' && host !== 'localhost' && host !== '::1') {
  console.error(`Refusing to bind non-loopback host: ${host}`)
  process.exit(1)
}

const types = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.pdf': 'application/pdf',
  '.map': 'application/json',
}

function resolvePath(urlPath) {
  let p
  try {
    p = decodeURIComponent(urlPath.split('?')[0])
  } catch {
    return null
  }
  if (p.includes('\0')) return null
  const clean = normalize(p).replace(/^(\.\.[/\\])+/, '')
  let abs = join(root, clean)
  if (!abs.startsWith(root)) return null
  const candidates = [abs, abs + '.html', join(abs, 'index.html')]
  for (const c of candidates) {
    try {
      const st = statSync(c)
      if (st.isFile()) return c
    } catch {}
  }
  return null
}

const server = http.createServer((req, res) => {
  const file = req.method === 'GET' || req.method === 'HEAD' ? resolvePath(req.url ?? '/') : null
  const target = file ?? join(root, '404.html')
  const status = file ? 200 : 404
  const ext = extname(target).toLowerCase()
  res.writeHead(status, {
    'content-type': types[ext] ?? 'application/octet-stream',
    'cache-control': ext === '.html' ? 'no-cache' : 'public, max-age=3600',
    'x-content-type-options': 'nosniff',
    'referrer-policy': 'no-referrer',
  })
  if (req.method === 'HEAD') return res.end()
  createReadStream(target).pipe(res)
})

server.listen(port, host, () => {
  console.log(`okf-wiki-quartz serving ${root} at http://${host}:${port}`)
})
