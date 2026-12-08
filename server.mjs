import { createServer } from 'node:http';
import { createHash } from 'node:crypto';
import { readFile, stat } from 'node:fs/promises';
import { networkInterfaces } from 'node:os';
import { extname, normalize, resolve } from 'node:path';
import { acceptWebSocket } from './server/websocket.mjs';
import { createRoomManager } from './server/rooms.mjs';

const ROOT = resolve('.');
const etagCache = new Map(); // fullPath -> { sig, etag }
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.gif': 'image/gif',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2',
  '.txt': 'text/plain; charset=utf-8',
};

const ALLOWED_PREFIXES = ['/index.html', '/style.css', '/src/', '/ui/', '/assets/'];

const server = createServer(async (req, res) => {
  if (!['GET', 'HEAD'].includes(req.method)) {
    res.writeHead(405, { Allow: 'GET, HEAD' });
    res.end();
    return;
  }
  const rawPath = decodeURIComponent((req.url || '/').split('?')[0]);
  if (rawPath === '/health') {
    res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(req.method === 'HEAD' ? undefined : 'ok');
    return;
  }
  const rel = rawPath === '/' ? '/index.html' : rawPath;
  if (!ALLOWED_PREFIXES.some(p => rel === p || rel.startsWith(p))) {
    res.writeHead(404);
    res.end('Not found');
    return;
  }
  const fullPath = resolve(ROOT, normalize(rel.slice(1)));
  if (!fullPath.startsWith(ROOT)) {
    res.writeHead(403);
    res.end('Forbidden');
    return;
  }
  try {
    const ct = MIME[extname(fullPath).toLowerCase()] || 'application/octet-stream';
    const isCloud = Boolean(process.env.PORT);
    const cacheable = isCloud && (rel.startsWith('/assets/') || rel.startsWith('/ui/fonts/'));
    if (cacheable) {
      const info = await stat(fullPath);
      const sig = `${info.size}:${info.mtimeMs}`;
      const cached = etagCache.get(fullPath);
      let body = null;
      let etag;
      if (cached && cached.sig === sig) {
        etag = cached.etag;
      } else {
        body = await readFile(fullPath);
        etag = `"${createHash('sha1').update(body).digest('base64url').slice(0, 16)}"`;
        etagCache.set(fullPath, { sig, etag });
      }
      const headers = {
        'Content-Type': ct,
        'Cache-Control': 'public, no-cache',
        'ETag': etag,
        'X-Content-Type-Options': 'nosniff',
      };
      if (req.headers['if-none-match'] === etag) {
        res.writeHead(304, headers);
        res.end();
        return;
      }
      if (!body && req.method !== 'HEAD') body = await readFile(fullPath);
      res.writeHead(200, headers);
      res.end(req.method === 'HEAD' ? undefined : body);
      return;
    }
    const body = await readFile(fullPath);
    res.writeHead(200, {
      'Content-Type': ct,
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    });
    res.end(req.method === 'HEAD' ? undefined : body);
  } catch {
    res.writeHead(404);
    res.end('Not found');
  }
});

const rooms = createRoomManager();
server.on('upgrade', (req, socket) => {
  if ((req.url || '').split('?')[0] !== '/ws') { socket.destroy(); return; }
  acceptWebSocket(req, socket, conn => rooms.handleConnection(conn));
});

server.on('error', error => {
  console.error(`Cannot start StickmanWar server: ${error.message}`);
  process.exitCode = 1;
});

const lan = process.argv.includes('--lan');
const isCloud = Boolean(process.env.PORT);
const host = (lan || isCloud) ? '0.0.0.0' : '127.0.0.1';
const port = Number(process.env.PORT ?? process.env.STICKFRONT_PORT ?? 4173);
server.listen(port, host, () => {
  const p = server.address().port;
  console.log(`StickmanWar HD Hi-Bit: http://${host === '0.0.0.0' ? '127.0.0.1' : host}:${p}`);
  if (lan) {
    const ips = Object.values(networkInterfaces()).flat()
      .filter(n => n && n.family === 'IPv4' && !n.internal)
      .map(n => n.address);
    console.log('LAN mode: may khac cung mang mo mot trong cac dia chi sau:');
    for (const ip of ips) console.log(`  http://${ip}:${p}`);
    console.log(`Remote (Internet): chay "cloudflared tunnel --url http://127.0.0.1:${p}" de lay link cho ban be tu xa.`);
  }
});
