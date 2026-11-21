import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
const files = new Map([
  ['/', ['index.html', 'text/html; charset=utf-8']],
  ['/dist/level1.js', ['dist/level1.js', 'text/javascript; charset=utf-8']],
  ['/dist/game.js', ['dist/game.js', 'text/javascript; charset=utf-8']],
  ['/style.css', ['style.css', 'text/css; charset=utf-8']],
  ...['game', 'app', 'draw'].map(name => [`/src/${name}.mjs`, [`src/${name}.mjs`, 'text/javascript; charset=utf-8']])
]);
const server = createServer(async (req, res) => {
  if (!['GET', 'HEAD'].includes(req.method)) { res.writeHead(405, { Allow: 'GET, HEAD' }); res.end(); return; }
  const file = files.get(req.url.split('?')[0]);
  if (!file) { res.writeHead(404); res.end('Not found'); return; }
  try {
    const body = await readFile(new URL(file[0], import.meta.url));
    res.writeHead(200, { 'Content-Type': file[1], 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
    res.end(req.method === 'HEAD' ? undefined : body);
  } catch { res.writeHead(500); res.end('Unable to load demo file'); }
});
server.on('error', error => { console.error(`Cannot start preview: ${error.message}`); process.exitCode = 1; });
server.listen(Number(process.env.STICKFRONT_PORT ?? 4173), '127.0.0.1', () => console.log('Stickfront demo: http://127.0.0.1:' + server.address().port));
