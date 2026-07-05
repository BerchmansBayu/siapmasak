/**
 * search.js
 * Logika halaman pencarian resep berdasarkan bahan:
 * - Autocomplete input
 * - Chip management (tambah / hapus bahan)
 * - Bahan tag list dengan KATEGORI (klik untuk pilih)
 * - AJAX search ke /api/search
 * - Render kartu hasil rekomendasi
 */

// ── Daftar bahan per kategori ────────────────────────────────────────────────
let BAHAN_KATEGORI = {
  "🐟 Ikan & Seafood": [
    "ikan","teri","sarden","udang","cumi","kerang","kepiting","ebi",
    "udang jerbung","udang rebon","daging kerang","juhi","belut","rajungan",
    "petis udang","nori","daging sukiyaki",
    "bandeng","kakap","lele","seafood"
  ],
  "🍖 Daging & Unggas": [
    "daging ayam","sayap ayam","hati ampela ayam","ceker ayam","usus ayam",
    "jantung ayam","kulit ayam","daging bebek",
    "iga sapi","daging sapi","kikir sapi","buntut sapi","paru sapi",
    "hati sapi","lidah sapi","dendeng sapi","kornet","kikil",
    "daging kambing","iga kambing",
    "abon","otak otak","bakso","sosis",
    "ayam","daging","sapi","bebek","kambing","sengkel","tetelan","jeroan"
  ],
  "🥚 Telur, Tahu & Tempe": [
    "telur","tahu","tempe","oncom","tofu","kembang tahu","kulit tahu"
  ],
  "🌿 Sayuran Hijau & Daun": [
    "kangkung","bayam","genjer","caisim","pokcoy","kalian","sawi hijau","sawi putih",
    "sawi asin","kol","selada air","leunca","lembayung","daun singkong","daun katuk",
    "daun melinjo","daun kemangi","kemangi","daun labu","daun kucai","daun pandan",
    "daun bawang","seledri","peterseli","daun kenikir","daun ubi jalar","daun jambu",
    "daun kari","daun pepaya","daun pisang","daun salam","daun jeruk","daun kunyit",
    "pakis","sedap malam","bunga pepaya","bunga turi putih","okra","zucchini",
    "brokoli","kembang kol","lamtoro",
    "daun","bokcoy","bok coy","pok coy","kailan"
  ],
  "🥕 Sayuran & Umbi": [
    "wortel","kentang","tomat","paprika","buncis","terung","pare","oyong","labu siam",
    "labu kuning","labu air","mentimun","taoge","rebung","kecipir","kapri","kacang panjang",
    "jagung muda","jagung manis","jagung putren","cuciwis","kaulian","tekokak","jantung pisang",
    "pepaya muda","nangka","nanas","bengkuang","singkong","ubi jalar","ubi merah","ubi ungu",
    "talas","lobak","sukun","petai","buah melinjo","bawang bombai","bawang goreng",
    "jengkol","kecambah","melinjo","pisang"
  ],
  "🍄 Jamur": [
    "jamur kuping","jamur merang","jamur tiram","jamur shitake","jamur enoki",
    "jamur kancing","jamur hioko"
  ],
  "🌶️ Bumbu Dasar & Rempah": [
    "bawang merah","bawang putih","cabai rawit","cabai keriting",
    "cabai merah besar","cabai hijau besar","garam","gula pasir","gula merah",
    "merica","lada","ketumbar","kunyit","jahe","lengkuas","kemiri","terasi",
    "kencur","jinten","jintan","pala","cengkih","kapulaga","kayu manis",
    "serai","temu kunci","kluwak","keluak","kecombrang",
    "cabai","bawang","adas","ngo hiong","kecur","kuntir","keluwak","pasir","wijen","gula","gua merah"
  ],
  "🫙 Saus, Kecap & Bumbu Olahan": [
    "kecap manis","kecap asin","kecap ikan","saus tomat","saus sambal","saus tiram",
    "saus steak","saus teriyaki","saus barbeque","saus cabai","pasta tomat","tauco","taoco",
    "terasi","petis udang","bumbu gulai instan","bumbu rendang instan","bumbu kare instan",
    "bubuk kari","oregano bubuk","tabasco","madu","cuka","asam jawa","asam kandis",
    "belimbing wuluh","belimbing sayur","jeruk nipis","jeruk limo","angciu",
    "ang ciu","kecap","sambal","saus"
  ],
  "🥛 Minyak, Lemak & Cair": [
    "minyak goreng","minyak wijen","minyak zaitun","margarin","santan","susu","keju",
    "mayones","air","kaldu ayam","kaldu sapi","kaldu bubuk","air kelapa muda","kelapa parut",
    "es","kaldu","kelapa","mentega","minyak","mnyak","penyedap","menumis"
  ],
  "🌾 Karbohidrat & Tepung": [
    "beras","nasi putih","tepung","tepung terigu","tepung beras","tepung kanji",
    "tepung maizena","tepung panir","tepung roti","tepung bumbu","baking powder","soda kue",
    "mi","bihun","soun","havermut","misoa","macaroni","spaghetti","kwetiau","roti tawar",
    "maizena","makaroni"
  ],
  "🥜 Kacang-kacangan": [
    "kacang merah","kacang tanah","kacang polong","kacang tolo","kacang panjang",
    "kacang mede","kacang mete","selai kacang"
  ],
  "🍱 Kulit, Produk Olahan & Lain": [
    "kulit martabak","kulit pangsit","kulit melinjo","kulit lumpia",
    "kerupuk kulit","kerupuk udang","otak otak","dendeng sapi","kornet","abon",
    "kentang rendang","nori","kapur sirih","lokio",
    "krecek","otak-otak"
  ],
  "🧄 Lainnya": [
    "daun papaya","lada","kapri","kapur sirih","taoco","kecipir","rebung",
    "kaulian","baking powder","kluwak","kayu manis","lembayung","bunga turi putih",
    "lidah sapi","kapulaga","daun pisang","daun pandan","daun kari","daun jambu",
    "angciu","soda kue","pasta tomat","oregano bubuk","tabasco","nori","lamtoro"
  ]
};

// Flatten semua bahan untuk keperluan autocomplete & filter global
let BAHAN_LIST = [...new Set(Object.values(BAHAN_KATEGORI).flat())].sort();

// ── State ────────────────────────────────────────────────────────────────────
let selectedBahan  = new Map(); // nama_bahan -> { jumlah: float|null, satuan: str|null }
let satuanRegistry = {};        // nama_bahan -> satuan_default
let activeCategory = null;      // null = tampil semua kategori
let searchQuery    = '';
let currentFormBahan = null;

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  await loadSatuanRegistry();
  await loadBahanList();
  renderKategoriTabs();
  renderBahanGrid();
  setupAutocomplete();
  initQtyForm();

  // Restore from session if available
  if (window.SESSION_BAHAN && window.SESSION_BAHAN.length > 0) {
    window.SESSION_BAHAN.forEach(nama => {
      const stokInfo = window.SESSION_STOK[nama] || { jumlah: null, satuan: null };
      selectedBahan.set(nama, {
        jumlah: stokInfo.jumlah,
        satuan: stokInfo.satuan
      });
    });
    renderBahanGrid();
    renderChips();
    updateSearchBtn();
    runSearch();
  }
});

// Load daftar semua bahan unik yang dipreproses dari database
async function loadBahanList() {
  try {
    const res = await fetch('/api/bahan-list');
    const data = await res.json();
    if (data.success) {
      const dbBahan = data.data; // Sorted array of strings from DB
      
      // 1. Rebuild BAHAN_LIST to match DB exactly
      BAHAN_LIST = dbBahan;
      
      // 2. Map DB ingredients into BAHAN_KATEGORI dynamically
      function escapeRegExp(string) {
        return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      }
      
      const newKategori = {};
      Object.keys(BAHAN_KATEGORI).forEach(kat => {
        newKategori[kat] = [];
      });
      
      dbBahan.forEach(item => {
        let bestCategory = "🧄 Lainnya";
        let bestMatchLength = 0;
        
        Object.entries(BAHAN_KATEGORI).forEach(([kat, list]) => {
          if (kat !== "🧄 Lainnya") {
            list.forEach(catItem => {
              const catItemLower = catItem.toLowerCase();
              if (item === catItemLower) {
                bestCategory = kat;
                bestMatchLength = 9999;
              } else if (item.includes(catItemLower)) {
                // Word boundary check: e.g. "cabai" matches "cabai merah"
                const regex = new RegExp('\\b' + escapeRegExp(catItemLower) + '\\b');
                if (regex.test(item)) {
                  if (catItemLower.length > bestMatchLength) {
                    bestCategory = kat;
                    bestMatchLength = catItemLower.length;
                  }
                }
              }
            });
          }
        });
        
        newKategori[bestCategory].push(item);
      });
      
      // Sort lists alphabetically
      Object.keys(newKategori).forEach(kat => {
        newKategori[kat].sort();
      });
      
      BAHAN_KATEGORI = newKategori;
    }
  } catch (err) {
    console.error("Failed to load bahan list from database", err);
    // fallback if API fails
    BAHAN_LIST = [...new Set(Object.values(BAHAN_KATEGORI).flat())].sort();
  }
}

// Load satuan registry dari API
async function loadSatuanRegistry() {
  try {
    const res = await fetch('/api/satuan-registry');
    const data = await res.json();
    if (data.success) {
      satuanRegistry = data.data;
    }
  } catch (err) {
    console.error("Failed to load satuan registry", err);
  }
}

// Inisialisasi event listener form quantity
function initQtyForm() {
  const btnMinus = document.getElementById('btnMinus');
  const btnPlus = document.getElementById('btnPlus');
  const btnFracQuarter = document.getElementById('btnFracQuarter');
  const btnFracHalf = document.getElementById('btnFracHalf');
  const btnFracThreeQuarters = document.getElementById('btnFracThreeQuarters');
  const btnAddBahan = document.getElementById('btnAddBahan');
  const btnCancelBahan = document.getElementById('btnCancelBahan');
  
  if (btnMinus) btnMinus.addEventListener('click', () => adjustQty(-1));
  if (btnPlus) btnPlus.addEventListener('click', () => adjustQty(1));
  if (btnFracQuarter) btnFracQuarter.addEventListener('click', () => setFraction(0.25));
  if (btnFracHalf) btnFracHalf.addEventListener('click', () => setFraction(0.5));
  if (btnFracThreeQuarters) btnFracThreeQuarters.addEventListener('click', () => setFraction(0.75));
  if (btnAddBahan) btnAddBahan.addEventListener('click', addSelectedBahanFromForm);
  if (btnCancelBahan) btnCancelBahan.addEventListener('click', closeQtyForm);

  const qtyInput = document.getElementById('bahanQtyInput');
  const errorJumlah = document.getElementById('errorJumlahBahan');
  if (qtyInput) {
    qtyInput.addEventListener('input', () => {
      const val = qtyInput.value.trim();
      if (/[a-zA-Z]/.test(val)) {
        if (errorJumlah) {
          errorJumlah.textContent = "⚠️ Jumlah takaran harus berupa angka!";
          errorJumlah.classList.remove('hidden');
        }
        if (btnAddBahan) btnAddBahan.disabled = true;
      } else {
        if (errorJumlah) {
          errorJumlah.classList.add('hidden');
          errorJumlah.textContent = "";
        }
        if (btnAddBahan) btnAddBahan.disabled = false;
      }
    });
  }
}

// Tampilkan form input jumlah & satuan
function showQtyForm(bahan) {
  currentFormBahan = bahan;
  document.getElementById('qtyBahanName').textContent = bahan;
  
  const qtyInput = document.getElementById('bahanQtyInput');
  qtyInput.value = ''; // kosong = no quantity

  const errorJumlah = document.getElementById('errorJumlahBahan');
  if (errorJumlah) {
    errorJumlah.classList.add('hidden');
    errorJumlah.textContent = '';
  }
  const btnAddBahan = document.getElementById('btnAddBahan');
  if (btnAddBahan) {
    btnAddBahan.disabled = false;
  }
  
  const satuanSelect = document.getElementById('bahanSatuanSelect');
  satuanSelect.innerHTML = '';
  
  const defaultSatuan = satuanRegistry[bahan];
  if (defaultSatuan) {
    const opt = document.createElement('option');
    opt.value = defaultSatuan;
    opt.textContent = defaultSatuan;
    satuanSelect.appendChild(opt);
    satuanSelect.value = defaultSatuan;
    satuanSelect.disabled = true;
  } else {
    const opt = document.createElement('option');
    opt.value = '';
    opt.textContent = '—';
    satuanSelect.appendChild(opt);
    satuanSelect.disabled = true;
  }
  
  document.getElementById('qtyFormWrap').classList.remove('hidden');
  qtyInput.focus();
}

// Tutup form quantity
function closeQtyForm() {
  currentFormBahan = null;
  document.getElementById('qtyFormWrap').classList.add('hidden');
}

// Menambah/mengurangi nilai qty input
function adjustQty(amount) {
  const input = document.getElementById('bahanQtyInput');
  let val = parseFloat(input.value) || 0;
  val = Math.max(0, val + amount);
  input.value = val === 0 ? '' : Math.round(val * 10) / 10;
}

// Menyetel nilai decimal pecahan
function setFraction(frac) {
  const input = document.getElementById('bahanQtyInput');
  let val = parseFloat(input.value) || 0;
  let integerPart = Math.floor(val);
  input.value = (integerPart + frac).toString();
}

// Simpan bahan dari form ke state
function addSelectedBahanFromForm() {
  if (!currentFormBahan) return;
  const qtyInput = document.getElementById('bahanQtyInput');
  const satuanSelect = document.getElementById('bahanSatuanSelect');
  const errorJumlah = document.getElementById('errorJumlahBahan');
  
  let qty = qtyInput.value.trim();
  let satuan = satuanSelect.value;
  
  if (/[a-zA-Z]/.test(qty)) {
    if (errorJumlah) {
      errorJumlah.textContent = "⚠️ Jumlah takaran harus berupa angka!";
      errorJumlah.classList.remove('hidden');
    }
    return;
  }
  
  let parsedQty = null;
  if (qty !== "") {
    // Replace comma with dot to allow parsing decimals with commas
    let cleanQty = qty.replace(',', '.');
    parsedQty = parseFloat(cleanQty);
    if (isNaN(parsedQty) || parsedQty < 0) {
      if (errorJumlah) {
        errorJumlah.textContent = "⚠️ Masukkan jumlah angka yang valid (>= 0).";
        errorJumlah.classList.remove('hidden');
      }
      return;
    }
  }
  
  if (parsedQty !== null) {
    selectedBahan.set(currentFormBahan, { jumlah: parsedQty, satuan: satuan });
  } else {
    selectedBahan.set(currentFormBahan, { jumlah: null, satuan: null });
  }
  
  closeQtyForm();
  renderBahanGrid();
  renderChips();
  updateSearchBtn();
}

// Alur pemilihan bahan utama
function selectBahan(name) {
  const b = name.trim().toLowerCase();
  if (!b) return;
  
  if (selectedBahan.has(b)) {
    removeBahan(b);
  } else {
    if (b in satuanRegistry) {
      showQtyForm(b);
    } else {
      // Masuk sebagai ada tanpa jumlah
      selectedBahan.set(b, { jumlah: null, satuan: null });
      renderBahanGrid();
      renderChips();
      updateSearchBtn();
    }
  }
}

// ── Render tab kategori ───────────────────────────────────────────────────────
function renderKategoriTabs() {
  const container = document.getElementById('kategoriTabs');
  if (!container) return;

  // Tab "Semua"
  const allTab = document.createElement('button');
  allTab.className = 'kat-tab active';
  allTab.textContent = '🍽️ Semua';
  allTab.dataset.kat = '';
  allTab.addEventListener('click', () => switchCategory(null, allTab));
  container.appendChild(allTab);

  Object.keys(BAHAN_KATEGORI).forEach(kat => {
    const tab = document.createElement('button');
    tab.className = 'kat-tab';
    tab.textContent = kat;
    tab.dataset.kat = kat;
    tab.addEventListener('click', () => switchCategory(kat, tab));
    container.appendChild(tab);
  });
}

function switchCategory(kat, tabEl) {
  activeCategory = kat;
  // Update tab active state
  document.querySelectorAll('.kat-tab').forEach(t => t.classList.remove('active'));
  tabEl.classList.add('active');
  renderBahanGrid();
}

// ── Render bahan per kategori ─────────────────────────────────────────────────
function renderBahanGrid() {
  const container = document.getElementById('bahanGrid');
  container.innerHTML = '';

  const q = searchQuery.trim().toLowerCase();

  if (activeCategory) {
    // Tampilkan hanya satu kategori
    const list = BAHAN_KATEGORI[activeCategory];
    const filtered = q ? list.filter(b => b.includes(q)) : list;
    renderCategorySection(container, activeCategory, filtered, true);
  } else {
    // Tampilkan semua kategori
    let anyResult = false;
    Object.entries(BAHAN_KATEGORI).forEach(([kat, list]) => {
      const filtered = q ? list.filter(b => b.includes(q)) : list;
      if (filtered.length > 0) {
        renderCategorySection(container, kat, filtered, !q);
        anyResult = true;
      }
    });
    if (!anyResult) {
      container.innerHTML = `<p class="bahan-empty">Tidak ada bahan yang cocok dengan "<strong>${q}</strong>"</p>`;
    }
  }
}

function renderCategorySection(container, kat, list, collapsed) {
  const section = document.createElement('div');
  section.className = 'kat-section';

  const header = document.createElement('button');
  header.className = `kat-section-header ${collapsed ? '' : 'open'}`;
  const selectedInCat = list.filter(b => selectedBahan.has(b)).length;
  header.innerHTML = `
    <span class="kat-section-name">${kat}</span>
    <span class="kat-section-meta">
      ${selectedInCat > 0 ? `<span class="kat-selected-badge">${selectedInCat} dipilih</span>` : ''}
      <span class="kat-count">${list.length} bahan</span>
      <span class="kat-chevron">${collapsed ? '▼' : '▲'}</span>
    </span>
  `;

  const body = document.createElement('div');
  body.className = `kat-section-body ${collapsed ? '' : 'open'}`;

  const grid = document.createElement('div');
  grid.className = 'bahan-grid-inner';

  list.forEach(bahan => {
    const tag = document.createElement('span');
    tag.className = `bahan-tag ${selectedBahan.has(bahan) ? 'selected' : ''}`;
    tag.textContent = bahan;
    tag.dataset.bahan = bahan;
    tag.addEventListener('click', () => toggleBahan(bahan, tag));
    grid.appendChild(tag);
  });

  body.appendChild(grid);
  section.appendChild(header);
  section.appendChild(body);
  container.appendChild(section);

  header.addEventListener('click', () => {
    const isOpen = body.classList.toggle('open');
    header.classList.toggle('open', isOpen);
    header.querySelector('.kat-chevron').textContent = isOpen ? '▲' : '▼';
  });

  // Auto-open first category or when searching
  if (!collapsed || activeCategory || searchQuery) {
    body.classList.add('open');
    header.classList.add('open');
    header.querySelector('.kat-chevron').textContent = '▲';
  }
}

// ── Filter across categories ──────────────────────────────────────────────────
function filterBahanList(query) {
  searchQuery = query;
  renderBahanGrid();
}

// ── Toggle bahan selection ───────────────────────────────────────────────────
function toggleBahan(bahan, tagEl) {
  selectBahan(bahan);
}

function removeBahan(bahan) {
  selectedBahan.delete(bahan);
  if (currentFormBahan === bahan) {
    closeQtyForm();
  }
  renderBahanGrid();
  renderChips();
  updateSearchBtn();
}

function clearAll() {
  selectedBahan.clear();
  closeQtyForm();
  renderBahanGrid();
  renderChips();
  updateSearchBtn();
}

// ── Render chips ─────────────────────────────────────────────────────────────
function renderChips() {
  const container = document.getElementById('chipContainer');
  const countEl   = document.getElementById('selectedCount');
  const clearBtn  = document.getElementById('clearAllBtn');

  if (selectedBahan.size === 0) {
    container.innerHTML = '<span class="chip-placeholder">Belum ada bahan dipilih. Pilih bahan di bawah atau ketik di kolom pencarian.</span>';
    clearBtn.style.display = 'none';
    countEl.textContent = '0 bahan';
    return;
  }

  clearBtn.style.display = '';
  countEl.textContent = `${selectedBahan.size} bahan`;

  container.innerHTML = '';
  const sortedBahan = [...selectedBahan.keys()].sort();
  sortedBahan.forEach(bahan => {
    const data = selectedBahan.get(bahan);
    const chip = document.createElement('span');
    chip.className = 'chip';
    
    let label = bahan;
    if (data.jumlah !== null && data.satuan) {
      label += ` (${data.jumlah} ${data.satuan})`;
    } else {
      label += ` (ada)`;
    }
    
    chip.innerHTML = `
      <span>${label}</span>
      <button class="chip-remove" onclick="removeBahan('${bahan}')" title="Hapus ${bahan}">×</button>
    `;
    container.appendChild(chip);
  });
}

function updateSearchBtn() {
  const btn = document.getElementById('searchBtn');
  btn.disabled = selectedBahan.size === 0;
}

// ── Autocomplete ─────────────────────────────────────────────────────────────
function setupAutocomplete() {
  const input    = document.getElementById('bahanSearchInput');
  const dropdown = document.getElementById('autocompleteDropdown');
  const errorNama = document.getElementById('errorNamaBahan');

  input.addEventListener('input', () => {
    const val = input.value;
    if (/\d/.test(val)) {
      if (errorNama) {
        errorNama.textContent = "⚠️ Nama bahan tidak boleh mengandung angka!";
        errorNama.classList.remove('hidden');
      }
    } else {
      if (errorNama) {
        errorNama.classList.add('hidden');
        errorNama.textContent = "";
      }
    }

    const q = input.value.trim().toLowerCase();
    if (!q) { dropdown.classList.add('hidden'); return; }

    const matches = BAHAN_LIST.filter(b => b.includes(q)).slice(0, 12);
    if (!matches.length) { dropdown.classList.add('hidden'); return; }

    dropdown.innerHTML = '';
    matches.forEach(b => {
      const item = document.createElement('div');
      item.className = 'autocomplete-item';
      item.textContent = b;
      item.addEventListener('click', () => {
        selectBahan(b);
        input.value = '';
        if (errorNama) {
          errorNama.classList.add('hidden');
          errorNama.textContent = '';
        }
        dropdown.classList.add('hidden');
      });
      dropdown.appendChild(item);
    });
    dropdown.classList.remove('hidden');
  });

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      const q = input.value.trim();
      if (/\d/.test(q)) {
        if (errorNama) {
          errorNama.textContent = "⚠️ Nama bahan tidak boleh mengandung angka!";
          errorNama.classList.remove('hidden');
        }
        return;
      }
      if (q) {
        selectBahan(q);
        input.value = '';
        if (errorNama) {
          errorNama.classList.add('hidden');
          errorNama.textContent = '';
        }
        dropdown.classList.add('hidden');
      }
    }
    if (e.key === 'Escape') { dropdown.classList.add('hidden'); }
  });

  document.addEventListener('click', (e) => {
    if (!e.target.closest('.bahan-input-wrap')) {
      dropdown.classList.add('hidden');
    }
  });
}

// ── Run search ───────────────────────────────────────────────────────────────
async function runSearch() {
  if (selectedBahan.size === 0) return;

  const payload = [...selectedBahan.entries()].map(([nama, data]) => ({
    nama,
    jumlah: data.jumlah,
    satuan: data.satuan
  }));

  // Show loading
  document.getElementById('loadingOverlay').classList.remove('hidden');
  document.getElementById('resultSection').classList.add('hidden');

  try {
    const res = await fetch('/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ bahan: payload }),
    });
    const data = await res.json();

    document.getElementById('loadingOverlay').classList.add('hidden');

    if (!data.success) {
      alert(data.error || 'Terjadi kesalahan saat mencari resep.');
      return;
    }

    renderResults(data);

    // Scroll to results
    setTimeout(() => {
      document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);

  } catch (err) {
    document.getElementById('loadingOverlay').classList.add('hidden');
    alert('Gagal terhubung ke server. Pastikan aplikasi berjalan.');
  }
}

// ── Render results ───────────────────────────────────────────────────────────
function renderResults(data) {
  const section  = document.getElementById('resultSection');
  const metaEl   = document.getElementById('resultMeta');
  const gridEl   = document.getElementById('resultGrid');

  section.classList.remove('hidden');

  metaEl.innerHTML = `
    Bahan Anda: <strong>${data.bahan_user.length}</strong> bahan |
    Resep ditemukan: <strong>${data.total}</strong>
  `;

  gridEl.innerHTML = '';

  if (data.total === 0) {
    gridEl.innerHTML = `
      <div class="no-result">
        <div class="no-result-icon">🍽️</div>
        <p>Tidak ada resep yang cocok dengan bahan Anda.</p>
      </div>`;
    return;
  }

  data.hasil.forEach((r, idx) => {
    const fillClass = r.persentase >= 80 ? 'fill-green' : r.persentase >= 60 ? 'fill-yellow' : 'fill-red';

    let mrsHtml = '';
    if (r.mrs) {
      const conditionClass = `mrs-badge-${r.mrs.kondisi.toLowerCase()}`;
      let shortMsg = '';
      if (r.mrs.kondisi === 'C1') {
        shortMsg = '⚠️ Takaran Kosong';
      } else if (r.mrs.kondisi === 'C2') {
        shortMsg = '⚠️ Takaran Belum Lengkap';
      } else {
        shortMsg = `✅ Estimasi: ±${r.mrs.teks_porsi}`;
      }

      mrsHtml = `
        <div class="mrs-card-info" style="margin-top: 0.6rem; padding-top: 0.6rem; border-top: 1px dashed var(--clr-border);">
          <div class="mrs-badge ${conditionClass}" style="margin-bottom: 0.3rem;">
            <strong>${r.mrs.kondisi}</strong>: ${shortMsg}
          </div>
          ${r.mrs.kondisi === 'C2' ? `
            <div class="mrs-detail-text" style="color: #a16207; font-size: 0.74rem; line-height: 1.3; margin-bottom: 0.3rem;">
              Bahan/takaran kurang lengkap untuk estimasi.
            </div>
          ` : ''}
          ${r.mrs.kondisi === 'C1' ? `
            <div class="mrs-detail-text" style="color: #0369a1; font-size: 0.74rem; line-height: 1.3; margin-bottom: 0.3rem;">
              Masukkan takaran untuk melihat estimasi porsi.
            </div>
          ` : ''}
          ${r.mrs.kondisi === 'C3' && r.mrs.bahan_penentu ? `
            <div class="mrs-detail-text" style="font-size: 0.75rem; margin-bottom: 0.2rem;">
              Bahan pembatas: <strong style="text-transform: capitalize; color: #dc2626;">${r.mrs.bahan_penentu}</strong>
            </div>
          ` : ''}
          ${r.mrs.bahan_belum_ada && r.mrs.bahan_belum_ada.length > 0 ? `
            <div class="mrs-detail-text missing-ingredients" style="font-size: 0.75rem; margin-top: 0.15rem; line-height: 1.3;">
              Bahan kurang: <span class="missing-list" style="color: #c2410c; font-weight: 500;">${r.mrs.bahan_belum_ada.join(', ')}</span>
            </div>
          ` : ''}
        </div>
      `;
    }

    const card = document.createElement('article');
    card.className = 'result-card';
    card.innerHTML = `
      <div class="result-card-rank" style="display: flex; justify-content: space-between; align-items: center; background: linear-gradient(90deg, var(--clr-primary-dark), var(--clr-primary)); color: #fff; padding: 0.5rem 1rem; font-size: 0.8rem; font-weight: 700;">
        <span>Peringkat #${r.rank}</span>
        <span>Hybrid Score: ${r.hybrid_score}</span>
      </div>
      <div class="result-card-body" style="padding: 1rem; flex: 1; display: flex; flex-direction: column; gap: 0.4rem;">
        <div class="result-card-name" style="font-size: 1.05rem; font-weight: 700; color: var(--clr-text); line-height: 1.3;">${r.nama_resep}</div>
        <div class="result-score-row" style="display: flex; gap: 0.35rem; margin-bottom: 0.1rem; flex-wrap: wrap;">
          <span class="score-chip" style="font-size: 0.72rem; padding: 0.15rem 0.5rem; border-radius: var(--radius-full); background: var(--clr-cream); border: 1px solid var(--clr-border); font-weight: 600;">Jaccard: ${r.jaccard}</span>
          <span class="score-chip" style="font-size: 0.72rem; padding: 0.15rem 0.5rem; border-radius: var(--radius-full); background: var(--clr-cream); border: 1px solid var(--clr-border); font-weight: 600;">IM: ${r.ingredient_matching}</span>
        </div>
        <div class="result-progress" style="margin-bottom: 0.1rem;">
          <div class="progress-label" style="display: flex; justify-content: space-between; font-size: 0.78rem; font-weight: 600; margin-bottom: 0.2rem;">
            <span>Kelengkapan Bahan</span>
            <span>${r.persentase}%</span>
          </div>
          <div class="progress-bar-wrap" style="height: 6px; background: var(--clr-border); border-radius: var(--radius-full); overflow: hidden;">
            <div class="progress-bar-fill ${fillClass}" style="width: ${r.persentase}%; height: 100%;"></div>
          </div>
        </div>
        <div style="font-size:0.78rem; display:flex; gap:0.5rem; margin-top:0.15rem; margin-bottom:0.15rem; font-weight:600;">
          <span style="color:#16a34a;">✓ ${r.jumlah_cocok} Cocok</span>
          <span style="color:#dc2626;">✗ ${r.bahan_kurang.length} Kurang</span>
        </div>
        
        <!-- MRS Info (New) -->
        ${mrsHtml}
        
      </div>
      <div class="result-card-footer" style="padding: 0 1rem 1rem;">
        <a href="/detail/${r.id_resep}" class="btn-lihat-detail">Lihat Detail →</a>
      </div>
    `;
    gridEl.appendChild(card);
  });
}
