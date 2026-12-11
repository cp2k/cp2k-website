import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

const redirects = JSON.parse(fs.readFileSync(new URL('./src/redirects.json', import.meta.url), 'utf8'));

function walkFiles(dir, results = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkFiles(full, results);
    } else {
      results.push(full);
    }
  }
  return results;
}

function toRelative(distDir, fromDir, url) {
  if (!url.startsWith('/') || url.startsWith('//')) return url;

  const match = url.match(/^([^?#]*)(.*)$/);
  const rawPath = match[1].replace(/^\/+/, '');
  const suffix = match[2];

  let target;
  if (rawPath === '') {
    target = 'index.html';
  } else {
    const normalized = rawPath.replace(/\/+$/, '');
    let decoded = normalized;
    try {
      decoded = decodeURIComponent(normalized);
    } catch {}
    const asFile = path.join(distDir, decoded);
    const asDirIndex = path.join(distDir, decoded, 'index.html');
    if (fs.existsSync(asFile) && fs.statSync(asFile).isFile()) {
      target = normalized;
    } else if (fs.existsSync(asDirIndex) && fs.statSync(asDirIndex).isFile()) {
      target = `${normalized}/index.html`;
    } else {
      target = rawPath;
    }
  }

  return (path.posix.relative(fromDir, target) || 'index.html') + suffix;
}

function relativeLinks() {
  return {
    name: 'relative-links',
    hooks: {
      'astro:build:done'({ dir }) {
        const distDir = fileURLToPath(dir);
        for (const file of walkFiles(distDir)) {
          const ext = path.extname(file);
          if (ext !== '.html' && ext !== '.css') continue;

          const relFile = path.relative(distDir, file).split(path.sep).join('/');
          const fromDir = path.posix.dirname(relFile) === '.' ? '' : path.posix.dirname(relFile);
          const content = fs.readFileSync(file, 'utf8');

          const updated =
            ext === '.html'
              ? content
                  .replace(
                    /<(?:a|link|img|script|source|iframe|video|audio|embed|object|area)\b[^>]*>/gi,
                    (tag) =>
                      tag.replace(
                        /\b(href|src)=(["'])(\/[^"']*)\2/gi,
                        (_m, attr, quote, url) => `${attr}=${quote}${toRelative(distDir, fromDir, url)}${quote}`,
                      ),
                  )
                  .replace(
                    /<meta\b[^>]*http-equiv=(["'])refresh\1[^>]*>/gi,
                    (tag) =>
                      tag.replace(
                        /\b(content=(["'])\d+;\s*url=)(\/[^"']*)\2/gi,
                        (_m, prefix, quote, url) => `${prefix}${toRelative(distDir, fromDir, url)}${quote}`,
                      ),
                  )
              : content.replace(
                  /url\((["']?)(\/[^)"']*)\1\)/gi,
                  (_m, quote, url) => `url(${quote}${toRelative(distDir, fromDir, url)}${quote})`,
                );

          if (updated !== content) {
            fs.writeFileSync(file, updated, 'utf8');
          }
        }
      },
    },
  };
}

export default defineConfig({
  site: 'https://www.cp2k.org',
  redirects,
  integrations: [relativeLinks()],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [[rehypeKatex, { strict: false, throwOnError: false }]],
    shikiConfig: {
      theme: 'github-light',
    },
  },
});
