import fs from 'node:fs';
import path from 'node:path';

const assetsDir = path.resolve('dist/assets');
if (!fs.existsSync(assetsDir)) {
  throw new Error('Build output directory dist/assets does not exist.');
}
const cssFiles = fs.readdirSync(assetsDir).filter((name) => name.endsWith('.css'));
if (cssFiles.length === 0) {
  throw new Error('No generated CSS assets were found.');
}

const forbidden = [
  ['CSS @property registration', /@property\\s/],
  ['color-mix()', /color-mix\\s*\\(/i],
  ['OKLab color function', /oklab\\s*\\(/i],
  ['OKLCH color function', /oklch\\s*\\(/i],
  ['CSS :has() selector', /:has\\s*\\(/i],
  ['CSS container query', /@container\\b/i],
];
const failures = [];
let totalBytes = 0;
for (const name of cssFiles) {
  const fullPath = path.join(assetsDir, name);
  const css = fs.readFileSync(fullPath, 'utf8');
  totalBytes += Buffer.byteLength(css);
  for (const [label, pattern] of forbidden) {
    if (pattern.test(css)) failures.push(name + ': contains unsupported modern feature ' + label);
  }
}
if (failures.length) {
  console.error(failures.join('\\n'));
  process.exit(1);
}
console.log('PASS: inspected ' + cssFiles.length + ' CSS asset(s), ' + totalBytes + ' bytes; no flagged modern CSS constructs for Chrome 92.');
