// Build-time asset fetcher for Render.com (keeps binary PNG/media out of Git per AGENTS.md).
// Usage on Render: set ASSETS_ARCHIVE_URL to a direct download link for assets.tar.gz (or assets.zip).
import { existsSync } from 'node:fs';
import { writeFile, unlink } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';

const MARKER = resolve('assets/ui/logo_stickmanwar.png');
if (existsSync(MARKER)) {
  console.log('[fetch_assets] assets/ already present, skipping download.');
  process.exit(0);
}

const url = (process.env.ASSETS_ARCHIVE_URL || process.env.ASSETS_ZIP_URL || '').trim();
if (!url) {
  console.error('[fetch_assets] Missing ASSETS_ARCHIVE_URL environment variable.');
  console.error('  1) Run "npm run pack:assets" locally to create assets.tar.gz');
  console.error('  2) Upload assets.tar.gz to a GitHub Release of this repo');
  console.error('  3) Paste its download URL into Render Environment -> ASSETS_ARCHIVE_URL');
  process.exit(1);
}

console.log(`[fetch_assets] Downloading runtime assets from ${url} ...`);
const res = await fetch(url, { redirect: 'follow' });
if (!res.ok) {
  console.error(`[fetch_assets] Download failed: HTTP ${res.status} ${res.statusText}`);
  process.exit(1);
}
const buf = Buffer.from(await res.arrayBuffer());
const isZip = url.toLowerCase().split('?')[0].endsWith('.zip');
const tmpPath = resolve(isZip ? '.assets_download.zip' : '.assets_download.tar.gz');
await writeFile(tmpPath, buf);

try {
  if (isZip) {
    try {
      execFileSync('unzip', ['-oq', tmpPath, '-d', '.'], { stdio: 'inherit' });
    } catch {
      execFileSync('python3', ['-m', 'zipfile', '-e', tmpPath, '.'], { stdio: 'inherit' });
    }
  } else {
    execFileSync('tar', ['-xzf', tmpPath, '-C', '.'], { stdio: 'inherit' });
  }
} finally {
  await unlink(tmpPath).catch(() => {});
}

if (!existsSync(MARKER)) {
  console.error('[fetch_assets] Extracted archive did not contain assets/ui/logo_stickmanwar.png.');
  console.error('  Make sure you packed the "assets" folder itself using: npm run pack:assets');
  process.exit(1);
}
console.log('[fetch_assets] Runtime assets ready!');
