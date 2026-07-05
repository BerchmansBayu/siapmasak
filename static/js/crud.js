/**
 * crud.js
 * Logika halaman CRUD resep admin:
 *  - Load & render tabel resep
 *  - Filter tabel (client-side search)
 *  - Modal tambah / edit resep
 *  - Modal konfirmasi hapus
 *  - AJAX CRUD ke /api/recipes
 *
 * Kolom tabel: No, Nama Resep, Porsi Dasar, Jml Bahan, Aksi
 */

let allResep = [];
let deleteTargetId = null;

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', loadResep);

// ── Load Resep ────────────────────────────────────────────────────────────────
async function loadResep() {
  const tbody = document.getElementById('resepTableBody');
  tbody.innerHTML = `<tr><td colspan="5" class="table-loading">
    <div class="spinner inline-spinner"></div> Memuat data...
  </td></tr>`;

  try {
    const res  = await fetch('/api/recipes');
    const data = await res.json();

    if (!data.success) { tbody.innerHTML = `<tr><td colspan="5" class="table-loading">Gagal memuat data.</td></tr>`; return; }

    allResep = data.data;
    document.getElementById('totalResepCount').textContent = data.total;
    renderTable(allResep);
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="5" class="table-loading">Error: gagal terhubung ke server.</td></tr>`;
  }
}

function renderTable(list) {
  const tbody = document.getElementById('resepTableBody');
  if (!list.length) {
    tbody.innerHTML = `<tr><td colspan="5" class="table-loading">Belum ada resep. <a href="/admin/upload" style="color:var(--clr-accent)">Upload dataset</a> atau tambah manual.</td></tr>`;
    return;
  }

  tbody.innerHTML = list.map((r, i) => {
    // Count bahan from bahan_processed
    const bahanStr = r.bahan_processed || '';
    const jmlBahan = bahanStr ? bahanStr.split(',').filter(b => b.trim()).length : 0;

    return `
    <tr>
      <td>${i + 1}</td>
      <td><strong style="color:#fff">${r.nama_resep}</strong></td>
      <td>${r.porsi_dasar || 4} porsi</td>
      <td>${jmlBahan} bahan</td>
      <td>
        <div class="action-btns">
          <button class="btn-icon btn-edit" onclick="openModal('edit', ${r.id_resep})" title="Edit">✏️</button>
          <button class="btn-icon btn-del"  onclick="openDeleteModal(${r.id_resep}, '${escHtml(r.nama_resep)}')" title="Hapus">🗑️</button>
        </div>
      </td>
    </tr>`;
  }).join('');
}

function filterTable(q) {
  const query = q.toLowerCase().trim();
  const filtered = query ? allResep.filter(r => r.nama_resep.toLowerCase().includes(query)) : allResep;
  renderTable(filtered);
}

// ── Modal Tambah / Edit ───────────────────────────────────────────────────────
function openModal(mode, idResep) {
  const modal = document.getElementById('resepModal');
  document.getElementById('modalTitle').textContent = mode === 'add' ? 'Tambah Resep Baru' : 'Edit Resep';

  clearForm();

  if (mode === 'edit' && idResep) {
    const r = allResep.find(x => x.id_resep === idResep);
    if (!r) return;
    document.getElementById('formId').value         = r.id_resep;
    document.getElementById('formNama').value        = r.nama_resep || '';
    document.getElementById('formBahan').value       = r.bahan_mentah || '';
    document.getElementById('formCaraMasak').value   = r.cara_masak || '';
  }

  modal.classList.remove('hidden');
}

function closeModal() {
  document.getElementById('resepModal').classList.add('hidden');
  clearForm();
}

function clearForm() {
  ['formId', 'formNama', 'formBahan', 'formCaraMasak'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
}

async function submitResep() {
  const id = document.getElementById('formId').value;
  const nama = document.getElementById('formNama').value.trim();
  const bahan = document.getElementById('formBahan').value.trim();

  if (!nama) { alert('Nama resep wajib diisi.'); return; }
  if (!bahan) { alert('Bahan mentah wajib diisi.'); return; }

  const payload = {
    nama_resep:     nama,
    bahan_mentah:   bahan,
    cara_masak:     document.getElementById('formCaraMasak').value.trim(),
  };

  const btn = document.getElementById('btnSubmit');
  btn.textContent = '⏳ Menyimpan...';
  btn.disabled = true;

  try {
    const url    = id ? `/api/recipes/${id}` : '/api/recipes';
    const method = id ? 'PUT' : 'POST';
    const res    = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    btn.textContent = '💾 Simpan';
    btn.disabled = false;

    if (data.success) {
      closeModal();
      loadResep();
    } else {
      alert(data.error || 'Gagal menyimpan resep.');
    }
  } catch (err) {
    btn.textContent = '💾 Simpan';
    btn.disabled = false;
    alert('Gagal terhubung ke server.');
  }
}

// ── Delete Modal ──────────────────────────────────────────────────────────────
function openDeleteModal(id, nama) {
  deleteTargetId = id;
  document.getElementById('deleteResepName').textContent = nama;
  document.getElementById('deleteModal').classList.remove('hidden');
}

function closeDeleteModal() {
  deleteTargetId = null;
  document.getElementById('deleteModal').classList.add('hidden');
}

async function confirmDelete() {
  if (!deleteTargetId) return;

  const btn = document.getElementById('btnConfirmDelete');
  btn.textContent = '⏳ Menghapus...';
  btn.disabled = true;

  try {
    const res  = await fetch(`/api/recipes/${deleteTargetId}`, { method: 'DELETE' });
    const data = await res.json();

    btn.textContent = '🗑️ Ya, Hapus';
    btn.disabled = false;

    if (data.success) {
      closeDeleteModal();
      loadResep();
    } else {
      alert(data.error || 'Gagal menghapus resep.');
    }
  } catch (err) {
    btn.textContent = '🗑️ Ya, Hapus';
    btn.disabled = false;
    alert('Gagal terhubung ke server.');
  }
}

// ── Util ──────────────────────────────────────────────────────────────────────
function escHtml(str) {
  return String(str).replace(/'/g, "\\'").replace(/"/g, '&quot;');
}

// Close modal on backdrop click
document.addEventListener('click', (e) => {
  if (e.target.id === 'resepModal') closeModal();
  if (e.target.id === 'deleteModal') closeDeleteModal();
});
