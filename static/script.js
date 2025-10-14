// Global variables
let currentData = [];
let uploadedFile = null;

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initializeUpload();
    initializeTipeKodeChange();
    updateNoBreakOptions();
});

// Upload functionality
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');

    // Click to upload
    uploadArea.addEventListener('click', () => fileInput.click());

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    // Validate file type
    const validTypes = ['.csv', '.xlsx', '.xls'];
    const fileExt = '.' + file.name.split('.').pop().toLowerCase();
    
    if (!validTypes.includes(fileExt)) {
        showStatus('Format file tidak valid. Gunakan CSV atau Excel.', 'error');
        return;
    }

    // Validate file size (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showStatus('Ukuran file terlalu besar. Maksimal 16MB.', 'error');
        return;
    }

    uploadedFile = file;
    
    // Show file info
    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileInfo').style.display = 'flex';
    document.getElementById('uploadArea').style.display = 'none';
    document.getElementById('btnProcess').disabled = false;
    
    showStatus(`File "${file.name}" siap diproses.`, 'success');
}

function clearFile() {
    uploadedFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('btnProcess').disabled = true;
    hideStatus();
    hideResults();
}

// Tipe Kode change handler
function initializeTipeKodeChange() {
    document.getElementById('tipeKode').addEventListener('change', updateNoBreakOptions);
}

function updateNoBreakOptions() {
    const tipeKode = document.getElementById('tipeKode').value;
    const container = document.getElementById('noBreakOptions');
    
    container.innerHTML = '';
    
    if (tipeKode === 'NP') {
        container.innerHTML = `
            <label class="checkbox-label">
                <input type="checkbox" id="noBreak1" value="1">
                <span>No Break 1 jam</span>
            </label>
        `;
    } else if (tipeKode === 'NJP') {
        container.innerHTML = `
            <label class="checkbox-label">
                <input type="checkbox" id="noBreak1" value="1">
                <span>No Break 1 jam</span>
            </label>
            <label class="checkbox-label">
                <input type="checkbox" id="noBreak2" value="2">
                <span>No Break 2 jam</span>
            </label>
        `;
    } else if (tipeKode === 'LP') {
        container.innerHTML = `
            <span style="color: var(--text-secondary); font-size: 14px;">Tidak tersedia untuk LP</span>
        `;
    }
}

function getNoBreakValue() {
    const tipeKode = document.getElementById('tipeKode').value;
    let value = 0;
    
    if (tipeKode === 'NP') {
        const cb1 = document.getElementById('noBreak1');
        if (cb1 && cb1.checked) value = 1;
    } else if (tipeKode === 'NJP') {
        const cb1 = document.getElementById('noBreak1');
        const cb2 = document.getElementById('noBreak2');
        if (cb1 && cb1.checked) value += 1;
        if (cb2 && cb2.checked) value += 2;
    }
    
    return value;
}

// Process data
async function processData() {
    if (!uploadedFile) {
        showStatus('Silakan pilih file terlebih dahulu.', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', uploadedFile);
    formData.append('tipe_kode', document.getElementById('tipeKode').value);
    formData.append('no_break', getNoBreakValue());

    showLoading(true);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            currentData = result.data;
            displayResults(result.data);
            showStatus(`Berhasil memproses ${result.count} baris data.`, 'success');
        } else {
            showStatus(result.error || 'Terjadi kesalahan saat memproses data.', 'error');
        }
    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Display results
function displayResults(data) {
    const tbody = document.getElementById('resultsBody');
    tbody.innerHTML = '';

    data.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${row['Nama']}</td>
            <td>${row['Jam Masuk']}</td>
            <td>${row['Jam Keluar']}</td>
            <td><span class="badge">${row['Tipe Kode']}</span></td>
            <td>${row['No Break'] > 0 ? row['No Break'] + ' jam' : 'Tidak'}</td>
            <td>${row['Kode Angka']}</td>
            <td><strong>${row['Kode Tilde']}</strong></td>
            <td>${formatNumber(row['Basic'])}</td>
            <td>${formatNumber(row['Lembur 1.5'])}</td>
            <td>${formatNumber(row['Lembur 2'])}</td>
            <td>${formatNumber(row['Lembur 3'])}</td>
            <td>${formatNumber(row['Lembur 4'])}</td>
        `;
        tbody.appendChild(tr);
    });

    document.getElementById('rowCount').textContent = `Total: ${data.length} baris`;
    document.getElementById('resultsSection').style.display = 'block';
}

function hideResults() {
    document.getElementById('resultsSection').style.display = 'none';
    currentData = [];
}

// Save to database
async function saveToDatabase() {
    if (currentData.length === 0) {
        showStatus('Tidak ada data untuk disimpan.', 'error');
        return;
    }

    if (!confirm(`Simpan ${currentData.length} baris data ke database?`)) {
        return;
    }

    showLoading(true);

    try {
        const response = await fetch('/api/save', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ data: currentData })
        });

        const result = await response.json();

        if (response.ok) {
            showStatus(result.message, 'success');
        } else {
            showStatus(result.error || 'Gagal menyimpan ke database.', 'error');
        }
    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Export to CSV
async function exportToCSV() {
    if (currentData.length === 0) {
        showStatus('Tidak ada data untuk diexport.', 'error');
        return;
    }

    showLoading(true);

    try {
        const response = await fetch('/api/export', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ data: currentData })
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `absensi_export_${new Date().getTime()}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            showStatus('File berhasil diexport.', 'success');
        } else {
            const result = await response.json();
            showStatus(result.error || 'Gagal mengexport data.', 'error');
        }
    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Download template
async function downloadTemplate() {
    showLoading(true);

    try {
        const response = await fetch('/api/template');

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'template_absensi.csv';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            showStatus('Template berhasil didownload.', 'success');
        } else {
            showStatus('Gagal mendownload template.', 'error');
        }
    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Utility functions
function showStatus(message, type = 'success') {
    const statusEl = document.getElementById('status');
    const statusText = document.getElementById('statusText');
    
    statusText.textContent = message;
    statusEl.className = 'status ' + (type === 'error' ? 'error' : '');
    statusEl.style.display = 'block';

    // Auto hide after 5 seconds
    setTimeout(() => {
        hideStatus();
    }, 5000);
}

function hideStatus() {
    document.getElementById('status').style.display = 'none';
}

function showLoading(show) {
    document.getElementById('loadingOverlay').style.display = show ? 'flex' : 'none';
}

function formatNumber(value) {
    return parseFloat(value).toFixed(2);
}

