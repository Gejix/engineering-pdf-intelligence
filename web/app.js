'use strict';

const sample = JSON.parse(document.getElementById('sample').textContent);
const el = id => document.getElementById(id);
const fmt = (number, digits = 1) => Number(number.toFixed(digits)).toLocaleString('en-GB', {maximumFractionDigits: digits});
const esc = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[ch]);
const set = (id, text) => { el(id).textContent = text; };
function stats(...values) {
  el('stats').innerHTML = values.map(([title, value]) => '<div><span>' + esc(title) + '</span><b>' + esc(value) + '</b></div>').join('');
}
function badge(status) {
  const kind = ['PASS','CLEAR','BELOW'].includes(status) ? '' : ['REVIEW','NEAR','WATCH'].includes(status) ? 'info' : 'alert';
  return '<span class="badge ' + kind + '">' + esc(status) + '</span>';
}
function options(id, entries) {
  const select = el(id);
  select.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));
}
function exportRows(filename, columns, rows) {
  const quote = v => {
    let value = String(v ?? '');
    if (typeof v === 'string' && /^[\s]*[=+@\-\t\r\n]/.test(value)) value = "'" + value;
    return '"' + value.replace(/"/g, '""') + '"';
  };
  const csv = [columns, ...rows].map(row => row.map(quote).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob(['\ufeff', csv], {type: 'text/csv;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
function bars(id, items) {
  const ceiling = Math.max(1, ...items.map(x => x[1]));
  el(id).innerHTML = items.map(([title, value, color, label]) => '<div class="chartitem"><div class="row"><span>' + esc(title) + '</span><b>' + esc(label) + '</b></div><div class="bar"><i class="' + color + '" style="width:' + (100 * value / ceiling) + '%"></i></div></div>').join('');
}

const sheets = sample.sheets;
let active, cached = [], frame = 0, previewURL = '';
function inspect() {
  const row = cached.find(r => r.id === active.id && r.key === el('key').value);
  const exceeded = row.reading > row.high ? 'above the maximum' : 'below the minimum';
  const report = row.flag ? fmt(row.miss, 3) + ' mm ' + exceeded : 'Within the inclusive range';
  el('finding').innerHTML = '<b>' + esc(row.key + ' · ' + report) + '</b>' + fmt(row.reading) +
    ' mm measured against a ' + fmt(row.target) + ' mm target. Permitted range ' + fmt(row.low, 3) + '–' +
    fmt(row.high, 3) + ' mm.' + (row.callout ? ' Printed callout ' + esc(row.callout) + ' mm.' : '');
  for (const tr of el('rows').children) tr.classList.toggle('active', tr.dataset.key === row.key);
}
function route() {
  const model = classify(el('desc').value);
  el('routing').innerHTML = '<b>AI suggestion · ' + esc(model.label) + '</b>' + model.matches +
    ' recognised terms. Register family · ' + esc(active.family);
}
function calculate() {
  const scale = Number(el('width').value);
  set('widthVal', scale + '%');
  cached = sheets.flatMap(sheet => sheet.dims.map(([key, label, reading, target, lo, hi, callout]) => {
    const low = target - (target - lo) * scale / 100;
    const high = target + (hi - target) * scale / 100;
    const miss = Math.max(0, low - reading, reading - high);
    return {id:sheet.id, key, label, reading, target, low, high, miss, flag:miss > 1e-9, callout};
  }));
  const flags = cached.filter(r => r.flag);
  const count = new Set(flags.map(r => r.id)).size;
  stats(['Sheets passing', (sheets.length-count) + ' / ' + sheets.length], ['Sheets flagged',count], ['Dimensions flagged', flags.length + ' / ' + cached.length]);
  const rows = cached.filter(r => r.id === active.id);
  const n = rows.filter(r => r.flag).length;
  set('sheetState', n ? n + ' flagged' : 'Pass');
  el('rows').innerHTML = rows.map(r => '<tr data-key="' + r.key + '"><td><button>' + r.key +
    '</button></td><td class="long">' + esc(r.label) + '</td><td>' + fmt(r.reading) +
    '</td><td>' + fmt(r.low,3) + '–' + fmt(r.high,3) + '</td><td>' + badge(r.flag ? 'FLAG':'PASS') + '</td></tr>').join('');
  inspect();
}
async function showDrawing() {
  const seq = ++frame;
  const img = el('preview');
  img.removeAttribute('src');
  img.alt = active.id + ' · ' + active.family;
  el('paper').classList.remove('zoom');
  if (previewURL) URL.revokeObjectURL(previewURL);
  el('pdf').href = 'data:application/pdf;base64,' + active.pdf;
  el('pdf').download = active.id + '.pdf';
  try {
    const bytes = Uint8Array.from(atob(active.svg), x => x.charCodeAt(0));
    const decoded = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const data = await new Response(decoded).arrayBuffer();
    if (seq !== frame) return;
    previewURL = URL.createObjectURL(new Blob([data], {type:'image/svg+xml'}));
    img.src = previewURL;
    set('hint', 'Select the drawing to zoom. Compare the readings below with the dimension schedule on the right.');
  } catch {
    set('hint', 'This browser cannot display the vector preview. Download the PDF above to inspect the source.');
  }
}
function choose() {
  active = sheets.find(s => s.id === el('sheet').value);
  set('current',active.id + ' · ' + active.family);
  el('desc').value = active.desc;
  options('key', active.dims.map(d => [d[0], d[0] + ' · ' + d[1]]));
  const flag = active.dims.find(d => d[2] < d[4] || d[2] > d[5]);
  if (flag) el('key').value = flag[0];
  route();
  calculate();
  showDrawing();
}
el('paper').onclick = e => { e.preventDefault(); el('paper').classList.toggle('zoom'); };
el('sheet').onchange = choose;
el('desc').oninput = route;
el('width').oninput = calculate;
el('key').onchange = inspect;
el('rows').onclick = e => {
  if (!e.target.closest('button')) return;
  el('key').value = e.target.closest('tr').dataset.key;
  inspect();
};
el('export').onclick = () => exportRows('CW47-review.csv',
  ['drawing','key','measurement','read_mm','target_mm','lower_mm','upper_mm','outside_mm','scale_percent','status'],
  cached.map(r => [r.id,r.key,r.label,r.reading,r.target,r.low,r.high,+r.miss.toFixed(4),+el('width').value,r.flag ? 'FLAG':'PASS']));
options('sheet',sheets.map(s => [s.id,s.id + ' · ' + s.family]));
el('reset').onclick = () => { el('sheet').value = 'CW47-VAL-002'; el('width').value = 100; choose(); };
el('reset').onclick();
