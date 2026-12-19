# Sisa Waktu

Wallpaper Windows untuk **2 monitor** yang menghitung mundur ke satu tanggal tujuan, sebagai pengingat bahwa waktumu terbatas.

Proyek oleh **ig: [fairuszb_](https://www.instagram.com/fairuszb_/)**

![Contoh wallpaper Sisa Waktu](contoh.png)

## Isi wallpaper

- **Layar kiri:** kartu jam flip **BULAN · HARI · JAM** yang menunjukkan sisa waktu.
- **Layar kanan:** kalender titik (1 titik = 1 hari) dan tulisan *"Ingat, waktu kamu tersisa."*
- **Kata motivasi** yang berganti **setiap 45 menit**. Ada 212 kata bawaan di `kutipan.txt`.
- Hitam-putih. Tidak ada elemen yang terpotong di sambungan dua monitor, dan area ikon desktop serta taskbar dibiarkan kosong.

## Cara kerja kata motivasi

- Urutan kata acak tapi **tetap**, karena ditentukan oleh isi kata, bukan oleh nomor baris. Setiap putaran urutannya sama.
- Posisi kata terakhir disimpan di `status.json`, yang dibuat otomatis. Setiap pembaruan maju satu kata.
- Saat PC mati atau sleep, tidak ada kata yang terlewat. Begitu PC menyala, kata berikutnya yang tampil.
- Saat login, kalau belum 45 menit sejak kata terakhir tayang, yang tampil tetap kata yang sama.
- Setelah semua kata tayang, urutan kembali ke kata pertama.
- Kamu bisa menambah atau menghapus kata di `kutipan.txt` kapan saja tanpa menimbulkan error.

## Kebutuhan

- Windows 10/11 dengan 2 monitor 1920×1080 berdampingan
- [uv](https://docs.astral.sh/uv/) (`winget install astral-sh.uv`). Python 3.12 dan Pillow diunduh otomatis oleh uv.
- Font Bahnschrift, yang sudah ada di Windows 10/11

## Cara pakai

1. Unduh atau clone repo ini ke folder mana saja.
2. Atur tanggal di bagian atas `buat_wallpaper.py`:
   ```python
   TARGET = datetime(2027, 7, 7, 0, 0)    # tanggal tujuan
   START  = datetime(2026, 12, 19, 0, 0)  # tanggal mulai
   ```
3. (Opsional) Ganti isi `kutipan.txt` dengan kata-katamu sendiri, satu kata per baris.
4. Coba tanpa memasang wallpaper:
   ```
   uv run --python 3.12 --with pillow buat_wallpaper.py --preview
   ```
   Hasilnya disimpan di `wallpaper.png`.
5. Pasang jadwal otomatis (saat login dan setiap 45 menit):
   ```
   powershell -ExecutionPolicy Bypass -File .\pasang-jadwal.ps1
   ```
   Untuk menghapus jadwal, jalankan perintah yang sama dengan tambahan `-Hapus`.

## Opsi untuk uji coba

| Opsi | Fungsi |
|---|---|
| `--preview` | membuat gambar saja: kata tidak maju dan wallpaper tidak dipasang |
| `--waktu 2027-03-03T14:00` | berpura-pura waktunya sekarang |
| `--status uji.json` | memakai file status lain |
| `--kutipan daftar.txt` | memakai daftar kata lain |
| `--tanpa-gambar` | hanya menjalankan logika kata |
| `--keluaran file.png` | menyimpan gambar ke file lain |

## Catatan

- Kalender titik dirancang untuk rentang sampai ±200 hari.
- Kalau ukuran atau susunan monitormu berbeda, ubah `W, H` dan posisi elemen di `buat()`.

## Terima kasih

Proyek ini berjalan berkat alat-alat berikut:

- [uv](https://docs.astral.sh/uv/) untuk menjalankan Python tanpa repot instalasi
- [Pillow](https://python-pillow.org/) untuk menggambar wallpaper
- Font Bahnschrift bawaan Windows

Sisa Waktu adalah proyek pribadi dan tidak berafiliasi dengan pembuat alat-alat di atas.

## Lisensi

Skrip ini memakai [lisensi MIT](LICENSE). Kata-kata di `kutipan.txt` adalah ringkasan konten motivasi milik pembuatnya masing-masing. Pakai untuk keperluan pribadi.
