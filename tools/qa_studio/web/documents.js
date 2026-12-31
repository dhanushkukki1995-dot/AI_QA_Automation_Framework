// QAForge | Stage extracted text separately so a failed import preserves the current draft.
const previewText = el('previewText');
const importer = el('importer');
const filePicker = el('file');
let importReady = false;

function updateImport() {
  const length = previewText.value.trim().length;
  const tooLong = length > 4000;
  el('apply').disabled = !importReady || !length || tooLong;
  el('selection').disabled = !importReady || previewText.selectionStart === previewText.selectionEnd;
  el('importInfo').textContent = length + ' / 4,000 characters' +
    (tooLong ? ' · Select a smaller section or edit the text.' : '');
}

function reviewDocument(name, text) {
  importReady = true;
  el('fileName').textContent = name;
  previewText.disabled = false;
  previewText.value = text;
  previewText.setSelectionRange(0,0);
  if (!importer.open) importer.showModal();
  updateImport();
  previewText.focus();
}

el('upload').onclick = () => filePicker.click();
el('cancelImport').onclick = () => importer.close();
previewText.oninput = updateImport;
previewText.onselect = updateImport;
previewText.onselectionchange = () => { if (importReady) updateImport(); };
el('selection').onclick = () => {
  const selection = previewText.value.slice(previewText.selectionStart,previewText.selectionEnd);
  if (selection.trim()) reviewDocument(el('fileName').textContent,selection.trim());
};
el('apply').onclick = () => {
  if (story.value.trim() && !confirm('Replace the current requirement with the reviewed text?')) return;
  story.value = previewText.value.trim();
  importer.close();
  updateForm();
  story.focus();
};

let controller;
importer.onclose = () => {
  controller?.abort();
  previewText.value = '';
  importReady = false;
};
filePicker.onchange = async () => {
  const file = filePicker.files[0];
  filePicker.value = '';
  if (!file) return;
  const kind = file.name.split('.').pop().toLowerCase();
  importReady = false;
  previewText.disabled = true;
  el('apply').disabled = el('selection').disabled = true;
  el('fileName').textContent = file.name;
  el('importInfo').textContent = 'Reading locally…';
  importer.showModal();
  controller = new AbortController();
  try {
    if (!['pdf','docx','txt'].includes(kind)) throw new Error('Choose PDF, DOCX or UTF-8 TXT.');
    if (file.size > 5 * 1024 * 1024) throw new Error('File exceeds the 5 MB limit.');
    const result = await fetch('/extract/' + kind, {method:'POST', body:file, signal:controller.signal});
    const data = await result.json();
    if (!result.ok) throw new Error(data.detail || 'Could not read the document.');
    if (importer.open) reviewDocument(file.name,data.text);
  } catch (error) {
    if (error.name !== 'AbortError') el('importInfo').textContent = error.message;
  }
};
