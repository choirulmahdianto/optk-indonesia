# Basis Data OPTK Indonesia

Basis data terbuka dan bisa dicari untuk **Organisme Pengganggu Tumbuhan Karantina (OPTK)** kategori A1 dan A2 yang ditetapkan Pemerintah Indonesia. Dikelola oleh **Informasi Serangga** (www.informasiserangga.com).

- **Halaman pencarian:** https://www.informasiserangga.com/p/basis-data-optk.html
- **Sumber resmi:** Keputusan Kepala Badan Karantina Indonesia Nomor 571 Tahun 2025 tentang Penetapan Jenis OPTK, Media Pembawa OPTK, dan Media Pembawa OPTK yang Dilarang (ditetapkan dan berlaku 6 Maret 2025). Keputusan ini melaksanakan Pasal 2 ayat (4) Peraturan Badan Karantina Indonesia Nomor 2 Tahun 2025.
- **Isi:** 854 OPTK, yaitu 725 kategori A1 dan 129 kategori A2. Semuanya diambil dari bagian A dan B Lampiran.

> **Penting:** data ini diekstrak otomatis dari PDF resmi untuk memudahkan pencarian. Rujukan hukum yang berlaku tetap **dokumen asli**. Setiap entri mencantumkan nomor halaman Lampiran (`hal`) agar mudah dicocokkan.

## Struktur data

Tersedia lima berkas di `data/`:

| Berkas | Isi |
|---|---|
| `optk-1.json` | A1 serangga |
| `optk-2.json` | A1 tungau, keong, siput, nematoda, gulma parasitik, gulma non parasitik |
| `optk-3.json` | A1 cendawan |
| `optk-4.json` | A1 bakteri, mollicute, viroid, virus |
| `optk-5.json` | semua A2 |

Ringkasan jumlah per golongan ada di `data/meta.json`.

Field setiap entri:

| Field | Arti |
|---|---|
| `id` | nomor urut dalam basis data ini |
| `k` | kategori (`A1` / `A2`) |
| `g` | golongan (SERANGGA, TUNGAU, KEONG, SIPUT, NEMATODA, GULMA PARASITIK, GULMA NON PARASITIK, CENDAWAN, BAKTERI, MOLLICUTE, VIROID, VIRUS) |
| `n` | nomor urut dalam tabel Lampiran |
| `nm` | nama ilmiah (bagian pertama kolom nama) |
| `tx` | ordo: famili, bila tercantum |
| `um` | nama umum, bila tercantum |
| `raw` | isi lengkap kolom nama ilmiah/sinonim/klasifikasi/nama umum |
| `in` | inang (*host*) |
| `md` | media pembawa (*pathway*) |
| `sb` | daerah sebar (*geographical distribution*) |
| `id_sb` | daerah sebar di Indonesia (khusus A2) |
| `hal` | halaman PDF Lampiran tempat entri dimulai |

## Cara pembuatan

- `extract.py` membaca tabel setiap halaman PDF dengan pdfplumber.
- Kolom dipetakan berdasarkan posisi judul kolom, dan golongan serta kategori dilacak dari judul bagian.
- Penomoran setiap golongan diperiksa agar lengkap tanpa celah. Hasilnya 854 entri tanpa nomor yang hilang atau ganda.
- Satu entri (A1 cendawan no. 11, *Botryosphaeria dothidea*) disusun ulang secara manual karena tata letak halaman 463–464 tidak terbaca otomatis.

## Pembaruan

Bila Barantin menerbitkan perubahan, jalankan ulang `extract.py` pada PDF baru, lalu bandingkan jumlah per golongan dengan `meta.json`.

## Lisensi

Isi peraturan perundang-undangan dan keputusan pejabat negara tidak dilindungi hak cipta (UU No. 28 Tahun 2014, Pasal 42). Struktur basis data dan kode © 2026 Choirul Mahdianto, Informasi Serangga. Boleh dipakai ulang dengan menyebut sumber.
