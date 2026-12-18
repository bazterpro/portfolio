import { mkdir, readFile, writeFile } from 'node:fs/promises';

const document = await readFile(new URL('../index.html', import.meta.url), 'utf8');
const inlineScripts = [...document.matchAll(/<script>\s*([\s\S]*?)<\/script>/gi)];
if (inlineScripts.length !== 1) {
  throw new Error(`Expected one inline script in index.html, found ${inlineScripts.length}`);
}

const output = new URL('../generated-quality/', import.meta.url);
await mkdir(output, { recursive: true });
await writeFile(new URL('portfolio.js', output), inlineScripts[0][1]);
