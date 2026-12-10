# TEST_PLAN.md - ZZLUXORA v10 Verification & Quality Assurance Plan

**Rencana Pengujian Komprehensif, Verifikasi Software-in-the-Loop (SITL), & Uji Lapangan**  
*Senior Software Architect Edition - Standar Disiplin TDD & Validasi Ilmiah*

---

## 1. Strategi & Disiplin Verifikasi

Sesuai dengan pedoman **Test-Driven Development (TDD)** dan skill **Verification Before Completion**:
1. **Zero False Positives:** Setiap fitur baru wajib dibuktikan dengan pengujian nyata yang dapat dieksekusi (*executable test*), bukan sekadar asumsi teoritis.
2. **Pengujian Bertingkat (Multi-Tier Testing):**
   * **Level 1 - Unit Testing (`tests/`):** Validasi komputasi matematika murni DSP, pemodelan afektif, dan enkapsulasi biner paket DMX.
   * **Level 2 - SITL Loopback Testing (`tools/`):** Validasi komunikasi antar-aplikasi (ZZLUXORA v10 -> QLC+ v4/v5 via `127.0.0.1:6454`).
   * **Level 3 - GUI & Responsiveness Testing:** Validasi tata letak dan skalabilitas visual pada resolusi 1920x1080 (Windows 11, Acer Swift 3 sebagai mesin utama) dan baseline kompatibilitas 1366x768.
   * **Level 4 - Hardware Field Testing:** Validasi fisik pada modul mikrokontroler ESP32 dan lampu PAR LED RGBW di Gereja GIA Deliksari.
   * **Level 5 - Audit Adversarial & Regresi:** Setiap defect yang ditemukan audit direproduksi lebih dulu, diperbaiki, lalu dikunci dengan uji regresi. Uji memeriksa isi paket dan state nyata, bukan hanya tampilan, karena defect seperti frame basi pada BLACKOUT dan alamat DMX yang rusak saat simpan lolos dari pengujian yang hanya membaca state antarmuka.

---

## 2. Matriks Pengujian Unit (220 Collected Tests: 219 Passed, 1 Windows Skip)

Per 10 Desember 2026 di Windows 11 (Acer Swift 3, `.venv` Python 3.15.2), suite mengumpulkan **220 kasus uji unik** (**219 lulus, 1 dilewati**, exit 0) melalui
`$env:PYTHONPATH="$PWD\tools"; .\.venv\Scripts\python.exe tools\run_tests_guarded.py`. Wrapper ini menetralkan
`QMessageBox`, `QFileDialog`, dan `QInputDialog` lebih dulu sehingga pengujian tidak
pernah memunculkan dialog di layar operator; sejumlah jalur yang diuji memang berakhir
dengan dialog (mis. penyimpanan berkas).

Suite terdiri dari dua gaya penulisan: **189 test** berbasis `unittest` (188 lulus, 1 dilewati di Windows pada `test_permission_error_is_not_swallowed` karena Windows tidak mendukung pencabutan izin POSIX lewat `chmod`) dan **31 test**
berbasis `pytest`. Perintah lama
`python -m unittest discover -s tests -p "test_*.py"` tidak direkomendasikan karena **dapat
memunculkan popup** dan tidak menjalankan modul bergaya pytest.

| ID Suite | Berkas Uji | Cakupan Pengujian | Jumlah Test | Kriteria Lulus |
| :--- | :--- | :--- | :--- | :--- |
| **UT-01** | `test_fft_engine.py` | STFT Hann Windowing ($N=2048, H=512, f_s=22050$, `np.fft.rfft`) | 3 tests | Output shape matriks frekuensi-waktu tepat, laju $43.07\text{ FPS}$ |
| **UT-02** | `test_feature_extractor.py` | RMS Parseval, Centroid 1 kHz, 13 MFCC Mel+DCT-II, Spectral Flux, Onset Strength, Tempo Autokorelasi 120 BPM | 9 tests | Seluruh fitur numerik finite, flux positif pada transien, tempo $\pm 5$ BPM |
| **UT-03** | `test_audio_loader.py` | Pemuatan berkas WAV, normalisasi mono float32, penanganan format rusak / non-existent (1 POSIX chmod skip di Windows) | 6 tests | Signal ternormalisasi $\in [-1.0, 1.0]$, error handling tepat |
| **UT-04** | `test_emotion_model.py` | Russell 2D Affective Plane ($V, A$), Krumhansl Pearson Mode Score, input bobot $0.50/0.30/0.20$ | 6 tests | Koordinat $V, A \in [-1.0, 1.0]$, klasifikasi kuadran akurat |
| **UT-05** | `test_color_engine.py` | Polar atan2 HSV, lantai saturasi $S \ge 0.2$, dekomposisi 4-Kanal Physical RGBW | 2 tests | $W = \min(R,G,B)$ anti-washout, $R',G',B',W \in [0, 255]$ |
| **UT-06** | `test_artnet_sender.py` | Konstruksi Paket ArtDmx 530 Byte (Universe 0, OpCode `0x5000`) | 2 tests | Header 18B tepat little-endian, payload 512B terisi |
| **UT-07** | `test_project_io.py` | Serialisasi `.zlx` simetris (`patches`, `faders`, `cues`, `port`, universe 0, master 255), validasi skema, write atomik | 16 tests | Simpan & muat berkas `.zlx` identik 100%, berkas cacat ditolak |
| **UT-08** | `test_ui_components.py` | Universal Qt6 headless, Impeccable Theme tokens (pure neutral grey), Mixer 513 fader, Perform, Page, Preview 2D/3D | 85 tests | Semua modul antarmuka FOH teruji headless tanpa Qt crash |
| **UT-09** | `test_audit_regressions.py` | Regresi audit: anotasi model, konsistensi universe, PCM 24-bit, atomisitas paket Art-Net, skema `.zlx`, white folding | 19 tests | Defect yang ditemukan audit tidak dapat kembali |
| **UT-10** | `test_fixture_editor.py` | Fixture Editor (pytest): label bertahan saat jumlah kanal berubah, save tidak merusak, widget tidak bocor, berkas rusak ditolak, write atomik | 7 tests | Round-trip profil `.zfx` setia dan berkas rusak tidak pernah dimuat |
| **UT-11** | `test_analyze_result.py` | Alur analisis (pytest): input diam tidak mengklaim nada, metrik dibersihkan setelah gagal, field kosong tidak diisi angka karangan, metrik ternormalisasi 0-1 | 9 tests | Hasil analisis tidak pernah menyajikan bukti yang tidak terukur |
| **UT-12** | `test_preview_lifecycle.py` | Visualizer (pytest): timer haze berhenti saat ditutup, proyeksi lantai tidak degenerat, seleksi 2D/3D bersama, geser grup menjaga jarak, pivot panggung kosong | 11 tests | Visualizer tidak menyesatkan operator maupun membocorkan sumber daya |
| **UT-13** | `test_youtube_importer.py` | Impor YouTube: validasi URL, worker QThread non-blocking, lifecycle dialog `YouTubeDialog` | 13 tests | Unduhan audio terisolasi aman tanpa membekukan GUI |
| **UT-14** | `test_paths_and_version.py` | Resolusi path portabel, konsistensi `APP_VERSION` (`10.1.0`), standar nama fixture resmi | 14 tests | Path proyek portabel lintas mesin dan versi paket konsisten |
| **UT-15** | `test_section15_consolidation.py` | Konsolidasi SongLibrary bersama, sinkronisasi seleksi antar-tab, reset & blackout menyeluruh | 8 tests | State antar-tab tetap sinkron pada mutasi berantai |
| **UT-16** | `test_suite_hygiene.py` | Penjaga kebersihan suite (pytest): menolak test pasca-main, menolak fungsi tingkat modul non-pytest, menjaga jumlah test minimum | 4 tests | Seluruh test benar-benar terkumpul oleh runner |
| **UT-17** | `test_platform_gate.py` | Gerbang Windows 10/11: aturan versi kernel, pesan penolakan, jalur keluar `main.py` | 6 tests | Host non-Windows dan Windows lama ditolak dengan pesan jelas |

Total pada tabel di atas adalah **220 kasus uji unik** (**189 unittest + 31 pytest**), cocok dengan `pytest tests/ --collect-only -q`.

---

## 3. Pengujian Software-in-the-Loop (SITL bersama QLC+)

### 3.1. Skenario Pengujian Loopback 127.0.0.1
1. **Langkah 1:** Buka QLC+ v4 (`qlc+4`) atau QLC+ v5 (`qlc+5`) dengan memuat template workspace `showfiles/zzluxora_test.qxw` (atau `showfiles/qlcplus_template.qxw` untuk mode 8CH).
2. **Langkah 2:** Pastikan Universe 1 di QLC+ terkonfigurasi ke input Art-Net `127.0.0.1` Line 0 (Universe 0) dengan opsi `Passthrough = True`.
3. **Langkah 3:** Jalankan ZZLUXORA v10, klik tombol `[PLAY]` pada Header Bar.
4. **Verifikasi Visual:**
   * Di QLC+ Virtual Console / Simple Desk: Fader kanal 1 s.d. 16 bergerak secara real-time mengikuti pergerakan fader di Tab Mixer ZZLUXORA.
   * Di QLC+ 3D Visualizer (v5): Lampu PAR LED memancarkan warna RGBW dinamis sesuai musik.
5. **Uji Blackout:**
   * Tekan tombol `[BLACKOUT]` di ZZLUXORA: Seluruh fader di QLC+ seketika turun ke 0.
   * Naikkan kembali fader Grand Master: Output pulih seketika.

---

## 4. Pengujian Responsivitas Antarmuka Lintas Layar

### 4.1. Baseline Resolusi 1920x1080 (Windows 11 Acer Swift 3 - Mesin Utama)
- Seluruh panel berekspansi mengisi ruang Full HD secara elastis.
- Jendela pop-up (`Preview` Visualizer, `Fixture List`, `Fixture Editor`) dapat dipindahkan ke monitor kedua secara independen (*multi-screen workflow*).

### 4.2. Baseline Kompatibilitas 1366x768 (Layar Kecil & Lintas OS)
- Pastikan jendela utama muat secara proporsional tanpa ada tombol atau tab yang terpotong.
- Tab Mixer dapat di-scroll horizontal secara mulus (*smooth horizontal scroll*).
- Tab Address menampilkan 20 kolom kotak tanpa horizontal scrollbar yang mengganggu.

---

## 5. Rencana Pengujian Lapangan Hardware (Field Test GIA Deliksari)

1. **Jaringan Wi-Fi:** Sambungkan laptop ke SoftAP ESP32 SSID `ZZLUXORA_NODE` (IP Gateway `192.168.4.1`).
2. **Konektivitas Fisik:** Hubungkan output XLR 3-pin ESP32 MAX485 ke rantai *daisy-chain* 4 unit PAR LED RGBW.
3. **Verifikasi Output Panggung:**
   * Putar lagu Praise bertempo cepat (BPM > 120): Output lampu menghasilkan warna cerah enerjik (Kuning/Merah/Cyan) dan responsif terhadap ketukan beat.
   * Putar lagu Worship berirama syahdu (BPM < 80): Output lampu menghasilkan suasana hangat khidmat (Ungu/Biru/Amber Warm White) dengan transisi fade halus.
