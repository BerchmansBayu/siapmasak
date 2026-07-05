/**
 * upload.js
 * =========
 * Logika halaman upload dataset Excel (.xlsx) admin:
 *  - Drag & drop handling
 *  - Preview Excel via /api/upload/preview
 *  - Step flow indicator
 *  - Import + preprocessing T1-T12 log via /api/upload/import
 *  - Accordion per tahap dengan tabel 10 data sample
 */

let selectedFile = null;
let importData = null; // Store import response for navigation

// ── Drag & Drop ───────────────────────────────────────────────────────────────
function handleDragOver(e) {
  e.preventDefault();
  document.getElementById('dropzone').classList.add('drag-over');
}

function handleDragLeave(e) {
  document.getElementById('dropzone').classList.remove('drag-over');
}

function handleDrop(e) {
  e.preventDefault();
  document.getElementById('dropzone').classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) setFile(file);
}

function handleFileSelect(input) {
  if (input.files[0]) setFile(input.files[0]);
}

function setFile(file) {
  if (!file.name.endsWith('.xlsx')) {
    alert('Hanya file Excel (.xlsx) yang diizinkan.');
    return;
  }
  selectedFile = file;
  document.getElementById('fileNameDisplay').textContent = `📊 ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
  document.getElementById('previewBtn').style.display = '';
}

// ── Step Management ───────────────────────────────────────────────────────────
function setStep(num) {
  [1, 2, 3, 4].forEach(n => {
    const el = document.getElementById(`step${n}Indicator`);
    if (!el) return;
    el.classList.remove('active', 'done');
    if (n < num) el.classList.add('done');
    if (n === num) el.classList.add('active');
  });
}

function showCard(id) {
  ['uploadCard', 'previewCard', 'preprocessingCard', 'successCard'].forEach(cardId => {
    const el = document.getElementById(cardId);
    if (el) el.classList.add('hidden');
  });
  const target = document.getElementById(id);
  if (target) target.classList.remove('hidden');
}

// ── Preview Upload ────────────────────────────────────────────────────────────
async function uploadPreview() {
  if (!selectedFile) return;

  const btn = document.getElementById('previewBtn');
  btn.textContent = '⏳ Memproses...';
  btn.disabled = true;

  const formData = new FormData();
  formData.append('file', selectedFile);

  try {
    const res = await fetch('/api/upload/preview', { method: 'POST', body: formData });
    const data = await res.json();

    btn.textContent = '👁️ Preview Data →';
    btn.disabled = false;

    if (!data.success) {
      alert(data.error || 'Gagal membaca file Excel.');
      return;
    }

    renderPreview(data);
    setStep(2);
    showCard('previewCard');

  } catch (err) {
    btn.textContent = '👁️ Preview Data →';
    btn.disabled = false;
    alert('Gagal terhubung ke server.');
  }
}

function renderPreview(data) {
  document.getElementById('previewMeta').innerHTML =
    `Total baris: <strong>${data.total_rows}</strong> | Kolom: <strong>${data.columns.join(', ')}</strong>`;

  const thead = document.getElementById('previewThead');
  const tbody = document.getElementById('previewTbody');

  thead.innerHTML = `<tr>${data.columns.map(c => `<th>${c}</th>`).join('')}</tr>`;
  tbody.innerHTML = '';

  data.preview.forEach(row => {
    const tr = document.createElement('tr');
    tr.innerHTML = data.columns.map(c => {
      const val = String(row[c] || '');
      return `<td class="long-text" title="${val}">${val}</td>`;
    }).join('');
    tbody.appendChild(tr);
  });
}

// ── Start Import ──────────────────────────────────────────────────────────────
async function startImport() {
  setStep(3);
  showCard('preprocessingCard');
  document.getElementById('preprocessingSpinner').classList.remove('hidden');
  document.getElementById('preprocessingSteps').classList.add('hidden');
  document.getElementById('preprocessingActions').classList.add('hidden');

  try {
    const res = await fetch('/api/upload/import', { method: 'POST' });
    const data = await res.json();

    document.getElementById('preprocessingSpinner').classList.add('hidden');

    if (!data.success) {
      alert(data.error || 'Gagal mengimport data.');
      setStep(2);
      showCard('previewCard');
      return;
    }

    // Store data for navigation to success
    importData = data;

    // Render preprocessing steps
    renderPreprocessingSteps(data.preprocessing_steps);

    // Show the "next" button
    document.getElementById('preprocessingActions').classList.remove('hidden');

  } catch (err) {
    document.getElementById('preprocessingSpinner').classList.add('hidden');
    alert('Gagal terhubung ke server.');
    setStep(2);
    showCard('previewCard');
  }
}

function goToSuccess() {
  if (!importData) return;
  setStep(4);
  showCard('successCard');
  document.getElementById('successMsg').textContent =
    `${importData.message} Preprocessing selesai untuk ${importData.total_processed} resep.`;
}

// ── Render Preprocessing Steps (T1-T12) ──────────────────────────────────────

/**
 * Warna badge per tahap (cycling palette)
 */
const STEP_COLORS = [
  '#3b82f6', // T1  blue
  '#ef4444', // T2  red
  '#10b981', // T3  emerald
  '#f59e0b', // T4  amber
  '#8b5cf6', // T5  violet
  '#ec4899', // T6  pink
  '#06b6d4', // T7  cyan
  '#f97316', // T8  orange
  '#14b8a6', // T9  teal
  '#6366f1', // T10 indigo
  '#e8a838', // T11 gold
  '#22c55e', // T12 green
  '#d946ef', // T_DEDUP fuchsia
];

function renderPreprocessingSteps(steps) {
  const container = document.getElementById('preprocessingSteps');
  container.classList.remove('hidden');
  container.innerHTML = '';

  steps.forEach((step, idx) => {
    const color = STEP_COLORS[idx % STEP_COLORS.length];
    const isOpen = idx === 0; // First accordion open by default

    const card = document.createElement('div');
    card.className = 'pp-step-card';
    card.style.setProperty('--step-color', color);

    // Build sample rows
    let tableRows = '';
    if (step.samples && step.samples.length > 0) {
      step.samples.forEach(sample => {
        tableRows += `
          <tr>
            <td class="pp-cell-no">${sample.no}</td>
            <td class="pp-cell-nama" title="${escapeHtml(sample.nama_resep)}">${escapeHtml(sample.nama_resep)}</td>
            <td class="pp-cell-data"><div class="pp-cell-scroll">${escapeHtml(sample.input)}</div></td>
            <td class="pp-cell-data"><div class="pp-cell-scroll">${escapeHtml(sample.output)}</div></td>
          </tr>`;
      });
    } else {
      tableRows = `<tr><td colspan="4" class="pp-cell-empty">Tidak ada data sample</td></tr>`;
    }

    card.innerHTML = `
      <div class="pp-step-header" onclick="toggleStep(this)">
        <div class="pp-step-badge" style="background:${color}">${step.tahap}</div>
        <div class="pp-step-info">
          <div class="pp-step-name">${step.nama}</div>
          <div class="pp-step-desc">${step.deskripsi}</div>
        </div>
        <div class="pp-step-count">${step.samples ? step.samples.length : 0} sample</div>
        <div class="pp-step-chevron">${isOpen ? '▲' : '▼'}</div>
      </div>
      <div class="pp-step-body${isOpen ? '' : ' collapsed'}">
        <div class="pp-table-wrap">
          <table class="pp-step-table">
            <thead>
              <tr>
                <th class="pp-th-no">No</th>
                <th class="pp-th-nama">Nama Resep</th>
                <th class="pp-th-data">Input</th>
                <th class="pp-th-data">Output</th>
              </tr>
            </thead>
            <tbody>${tableRows}</tbody>
          </table>
        </div>
      </div>
    `;

    container.appendChild(card);

    // Animate in with stagger
    card.style.opacity = '0';
    card.style.transform = 'translateY(12px)';
    setTimeout(() => {
      card.style.transition = 'opacity 0.35s ease, transform 0.35s ease';
      card.style.opacity = '1';
      card.style.transform = 'translateY(0)';
    }, idx * 60);
  });
}

function toggleStep(headerEl) {
  const body = headerEl.nextElementSibling;
  const chevron = headerEl.querySelector('.pp-step-chevron');
  if (body.classList.contains('collapsed')) {
    body.classList.remove('collapsed');
    chevron.textContent = '▲';
  } else {
    body.classList.add('collapsed');
    chevron.textContent = '▼';
  }
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function escapeHtml(str) {
  if (!str) return '';
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function truncate(str, maxLen) {
  if (!str) return '';
  if (str.length <= maxLen) return str;
  return str.substring(0, maxLen) + '…';
}

// ── Reset ─────────────────────────────────────────────────────────────────────
function resetUpload() {
  selectedFile = null;
  importData = null;
  document.getElementById('fileNameDisplay').textContent = '';
  document.getElementById('previewBtn').style.display = 'none';
  document.getElementById('xlsxFileInput').value = '';
  setStep(1);
  showCard('uploadCard');
}

function resetAll() {
  resetUpload();
  document.getElementById('preprocessingSteps').innerHTML = '';
}
