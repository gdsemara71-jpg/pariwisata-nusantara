# 🌿 Website Dinas Pariwisata — Kabupaten Nusantara

Website resmi instansi pemerintah bidang pariwisata dengan desain modern minimalis.
Dibangun dengan **Python Flask + SQLite** dan template **Jinja2**.

---

## 📁 Struktur Proyek

```
pariwisata/
├── app.py                        ← Backend Flask utama
├── requirements.txt              ← Dependensi Python
├── README.md
│
├── static/
│   ├── css/
│   │   ├── style.css             ← CSS halaman publik
│   │   └── admin.css             ← CSS panel admin
│   ├── js/
│   │   ├── app.js                ← JS halaman publik
│   │   └── admin.js              ← JS panel admin
│   └── img/
│       └── uploads/              ← Upload gambar (opsional)
│
├── templates/
│   ├── base.html                 ← Base template publik
│   ├── index.html                ← Halaman utama (hero + semua section)
│   ├── destinasi.html            ← Daftar destinasi
│   ├── destinasi_detail.html     ← Detail destinasi
│   ├── event.html                ← Daftar event
│   ├── event_detail.html         ← Detail event
│   ├── berita.html               ← Daftar berita
│   ├── berita_detail.html        ← Detail berita
│   ├── galeri.html               ← Galeri foto
│   └── pengumuman.html           ← Pengumuman
│
│   └── admin/
│       ├── base_admin.html       ← Base template admin
│       ├── login.html            ← Halaman login
│       ├── dashboard.html        ← Dashboard admin
│       ├── destinasi.html        ← CRUD destinasi
│       ├── destinasi_form.html
│       ├── event.html            ← CRUD event
│       ├── event_form.html
│       ├── berita.html           ← CRUD berita
│       ├── berita_form.html
│       ├── galeri.html           ← CRUD galeri
│       ├── galeri_form.html
│       ├── pengumuman.html       ← CRUD pengumuman
│       ├── pengumuman_form.html
│       ├── slider.html           ← CRUD hero slider
│       └── slider_form.html
│
└── instance/
    └── pariwisata.db             ← Database SQLite (auto-dibuat)
```

---

## ⚙️ Cara Install & Jalankan

### 1. Persiapan Environment

```bash
# Masuk ke folder project
cd pariwisata

# Buat virtual environment (dianjurkan)
python -m venv venv

# Aktifkan virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Jalankan Aplikasi

```bash
python app.py
```

Aplikasi akan berjalan di: **http://localhost:5000**

> Database SQLite akan otomatis dibuat dan diisi data sample saat pertama kali dijalankan.

---

## 🔐 Login Admin

| URL | Aksi |
|-----|------|
| `http://localhost:5000/admin` | Panel admin |
| `http://localhost:5000/admin/login` | Halaman login |

**Kredensial default:**
- Username: `admin`
- Password: `admin123`

> ⚠️ Ganti password di production! Edit fungsi `seed_database()` di `app.py`.

---

## 🌐 Halaman Publik

| URL | Halaman |
|-----|---------|
| `/` | Beranda (hero slider, destinasi, event, galeri, berita, pengumuman) |
| `/destinasi` | Daftar destinasi wisata (dengan filter & search) |
| `/destinasi/<id>` | Detail destinasi |
| `/event` | Daftar event & festival |
| `/event/<id>` | Detail event |
| `/berita` | Daftar berita & artikel |
| `/berita/<id>` | Detail berita |
| `/galeri` | Galeri foto |
| `/pengumuman` | Pengumuman resmi |

---

## 🛠️ Fitur

### Halaman Publik
- ✅ Hero slider otomatis dengan dot navigasi + swipe mobile
- ✅ Section destinasi, event, galeri, berita, pengumuman
- ✅ Halaman detail untuk destinasi, event, dan berita
- ✅ Filter dan search destinasi
- ✅ Lightbox untuk galeri foto
- ✅ Announcement ticker berjalan
- ✅ Responsive mobile (hamburger menu)
- ✅ Scroll to top button
- ✅ Fade-in animation on scroll

### Panel Admin (CMS)
- ✅ Login dengan session + password hashing (Werkzeug)
- ✅ Dashboard dengan statistik konten
- ✅ CRUD lengkap: Destinasi, Event, Berita, Galeri, Pengumuman, Hero Slider
- ✅ Preview gambar real-time saat input URL
- ✅ Flash messages (sukses/error)
- ✅ Auto-dismiss flash messages
- ✅ Table search filter
- ✅ Konfirmasi sebelum hapus

---

## 🗄️ Database

Menggunakan **SQLite** via **Flask-SQLAlchemy**.

### Model Data:
- `Admin` — akun administrator
- `Destinasi` — destinasi wisata
- `Event` — event & festival
- `Berita` — berita & artikel
- `Galeri` — foto & video
- `Pengumuman` — pengumuman resmi
- `HeroSlider` — slide hero banner

---

## 🚀 Deploy ke Production

### Menggunakan Gunicorn (Linux/Mac):

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Menggunakan Nginx (reverse proxy):

```nginx
server {
    listen 80;
    server_name pariwisatanusantara.go.id;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/pariwisata/static;
    }
}
```

### Ganti Secret Key untuk Production:

Edit di `app.py`:
```python
app.config['SECRET_KEY'] = 'ganti-dengan-string-acak-yang-panjang'
```

---

## 📦 Dependencies

```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Werkzeug==3.0.3
SQLAlchemy==2.0.31
```

---

© 2025 Dinas Pariwisata Kabupaten Nusantara
