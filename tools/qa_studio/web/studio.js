// QAForge AI | Browser-only presentation. Keep the original FastAPI request contract.
const el = id => document.getElementById(id);
const types = [...document.querySelectorAll('.types input')];
const story = el('story');
let rows = [], runs = [], count = 1, busy = false, dirty = false;
const message = text => el('message').textContent = text;
const chosen = () => types.filter(box => box.checked).map(box => box.value);
const canReplace = () => !dirty || confirm('Discard edits? Download first to keep them.');
const number = i => String(i+1).padStart(2,'0');

async function request(path, data) {
  const response = await fetch(path, data ? {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
  } : {});
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === 'string' ? error.detail : 'Check your inputs and local server.');
  }
  return response;
}

function updateForm() {
  const total = chosen().length * count;
  el('chars').textContent = story.value.length + ' / 4000';
  el('generate').disabled = busy || !total || !story.value.trim();
  el('generate').textContent = busy ? 'Generating…' : 'Generate ' + total + (total===1 ? ' test case' : ' test cases') + ' →';
  for (const btn of el('count').children) btn.setAttribute('aria-pressed', Number(btn.textContent) === count);
}
story.oninput = updateForm;
story.onpaste = event => {
  const pasted = event.clipboardData.getData('text/plain').replace(/\r\n/g,'\n');
  if (story.value.length + pasted.length - (story.selectionEnd - story.selectionStart) > 4000) {
    event.preventDefault();
    reviewDocument('Pasted text', pasted);
  }
};
types.forEach(box => box.onchange = updateForm);
for (const btn of el('count').children) btn.onclick = () => { count = Number(btn.textContent); updateForm(); };

// Selection persists across filters. The master checkbox affects visible rows only.
// Request exactly the same reviewed Gherkin bytes as Download.
let previewTimer, previewVersion = 0;
function schedulePreview() {
  const version = ++previewVersion;
  clearTimeout(previewTimer);
  const view = el('outlineView');
  const code = el('outlineText');
  const summary = view.querySelector('summary');
  view.hidden = !rows.length;
  code.textContent = '';
  if (!rows.length) return;
  summary.textContent = 'Updating Gherkin preview…';
  previewTimer = setTimeout(async () => {
    const selected = rows.filter(row => row.box.checked);
    const cases = selected.length ? selected : rows;
    try {
      const response = await request('/export/feature', cases.map(row => row.item));
      const text = await response.text();
      if (version !== previewVersion) return;
      const count = (text.match(/^  Scenario Outline:/gm) || []).length;
      const scope = selected.length ? selected.length + ' selected' : 'all ' + cases.length;
      summary.textContent = 'Gherkin preview · ' + scope + (count ? ' · ' + count + (count === 1 ? ' outline' : ' outlines') : '');
      code.textContent = text;
    } catch (error) {
      if (version !== previewVersion) return;
      summary.textContent = 'Gherkin preview unavailable';
      code.textContent = error.message;
    }
  }, 120);
}

function updateSelection() {
  schedulePreview();
  const visible = rows.filter(row => !row.card.hidden);
  const marked = visible.filter(row => row.box.checked).length;
  const selected = rows.filter(row => row.box.checked).length;
  el('total').textContent = rows.length ? selected + ' of ' + rows.length + ' selected' : el('preview').hidden ? '0 generated' : '';
  el('all').disabled = !visible.length;
  el('all').checked = marked > 0 && marked === visible.length;
  el('all').indeterminate = marked > 0 && marked < visible.length;
  el('save').disabled = !selected;
  el('noMatch').hidden = !!visible.length;
}
function filterRows() {
  const query = el('search').value.trim().toLowerCase();
  const type = el('filter').value;
  for (const row of rows) {
    const text = Object.values(row.item).join(' ').toLowerCase();
    row.card.hidden = !!(type && type !== row.item.type) || !text.includes(query);
  }
  updateSelection();
}
el('search').oninput = filterRows;
el('filter').onchange = filterRows;
el('all').onchange = () => {
  for (const row of rows) if (!row.card.hidden) row.box.checked = el('all').checked;
  updateSelection();
};

function editor(item,index) {
  const card = document.createElement('article');
  const bar = document.createElement('div');
  bar.className = 'bar';
  const label = document.createElement('label');
  const box = document.createElement('input');
  box.type = 'checkbox';
  box.onchange = updateSelection;
  label.append(box, 'TC ' + number(index));
  const badge = document.createElement('small');
  badge.textContent = item.type.toUpperCase();
  bar.append(label,badge);
  card.append(bar);
  const body = document.createElement('div');
  const toggle = document.createElement('button');
  toggle.className = 'fold';
  function fold(hidden) {
    body.hidden = hidden;
    toggle.textContent = (hidden ? '▸ ' : '▾ ') + 'Scenario: ' + item.title;
    toggle.setAttribute('aria-expanded', !hidden);
  }
  toggle.onclick = () => fold(!body.hidden);
  bar.insertBefore(toggle,badge);
  badge.dataset.type = item.type;
  card.append(body);
  fold(index > 0);
  const preview = document.createElement('div');
  preview.className = 'gherkin';
  const fields = document.createElement('div');
  fields.hidden = true;
  const edit = document.createElement('button');
  edit.textContent = 'Edit';
  function renderSteps() {
    preview.replaceChildren();
    for (const phase of ['given','when','then']) {
      const lines = item[phase].split('\n');
      lines.forEach((line,i) => {
        const step = document.createElement('div');
        const keyword = document.createElement('b');
        keyword.textContent = i ? (/^but\s/i.test(line) ? 'But' : 'And') : phase[0].toUpperCase()+phase.slice(1);
        const text = document.createElement('span');
        text.textContent = i ? line.replace(/^(and|but)\s+/i,'') : line;
        step.append(keyword,text);
        preview.append(step);
      });
    }
  }
  function editFields() {
    fields.replaceChildren();
    for (const phase of ['title','given','when','then']) {
      const lines = item[phase].split('\n');
      const update = () => {
        item[phase] = lines.join('\n');
        dirty = true;
        schedulePreview();
        fold(false);
        renderSteps();
      };
      lines.forEach((line,i) => {
        const field = document.createElement('div');
        field.className = 'editStep';
        const name = phase[0].toUpperCase()+phase.slice(1);
        const input = document.createElement('textarea');
        input.rows = 2;
        input.maxLength = i ? 496 : 500;
        input.setAttribute('aria-label',name+' '+(i+1));
        input.value = i ? line.replace(/^(and|but)\s+/i,'') : line;
        const keyword = document.createElement(i ? 'select' : 'b');
        if (i) {
          keyword.add(new Option('And','And'));
          keyword.add(new Option('But','But'));
          keyword.value = /^but\s/i.test(line) ? 'But' : 'And';
          keyword.setAttribute('aria-label','Continuation');
        } else keyword.textContent = name;
        input.oninput = keyword.onchange = () => {
          input.value = input.value.replace(/[\r\n]+/g,' ');
          lines[i] = (i ? keyword.value+' ' : '') + input.value;
          update();
        };
        field.append(keyword,input);
        if (phase !== 'title' && (i || lines.length<6)) {
          const button = document.createElement('button');
          button.textContent = i ? '−' : '+';
          button.setAttribute('aria-label',(i ? 'Remove ' : 'Add ')+name+' step');
          button.onclick = () => {
            if (i) lines.splice(i,1);
            else lines.push('And ');
            update();
            editFields();
            if (!i) fields.querySelector('[aria-label="'+name+' '+lines.length+'"]').focus();
          };
          field.append(button);
        }
        fields.append(field);
      });
    }
  }
  edit.onclick = () => {
    if (fields.hidden) editFields();
    else if ([...fields.querySelectorAll('textarea')].some(input => !input.value.trim())) {
      message('Fill in or remove the empty step.');
      return;
    }
    fields.hidden = !fields.hidden;
    preview.hidden = !fields.hidden;
    edit.textContent = fields.hidden ? 'Edit' : 'Done';
    if (fields.hidden) updateOverview();
    message('');
  };
  renderSteps();
  body.append(preview,fields,edit);
  if (item.assumption) {
    const details = document.createElement('details');
    const summary = document.createElement('summary');
    summary.textContent = 'Confirm expected behaviour';
    details.className = 'assumptionDetail';
    details.append(summary,document.createTextNode(item.assumption));
    body.append(details);
  }
  if (item.evidence) {
    const evidence = document.createElement('details');
    const summary = document.createElement('summary');
    summary.textContent = 'Requirement evidence';
    evidence.append(summary, document.createTextNode(item.evidence));
    body.append(evidence);
  }
  el('cases').append(card);
  return {item,card,box};
}

// Keep one editable card per test, including cases that will share an outline.
let previewSequence = 0;
async function updateOverview() {
  const sequence = ++previewSequence;
  const title = el('featureName');
  const panel = el('sharedNotes');
  const notes = panel.querySelector('div');
  notes.replaceChildren();
  const groups = new Map();
  rows.forEach(({item}, index) => {
    if (!item.assumption) return;
    if (!groups.has(item.assumption)) groups.set(item.assumption, []);
    groups.get(item.assumption).push(index);
  });
  for (const [note, indexes] of groups) {
    const shared = indexes.length > 1;
    for (const index of indexes) rows[index].card.querySelector('.assumptionDetail').hidden = shared;
    if (!shared) continue;
    const text = document.createElement('p');
    const scope = indexes.length === rows.length ? 'All cases' : 'TC ' + indexes.map(i => number(i)).join(', ');
    text.textContent = scope + ' — ' + note;
    notes.append(text);
  }
  panel.hidden = !notes.childElementCount;
  title.hidden = true;
  for (const {card} of rows) card.querySelector('.moreTags')?.remove();
  if (!rows.length) return;
  try {
    const result = await (await request('/presentation', rows.map(row => row.item))).json();
    if (sequence !== previewSequence) return;
    title.textContent = result.name;
    title.hidden = false;
    result.tags.forEach((tags, i) => {
      if (tags.length === 1) return;
      const extra = document.createElement('span');
      extra.className = 'moreTags';
      for (const type of tags.slice(1)) {
        const chip = document.createElement('small');
        chip.dataset.type = type;
        chip.textContent = type.toUpperCase();
        extra.append(chip);
      }
      rows[i].card.firstElementChild.append(extra);
    });
  } catch {
    // A draft can temporarily have incomplete steps. Export validation remains authoritative.
  }
}

function renderStats(batch, categories = chosen()) {
  el('stats').replaceChildren();
  for (const type of types) {
    const amount = batch.filter(row => row.type === type.value).length;
    if (!amount && !categories.includes(type.value)) continue;
    const tag = document.createElement('span');
    tag.dataset.type = type.value;
    tag.textContent = type.value + ' · ' + amount;
    el('stats').append(tag);
  }
}

function renderRules(rules = []) {
  const list = el('ruleList');
  list.replaceChildren();
  for (const rule of rules) {
    const item = document.createElement('div');
    const source = document.createElement('p');
    source.textContent = rule.source || rule.policy;
    item.append(source);
    if (rule.operator) {
      const detail = document.createElement('small');
      const values = (rule.range || [rule.value]).join(' to ');
      detail.textContent = [rule.field, rule.operator, values].filter(Boolean).join(' ')
        + (rule.boundary ? ' · Probe: ' + rule.boundary.map(point => point.value).join(', ') : '')
        + (rule.precision ? ' · ' + rule.precision : '');
      item.append(detail);
    }
    if (rule.warning) {
      const warning = document.createElement('small');
      warning.textContent = rule.warning;
      item.append(warning);
    }
    list.append(item);
  }
  el('ruleReview').hidden = !list.childElementCount;
}

function show(record) {
  message('');
  dirty = false;
  const notes = record.mode ? ['Saved draft from an earlier version. Generate again to update it.'] : record.notes || [];
  el('notes').hidden = !notes.length;
  el('notes').textContent = notes.join('\n');
  renderStats(record.rows, record.categories);
  story.value = record.requirement;
  el('context').textContent = record.requirement;
  renderRules(record.rules);
  el('preview').hidden = !!record.rows.length || !!notes.length;
  el('results').hidden = !record.rows.length;
  el('search').value = '';
  el('cases').replaceChildren();
  rows = structuredClone(record.rows).map(editor);
  updateOverview();
  el('filter').replaceChildren(new Option('All types',''));
  for (const type of new Set(rows.map(row => row.item.type))) {
    el('filter').add(new Option(type[0].toUpperCase()+type.slice(1),type));
  }
  filterRows();
  updateForm();
}
function listHistory() {
  el('history').replaceChildren();
  const query = el('find').value.trim().toLowerCase();
  for (const run of runs.filter(r => r.requirement.toLowerCase().includes(query))) {
    const button = document.createElement('button');
    const date = document.createElement('small');
    date.textContent = run.date + ' UTC · ' + run.rows.length + ' cases';
    if (run.metrics) date.textContent += ' · ' + run.model + ' · ' + run.metrics.seconds.toFixed(1) + 's · Retries ' + run.metrics.retries;
    button.append(date,run.requirement.slice(0,130));
    button.onclick = () => {
      if (!canReplace()) return;
      el('drawer').close();
      types.forEach(box => box.checked = run.categories ? run.categories.includes(box.value) : run.rows.some(item => box.value===item.type));
      count = run.count || run.rows.filter(item => item.type === run.rows[0].type).length;
      show(run);
    };
    el('history').append(button);
  }
  if (!el('history').childElementCount) el('history').textContent = query ? 'No matching requirements.' : 'No saved generations yet.';
}
async function refresh() {
  const data = await (await request('/history')).json();
  el('model').textContent = 'Local / ' + data.model;
  runs = data.runs;
  el('historyBtn').textContent = 'History (' + runs.length + ')';
  listHistory();
}
el('find').oninput = listHistory;
el('historyBtn').onclick = () => { el('find').value=''; listHistory(); el('drawer').showModal(); };
el('close').onclick = () => el('drawer').close();
el('reset').onclick = () => {
  if (!canReplace()) return;
  count=1;
  types.forEach((box,i) => box.checked = i<2);
  show({requirement:'',rows:[]});
  story.focus();
};
function theme(dark) {
  document.body.classList.toggle('dark',dark);
  el('theme').setAttribute('aria-pressed',dark);
}
theme(localStorage.getItem('qa-theme')==='dark');
el('theme').onclick = () => {
  theme(!document.body.classList.contains('dark'));
  localStorage.setItem('qa-theme',document.body.classList.contains('dark')?'dark':'light');
};

function setBusy(value) {
  busy = value;
  el('composer').inert = busy;
  for (const id of ['reset','historyBtn']) el(id).disabled = busy;
  updateForm();
  updateSelection();
}
async function* liveBatches(spec) {
  const response = await request('/generate/live',spec);
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = '';
  try {
    while (true) {
      const {value,done} = await reader.read();
      if (done) break;
      buffer += value;
      const lines = buffer.split('\n');
      buffer = lines.pop();
      for (const line of lines) if (line.trim()) yield JSON.parse(line);
    }
    if (buffer.trim()) yield JSON.parse(buffer);
  } finally {
    await reader.cancel();
  }
}

// Add only new cards. Keep edits, filters and selections on earlier results.
function appendBatch(batch) {
  for (const item of batch.slice(rows.length)) {
    rows.push(editor(structuredClone(item),rows.length));
    if (![...el('filter').options].some(option => option.value === item.type)) {
      el('filter').add(new Option(item.type[0].toUpperCase()+item.type.slice(1),item.type));
    }
  }
  renderStats(batch);
  updateOverview();
  filterRows();
}

el('generate').onclick = async () => {
  if (!canReplace()) return;
  const spec = {requirement:story.value.trim(),categories:chosen(),count};
  const target = spec.categories.length * count;
  const start = performance.now();
  const seconds = () => ((performance.now()-start)/1000).toFixed(1);
  let received = 0, first = null, stage = 'Connecting', finished = false;
  setBusy(true);
  el('results').inert = true;
  const tick = () => message(stage+' · '+received+' of '+target+' ready · '+seconds()+'s');
  tick();
  const timer = setInterval(tick,1000);
  try {
    for await (const event of liveBatches(spec)) {
      if (event.error) throw new Error(event.error);
      if (event.rows.length && !received) {
        first = seconds();
        show({...spec,rows:event.rows,notes:[]});
        el('results').inert = false;
      } else if (event.rows.length > received) {
        appendBatch(event.rows);
      }
      received = event.rows.length;
      if (!event.done) {
        stage = (event.retry ? 'Retrying ' : 'Generating ') + event.kind + ' cases';
        tick();
        continue;
      }
      finished = true;
      renderRules(event.rules);
      clearInterval(timer);
      el('notes').hidden = !event.notes.length;
      el('notes').textContent = event.notes.join('\n');
      if (received) {
        const metrics = event.metrics;
        const detail = metrics?.cache_hit ? 'From local cache' : 'First results in '+first+'s';
        const ready = event.notes.includes('All listed quantities covered once.') ? received+' ready · All listed quantities covered' : received+' of '+target+' ready';
        if (event.notes.includes('All listed quantities covered once.')) el('notes').hidden = true;
        message(ready+' · '+detail+' · Total '+seconds()+'s'+(metrics?.llm_calls !== undefined ? ' · '+metrics.llm_calls+' LLM calls' : ''));
        await refresh().catch(() => message('Cases loaded. Reload to refresh history.'));
      } else {
        message(rows.length ? 'No new cases. Previous draft retained.' : 'No valid cases returned.');
      }
    }
    if (!finished) throw new Error('The connection ended early.');
  } catch(error) {
    message(error.message + (received ? ' Download the available cases.' : rows.length ? ' Previous cases are still shown.' : ''));
  } finally {
    clearInterval(timer);
    setBusy(false);
    el('results').inert = false;
  }
};
el('save').onclick = async () => {
  const format = el('format').value;
  try {
    const response = await request('/export/'+format,rows.filter(row => row.box.checked).map(row => row.item));
    const link = document.createElement('a');
    link.href = URL.createObjectURL(await response.blob());
    link.download = 'reviewed.' + format;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href),1000);
    message('Download requested. Check your browser downloads.');
  } catch(error) { message(error.message); }
};
refresh().catch(error => message(error.message));

updateForm();
