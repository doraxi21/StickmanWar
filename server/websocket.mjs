// Minimal RFC 6455 WebSocket server (text frames + ping/pong heartbeat) — zero npm deps.
import { createHash } from 'node:crypto';

const GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11';
const MAX_MESSAGE = 64 * 1024;
const PING_INTERVAL_MS = 15_000;
const IDLE_TIMEOUT_MS = 35_000;

export function acceptWebSocket(req, socket, onOpen, { pingMs = PING_INTERVAL_MS, timeoutMs = IDLE_TIMEOUT_MS } = {}) {
  const key = req.headers['sec-websocket-key'];
  if (!key || String(req.headers.upgrade || '').toLowerCase() !== 'websocket') {
    socket.destroy();
    return;
  }
  const accept = createHash('sha1').update(key + GUID).digest('base64');
  socket.write([
    'HTTP/1.1 101 Switching Protocols',
    'Upgrade: websocket',
    'Connection: Upgrade',
    `Sec-WebSocket-Accept: ${accept}`,
    '', '',
  ].join('\r\n'));
  socket.setNoDelay(true);
  onOpen(createConnection(socket, { pingMs, timeoutMs }));
}

function createConnection(socket, { pingMs, timeoutMs }) {
  let buf = Buffer.alloc(0);
  let fragments = [];
  let fragBytes = 0;
  let closed = false;
  let lastSeen = Date.now();
  let onMessage = () => {};
  let onClose = () => {};

  function sendFrame(opcode, payload) {
    if (closed || socket.destroyed) return;
    const len = payload.length;
    let header;
    if (len < 126) {
      header = Buffer.from([0x80 | opcode, len]);
    } else if (len < 65536) {
      header = Buffer.alloc(4);
      header[0] = 0x80 | opcode; header[1] = 126; header.writeUInt16BE(len, 2);
    } else {
      header = Buffer.alloc(10);
      header[0] = 0x80 | opcode; header[1] = 127; header.writeBigUInt64BE(BigInt(len), 2);
    }
    socket.write(Buffer.concat([header, payload]));
  }

  const heartbeat = pingMs > 0 ? setInterval(() => {
    if (closed) return;
    if (Date.now() - lastSeen > timeoutMs) { close(); return; }
    sendFrame(0x9, Buffer.alloc(0));
  }, pingMs) : null;
  if (heartbeat && heartbeat.unref) heartbeat.unref();

  function finishClose() {
    if (closed) return;
    closed = true;
    if (heartbeat) clearInterval(heartbeat);
    onClose();
  }

  function close() {
    if (closed) return;
    try { sendFrame(0x8, Buffer.alloc(0)); } catch { /* ignore */ }
    finishClose();
    socket.end();
  }

  socket.on('data', chunk => {
    lastSeen = Date.now();
    buf = Buffer.concat([buf, chunk]);
    while (buf.length >= 2) {
      const fin = (buf[0] & 0x80) !== 0;
      const op = buf[0] & 0x0f;
      const masked = (buf[1] & 0x80) !== 0;
      let len = buf[1] & 0x7f;
      let off = 2;
      if (len === 126) {
        if (buf.length < 4) return;
        len = buf.readUInt16BE(2); off = 4;
      } else if (len === 127) {
        if (buf.length < 10) return;
        const big = buf.readBigUInt64BE(2);
        if (big > BigInt(MAX_MESSAGE)) { close(); return; }
        len = Number(big); off = 10;
      }
      if (len > MAX_MESSAGE) { close(); return; }
      const maskOff = off;
      if (masked) off += 4;
      if (buf.length < off + len) return;
      const payload = Buffer.from(buf.subarray(off, off + len));
      if (masked) {
        for (let i = 0; i < payload.length; i++) payload[i] ^= buf[maskOff + (i & 3)];
      }
      buf = buf.subarray(off + len);

      if (op === 0x8) { close(); return; }
      if (op === 0x9) { sendFrame(0xA, payload); continue; }
      if (op === 0xA) continue;
      fragBytes += payload.length;
      if (fragBytes > MAX_MESSAGE) { close(); return; }
      fragments.push(payload);
      if (fin) {
        const text = Buffer.concat(fragments).toString('utf8');
        fragments = [];
        fragBytes = 0;
        try { onMessage(text); } catch (err) { console.error('WS message error:', err); }
      }
    }
  });
  socket.on('close', finishClose);
  socket.on('error', finishClose);

  return {
    send(text) { sendFrame(0x1, Buffer.from(text, 'utf8')); },
    close,
    onMessage(fn) { onMessage = fn; },
    onClose(fn) { onClose = fn; },
    get closed() { return closed; },
  };
}
