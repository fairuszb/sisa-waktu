"""Wallpaper hitung mundur ke 7 Juli 2027 untuk 2 monitor (3840x1080, mode Span).
Gaya hitam-putih: kartu jam flip BULAN / HARI / JAM + tipografi tegas.

Kata motivasi maju 1 kata tiap 45 menit; posisi disimpan di status.json (lihat kutipan_berikutnya).

Pakai:  uv run --python 3.12 --with pillow buat_wallpaper.py            -> buat + pasang (+ maju kata bila >=45 mnt)
        ... buat_wallpaper.py --preview                                  -> buat saja, kata tidak maju
        ... buat_wallpaper.py --preview --waktu 2027-06-15T14:00         -> uji tanggal lain
        ... --tanpa-gambar --status uji.json --waktu ...                 -> uji logika kata saja
"""
import calendar
import ctypes
import sys
import winreg
from datetime import date, datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ===== ATUR DI SINI =====
TARGET = datetime(2027, 7, 7, 0, 0)    # tanggal tujuan hitung mundur
START = datetime(2026, 12, 19, 0, 0)   # tanggal mulai (titik pertama kalender titik)
# kalender titik dirancang untuk rentang sampai ±200 hari (20 kolom x 10 baris)
W, H = 3840, 1080                      # 2 monitor 1920x1080 berdampingan (mode Span)
HERE = Path(__file__).resolve().parent
OUT = HERE / "wallpaper.png"
BULAN = ["JAN", "FEB", "MAR", "APR", "MEI", "JUN", "JUL", "AGU", "SEP", "OKT", "NOV", "DES"]


def bahn(size, style="Bold Condensed"):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", size)
    f.set_variation_by_name(style)
    return f


def tambah_bulan(t, m):
    y, mo = t.year + (t.month - 1 + m) // 12, (t.month - 1 + m) % 12 + 1
    return t.replace(year=y, month=mo, day=min(t.day, calendar.monthrange(y, mo)[1]))


def sisa(now):
    if now >= TARGET:
        return 0, 0, 0
    m = (TARGET.year - now.year) * 12 + TARGET.month - now.month
    while m > 0 and tambah_bulan(now, m) > TARGET:
        m -= 1
    r = TARGET - tambah_bulan(now, m)
    return m, r.days, r.seconds // 3600


JEDA_MENIT = 45      # kata berganti tiap 45 menit
TOLERANSI_MENIT = 1  # jadwal bisa meleset beberapa detik; 44 menit lebih dianggap sudah waktunya


def baca_kutipan(path):
    try:
        raw = Path(path).read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return []
    out, seen = [], set()
    for l in raw:
        l = l.strip()
        if l and not l.startswith("#") and l not in seen:
            seen.add(l)
            out.append(l)
    return out


def urutan_tetap(lines):
    """Urutan acak yang tetap: ditentukan oleh isi kata (hash), bukan posisi baris.
    Menambah/menghapus kata tidak mengacak ulang kata lainnya."""
    import hashlib
    return sorted(lines, key=lambda s: hashlib.sha1(s.encode("utf-8")).hexdigest())


def baca_status(path):
    import json
    try:
        st = json.loads(Path(path).read_text(encoding="utf-8"))
        return st if isinstance(st, dict) else {}
    except (OSError, ValueError):
        return {}  # belum ada / rusak -> mulai baru, jangan error


def simpan_status(path, st):
    import json, os
    path = Path(path)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)  # tulis atomik: status tidak pernah setengah jadi


def kutipan_berikutnya(waktu, kutipan_path, status_path, maju=True):
    """Kembalikan (kata, status, berganti?). Maju satu kata hanya jika sudah >= 45 menit
    sejak kata terakhir tayang. PC mati/sleep tidak membuat kata terlewat: selalu maju 1."""
    order = urutan_tetap(baca_kutipan(kutipan_path))
    if not order:
        return "", {}, False
    st = baca_status(status_path)
    ada = set(order)
    sudah = [q for q in st.get("sudah_tayang", []) if q in ada]  # kata yang dihapus dibuang
    terakhir = st.get("terakhir")
    try:
        t_akhir = datetime.fromisoformat(st["waktu_tayang"])
    except (KeyError, TypeError, ValueError):
        t_akhir = None

    if terakhir in ada and t_akhir is not None:
        selisih = (waktu - t_akhir).total_seconds() / 60
        if not maju or 0 <= selisih < JEDA_MENIT - TOLERANSI_MENIT:
            return terakhir, st, False  # belum 45 menit -> tampilkan kata yang sama
    if not maju:
        return order[0], st, False      # pratinjau tanpa status: jangan simpan apa pun

    sisa = [q for q in order if q not in set(sudah)]
    putaran = int(st.get("putaran", 1) or 1)
    if not sisa:                        # semua sudah tayang -> kembali ke urutan pertama
        sudah, sisa, putaran = [], order, putaran + 1
    kata = sisa[0]
    sudah.append(kata)
    st = {
        "terakhir": kata,
        "posisi": order.index(kata) + 1,
        "total": len(order),
        "sudah_tayang_putaran_ini": len(sudah),
        "putaran": putaran,
        "waktu_tayang": waktu.isoformat(timespec="seconds"),
        "sudah_tayang": sudah,
    }
    simpan_status(status_path, st)
    return kata, st, True


def wrap(dr, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def kartu(img, box, teks, label, font_angka, font_label, belakang=False):
    """Satu kartu jam flip."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    r = int(min(w, h) * 0.05)
    # bayangan
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 18, x1, y1 + 30), r, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    img.paste(Image.new("RGB", img.size, (0, 0, 0)), (0, 0), sh)
    dr = ImageDraw.Draw(img)
    if belakang:  # kartu di belakang yang mengintip di atas (seperti referensi)
        dr.rounded_rectangle((x0 + 12, y0 - 26, x1 - 12, y0 + 60), r, fill=(30, 30, 31))
    # badan kartu: atas sedikit lebih terang dari bawah
    card = Image.new("RGB", (w, h))
    cd = ImageDraw.Draw(card)
    for yy in range(h):
        v = 40 - int(10 * yy / h) if yy < h // 2 else 31 - int(6 * (yy - h / 2) / h)
        cd.line((0, yy, w, yy), fill=(v, v, v + 1))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    # angka bergradasi abu terang -> abu
    tl = Image.new("L", (w, h), 0)
    td = ImageDraw.Draw(tl)
    bb = td.textbbox((0, 0), teks, font=font_angka, anchor="ls")
    tw, th = bb[2] - bb[0], -bb[1]
    td.text(((w - tw) / 2 - bb[0], (h + th) / 2), teks, font=font_angka, anchor="ls", fill=255)
    grad = Image.new("RGB", (w, h))
    gd = ImageDraw.Draw(grad)
    for yy in range(h):
        v = int(212 - 70 * (yy / h))
        gd.line((0, yy, w, yy), fill=(v, v, v))
    card.paste(grad, (0, 0), tl)
    # garis belahan tengah
    cd = ImageDraw.Draw(card)
    mid = h // 2
    cd.rectangle((0, mid - 3, w, mid + 2), fill=(8, 8, 8))
    cd.line((0, mid + 3, w, mid + 3), fill=(52, 52, 53))
    # label di pojok kiri bawah (seperti "PM")
    cd.text((int(w * 0.07), h - int(h * 0.07)), label, font=font_label, anchor="ls", fill=(170, 170, 170))
    img.paste(card, (x0, y0), mask)


def buat(now, kata):
    m, d, j = sisa(now)
    total = (TARGET - START).total_seconds()
    done = max(0.0, min(1.0, 1 - (TARGET - now).total_seconds() / total))
    hari_total = max(0, (TARGET.date() - now.date()).days)

    # latar hitam dengan sedikit cahaya lembut (ala referensi c3/c4)
    img = Image.new("RGB", (W, H), (9, 9, 10))
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    # satu cahaya per layar, tidak ada yang melintasi sambungan monitor
    gd.ellipse((200, 100, 1850, 1000), fill=26)
    gd.ellipse((2000, 80, 3800, 1000), fill=16)
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    img.paste(Image.new("RGB", (W, H), (60, 60, 62)), (0, 0), glow)

    redup = (62, 62, 64)
    putih = (244, 244, 244)
    abu = (150, 150, 152)

    # ================= LAYAR KIRI (0..1920): jam flip BULAN | HARI | JAM
    # (x < 210 dibiarkan untuk ikon desktop, y > 1035 untuk taskbar)
    angka_besar = bahn(600)
    angka_kecil = bahn(300)
    lab_besar = bahn(66, "SemiBold Condensed")
    lab_kecil = bahn(48, "SemiBold Condensed")
    cy0, cy1 = 120, 850
    kartu(img, (230, cy0, 840, cy1), f"{m}", "BULAN", angka_besar, lab_besar)
    kartu(img, (870, cy0, 1480, cy1), f"{d:02d}", "HARI", angka_besar, lab_besar, belakang=True)
    kartu(img, (1510, 430, 1880, cy1), f"{j:02d}", "JAM", angka_kecil, lab_kecil)
    dr = ImageDraw.Draw(img)
    info = bahn(54, "SemiBold Condensed")
    dr.text((1055, 915), f"{hari_total} HARI LAGI  \u00b7  MENUJU 7 JULI 2027",
            font=info, anchor="ma", fill=abu)

    # ================= LAYAR KANAN (1920..3840)
    # -- kalender titik: 1 titik = 1 hari (berubah setiap hari)
    total_hari = (TARGET.date() - START.date()).days
    terpakai = max(0, min(total_hari, (now.date() - START.date()).days))
    cols, step, rad = 20, 40, 12
    gx0, gy0 = 2070, 150
    for i in range(total_hari):
        cx, cy = gx0 + (i % cols) * step + rad, gy0 + (i // cols) * 46 + rad
        if i < terpakai:      # hari yang sudah lewat: lingkaran redup
            dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(70, 70, 72), width=2)
        elif i == terpakai:   # hari ini: putih terang dengan cincin
            dr.ellipse((cx - rad - 6, cy - rad - 6, cx + rad + 6, cy + rad + 6), outline=putih, width=3)
            dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=putih)
        else:                 # hari yang tersisa
            dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(175, 175, 177))
    ly = gy0 + ((total_hari - 1) // cols + 1) * 46 + 14
    small = bahn(34, "SemiBold Condensed")
    dr.text((gx0, ly), f"1 TITIK = 1 HARI  \u00b7  {terpakai} LEWAT  \u00b7  {total_hari - terpakai} TERSISA",
            font=small, fill=abu)

    # -- judul rata kanan (ala referensi c5/c6)
    xr = W - 200
    besar = bahn(175)
    dr.text((xr, 110), "INGAT,", font=besar, anchor="ra", fill=redup)
    dr.text((xr, 280), "WAKTU KAMU", font=besar, anchor="ra", fill=putih)
    dr.text((xr, 450), "TERSISA.", font=besar, anchor="ra", fill=abu)

    # -- kata motivasi hari ini: lebar penuh layar kanan, besar & tebal
    q = f"\u201c{kata}\u201d" if kata else ""
    qx0 = 2070
    for size in (88, 80, 72, 64, 56):
        qf = bahn(size, "SemiBold Condensed")
        lines = wrap(dr, q, qf, xr - qx0)
        if len(lines) <= 2:
            break
    if len(lines) == 2:  # seimbangkan dua baris
        half = dr.textlength(q, font=qf) / 2
        for extra in range(40, 800, 20):
            bal = wrap(dr, q, qf, half + extra)
            if len(bal) == 2:
                lines = bal
                break
    lh = int(size * 1.15)
    y = 735
    if q:
        dr.line((xr - 120, y - 30, xr, y - 30), fill=putih, width=5)
    for ln in lines[:3]:
        dr.text((xr, y), ln, font=qf, anchor="ra", fill=putih)
        y += lh

    img.save(OUT)
    return m, d, j


def pasang():
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(k, "WallpaperStyle", 0, winreg.REG_SZ, "22")  # Span
    winreg.SetValueEx(k, "TileWallpaper", 0, winreg.REG_SZ, "0")
    winreg.CloseKey(k)
    ctypes.windll.user32.SystemParametersInfoW(20, 0, str(OUT), 3)


def arg(nama, bawaan=None):
    return sys.argv[sys.argv.index(nama) + 1] if nama in sys.argv else bawaan


if __name__ == "__main__":
    # Opsi:  --preview        buat gambar saja: kata tidak maju, wallpaper tidak dipasang
    #        --waktu ISO      pura-pura sekarang jam segini (untuk uji)
    #        --status PATH    file status lain (untuk uji);  --kutipan PATH  daftar kata lain
    #        --tanpa-gambar   hanya jalankan logika kata (uji cepat)
    #        --keluaran PATH  simpan gambar ke file lain
    if arg("--keluaran"):
        OUT = Path(arg("--keluaran")).resolve()
    waktu = datetime.fromisoformat(arg("--waktu")) if arg("--waktu") else datetime.now()
    preview = "--preview" in sys.argv
    kata, st, berganti = kutipan_berikutnya(
        waktu, arg("--kutipan", HERE / "kutipan.txt"), arg("--status", HERE / "status.json"),
        maju=not preview)
    print(f"{'GANTI' if berganti else 'TETAP'} | kata ke-{st.get('posisi', '?')}/{st.get('total', '?')}"
          f" | putaran {st.get('putaran', '?')} | tayang {st.get('waktu_tayang', '-')} | {kata}")
    if "--tanpa-gambar" not in sys.argv:
        r = buat(waktu.replace(minute=0, second=0, microsecond=0), kata)  # hitungan tetap per jam
        if not preview:
            pasang()
        print(OUT, r)
