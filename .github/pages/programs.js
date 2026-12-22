const form = document.querySelector('#sources');
const search = document.querySelector('#q');
const source = document.querySelector('#source');
const group = document.querySelector('#group');
const download = document.querySelector('#export');
const body = document.querySelector('tbody');
const headers = Array.from(document.querySelectorAll('th'));
const collator = new Intl.Collator('en', {numeric: true, sensitivity: 'base'});
const sources = new Map();
const records = Array.from(body.rows, (row, position) => {
  const [key, project, file, description] = row.cells;
  const label = project.firstChild.textContent;
  const link = file.querySelector('a');
  sources.set(label, (sources.get(label) || 0) + 1);
  const fields = [key.textContent, label, project.querySelector('small').textContent,
    link.textContent, link.href, description.textContent, link.title,
    key.textContent + '.c', row.dataset.group];
  return {row, position, fields, text: fields.join(' ').toLowerCase()};
});
for (const [label, count] of Array.from(sources).sort(([a], [b]) => collator.compare(a, b))) {
  source.add(new Option(label + ' (' + count + ')', label));
}

let column = -1;
let direction = 1;
let matches = [];
function filter() {
  const words = search.value.trim().toLowerCase().split(/\s+/);
  matches = records.filter(({row, fields, text}) => {
    row.hidden = (source.value && fields[1] !== source.value)
      || (group.value && row.dataset.group !== group.value)
      || !words.every(word => text.includes(word));
    return !row.hidden;
  });
  document.querySelector('#count').textContent = matches.length
    ? matches.length.toLocaleString('en') + ' of 1,000 programs'
    : 'No matches. Try another term or reset the filters.';
  download.hidden = !matches.length;
  download.textContent = matches.length === records.length ? 'Download CSV ↓' : 'Export matches ↓';
}

headers.forEach((header, i) => {
  const button = document.createElement('button');
  button.textContent = header.textContent;
  header.replaceChildren(button);
  button.addEventListener('click', () => {
    direction = column === i ? -direction : 1;
    column = i;
    const field = [0, 1, 3, 5][i];
    records.sort((a, b) => direction * collator.compare(a.fields[field], b.fields[field]));
    body.replaceChildren(...records.map(r => r.row));
    for (const h of headers) h.removeAttribute('aria-sort');
    header.setAttribute('aria-sort', direction === 1 ? 'ascending' : 'descending');
    filter();
  });
});

download.addEventListener('click', event => {
  if (matches.length === records.length && column === -1) return;
  event.preventDefault();
  const first = ['test_id', 'source', 'repository', 'filename', 'source_url', 'description',
    'repository_path', 'test_file', 'group'];
  const lines = [first, ...matches.map(r => r.fields)].map(fields =>
    fields.map(s => '"' + s.replaceAll('"', '""') + '"').join(','));
  const link = document.createElement('a');
  link.download = 'uc80-' + matches.length + '-programs.csv';
  const csv = new Blob(['\uFEFF', lines.join('\r\n'), '\r\n'], {type: 'text/csv;charset=utf-8'});
  link.href = URL.createObjectURL(csv);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 2000);
});
form.addEventListener('input', filter);
form.addEventListener('submit', event => event.preventDefault());
form.addEventListener('reset', () => {
  if (column !== -1) {
    records.sort((a, b) => a.position - b.position);
    body.replaceChildren(...records.map(r => r.row));
    headers[column].removeAttribute('aria-sort');
    column = -1;
  }
  requestAnimationFrame(filter);
});
form.hidden = false;
filter();
