import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { sitemapMismatches } from '../scripts/check-sitemap.mjs';

const tmpDirs = [];
const dist = (urls, pages) => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'ip-sitemap-'));
  tmpDirs.push(d);
  fs.writeFileSync(path.join(d, 'sitemap-0.xml'), urls.map((u) => `<url><loc>${u}</loc></url>`).join(''));
  for (const [file, canonical] of Object.entries(pages)) {
    fs.writeFileSync(path.join(d, file), `<link rel="canonical" href="${canonical}"/>`);
  }
  return d;
};
after(() => {
  for (const d of tmpDirs) fs.rmSync(d, { recursive: true, force: true });
});

test('matching sitemap and canonical addresses pass, the home page included', () => {
  const d = dist(['https://x.io/', 'https://x.io/pg.html'], { 'index.html': 'https://x.io/', 'pg.html': 'https://x.io/pg.html' });
  assert.deepEqual(sitemapMismatches(d), { total: 2, mismatches: [] });
});

test('an address without .html, or a home page canonical of /index.html, is reported', () => {
  const d = dist(['https://x.io/', 'https://x.io/pg'], { 'index.html': 'https://x.io/index.html', 'pg.html': 'https://x.io/pg.html' });
  assert.deepEqual(sitemapMismatches(d).mismatches, [
    { url: 'https://x.io/', canonical: 'https://x.io/index.html' },
    { url: 'https://x.io/pg', canonical: null },
  ]);
});

test('an empty sitemap throws', () => {
  assert.throws(() => sitemapMismatches(dist([], {})), /no addresses found/);
});
