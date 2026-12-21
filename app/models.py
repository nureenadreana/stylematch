from datetime import datetime
from flask_login import UserMixin
from app import db


class Pengguna(UserMixin, db.Model):
    __tablename__ = "pengguna"
    idPengguna = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    emel = db.Column(db.String(120), unique=True, nullable=False)
    kataLaluan = db.Column(db.String(255), nullable=False)  # hash
    peranan = db.Column(db.String(20), nullable=False, default="Pelanggan")
    status = db.Column(db.String(20), nullable=False, default="aktif")

    profil = db.relationship("ProfilPelanggan", backref="pengguna", uselist=False)
    kegemaran = db.relationship("Kegemaran", backref="pengguna")
    maklumBalas = db.relationship("MaklumBalas", backref="pengguna")

    def get_id(self):
        return str(self.idPengguna)


class ProfilPelanggan(db.Model):
    __tablename__ = "profil_pelanggan"
    idProfil = db.Column(db.Integer, primary_key=True)
    idPengguna = db.Column(
        db.Integer, db.ForeignKey("pengguna.idPengguna"), unique=True, nullable=False
    )
    ketinggian = db.Column(db.Numeric(5, 1))
    berat = db.Column(db.Numeric(5, 1))
    gayaPilihan = db.Column(db.String(50))
    majlis = db.Column(db.String(50))
    bajet = db.Column(db.Numeric(8, 2))
    paletMusim = db.Column(db.String(20))
    persetujuan = db.Column(db.Boolean, nullable=False, default=False)


class Kategori(db.Model):
    __tablename__ = "kategori"
    idKategori = db.Column(db.Integer, primary_key=True)
    namaKategori = db.Column(db.String(100), nullable=False)
    jenisPakaian = db.Column(db.String(20), nullable=False)  # atasan/bawahan/dress

    produk = db.relationship("Produk", backref="kategori")
    cartaSaiz = db.relationship("CartaSaiz", backref="kategori")


# Jadual perantara: banyak produk <-> banyak tag
produk_tag = db.Table(
    "produk_tag",
    db.Column(
        "idProduk", db.Integer, db.ForeignKey("produk.idProduk"), primary_key=True
    ),
    db.Column("idTag", db.Integer, db.ForeignKey("tag.idTag"), primary_key=True),
)


class Produk(db.Model):
    __tablename__ = "produk"
    idProduk = db.Column(db.Integer, primary_key=True)
    idKategori = db.Column(
        db.Integer, db.ForeignKey("kategori.idKategori"), nullable=False
    )
    nama = db.Column(db.String(150), nullable=False)
    penerangan = db.Column(db.Text)
    harga = db.Column(db.Numeric(8, 2), nullable=False)
    warnaUtama = db.Column(db.String(30))
    imej = db.Column(db.String(255))
    lorong = db.Column(db.String(20))

    stok = db.relationship("StokProduk", backref="produk", cascade="all, delete-orphan")
    tag = db.relationship("Tag", secondary=produk_tag, backref="produk")

    @property
    def jumlah_stok(self):
        return sum(s.kuantiti for s in self.stok)


class StokProduk(db.Model):
    __tablename__ = "stok_produk"
    idStok = db.Column(db.Integer, primary_key=True)
    idProduk = db.Column(db.Integer, db.ForeignKey("produk.idProduk"), nullable=False)
    saiz = db.Column(db.String(10), nullable=False)
    warna = db.Column(db.String(30), nullable=False)
    kuantiti = db.Column(db.Integer, nullable=False, default=0)


class Tag(db.Model):
    __tablename__ = "tag"
    idTag = db.Column(db.Integer, primary_key=True)
    namaTag = db.Column(db.String(50), nullable=False)
    jenisTag = db.Column(db.String(20), nullable=False)  # gaya/majlis/lain-lain


class Kegemaran(db.Model):
    __tablename__ = "kegemaran"
    idKegemaran = db.Column(db.Integer, primary_key=True)
    idPengguna = db.Column(
        db.Integer, db.ForeignKey("pengguna.idPengguna"), nullable=False
    )
    idProduk = db.Column(db.Integer, db.ForeignKey("produk.idProduk"), nullable=False)
    tarikhTambah = db.Column(db.DateTime, default=datetime.utcnow)


class MaklumBalas(db.Model):
    __tablename__ = "maklum_balas"
    idMaklumBalas = db.Column(db.Integer, primary_key=True)
    idPengguna = db.Column(
        db.Integer, db.ForeignKey("pengguna.idPengguna"), nullable=False
    )
    penilaian = db.Column(db.Integer, nullable=False)
    ulasan = db.Column(db.Text)
    tarikh = db.Column(db.DateTime, default=datetime.utcnow)


class CartaSaiz(db.Model):
    __tablename__ = "carta_saiz"
    idCarta = db.Column(db.Integer, primary_key=True)
    idKategori = db.Column(
        db.Integer, db.ForeignKey("kategori.idKategori"), nullable=False
    )
    saiz = db.Column(db.String(10), nullable=False)
    tinggiMin = db.Column(db.Numeric(5, 1))
    tinggiMax = db.Column(db.Numeric(5, 1))
    beratMin = db.Column(db.Numeric(5, 1))
    beratMax = db.Column(db.Numeric(5, 1))


class KeserasianWarna(db.Model):
    __tablename__ = "keserasian_warna"
    idKeserasian = db.Column(db.Integer, primary_key=True)
    warna1 = db.Column(db.String(30), nullable=False)
    warna2 = db.Column(db.String(30), nullable=False)


class PaletWarna(db.Model):
    __tablename__ = "palet_warna"
    idPalet = db.Column(db.Integer, primary_key=True)
    musim = db.Column(db.String(20), nullable=False)
    warna = db.Column(db.String(30), nullable=False)


from app import login_manager


@login_manager.user_loader
def muat_pengguna(id_pengguna):
    return db.session.get(Pengguna, int(id_pengguna))
