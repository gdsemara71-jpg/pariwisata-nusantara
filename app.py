"""
Dinas Pariwisata - Kabupaten Nusantara
Flask Backend Application
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps
import os

# ─── APP CONFIG ────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'pariwisata-nusantara-secret-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join('/tmp', 'pariwisata.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/img/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

db = SQLAlchemy(app)

# ─── MODELS ────────────────────────────────────────────────────────────────────
class Admin(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    nama     = db.Column(db.String(120))
    created  = db.Column(db.DateTime, default=datetime.utcnow)


class Destinasi(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    nama      = db.Column(db.String(200), nullable=False)
    kategori  = db.Column(db.String(80))
    lokasi    = db.Column(db.String(200))
    harga     = db.Column(db.String(80))
    rating    = db.Column(db.Float, default=4.5)
    buka      = db.Column(db.String(100))
    telp      = db.Column(db.String(50))
    deskripsi = db.Column(db.Text)
    img_url   = db.Column(db.String(500))
    aktif     = db.Column(db.Boolean, default=True)
    created   = db.Column(db.DateTime, default=datetime.utcnow)
    updated   = db.Column(db.DateTime, onupdate=datetime.utcnow)


class Event(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    nama      = db.Column(db.String(200), nullable=False)
    kategori  = db.Column(db.String(80))
    tanggal   = db.Column(db.String(100))
    hari      = db.Column(db.String(10))
    bulan     = db.Column(db.String(10))
    lokasi    = db.Column(db.String(200))
    deskripsi = db.Column(db.Text)
    img_url   = db.Column(db.String(500))
    aktif     = db.Column(db.Boolean, default=True)
    created   = db.Column(db.DateTime, default=datetime.utcnow)


class Berita(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    judul     = db.Column(db.String(300), nullable=False)
    kategori  = db.Column(db.String(80))
    tanggal   = db.Column(db.String(100))
    isi       = db.Column(db.Text)
    img_url   = db.Column(db.String(500))
    penulis   = db.Column(db.String(120), default='Redaksi')
    aktif     = db.Column(db.Boolean, default=True)
    created   = db.Column(db.DateTime, default=datetime.utcnow)


class Galeri(db.Model):
    id      = db.Column(db.Integer, primary_key=True)
    judul   = db.Column(db.String(200), nullable=False)
    tipe    = db.Column(db.String(20), default='foto')   # foto | video
    img_url = db.Column(db.String(500))
    aktif   = db.Column(db.Boolean, default=True)
    created = db.Column(db.DateTime, default=datetime.utcnow)


class Pengumuman(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    judul     = db.Column(db.String(300), nullable=False)
    tipe      = db.Column(db.String(20), default='info')  # info | penting | baru
    deskripsi = db.Column(db.Text)
    tanggal   = db.Column(db.String(100))
    aktif     = db.Column(db.Boolean, default=True)
    created   = db.Column(db.DateTime, default=datetime.utcnow)


class HeroSlider(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    judul    = db.Column(db.String(200))
    subtitle = db.Column(db.String(300))
    desc     = db.Column(db.String(500))
    img_url  = db.Column(db.String(500))
    urutan   = db.Column(db.Integer, default=0)
    aktif    = db.Column(db.Boolean, default=True)


# ─── AUTH DECORATOR ─────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


# ─── PUBLIC ROUTES ──────────────────────────────────────────────────────────────
@app.route('/')
def index():
    destinasi  = Destinasi.query.filter_by(aktif=True).limit(6).all()
    events     = Event.query.filter_by(aktif=True).limit(4).all()
    berita     = Berita.query.filter_by(aktif=True).order_by(Berita.created.desc()).limit(4).all()
    galeri     = Galeri.query.filter_by(aktif=True).limit(6).all()
    pengumuman = Pengumuman.query.filter_by(aktif=True).limit(4).all()
    sliders    = HeroSlider.query.filter_by(aktif=True).order_by(HeroSlider.urutan).all()
    return render_template('index.html',
        destinasi=destinasi, events=events, berita=berita,
        galeri=galeri, pengumuman=pengumuman, sliders=sliders)


@app.route('/destinasi')
def destinasi():
    kat  = request.args.get('kategori', '')
    q    = request.args.get('q', '')
    qry  = Destinasi.query.filter_by(aktif=True)
    if kat:
        qry = qry.filter_by(kategori=kat)
    if q:
        qry = qry.filter(Destinasi.nama.contains(q) | Destinasi.lokasi.contains(q))
    items = qry.all()
    kategori_list = db.session.query(Destinasi.kategori).distinct().all()
    return render_template('destinasi.html', destinasi=items, kategori_list=kategori_list, kat=kat, q=q)


@app.route('/destinasi/<int:id>')
def destinasi_detail(id):
    item   = Destinasi.query.get_or_404(id)
    lainnya = Destinasi.query.filter(Destinasi.id != id, Destinasi.aktif == True).limit(3).all()
    return render_template('destinasi_detail.html', item=item, lainnya=lainnya)


@app.route('/event')
def event():
    items = Event.query.filter_by(aktif=True).all()
    return render_template('event.html', events=items)


@app.route('/event/<int:id>')
def event_detail(id):
    item = Event.query.get_or_404(id)
    lainnya = Event.query.filter(Event.id != id, Event.aktif == True).limit(3).all()
    return render_template('event_detail.html', item=item, lainnya=lainnya)


@app.route('/berita')
def berita():
    kat   = request.args.get('kategori', '')
    qry   = Berita.query.filter_by(aktif=True).order_by(Berita.created.desc())
    if kat:
        qry = qry.filter_by(kategori=kat)
    items = qry.all()
    return render_template('berita.html', berita=items, kat=kat)


@app.route('/berita/<int:id>')
def berita_detail(id):
    item    = Berita.query.get_or_404(id)
    lainnya = Berita.query.filter(Berita.id != id, Berita.aktif == True).limit(4).all()
    return render_template('berita_detail.html', item=item, lainnya=lainnya)


@app.route('/galeri')
def galeri():
    items = Galeri.query.filter_by(aktif=True).all()
    return render_template('galeri.html', galeri=items)


@app.route('/pengumuman')
def pengumuman():
    items = Pengumuman.query.filter_by(aktif=True).order_by(Pengumuman.created.desc()).all()
    return render_template('pengumuman.html', pengumuman=items)


# ─── API ENDPOINTS ──────────────────────────────────────────────────────────────
@app.route('/api/pengumuman')
def api_pengumuman():
    items = Pengumuman.query.filter_by(aktif=True).all()
    return jsonify([{'judul': p.judul} for p in items])


# ─── ADMIN ROUTES ───────────────────────────────────────────────────────────────
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        password = request.form.get('password','')
        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password, password):
            session['admin_id'] = admin.id
            session['admin_nama'] = admin.nama or admin.username
            return redirect(url_for('admin_dashboard'))
        flash('Username atau password salah!', 'error')
    return render_template('admin/login.html')


@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))


@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    stats = {
        'destinasi'  : Destinasi.query.count(),
        'event'      : Event.query.count(),
        'berita'     : Berita.query.count(),
        'pengumuman' : Pengumuman.query.count(),
        'galeri'     : Galeri.query.count(),
    }
    berita_terbaru = Berita.query.order_by(Berita.created.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats, berita_terbaru=berita_terbaru)


# ── Admin Destinasi ──
@app.route('/admin/destinasi')
@login_required
def admin_destinasi():
    items = Destinasi.query.order_by(Destinasi.created.desc()).all()
    return render_template('admin/destinasi.html', items=items)

@app.route('/admin/destinasi/tambah', methods=['GET','POST'])
@login_required
def admin_destinasi_tambah():
    if request.method == 'POST':
        item = Destinasi(
            nama=request.form['nama'], kategori=request.form['kategori'],
            lokasi=request.form['lokasi'], harga=request.form['harga'],
            rating=float(request.form.get('rating',4.5)), buka=request.form['buka'],
            telp=request.form.get('telp',''), deskripsi=request.form['deskripsi'],
            img_url=request.form['img_url']
        )
        db.session.add(item); db.session.commit()
        flash('Destinasi berhasil ditambahkan!', 'success')
        return redirect(url_for('admin_destinasi'))
    return render_template('admin/destinasi_form.html', item=None, title='Tambah Destinasi')

@app.route('/admin/destinasi/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_destinasi_edit(id):
    item = Destinasi.query.get_or_404(id)
    if request.method == 'POST':
        item.nama=request.form['nama']; item.kategori=request.form['kategori']
        item.lokasi=request.form['lokasi']; item.harga=request.form['harga']
        item.rating=float(request.form.get('rating',4.5)); item.buka=request.form['buka']
        item.telp=request.form.get('telp',''); item.deskripsi=request.form['deskripsi']
        item.img_url=request.form['img_url']
        db.session.commit()
        flash('Destinasi berhasil diperbarui!', 'success')
        return redirect(url_for('admin_destinasi'))
    return render_template('admin/destinasi_form.html', item=item, title='Edit Destinasi')

@app.route('/admin/destinasi/hapus/<int:id>')
@login_required
def admin_destinasi_hapus(id):
    item = Destinasi.query.get_or_404(id)
    db.session.delete(item); db.session.commit()
    flash('Destinasi dihapus.', 'info')
    return redirect(url_for('admin_destinasi'))


# ── Admin Event ──
@app.route('/admin/event')
@login_required
def admin_event():
    items = Event.query.order_by(Event.created.desc()).all()
    return render_template('admin/event.html', items=items)

@app.route('/admin/event/tambah', methods=['GET','POST'])
@login_required
def admin_event_tambah():
    if request.method == 'POST':
        item = Event(
            nama=request.form['nama'], kategori=request.form['kategori'],
            tanggal=request.form['tanggal'], hari=request.form['hari'],
            bulan=request.form['bulan'], lokasi=request.form['lokasi'],
            deskripsi=request.form['deskripsi'], img_url=request.form['img_url']
        )
        db.session.add(item); db.session.commit()
        flash('Event berhasil ditambahkan!', 'success')
        return redirect(url_for('admin_event'))
    return render_template('admin/event_form.html', item=None, title='Tambah Event')

@app.route('/admin/event/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_event_edit(id):
    item = Event.query.get_or_404(id)
    if request.method == 'POST':
        item.nama=request.form['nama']; item.kategori=request.form['kategori']
        item.tanggal=request.form['tanggal']; item.hari=request.form['hari']
        item.bulan=request.form['bulan']; item.lokasi=request.form['lokasi']
        item.deskripsi=request.form['deskripsi']; item.img_url=request.form['img_url']
        db.session.commit()
        flash('Event berhasil diperbarui!', 'success')
        return redirect(url_for('admin_event'))
    return render_template('admin/event_form.html', item=item, title='Edit Event')

@app.route('/admin/event/hapus/<int:id>')
@login_required
def admin_event_hapus(id):
    item = Event.query.get_or_404(id); db.session.delete(item); db.session.commit()
    flash('Event dihapus.', 'info'); return redirect(url_for('admin_event'))


# ── Admin Berita ──
@app.route('/admin/berita')
@login_required
def admin_berita():
    items = Berita.query.order_by(Berita.created.desc()).all()
    return render_template('admin/berita.html', items=items)

@app.route('/admin/berita/tambah', methods=['GET','POST'])
@login_required
def admin_berita_tambah():
    if request.method == 'POST':
        item = Berita(
            judul=request.form['judul'], kategori=request.form['kategori'],
            tanggal=request.form['tanggal'], isi=request.form['isi'],
            img_url=request.form['img_url'], penulis=request.form.get('penulis','Redaksi')
        )
        db.session.add(item); db.session.commit()
        flash('Berita berhasil ditambahkan!', 'success')
        return redirect(url_for('admin_berita'))
    return render_template('admin/berita_form.html', item=None, title='Tambah Berita')

@app.route('/admin/berita/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_berita_edit(id):
    item = Berita.query.get_or_404(id)
    if request.method == 'POST':
        item.judul=request.form['judul']; item.kategori=request.form['kategori']
        item.tanggal=request.form['tanggal']; item.isi=request.form['isi']
        item.img_url=request.form['img_url']; item.penulis=request.form.get('penulis','Redaksi')
        db.session.commit()
        flash('Berita berhasil diperbarui!', 'success')
        return redirect(url_for('admin_berita'))
    return render_template('admin/berita_form.html', item=item, title='Edit Berita')

@app.route('/admin/berita/hapus/<int:id>')
@login_required
def admin_berita_hapus(id):
    item = Berita.query.get_or_404(id); db.session.delete(item); db.session.commit()
    flash('Berita dihapus.', 'info'); return redirect(url_for('admin_berita'))


# ── Admin Galeri ──
@app.route('/admin/galeri')
@login_required
def admin_galeri():
    items = Galeri.query.order_by(Galeri.created.desc()).all()
    return render_template('admin/galeri.html', items=items)

@app.route('/admin/galeri/tambah', methods=['GET','POST'])
@login_required
def admin_galeri_tambah():
    if request.method == 'POST':
        item = Galeri(judul=request.form['judul'], tipe=request.form.get('tipe','foto'), img_url=request.form['img_url'])
        db.session.add(item); db.session.commit()
        flash('Galeri berhasil ditambahkan!', 'success')
        return redirect(url_for('admin_galeri'))
    return render_template('admin/galeri_form.html', item=None, title='Tambah Galeri')

@app.route('/admin/galeri/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_galeri_edit(id):
    item = Galeri.query.get_or_404(id)
    if request.method == 'POST':
        item.judul=request.form['judul']; item.tipe=request.form.get('tipe','foto'); item.img_url=request.form['img_url']
        db.session.commit(); flash('Galeri diperbarui!', 'success')
        return redirect(url_for('admin_galeri'))
    return render_template('admin/galeri_form.html', item=item, title='Edit Galeri')

@app.route('/admin/galeri/hapus/<int:id>')
@login_required
def admin_galeri_hapus(id):
    item = Galeri.query.get_or_404(id); db.session.delete(item); db.session.commit()
    flash('Item galeri dihapus.', 'info'); return redirect(url_for('admin_galeri'))


# ── Admin Pengumuman ──
@app.route('/admin/pengumuman')
@login_required
def admin_pengumuman():
    items = Pengumuman.query.order_by(Pengumuman.created.desc()).all()
    return render_template('admin/pengumuman.html', items=items)

@app.route('/admin/pengumuman/tambah', methods=['GET','POST'])
@login_required
def admin_pengumuman_tambah():
    if request.method == 'POST':
        item = Pengumuman(
            judul=request.form['judul'], tipe=request.form['tipe'],
            deskripsi=request.form['deskripsi'], tanggal=request.form['tanggal']
        )
        db.session.add(item); db.session.commit()
        flash('Pengumuman ditambahkan!', 'success')
        return redirect(url_for('admin_pengumuman'))
    return render_template('admin/pengumuman_form.html', item=None, title='Tambah Pengumuman')

@app.route('/admin/pengumuman/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_pengumuman_edit(id):
    item = Pengumuman.query.get_or_404(id)
    if request.method == 'POST':
        item.judul=request.form['judul']; item.tipe=request.form['tipe']
        item.deskripsi=request.form['deskripsi']; item.tanggal=request.form['tanggal']
        db.session.commit(); flash('Pengumuman diperbarui!', 'success')
        return redirect(url_for('admin_pengumuman'))
    return render_template('admin/pengumuman_form.html', item=item, title='Edit Pengumuman')

@app.route('/admin/pengumuman/hapus/<int:id>')
@login_required
def admin_pengumuman_hapus(id):
    item = Pengumuman.query.get_or_404(id); db.session.delete(item); db.session.commit()
    flash('Pengumuman dihapus.', 'info'); return redirect(url_for('admin_pengumuman'))


# ── Admin Slider ──
@app.route('/admin/slider')
@login_required
def admin_slider():
    items = HeroSlider.query.order_by(HeroSlider.urutan).all()
    return render_template('admin/slider.html', items=items)

@app.route('/admin/slider/tambah', methods=['GET','POST'])
@login_required
def admin_slider_tambah():
    if request.method == 'POST':
        item = HeroSlider(
            judul=request.form['judul'], subtitle=request.form['subtitle'],
            desc=request.form['desc'], img_url=request.form['img_url'],
            urutan=int(request.form.get('urutan',0))
        )
        db.session.add(item); db.session.commit()
        flash('Slide ditambahkan!', 'success'); return redirect(url_for('admin_slider'))
    return render_template('admin/slider_form.html', item=None, title='Tambah Slide')

@app.route('/admin/slider/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_slider_edit(id):
    item = HeroSlider.query.get_or_404(id)
    if request.method == 'POST':
        item.judul=request.form['judul']; item.subtitle=request.form['subtitle']
        item.desc=request.form['desc']; item.img_url=request.form['img_url']
        item.urutan=int(request.form.get('urutan',0))
        db.session.commit(); flash('Slide diperbarui!', 'success')
        return redirect(url_for('admin_slider'))
    return render_template('admin/slider_form.html', item=item, title='Edit Slide')

@app.route('/admin/slider/hapus/<int:id>')
@login_required
def admin_slider_hapus(id):
    item = HeroSlider.query.get_or_404(id); db.session.delete(item); db.session.commit()
    flash('Slide dihapus.', 'info'); return redirect(url_for('admin_slider'))


# ─── SEED DATA ──────────────────────────────────────────────────────────────────
def seed_database():
    if Admin.query.first():
        return

    admin = Admin(username='admin', password=generate_password_hash('admin123'), nama='Administrator')
    db.session.add(admin)

    sliders = [
        HeroSlider(judul='Selamat Datang di', subtitle='Surga <em>Nusantara</em>',
                   desc='Jelajahi pesona alam dan kekayaan budaya yang tiada duanya',
                   img_url='https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1400&q=85', urutan=1),
        HeroSlider(judul='Warisan Budaya', subtitle='Tak <em>Ternilai</em>',
                   desc='Ribuan tahun sejarah tersimpan dalam setiap sudut Kabupaten Nusantara',
                   img_url='https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=1400&q=85', urutan=2),
        HeroSlider(judul='Petualangan', subtitle='Tanpa <em>Batas</em>',
                   desc='Dari puncak gunung hingga kedalaman goa — semua menanti Anda',
                   img_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1400&q=85', urutan=3),
    ]
    db.session.add_all(sliders)

    destinasi_data = [
        Destinasi(nama='Pantai Sunriea Indah', kategori='Bahari', lokasi='Kec. Pesisir Barat',
                  harga='Rp 15.000', rating=4.8, buka='06.00–18.00 WIB', telp='(021) 111-2222',
                  deskripsi='Pantai eksotis dengan pasir putih halus dan air jernih kehijauan. Matahari terbenam di sini adalah salah satu yang terindah di Nusantara. Tersedia berbagai fasilitas lengkap untuk wisatawan.',
                  img_url='https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=600&q=80'),
        Destinasi(nama='Candi Ananta Raya', kategori='Budaya', lokasi='Kec. Tengah',
                  harga='Rp 25.000', rating=4.9, buka='07.00–17.00 WIB', telp='(021) 333-4444',
                  deskripsi='Kompleks candi bersejarah peninggalan abad ke-12 yang memukau. Arsitektur batu andesit yang megah dengan ukiran relief khas Jawa kuno menjadi daya tarik utama bagi pecinta sejarah dan budaya.',
                  img_url='https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600&q=80'),
        Destinasi(nama='Gunung Semeru Kecil', kategori='Petualangan', lokasi='Kec. Pegunungan',
                  harga='Rp 30.000', rating=4.7, buka='Setiap Hari', telp='(021) 555-6666',
                  deskripsi='Jalur pendakian menantang dengan pemandangan panorama pegunungan yang menakjubkan. Cocok bagi para pendaki pemula hingga berpengalaman.',
                  img_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80'),
        Destinasi(nama='Danau Biru Pesona', kategori='Alam', lokasi='Kec. Utara',
                  harga='Gratis', rating=4.6, buka='06.00–17.00 WIB', telp='-',
                  deskripsi='Danau vulkanik dengan warna air kebiruan yang memesona. Dikelilingi hutan pinus lebat dengan udara sejuk dan segar.',
                  img_url='https://images.unsplash.com/photo-1552733407-5d5c46c3bb3b?w=600&q=80'),
        Destinasi(nama='Desa Wisata Tenun', kategori='Budaya', lokasi='Kec. Selatan',
                  harga='Rp 10.000', rating=4.5, buka='08.00–16.00 WIB', telp='(021) 777-8888',
                  deskripsi='Desa tradisional penghasil kain tenun ikat khas daerah. Pengunjung dapat belajar langsung cara menenun dan membeli produk kerajinan lokal.',
                  img_url='https://images.unsplash.com/photo-1504214208698-ea1916a2195a?w=600&q=80'),
        Destinasi(nama='Goa Kristal Permata', kategori='Alam', lokasi='Kec. Timur',
                  harga='Rp 20.000', rating=4.7, buka='08.00–16.00 WIB', telp='(021) 999-0000',
                  deskripsi='Goa stalaktit dan stalagmit dengan formasi kristal alami yang berkilauan. Terdapat sungai bawah tanah yang dapat dijelajahi dengan perahu karet.',
                  img_url='https://images.unsplash.com/photo-1544735716-ea4e08dac5e2?w=600&q=80'),
    ]
    db.session.add_all(destinasi_data)

    events_data = [
        Event(nama='Festival Budaya Nusantara 2025', kategori='Festival', tanggal='15 Agustus 2025',
              hari='15', bulan='AGU', lokasi='Alun-alun Kota',
              deskripsi='Festival tahunan terbesar yang menampilkan kekayaan seni dan budaya lokal selama 5 hari penuh.',
              img_url='https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=600&q=80'),
        Event(nama='Lomba Perahu Naga', kategori='Olahraga', tanggal='22 Agustus 2025',
              hari='22', bulan='AGU', lokasi='Danau Biru Pesona',
              deskripsi='Kompetisi perahu naga yang meriah dengan peserta dari seluruh penjuru kabupaten.',
              img_url='https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600&q=80'),
        Event(nama='Pameran Foto Wisata', kategori='Seni', tanggal='1 Sep 2025',
              hari='01', bulan='SEP', lokasi='Gedung Kesenian',
              deskripsi='Pameran foto karya fotografer lokal dan nasional mengabadikan keindahan Nusantara.',
              img_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80'),
        Event(nama='Jambore Kuliner Daerah', kategori='Kuliner', tanggal='10 Sep 2025',
              hari='10', bulan='SEP', lokasi='Taman Kota',
              deskripsi='Pameran dan lomba masak antar kecamatan menampilkan ratusan jenis masakan tradisional.',
              img_url='https://images.unsplash.com/photo-1552733407-5d5c46c3bb3b?w=600&q=80'),
    ]
    db.session.add_all(events_data)

    berita_data = [
        Berita(judul='Kabupaten Nusantara Raih Penghargaan Wisata Halal Terbaik',
               kategori='Prestasi', tanggal='20 Jul 2025',
               isi='Dinas Pariwisata Kabupaten Nusantara berhasil meraih penghargaan bergengsi dalam ajang Indonesia Halal Tourism Award 2025.',
               img_url='https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=600&q=80'),
        Berita(judul='Pembangunan Jalan Wisata Pantai Sunriea Dimulai',
               kategori='Infrastruktur', tanggal='18 Jul 2025',
               isi='Pemerintah Kabupaten Nusantara resmi memulai pembangunan jalan akses wisata sepanjang 12 kilometer senilai Rp 45 miliar.',
               img_url='https://images.unsplash.com/photo-1544735716-ea4e08dac5e2?w=600&q=80'),
        Berita(judul='5 Destinasi Baru Dibuka untuk Umum',
               kategori='Informasi', tanggal='15 Jul 2025',
               isi='Dinas Pariwisata resmi membuka lima destinasi wisata baru yang tersebar di berbagai kecamatan dilengkapi fasilitas modern.',
               img_url='https://images.unsplash.com/photo-1566438480900-0609be27a4be?w=600&q=80'),
        Berita(judul='Pelatihan Pemandu Wisata Lokal Dibuka',
               kategori='Program', tanggal='10 Jul 2025',
               isi='Program pelatihan dan sertifikasi pemandu wisata lokal dibuka kembali selama dua minggu mencakup bahasa Inggris dan first aid.',
               img_url='https://images.unsplash.com/photo-1508193638397-1c4234db14d8?w=600&q=80'),
    ]
    db.session.add_all(berita_data)

    galeri_data = [
        Galeri(judul='Pantai Sunriea Saat Sunset', img_url='https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=600&q=80'),
        Galeri(judul='Candi Ananta di Pagi Hari', img_url='https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600&q=80'),
        Galeri(judul='Puncak Gunung Semeru Kecil', img_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80'),
        Galeri(judul='Danau Biru dari Atas', img_url='https://images.unsplash.com/photo-1552733407-5d5c46c3bb3b?w=600&q=80'),
        Galeri(judul='Kerajinan Tenun Tradisional', img_url='https://images.unsplash.com/photo-1504214208698-ea1916a2195a?w=600&q=80'),
        Galeri(judul='Goa Kristal Bagian Dalam', img_url='https://images.unsplash.com/photo-1544735716-ea4e08dac5e2?w=600&q=80'),
    ]
    db.session.add_all(galeri_data)

    pengumuman_data = [
        Pengumuman(judul='Perubahan Jam Operasional Candi Ananta Raya', tipe='penting',
                   tanggal='22 Jul 2025', deskripsi='Mulai 1 Agustus 2025, jam operasional berubah menjadi 07.00–17.00 WIB.'),
        Pengumuman(judul='Pendaftaran Event Budaya Nusantara 2025 Dibuka', tipe='baru',
                   tanggal='20 Jul 2025', deskripsi='Segera daftarkan komunitas seni Anda sebelum 31 Juli 2025.'),
        Pengumuman(judul='Informasi Tiket Online Destinasi Wisata', tipe='info',
                   tanggal='15 Jul 2025', deskripsi='Pembelian tiket kini bisa dilakukan online melalui aplikasi VisitNusantara.'),
        Pengumuman(judul='Larangan Membawa Drone di Kawasan Candi', tipe='penting',
                   tanggal='10 Jul 2025', deskripsi='Penggunaan drone dilarang di kawasan Candi tanpa izin resmi Dinas Pariwisata.'),
    ]
    db.session.add_all(pengumuman_data)
    db.session.commit()
    print("✅ Database seeded successfully!")


# ─── RUN ────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_database()
    app.run(debug=True, port=5000)


# ─── CONTEXT PROCESSOR (inject ticker to all public pages) ───
@app.context_processor
def inject_globals():
    # Only for public pages (not admin)
    if request.endpoint and request.endpoint.startswith('admin'):
        return {}
    try:
        ticker = Pengumuman.query.filter_by(aktif=True).limit(6).all()
    except:
        ticker = []
    return dict(pengumuman_ticker=ticker)
