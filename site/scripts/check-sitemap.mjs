// Every address in the sitemap must be the canonical address of the page it opens.
// When the two differ, search engines treat the page as a duplicate of itself.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export function sitemapMismatches(distDir) {
  const files = fs.readdirSync(distDir).filter((f) => /^sitemap-\d+\.xml$/.test(f));
  const urls = files.flatMap((f) =>
    [...fs.readFileSync(path.join(distDir, f), 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]),
  );
  if (!urls.length) throw new Error(`check-sitemap: no addresses found in ${distDir}/sitemap-*.xml`);
  const mismatches = [];
  for (const url of urls) {
    const { pathname } = new URL(url);
    const file = path.join(distDir, pathname === '/' ? 'index.html' : pathname);
    const html = fs.existsSync(file) && fs.statSync(file).isFile() ? fs.readFileSync(file, 'utf8') : '';
    const canonical = html.match(/<link rel="canonical" href="([^"]*)"/)?.[1] ?? null;
    if (canonical !== url) mismatches.push({ url, canonical });
  }
  return { total: urls.length, mismatches };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { total, mismatches } = sitemapMismatches(process.argv[2] ?? 'dist');
  for (const { url, canonical } of mismatches) console.log(`sitemap: ${url} but canonical: ${canonical ?? 'none'}`);
  if (mismatches.length) process.exit(1);
  console.log(`sitemap ok (${total} addresses match their canonical)`);
}
