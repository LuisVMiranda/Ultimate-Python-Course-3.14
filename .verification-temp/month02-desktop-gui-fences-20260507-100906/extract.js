const fs = require('fs');
const path = require('path');
const month = process.argv[2];
const outDir = process.argv[3];
let count = 0;
for (const name of fs.readdirSync(month).filter(n => n.endsWith('.md')).sort()) {
  const text = fs.readFileSync(path.join(month, name), 'utf8');
  const re = /```python\r?\n([\s\S]*?)```/g;
  let match;
  let index = 1;
  while ((match = re.exec(text)) !== null) {
    count += 1;
    const base = name.replace(/\.md$/, '').replace(/[^a-zA-Z0-9]+/g, '_');
    const file = path.join(outDir, `${String(count).padStart(2, '0')}_${base}_${index}.py`);
    fs.writeFileSync(file, match[1], 'utf8');
    index += 1;
  }
}
console.log(`Extracted ${count} Python fences to ${outDir}`);
