# ECOSYSTEM.md | ZZLUXORA (skripsi)

Kontrak lintas repo untuk ekosistem skripsi: konsol panggung ZZLUXORA, modul hardware Art-Net, katalog profil fixture, portal unduhan, dan naskah skripsi.

Dokumen ini terpusat di `zzluxora` karena konsol adalah simpul yang mengonsumsi tiga repo lain sekaligus. Setiap angka dan hash diambil dari berkas aktual pada 2 Desember 2026.

---

## 1. Peta ekosistem

| # | Repo | Peran | Lokal | Remote |
|:--|:---|:---|:---|:---|
| 1 | zzluxora | Konsol panggung (Python + Qt6) | `D:\ANDREAS\PERSONAL\zzluxora` | [github](https://github.com/zzdevxx/zzluxora) |
| 2 | esp32-artnet-dmx | Modul hardware Art-Net ke DMX512 | `D:\ANDREAS\PERSONAL\esp32-artnet-dmx` | [github](https://github.com/zzdevxx/esp32-artnet-dmx) |
| 3 | zz-fixture | Katalog profil lampu `.qxf` (QLC+) | `D:\ANDREAS\PERSONAL\zz-fixture` | [github](https://github.com/zzdevxx/zz-fixture) |
| 4 | zzluxora-download | Portal unduhan dan simulator browser | `D:\ANDREAS\PERSONAL\zzluxora-download` | [github](https://github.com/zzdevxx/zzluxora-download) |
| 5 | zzluxora-thesis | Naskah skripsi, bab, perangkat analisis | `D:\ANDREAS\PERSONAL\zzluxora-thesis` | [github](https://github.com/zzdevxx/zzluxora-thesis) |

Portal live: [https://zzdree.my.id/zzluxora/](https://zzdree.my.id/zzluxora/)

---

## 2. Arah ketergantungan

```text
zz-fixture (*.qxf)  --mirror-->  zzluxora/fixtures/*.zfx
esp32-artnet-dmx/firmware/*  --mirror-->  zzluxora-thesis/artnet_projects/*
zzluxora (konsol)   --rilis-->  zzluxora-download/release_manifest.json
zzluxora-thesis     --mengukur-->  zzluxora (hasil uji dan angka bab 4)
zz-fixture          --dipakai-->  zzluxora (patch dan visualizer)
esp32-artnet-dmx    --diterima-->  zzluxora (output Art-Net UDP 6454)
```

Aturan arah: sumber mendahului salinan. `.zfx` diturunkan dari `.qxf`. Salinan firmware di repo skripsi mengikuti repo hardware. Manifest di portal mengikuti repo konsol. Naskah skripsi mengutip hasil terukur, bukan sebaliknya.

---

## 3. Hubungan yang sudah terverifikasi

### 3.1 Firmware: esp32-artnet-dmx ke zzluxora-thesis

Tujuh berkas di `esp32-artnet-dmx/firmware/` dan `zzluxora-thesis/artnet_projects/` identik byte per byte.

| Berkas | Ukuran | SHA-256 |
|:---|---:|:---|
| `artnet_dmx_final.ino` | 38.809 | `817C30A3EF651D6D19D6709F188F0A64BFB90EA025F8427E5D5385E1E4D802AB` |
| `artnet_dmx_prompt.txt` | 9.461 | `E76B96C4CE77BE903925BAE565AD7FB72CBB3EE05381233FE1C52A84CF0A4E21` |
| `artnet_dmx_v1.txt` | 2.920 | `CDE444A000B1B81C743A3B1B7BFD7CF95B76C6CA6824B34D0482787FE4CE0E32` |
| `artnet_dmx_v2.txt` | 20.029 | `53287525DA328AEC1D5DF51B6FE9BC20BBDED659E9F8A5194FD660DE1DF38CF8` |
| `artnet_dmx_v3.txt` | 23.687 | `F2D1D73D32C683616268AB7F3AD89BAADB6A53E5DCED7BA0EFE97A7CE1873EA8` |
| `artnet_dmx_v4.txt` | 23.397 | `9E6040713317D60574586A8B7A21435B02A06B623D5C09F43991309447EE31AB` |
| `artnet_dmx_v5.txt` | 38.809 | `817C30A3EF651D6D19D6709F188F0A64BFB90EA025F8427E5D5385E1E4D802AB` |

Catatan: `artnet_dmx_final.ino` dan `artnet_dmx_v5.txt` identik. Itu memang diharapkan: `v5` adalah nama rilis, `final` adalah nama berkas kerja. Jangan "memperbaiki" keduanya agar berbeda.

### 3.2 Perkakas verifikasi yang dipakai bersama

| Berkas | zzluxora | zzluxora-thesis | Hash |
|:---|:---|:---|:---|
| `verify_blackbox_fb.py` | `tools/` | `tools/` | identik (`D59062B43890...`) |

Perkakas ini harus tetap identik. Jika salah satu diubah, ubah keduanya dalam satu perubahan.

### 3.3 Fixture: zz-fixture ke zzluxora

Lima nama dasar cocok persis.

| Nama dasar | zz-fixture | zzluxora |
|:---|:---|:---|
| `zzdree-36X` | `.qxf` | `.zfx` |
| `Alien-AL36` | `.qxf` | `.zfx` |
| `Illumsolid-YSP01` | `.qxf` | `.zfx` |
| `Kumastb-STL47` | `.qxf` | `.zfx` |
| `Wisdom-54X3` | `.qxf` | `.zfx` |

Format berbeda disengaja. `.qxf` adalah XML `FixtureDefinition` QLC+ 4.14.4. `.zfx` adalah JSON profil ZZLUXORA. Urutan label kanal harus sama, dan itu yang diperiksa `verify_ecosystem.py`.

### 3.4 Konsol ke portal

`release_manifest.json` di `zzluxora/` dan `zzluxora-download/` identik.

| Field | Nilai |
|:---|:---|
| Aplikasi | `ZZLUXORA` |
| Tag | `v10.1` |
| Versi | `10.1.0` |
| Tanggal rilis | `2026-11-25T23:01:01Z` |
| Installer | `ZZLUXORA-Setup-10.1.0.exe` |
| Ukuran | 80.544.241 byte (76,8 MB) |
| SHA-256 | `03fdef2953395d1713a3b0c45b6d186b91342693981565dce67ad474611f3508` |

Manifest itu sendiri sudah memuat blok `ecosystem`, jadi tautan ke kelima repo juga hidup di mesin, bukan hanya di dokumen.

---

## 4. Kontrak angka

| Angka | Sumber kebenaran |
|:---|:---|
| Versi konsol | `zzluxora/core/version.py` (`v10.1` / `10.1.0`) |
| Ukuran dan hash installer | `zzluxora/release_manifest.json` |
| Versi firmware | Header `firmware/artnet_dmx_final.ino` (`v5.2.0`) |
| Jumlah test konsol | keluaran `tools/run_tests_guarded.py` |
| Jumlah profil fixture | hitungan berkas `.qxf` di `zz-fixture` |

---

## 5. Menjalankan verifikasi ekosistem

Pemeriksaan yang dirancang untuk repo ini ada di `zzluxora/tools/verify_ecosystem.py`. Skrip itu memeriksa empat hal: paritas firmware, paritas fixture, paritas `verify_blackbox_fb.py`, dan paritas manifest.

Prasyarat: virtual environment dengan numpy.

```powershell
cd D:\ANDREAS\PERSONAL\zzluxora
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools\verify_ecosystem.py
```

Status 2 Desember 2026: `.venv` tidak ada di mesin ini, sehingga skrip gagal pada `import numpy`. Pemeriksaan paritas pada bagian 3 dilakukan langsung dengan `Get-FileHash` dan hasilnya semua cocok. Bangun ulang `.venv` sebelum memakai skrip itu sebagai gerbang rilis.

---

## 6. Batasan yang harus ditulis apa adanya

1. Portal tidak menyebut tautan repo skripsi karena repo itu privat. Jangan menambahkan tautan ke repo privat di halaman publik.
2. Remote yang tercatat di git lokal bernama `origin`, `codeberg`, `github`. Origin GitLab yang disebut di dokumentasi lama berasal dari mesin Linux; verifikasi URL lewat `git remote -v` sebelum mengandalkannya.
3. Pengujian node fisik Art-Net belum dilakukan. Naskah dan portal harus tetap menyebutnya.

---

## 7. Bagian lain ekosistem

| Ekosistem | Repo | Dokumen |
|:---|:---|:---|
| Banklycs | banklycs, banklycs-download | [../banklycs/ECOSYSTEM.md](../banklycs/ECOSYSTEM.md) |
| Kinglight | kinglight, kinglight-download | [../kinglight/ECOSYSTEM.md](../kinglight/ECOSYSTEM.md) |
| ZZLUXORA (skripsi) | esp32-artnet-dmx, zz-fixture, zzluxora, zzluxora-download, zzluxora-thesis | dokumen ini |
