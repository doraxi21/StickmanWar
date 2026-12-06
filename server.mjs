import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, normalize, resolve } from 'node:path';

const ROOT = resolve('.');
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
    const body = await readFile(fullPath);
    const ct = MIME[extname(fullPath).toLowerCase()] || 'application/octet-stream';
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

server.on('error', error => {
  console.error(`Cannot start StickmanWar server: ${error.message}`);
  process.exitCode = 1;
});

const port = Number(process.env.STICKFRONT_PORT ?? 4173);
server.listen(port, '127.0.0.1', () => {
  console.log(`StickmanWar HD Hi-Bit: http://127.0.0.1:${server.address().port}`);
});
