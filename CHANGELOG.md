# CHANGELOG - Aplikasi Absensi Palma Progress Shipyard

## [v2.0.0] - October 2025 - AUTO-CODE SYSTEM

### 🎉 Major Features

#### 1. **Auto-Detection System**
- ✅ Otomatis deteksi tipe shift (NP/NJP/LP) berdasarkan hari
- ✅ Auto-generate Kode Angka dan Kode Tidle dari jam pulang
- ✅ Support multiple CSV formats (dengan/tanpa Tanggal & Hari)
- ✅ Handle kasus khusus: Hari Libur (H), Cuti (C)

**Technical Details:**
- New function: `detect_day_and_shift_type()` - Auto-detect shift dari tanggal/hari
- Enhanced: `process_data()` - Flexible CSV column detection
- Enhanced: `convert_time_format()` - Handle empty values
- New: `find_master_code_by_jam_pulang()` - Jam pulang based code mapping

#### 2. **Manual Edit Feature**
- ✅ Edit kode per row secara manual via modal UI
- ✅ Dropdown dengan semua kode available untuk tipe shift tertentu
- ✅ Real-time update data tanpa reload page
- ✅ Show current vs new code comparison

**Technical Details:**
- New API: `POST /api/update_code` - Update kode manual
- New API: `GET /api/get_available_codes` - Get all codes for shift type
- New UI: Modal edit dengan form validation
- New JS functions: `editCode()`, `showCodeEditModal()`, `saveNewCode()`

#### 3. **Enhanced UI/UX**
- ✅ Table dengan kolom Tanggal, Hari, dan Aksi
- ✅ Badge khusus untuk status H (Hari Libur) dan C (Cuti)
- ✅ Responsive modal design dengan animasi smooth
- ✅ Better error handling dan user feedback

**UI Components:**
- Modal overlay dengan backdrop blur
- Form controls dengan focus states
- Edit button dengan hover effects
- Badge styling untuk special cases

### 🔧 Improvements

#### Backend (`app.py`)
```python
# New/Modified Functions:
+ detect_day_and_shift_type(tanggal_str, hari_str=None)
  → Auto-detect shift type from date/day

+ process_data(df, tipe_kode_default="NP", no_break_default=0)
  → Enhanced with flexible column detection
  → Support Tanggal, Hari, Jam Masuk, Jam Pulang columns
  → Handle H (Hari Libur) and C (Cuti) cases

+ convert_time_format(time_value)
  → Handle pd.isna() for empty values

# New API Endpoints:
+ POST /api/update_code → Manual code update
+ GET /api/get_available_codes → Get available codes list
```

#### Frontend (`static/script.js`)
```javascript
// New Functions:
+ editCode(rowIndex, tipeKode)
  → Open edit modal with available codes

+ showCodeEditModal(rowIndex, tipeKode, codes)
  → Display modal with code selection dropdown

+ closeEditModal()
  → Close modal and cleanup

+ saveNewCode(rowIndex, tipeKode)
  → Save updated code and refresh display

// Modified Functions:
+ displayResults(data)
  → Added Tanggal, Hari columns
  → Added Edit button per row
  → Badge styling for special cases
```

#### Styling (`static/style.css`)
```css
/* New Styles: */
+ .modal-overlay → Modal background with blur
+ .modal-content → Modal container with animation
+ .modal-header, .modal-body, .modal-footer → Modal sections
+ .form-group, .form-control → Form styling
+ .btn-edit → Edit button with hover effect
+ .badge-special → Special badge for H/C status
+ @media queries → Responsive modal design
```

### 📝 Templates
```html
<!-- Modified: templates/index.html -->
- Updated table headers with Tanggal, Hari, Aksi columns
- Removed Basic, Lembur columns from main view (simplified)
```

### 📚 Documentation

#### New Documentation Files:
- ✅ `AUTO_CODE_SYSTEM_GUIDE.md` - Complete user guide for new features
- ✅ `CHANGELOG.md` - This file, tracking all changes

#### Updated Documentation:
- 🔄 `README.md` - Added auto-code system overview
- 🔄 `DATABASE_DOCUMENTATION.md` - Updated with new API endpoints

### 🐛 Bug Fixes
- Fixed: Empty time values causing errors in processing
- Fixed: CSV column name variations (Jam_Masuk vs Jam Masuk)
- Fixed: Date format parsing with multiple format support
- Fixed: Modal z-index conflict with loading overlay

### ⚠️ Breaking Changes
**NONE** - Backward compatible with existing CSV formats

### 🔄 Migration Notes
- Existing CSV files work without modification
- New format with Tanggal/Hari recommended for auto-detection
- Database schema unchanged - no migration needed
- Old API endpoints still functional

---

## [v1.0.0] - Initial Release

### Features
- CSV/Excel file upload
- Manual kode assignment
- Tipe kode selection (NP/NJP/LP)
- No Break options
- Export to CSV
- Save to SQLite database
- User authentication
- History tracking
- Admin panel

---

**Version Numbering:**
- Major.Minor.Patch (Semantic Versioning)
- Major: Breaking changes or major features
- Minor: New features, backward compatible
- Patch: Bug fixes, minor improvements

**Made by Alzi**

