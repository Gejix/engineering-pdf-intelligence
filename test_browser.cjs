// Run with Node.js 20 or newer from the repository root.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const read = path => fs.readFileSync(path, 'utf8');
const page = read('docs/index.html');
const sample = JSON.parse(page.match(/id="sample">(.+?)<\/script>/s)[1]);
const model = read('web/model.js').trim();
assert.ok(page.includes(model), 'Rebuild the browser demo first');
const ctx = vm.createContext({sample});
vm.runInContext(model, ctx);

const {gunzipSync} = require('node:zlib');
let checks = 0, flags = 0, count = 0;
for (const sheet of sample.sheets) {
  assert.equal(ctx.classify(sheet.desc).label, sheet.family);
  assert.equal(Buffer.from(sheet.pdf, 'base64').toString('ascii',0,4), '%PDF');
  assert.ok(gunzipSync(Buffer.from(sheet.svg, 'base64')).toString().includes('<svg'));
  const failed = sheet.dims.filter(([key,label,x,t,lo,hi]) => x < lo || x > hi);
  flags += failed.length;
  count += Number(failed.length > 0);
  checks += sheet.dims.length;
}
assert.deepEqual([sample.sheets.length, checks, flags, count], [22,142,15,11]);
assert.equal(ctx.classify('zzqqxx').label, 'Unknown');
assert.equal(ctx.classify('globe valve and stud set').label, 'Valve');
console.log('Browser model checks passed.');
