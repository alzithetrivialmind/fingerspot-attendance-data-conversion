// Global variables
let currentData = [];
let uploadedFile = null;
let warningRows = new Set(); // Track rows with warnings

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initializeUpload();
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

// No settings needed - all auto-detection

// Process data
async function processData() {
    if (!uploadedFile) {
        showStatus('Silakan pilih file terlebih dahulu.', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', uploadedFile);

    showLoading(true);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            currentData = result.data;
            detectWarnings(result.data);
            displayResults(result.data);
            showStatus(`Berhasil memproses ${result.count} baris data.`, 'success');
            
            // Show warning modal if there are warnings
            if (warningRows.size > 0) {
                showWarningModal();
            }
        } else {
            showStatus(result.error || 'Terjadi kesalahan saat memproses data.', 'error');
        }
    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Detect warnings in data
function detectWarnings(data) {
    warningRows.clear();
    
    data.forEach((row, index) => {
        let hasWarning = false;
        
        // Skip if already special status (H, C, A, I, SKI, OFF)
        if (['H', 'C', 'A', 'I', 'SKI', 'OFF'].includes(row['Tipe Kode'])) {
            return;
        }
        
        const jamMasuk = row['Jam Masuk'];
        const jamKeluar = row['Jam Keluar'];
        
        // Check for missing times
        if (!jamMasuk || jamMasuk === '-' || jamMasuk.trim() === '') {
            hasWarning = true;
        }
        if (!jamKeluar || jamKeluar === '-' || jamKeluar.trim() === '') {
            hasWarning = true;
        }
        
        // Check jam masuk > 07:00
        if (jamMasuk && jamMasuk !== '-') {
            try {
                const masukParts = jamMasuk.split(':');
                const masukHour = parseInt(masukParts[0]);
                if (masukHour > 7) {
                    hasWarning = true;
                }
            } catch (e) {}
        }
        
        // Check jam pulang < 17:00
        if (jamKeluar && jamKeluar !== '-') {
            try {
                const keluarParts = jamKeluar.split(':');
                const keluarHour = parseInt(keluarParts[0]);
                if (keluarHour < 17) {
                    hasWarning = true;
                }
            } catch (e) {}
        }
        
        if (hasWarning) {
            warningRows.add(index);
        }
    });
}

// Show warning modal
function showWarningModal() {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.innerHTML = `
        <div class="modal-content" style="max-width: 400px;">
            <div class="modal-header">
                <h3>⚠️ Perhatian</h3>
            </div>
            <div class="modal-body">
                <p style="margin: 0; line-height: 1.6;">
                    Ada <strong>${warningRows.size} data</strong> yang perlu direview karena:<br>
                    • Jam masuk melebihi 07:00<br>
                    • Jam pulang kurang dari 17:00<br>
                    • Data jam masuk/pulang kosong
                </p>
            </div>
            <div class="modal-footer" style="justify-content: center;">
                <button class="btn btn-primary" onclick="closeWarningModal()" style="min-width: 180px;">OK, Saya Mengerti</button>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

// Close warning modal
function closeWarningModal() {
    const modal = document.querySelector('.modal-overlay');
    if (modal) {
        modal.remove();
    }
}

// Show confirm modal (custom modal untuk konfirmasi)
function showConfirmModal(title, message, onConfirm) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.id = 'confirmModal';
    
    const isWarning = title.includes('⚠️');
    
    modal.innerHTML = `
        <div class="modal-content" style="max-width: 450px;">
            <div class="modal-header">
                <h3>${title}</h3>
            </div>
            <div class="modal-body">
                <p style="margin: 0; line-height: 1.6; font-size: 15px;">
                    ${message}
                </p>
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary" onclick="closeConfirmModal()">
                    ${isWarning ? 'Tidak, Cek Kembali' : 'Batal'}
                </button>
                <button class="btn btn-primary" onclick="confirmAction()">
                    ${isWarning ? 'Ya, Saya Yakin' : 'Ya, Lanjutkan'}
                </button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // Store the callback
    window.confirmCallback = onConfirm;
}

// Close confirm modal
function closeConfirmModal() {
    const modal = document.getElementById('confirmModal');
    if (modal) {
        modal.remove();
    }
    window.confirmCallback = null;
}

// Execute confirmation action
function confirmAction() {
    const callback = window.confirmCallback;
    console.log('confirmAction called, callback:', callback);
    
    closeConfirmModal();
    
    // Execute callback after modal is closed
    if (callback && typeof callback === 'function') {
        console.log('Executing callback...');
        setTimeout(() => {
            callback();
        }, 100);
    } else {
        console.error('No valid callback found!');
    }
}

// Display results
function displayResults(data) {
    const tbody = document.getElementById('resultsBody');
    tbody.innerHTML = '';

    data.forEach((row, index) => {
        const tr = document.createElement('tr');
        
        // Handle special cases (H = Hari Libur, C = Cuti, A = Alpa, I = Izin, SKI = SK Istirahat, OFF = Tidak Bekerja)
        const isSpecialCase = ['H', 'C', 'A', 'I', 'SKI', 'OFF'].includes(row['Tipe Kode']);
        
        // Add warning class if this row has warning
        const hasWarning = warningRows.has(index);
        if (hasWarning) {
            tr.classList.add('warning-row');
        }
        
        tr.innerHTML = `
            <td>${hasWarning ? '⚠️ ' : ''}${row['Tanggal'] || '-'}</td>
            <td>${row['Hari'] || '-'}</td>
            <td>${row['Nama']}</td>
            <td>${row['Jam Masuk'] || '-'}</td>
            <td>${row['Jam Keluar'] || '-'}</td>
            <td><span class="badge ${isSpecialCase ? 'badge-special' : ''}">${row['Tipe Kode']}</span></td>
            <td>${row['Kode Angka'] || '-'}</td>
            <td><strong>${row['Kode Tilde'] || '-'}</strong></td>
            <td>
                <button class="btn-edit" onclick="editCode(${index}, '${row['Tipe Kode']}')">✏️ Edit</button>
            </td>
        `;
        tbody.appendChild(tr);
    });

    document.getElementById('rowCount').textContent = `Total: ${data.length} baris`;
    document.getElementById('resultsSection').style.display = 'block';
}

// Detect shift type from day name (similar to backend logic)
function detectShiftTypeFromDay(hari) {
    if (!hari) return "NP";

    const hari_lower = hari.toLowerCase();
    if (['senin', 'selasa', 'rabu', 'kamis'].some(h => hari_lower.includes(h))) {
        return "NP";
    } else if (['jum', 'jumat'].some(h => hari_lower.includes(h))) {
        return "NJP";
    } else if (['sabtu', 'minggu'].some(h => hari_lower.includes(h))) {
        return "LP";
    }
    return "NP"; // Default
}

// Edit code functionality
async function editCode(rowIndex, tipeKode) {
    const row = currentData[rowIndex];

    // If this is a special status, determine the correct shift type from day
    let actualTipeKode = tipeKode;
    if (['H', 'C', 'A', 'I', 'SKI', 'OFF'].includes(tipeKode)) {
        actualTipeKode = detectShiftTypeFromDay(row['Hari']);
    }

    // Get available codes for the correct shift type
    try {
        const response = await fetch(`/api/get_available_codes?tipe_kode=${actualTipeKode}`);
        const result = await response.json();

        if (!response.ok || !result.success) {
            showStatus('Gagal mengambil daftar kode.', 'error');
            return;
        }

        // Show modal with code selection
        showCodeEditModal(rowIndex, tipeKode, result.codes);

    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    }
}

function showCodeEditModal(rowIndex, tipeKode, codes) {
    const row = currentData[rowIndex];
    
    // Create modal HTML with new adjustment options
    const modalHTML = `
        <div class="modal-overlay" id="editModal" onclick="closeEditModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()">
                <div class="modal-header">
                    <h3>Edit Kode - ${row['Nama']}</h3>
                    <span class="modal-subtitle">${row['Tanggal']} (${row['Hari']})</span>
                    <button class="modal-close" onclick="closeEditModal()">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="info-section">
                        <div class="info-row">
                            <span class="info-label">Jam Masuk:</span>
                            <span class="info-value">${row['Jam Masuk']}</span>
                        </div>
                        <div class="info-row">
                            <span class="info-label">Jam Pulang:</span>
                            <span class="info-value">${row['Jam Keluar']}</span>
                        </div>
                        <div class="info-row">
                            <span class="info-label">Tipe Shift:</span>
                            <span class="info-value badge">${tipeKode}</span>
                        </div>
                        <div class="info-row">
                            <span class="info-label">Kode Awal:</span>
                            <span class="info-value"><strong>${row['Kode Angka']} (${row['Kode Tilde']})</strong></span>
                        </div>
                    </div>

                    <hr class="divider">

                    <div class="form-group">
                        <label>Status Khusus:</label>
                        <div class="radio-grid">
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="normal" checked>
                                <span>Normal</span>
                            </label>
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="H">
                                <span>H - Hari Libur</span>
                            </label>
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="C">
                                <span>C - Cuti</span>
                            </label>
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="A">
                                <span>A - Alpa</span>
                            </label>
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="I">
                                <span>I - Izin</span>
                            </label>
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="SKI">
                                <span>SKI - SK Istirahat</span>
                            </label>
                            <label class="radio-label">
                                <input type="radio" name="statusType" value="OFF">
                                <span>OFF - Tidak Bekerja</span>
                            </label>
                        </div>
                    </div>

                    <div id="adjustmentSection">
                        <div class="form-group">
                            <label>No Break:</label>
                            <div class="button-group">
                                <button class="btn-option active" data-value="0" onclick="setNoBreak(0)">0 jam</button>
                                <button class="btn-option" data-value="1" onclick="setNoBreak(1)">1 jam</button>
                                <button class="btn-option" data-value="2" onclick="setNoBreak(2)">2 jam</button>
                            </div>
                        </div>

                        <div class="form-group">
                            <label>Pengurangan Jam (Mundur): <span id="penguranganValue">0</span> jam</label>
                            <input type="range" id="penguranganSlider" class="slider" min="0" max="20" value="0"
                                   oninput="updatePenguranganValue(this.value); recalculateCode()">
                            <div class="slider-labels">
                                <span>0</span>
                                <span>5</span>
                                <span>10</span>
                                <span>15</span>
                                <span>20</span>
                            </div>
                        </div>

                        <div class="form-group">
                            <label>Lembur Tambahan: <span id="lemburValue">0</span> jam</label>
                            <input type="range" id="lemburSlider" class="slider" min="0" max="20" value="0"
                                   oninput="updateLemburValue(this.value); recalculateCode()">
                            <div class="slider-labels">
                                <span>0</span>
                                <span>5</span>
                                <span>10</span>
                                <span>15</span>
                                <span>20</span>
                            </div>
                        </div>

                        <div class="preview-section">
                            <div class="preview-label">Kode Final:</div>
                            <div id="kodeFinal" class="preview-value">${row['Kode Angka']} (${row['Kode Tilde']})</div>
                            <div id="adjustmentInfo" class="adjustment-info"></div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-primary" onclick="closeEditModal()">Batal</button>
                    <button class="btn btn-primary" onclick="saveAdjustment(${rowIndex}, '${tipeKode}')">Simpan</button>
                </div>
            </div>
        </div>
    `;
    
    // Append modal to body
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Store codes and initial data for recalculation
    window.currentEditData = {
        rowIndex: rowIndex,
        tipeKode: tipeKode,
        codes: codes,
        initialKode: row['Kode Angka'],
        initialTilde: row['Kode Tilde'],
        noBreak: 0,
        pengurangan: 0,
        lembur: 0
    };
    
    // Set the correct radio button based on current status
    const currentStatus = tipeKode;
    const statusRadio = document.querySelector(`input[name="statusType"][value="${currentStatus}"]`);
    if (statusRadio) {
        statusRadio.checked = true;

        // Trigger the change event to update the UI
        const adjustmentSection = document.getElementById('adjustmentSection');
        const kodeFinal = document.getElementById('kodeFinal');
        const adjustmentInfo = document.getElementById('adjustmentInfo');

        if (currentStatus === 'normal') {
            adjustmentSection.style.display = 'block';
        } else {
            adjustmentSection.style.display = 'none';

            // Show status description for special status
            const statusDescriptions = {
                'H': 'Hari Libur',
                'C': 'Cuti',
                'A': 'Alpa',
                'I': 'Izin',
                'SKI': 'Surat Keterangan Istirahat',
                'OFF': 'Sedang Tidak Bekerja'
            };

            const statusDesc = statusDescriptions[currentStatus] || currentStatus;
            kodeFinal.innerHTML = `<strong>${currentStatus}</strong> (${statusDesc})`;
            adjustmentInfo.innerHTML = `<span class="adjustment-tag">${currentStatus} - ${statusDesc}</span>`;
        }
    }

    // Add event listener for status type change
    document.querySelectorAll('input[name="statusType"]').forEach(radio => {
        radio.addEventListener('change', function() {
            const adjustmentSection = document.getElementById('adjustmentSection');
            const kodeFinal = document.getElementById('kodeFinal');
            const adjustmentInfo = document.getElementById('adjustmentInfo');

            if (this.value === 'normal') {
                adjustmentSection.style.display = 'block';
                // Restore original kode when switching back to normal
                if (window.currentEditData && window.currentEditData.initialKode) {
                    kodeFinal.innerHTML = `<strong>${window.currentEditData.initialKode}</strong> (${window.currentEditData.initialTilde})`;
                    adjustmentInfo.innerHTML = '';
                }
            } else {
                adjustmentSection.style.display = 'none';

                // Show status description for special status
                const statusDescriptions = {
                    'H': 'Hari Libur',
                    'C': 'Cuti',
                    'A': 'Alpa',
                    'I': 'Izin',
                    'SKI': 'Surat Keterangan Istirahat',
                    'OFF': 'Sedang Tidak Bekerja'
                };

                const statusDesc = statusDescriptions[this.value] || this.value;
                kodeFinal.innerHTML = `<strong>${this.value}</strong> (${statusDesc})`;
                adjustmentInfo.innerHTML = `<span class="adjustment-tag">${this.value} - ${statusDesc}</span>`;
            }
        });
    });
}

function setNoBreak(hours) {
    window.currentEditData.noBreak = hours;
    
    // Update button states
    document.querySelectorAll('.btn-option').forEach(btn => {
        btn.classList.remove('active');
        if (parseInt(btn.dataset.value) === hours) {
            btn.classList.add('active');
        }
    });
    
    recalculateCode();
}

function updatePenguranganValue(value) {
    document.getElementById('penguranganValue').textContent = value;
    window.currentEditData.pengurangan = parseInt(value);
}

function updateLemburValue(value) {
    document.getElementById('lemburValue').textContent = value;
    window.currentEditData.lembur = parseInt(value);
}

function recalculateCode() {
    const data = window.currentEditData;
    // Total adjustment: noBreak and lembur add, pengurangan subtracts
    const totalAdjustment = data.noBreak + data.lembur - data.pengurangan;
    
    // Find new code based on adjustment
    const currentKodeIndex = data.codes.findIndex(c => c.kode_angka === data.initialKode);
    const newKodeIndex = Math.max(0, Math.min(currentKodeIndex + totalAdjustment, data.codes.length - 1));
    const newCode = data.codes[newKodeIndex];
    
    // Update preview
    document.getElementById('kodeFinal').innerHTML = 
        `<strong>${newCode.kode_angka}</strong> (${newCode.kode_tilde})`;
    
    // Show adjustment info
    let adjustmentText = '';
    const adjustmentParts = [];
    
    if (data.noBreak > 0) adjustmentParts.push(`No Break: +${data.noBreak}h`);
    if (data.pengurangan > 0) adjustmentParts.push(`Pengurangan: -${data.pengurangan}h`);
    if (data.lembur > 0) adjustmentParts.push(`Lembur: +${data.lembur}h`);
    
    if (adjustmentParts.length > 0) {
        const sign = totalAdjustment >= 0 ? '+' : '';
        adjustmentText = `<span class="adjustment-tag">${sign}${totalAdjustment} jam (${adjustmentParts.join(', ')})</span>`;
    }
    
    document.getElementById('adjustmentInfo').innerHTML = adjustmentText;
    
    // Store final code
    data.finalKode = newCode.kode_angka;
    data.finalTilde = newCode.kode_tilde;
}

function closeEditModal(event) {
    const modal = document.getElementById('editModal');
    if (modal) {
        modal.remove();
    }
}

async function saveAdjustment(rowIndex, tipeKode) {
    const statusType = document.querySelector('input[name="statusType"]:checked').value;
    const data = window.currentEditData;

    showLoading(true);

    try {
        // Prepare request data
        const requestData = {
            row_index: rowIndex,
            tipe_kode: tipeKode
        };

        if (statusType === 'normal') {
            // Normal: send adjustment
            requestData.status = 'normal';
            requestData.kode_angka = data.finalKode;
            requestData.no_break = data.noBreak;
            requestData.pengurangan = data.pengurangan;
            requestData.lembur = data.lembur;
        } else {
            // Special status (H/C/A/I/SKI/OFF)
            requestData.status = statusType;
            requestData.kode_angka = statusType;
        }
        
        const response = await fetch('/api/update_code', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            // Update current data
            if (statusType === 'normal') {
                currentData[rowIndex]['Tipe Kode'] = tipeKode;
                currentData[rowIndex]['Kode Angka'] = result.kode_angka;
                currentData[rowIndex]['Kode Tilde'] = result.kode_tilde;
                currentData[rowIndex]['No Break'] = result.no_break;
                currentData[rowIndex]['Pengurangan'] = result.pengurangan;
                currentData[rowIndex]['Lembur'] = result.lembur;
                currentData[rowIndex]['Basic'] = result.basic;
                currentData[rowIndex]['Lembur 1.5'] = result.lembur_1_5;
                currentData[rowIndex]['Lembur 2'] = result.lembur_2;
                currentData[rowIndex]['Lembur 3'] = result.lembur_3;
                currentData[rowIndex]['Lembur 4'] = result.lembur_4;
            } else {
                // Special status (H/C/A/I/SKI/OFF)
                currentData[rowIndex]['Tipe Kode'] = statusType;
                currentData[rowIndex]['Kode Angka'] = statusType;
                currentData[rowIndex]['Kode Tilde'] = result.kode_tilde;
            }
            
            // Remove warning for this row (considered fixed)
            warningRows.delete(rowIndex);
            
            // Refresh display
            displayResults(currentData);
            
            closeEditModal();
            showStatus('Data berhasil diupdate!', 'success');
        } else {
            showStatus(result.error || 'Gagal mengupdate data.', 'error');
        }
    } catch (error) {
        showStatus('Gagal menghubungi server: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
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

    // Check if there are warnings
    if (warningRows.size > 0) {
        showConfirmModal(
            '⚠️ ADA DATA YANG BELUM DIPERBAIKI',
            `Ada <strong>${warningRows.size} data</strong> yang belum diperbaiki.<br><br>Apakah Anda sudah yakin bahwa data sudah benar?`,
            () => executeSaveToDatabase()
        );
        return;
    } else {
        showConfirmModal(
            'Konfirmasi Penyimpanan',
            `Simpan <strong>${currentData.length} baris</strong> data ke database?`,
            () => executeSaveToDatabase()
        );
        return;
    }
}

async function executeSaveToDatabase() {
    console.log('executeSaveToDatabase called!');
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

    // Check if there are warnings
    if (warningRows.size > 0) {
        showConfirmModal(
            '⚠️ ADA DATA YANG BELUM DIPERBAIKI',
            `Ada <strong>${warningRows.size} data</strong> yang belum diperbaiki.<br><br>Apakah Anda sudah yakin bahwa data sudah benar?`,
            () => executeExportToCSV()
        );
        return;
    } else {
        showConfirmModal(
            'Konfirmasi Export',
            `Export <strong>${currentData.length} baris</strong> data ke Excel?`,
            () => executeExportToCSV()
        );
        return;
    }
}

async function executeExportToCSV() {
    console.log('executeExportToCSV called!');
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
            a.download = `absensi_export_${new Date().getTime()}.xlsx`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            showStatus('File Excel berhasil diexport.', 'success');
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
function downloadTemplate() {
    // Show date range modal
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.id = 'templateModal';
    
    // Get today's date for default values
    const today = new Date();
    const todayStr = today.toISOString().split('T')[0];
    const nextWeek = new Date(today);
    nextWeek.setDate(today.getDate() + 6);
    const nextWeekStr = nextWeek.toISOString().split('T')[0];
    
    modal.innerHTML = `
        <div class="modal-content" style="max-width: 450px;">
            <div class="modal-header">
                <h3>Download Template Absensi</h3>
                <button class="modal-close" onclick="closeTemplateModal()">&times;</button>
            </div>
            <div class="modal-body">
                <p style="margin: 0 0 20px; color: var(--text-secondary); font-size: 14px;">
                    Pilih range tanggal untuk template absensi. Tanggal dan hari akan diisi otomatis.
                </p>
                <div class="form-group">
                    <label>Tanggal Mulai:</label>
                    <input type="date" id="startDate" class="input-field" value="${todayStr}" required>
                </div>
                <div class="form-group">
                    <label>Tanggal Selesai:</label>
                    <input type="date" id="endDate" class="input-field" value="${nextWeekStr}" required>
                </div>
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary" onclick="closeTemplateModal()">Batal</button>
                <button class="btn btn-primary" onclick="processTemplateDownload()">Download</button>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

function closeTemplateModal() {
    const modal = document.getElementById('templateModal');
    if (modal) {
        modal.remove();
    }
}

async function processTemplateDownload() {
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    
    if (!startDate || !endDate) {
        showStatus('Silakan pilih tanggal mulai dan selesai.', 'error');
        return;
    }
    
    if (new Date(startDate) > new Date(endDate)) {
        showStatus('Tanggal mulai tidak boleh lebih besar dari tanggal selesai.', 'error');
        return;
    }
    
    closeTemplateModal();
    showLoading(true);

    try {
        const response = await fetch(`/api/template?start_date=${startDate}&end_date=${endDate}`);

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `template_absensi_${startDate}_${endDate}.xlsx`;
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

