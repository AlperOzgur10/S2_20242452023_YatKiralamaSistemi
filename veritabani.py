import hashlib
import sqlite3
from datetime import date

from modeller.kisi import Musteri, Kaptan
from modeller.yat import Liman, Yat
from modeller.kiralama import Kiralama, Odeme


class VeriTabaniHatasi(Exception):
    """Veri tabanı hataları"""


# Tabloların yapısı
SEMA = """
CREATE TABLE IF NOT EXISTS kullanicilar (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_adi   TEXT    NOT NULL UNIQUE,
    sifre_hash      TEXT    NOT NULL,
    ad_soyad        TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS limanlar (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    ad      TEXT    NOT NULL,
    sehir   TEXT    NOT NULL,
    UNIQUE (ad, sehir)
);

CREATE TABLE IF NOT EXISTS yatlar (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ad            TEXT    NOT NULL UNIQUE,
    tip           TEXT    NOT NULL CHECK (tip IN ('Motor Yat', 'Yelkenli', 'Katamaran', 'Gulet')),
    kapasite      INTEGER NOT NULL CHECK (kapasite > 0),
    uzunluk       REAL    NOT NULL CHECK (uzunluk > 0),
    gunluk_fiyat  REAL    NOT NULL CHECK (gunluk_fiyat > 0),
    durum         TEXT    NOT NULL DEFAULT 'Müsait' CHECK (durum IN ('Müsait', 'Bakımda')),
    liman_id      INTEGER NOT NULL,
    FOREIGN KEY (liman_id) REFERENCES limanlar(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS musteriler (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ad        TEXT    NOT NULL,
    soyad     TEXT    NOT NULL,
    telefon   TEXT    NOT NULL,
    eposta    TEXT,
    tc_no     TEXT    NOT NULL UNIQUE CHECK (length(tc_no) = 11)
);

CREATE TABLE IF NOT EXISTS kaptanlar (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ad            TEXT    NOT NULL,
    soyad         TEXT    NOT NULL,
    telefon       TEXT    NOT NULL,
    eposta        TEXT,
    lisans_no     TEXT    NOT NULL UNIQUE,
    deneyim_yili  INTEGER NOT NULL CHECK (deneyim_yili >= 0),
    gunluk_ucret  REAL    NOT NULL CHECK (gunluk_ucret > 0)
);

CREATE TABLE IF NOT EXISTS kiralamalar (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    musteri_id    INTEGER NOT NULL,
    yat_id        INTEGER NOT NULL,
    kaptan_id     INTEGER,
    baslangic     TEXT    NOT NULL,
    bitis         TEXT    NOT NULL,
    kisi_sayisi   INTEGER NOT NULL CHECK (kisi_sayisi > 0),
    toplam_tutar  REAL    NOT NULL CHECK (toplam_tutar >= 0),
    durum         TEXT    NOT NULL DEFAULT 'Aktif' CHECK (durum IN ('Aktif', 'Tamamlandı', 'İptal')),
    CHECK (bitis > baslangic),
    FOREIGN KEY (musteri_id) REFERENCES musteriler(id) ON DELETE RESTRICT,
    FOREIGN KEY (yat_id)     REFERENCES yatlar(id)     ON DELETE RESTRICT,
    FOREIGN KEY (kaptan_id)  REFERENCES kaptanlar(id)  ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS odemeler (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    kiralama_id  INTEGER NOT NULL,
    tutar        REAL    NOT NULL CHECK (tutar > 0),
    yontem       TEXT    NOT NULL CHECK (yontem IN ('Nakit', 'Kredi Kartı', 'Havale/EFT')),
    tarih        TEXT    NOT NULL,
    FOREIGN KEY (kiralama_id) REFERENCES kiralamalar(id) ON DELETE CASCADE
);
"""


class VeriTabani:
    def __init__(self, dosya_yolu="yat_kiralama.db"):
        self.__dosya_yolu = dosya_yolu
        self.__baglanti = sqlite3.connect(dosya_yolu)
        self.__baglanti.row_factory = sqlite3.Row
        self.__baglanti.execute("PRAGMA foreign_keys = ON")
        self.tablolari_olustur()
        if self.__kayit_sayisi("kullanicilar") == 0:
            self.ornek_verileri_yukle()

    @property
    def dosya_yolu(self):
        return self.__dosya_yolu

    # Yardımcı metotlar
    def __calistir(self, sql, parametreler=()):
        # ekle / güncelle / sil için
        try:
            imlec = self.__baglanti.execute(sql, parametreler)
            self.__baglanti.commit()
            return imlec
        except sqlite3.IntegrityError as hata:
            self.__baglanti.rollback()
            raise VeriTabaniHatasi(self.__hata_mesaji(hata)) from hata
        except sqlite3.Error as hata:
            self.__baglanti.rollback()
            raise VeriTabaniHatasi(f"Veri tabanı hatası: {hata}") from hata

    def __sorgula(self, sql, parametreler=()):
        try:
            return self.__baglanti.execute(sql, parametreler).fetchall()
        except sqlite3.Error as hata:
            raise VeriTabaniHatasi(f"Sorgu çalıştırılamadı: {hata}") from hata

    def __tek_satir(self, sql, parametreler=()):
        satirlar = self.__sorgula(sql, parametreler)
        return satirlar[0] if satirlar else None

    def __kayit_sayisi(self, tablo):
        # tablo adı koddan gelir, kullanıcıdan değil
        return self.__tek_satir(f"SELECT COUNT(*) AS sayi FROM {tablo}")["sayi"]

    @staticmethod
    def __hata_mesaji(hata):
        metin = str(hata)
        if "FOREIGN KEY" in metin:
            return ("Bu kayıt başka kayıtlarla ilişkili olduğu için işlem yapılamadı.\n"
                    "Önce bağlı kayıtları (ör. kiralamalar) silin veya güncelleyin.")
        if "UNIQUE" in metin:
            alan = metin.split(".")[-1]
            return f"Aynı '{alan}' değerine sahip başka bir kayıt zaten var."
        if "CHECK" in metin:
            return "Girilen değerlerden biri izin verilen aralığın dışında."
        if "NOT NULL" in metin:
            return "Zorunlu alanlardan biri boş bırakılmış."
        return f"Veri bütünlüğü hatası: {metin}"

    @staticmethod
    def __tarih_metni(deger):
        return deger.isoformat() if isinstance(deger, date) else str(deger)

    # Kurulum
    def tablolari_olustur(self):
        self.__baglanti.executescript(SEMA)
        self.__baglanti.commit()

    def ornek_verileri_yukle(self):
        # sadece ilk açılışta çalışır
        b = self.__baglanti
        b.execute("INSERT INTO kullanicilar (kullanici_adi, sifre_hash, ad_soyad) VALUES (?, ?, ?)",
                  ("admin", self.sifre_ozeti("admin123"), "Sistem Yöneticisi"))
        b.executemany("INSERT INTO limanlar (ad, sehir) VALUES (?, ?)", [
            ("Milta Bodrum Marina", "Muğla"),
            ("D-Marin Göcek", "Muğla"),
            ("Setur Kuşadası Marina", "Aydın"),
            ("Netsel Marmaris Marina", "Muğla"),
            ("Kalamış Marina", "İstanbul"),
        ])
        b.executemany(
            "INSERT INTO yatlar (ad, tip, kapasite, uzunluk, gunluk_fiyat, durum, liman_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)", [
                ("Mavi Rüzgar", "Yelkenli", 8, 14.5, 9500, "Müsait", 1),
                ("Poseidon", "Motor Yat", 10, 22.0, 32000, "Müsait", 2),
                ("Ege Yıldızı", "Gulet", 16, 28.0, 41000, "Müsait", 4),
                ("Deniz Kızı", "Katamaran", 10, 13.7, 18500, "Müsait", 1),
                ("Lodos", "Yelkenli", 6, 11.2, 7200, "Bakımda", 3),
                ("Atlantis", "Motor Yat", 12, 26.5, 45000, "Müsait", 5),
                ("Karayel", "Gulet", 20, 32.0, 52000, "Müsait", 2),
                ("Martı", "Katamaran", 8, 12.8, 16000, "Müsait", 3),
            ])
        b.executemany(
            "INSERT INTO musteriler (ad, soyad, telefon, eposta, tc_no) VALUES (?, ?, ?, ?, ?)", [
                ("Ayşe", "Yılmaz", "05321234567", "ayse.yilmaz@mail.com", "12345678901"),
                ("Mehmet", "Kaya", "05339876543", "mehmet.kaya@mail.com", "23456789012"),
                ("Zeynep", "Demir", "05441112233", "zeynep.demir@mail.com", "34567890123"),
                ("Can", "Öztürk", "05055556677", "can.ozturk@mail.com", "45678901234"),
                ("Elif", "Şahin", "05362223344", "elif.sahin@mail.com", "56789012345"),
                ("Burak", "Arslan", "05427778899", "", "67890123456"),
            ])
        b.executemany(
            "INSERT INTO kaptanlar (ad, soyad, telefon, eposta, lisans_no, deneyim_yili, gunluk_ucret) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)", [
                ("Hasan", "Denizci", "05301112233", "hasan.denizci@mail.com", "KPT-1045", 18, 4500),
                ("Selin", "Akdeniz", "05312223344", "selin.akdeniz@mail.com", "KPT-2210", 9, 3500),
                ("Murat", "Poyraz", "05323334455", "", "KPT-3187", 25, 5500),
                ("Deniz", "Kara", "05334445566", "deniz.kara@mail.com", "KPT-4402", 4, 2800),
            ])
        b.executemany(
            "INSERT INTO kiralamalar (musteri_id, yat_id, kaptan_id, baslangic, bitis, kisi_sayisi, "
            "toplam_tutar, durum) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [
                (1, 1, 2, "2026-07-05", "2026-07-12", 6, 81900.0, "Tamamlandı"),
                (2, 2, 1, "2026-08-01", "2026-08-04", 8, 109500.0, "Tamamlandı"),
                (3, 3, 3, "2026-09-10", "2026-09-20", 14, 418500.0, "Tamamlandı"),
                (4, 4, None, "2026-10-15", "2026-10-18", 4, 55500.0, "İptal"),
                (5, 6, 1, "2026-12-20", "2026-12-27", 10, 311850.0, "Aktif"),
                (1, 7, 3, "2027-01-03", "2027-01-06", 18, 172500.0, "Aktif"),
                (6, 8, 4, "2026-12-15", "2026-12-17", 5, 37600.0, "Aktif"),
            ])
        b.executemany(
            "INSERT INTO odemeler (kiralama_id, tutar, yontem, tarih) VALUES (?, ?, ?, ?)", [
                (1, 81900.0, "Kredi Kartı", "2026-06-20"),
                (2, 50000.0, "Havale/EFT", "2026-07-15"),
                (2, 59500.0, "Kredi Kartı", "2026-08-04"),
                (3, 418500.0, "Havale/EFT", "2026-08-30"),
                (5, 100000.0, "Havale/EFT", "2026-12-01"),
                (6, 50000.0, "Nakit", "2026-12-10"),
            ])
        b.commit()

    def kapat(self):
        self.__baglanti.close()

    # Kullanıcı girişi
    @staticmethod
    def sifre_ozeti(sifre):
        return hashlib.sha256(sifre.encode("utf-8")).hexdigest()

    def kullanici_dogrula(self, kullanici_adi, sifre):
        # yanlışsa None döner
        satir = self.__tek_satir(
            "SELECT ad_soyad FROM kullanicilar WHERE kullanici_adi = ? AND sifre_hash = ?",
            (kullanici_adi, self.sifre_ozeti(sifre)))
        return satir["ad_soyad"] if satir else None

    # Limanlar
    @staticmethod
    def __liman_olustur(s):
        return Liman(ad=s["ad"], sehir=s["sehir"], id=s["id"])

    def limanlari_getir(self):
        return [self.__liman_olustur(s) for s in self.__sorgula("SELECT * FROM limanlar ORDER BY ad")]

    def liman_ekle(self, liman):
        return self.__calistir("INSERT INTO limanlar (ad, sehir) VALUES (?, ?)",
                               (liman.ad, liman.sehir)).lastrowid

    def liman_guncelle(self, liman):
        self.__calistir("UPDATE limanlar SET ad = ?, sehir = ? WHERE id = ?",
                        (liman.ad, liman.sehir, liman.id))

    def liman_sil(self, liman_id):
        self.__calistir("DELETE FROM limanlar WHERE id = ?", (liman_id,))

    # Yatlar
    @staticmethod
    def __yat_olustur(s):
        return Yat(ad=s["ad"], tip=s["tip"], kapasite=s["kapasite"], uzunluk=s["uzunluk"],
                   gunluk_fiyat=s["gunluk_fiyat"], liman_id=s["liman_id"], durum=s["durum"], id=s["id"])

    def yatlari_getir(self):
        return [self.__yat_olustur(s) for s in self.__sorgula("SELECT * FROM yatlar ORDER BY ad")]

    def yat_getir(self, yat_id):
        s = self.__tek_satir("SELECT * FROM yatlar WHERE id = ?", (yat_id,))
        return self.__yat_olustur(s) if s else None

    def yat_ekle(self, yat):
        return self.__calistir(
            "INSERT INTO yatlar (ad, tip, kapasite, uzunluk, gunluk_fiyat, durum, liman_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (yat.ad, yat.tip, yat.kapasite, yat.uzunluk, yat.gunluk_fiyat, yat.durum, yat.liman_id)).lastrowid

    def yat_guncelle(self, yat):
        self.__calistir(
            "UPDATE yatlar SET ad = ?, tip = ?, kapasite = ?, uzunluk = ?, gunluk_fiyat = ?, "
            "durum = ?, liman_id = ? WHERE id = ?",
            (yat.ad, yat.tip, yat.kapasite, yat.uzunluk, yat.gunluk_fiyat, yat.durum, yat.liman_id, yat.id))

    def yat_sil(self, yat_id):
        self.__calistir("DELETE FROM yatlar WHERE id = ?", (yat_id,))

    # Müşteriler
    @staticmethod
    def __musteri_olustur(s):
        return Musteri(ad=s["ad"], soyad=s["soyad"], telefon=s["telefon"], eposta=s["eposta"] or "",
                       tc_no=s["tc_no"], id=s["id"])

    def musterileri_getir(self):
        return [self.__musteri_olustur(s)
                for s in self.__sorgula("SELECT * FROM musteriler ORDER BY ad, soyad")]

    def musteri_ekle(self, m):
        return self.__calistir(
            "INSERT INTO musteriler (ad, soyad, telefon, eposta, tc_no) VALUES (?, ?, ?, ?, ?)",
            (m.ad, m.soyad, m.telefon, m.eposta, m.tc_no)).lastrowid

    def musteri_guncelle(self, m):
        self.__calistir(
            "UPDATE musteriler SET ad = ?, soyad = ?, telefon = ?, eposta = ?, tc_no = ? WHERE id = ?",
            (m.ad, m.soyad, m.telefon, m.eposta, m.tc_no, m.id))

    def musteri_sil(self, musteri_id):
        self.__calistir("DELETE FROM musteriler WHERE id = ?", (musteri_id,))

    # Kaptanlar
    @staticmethod
    def __kaptan_olustur(s):
        return Kaptan(ad=s["ad"], soyad=s["soyad"], telefon=s["telefon"], eposta=s["eposta"] or "",
                      lisans_no=s["lisans_no"], deneyim_yili=s["deneyim_yili"],
                      gunluk_ucret=s["gunluk_ucret"], id=s["id"])

    def kaptanlari_getir(self):
        return [self.__kaptan_olustur(s)
                for s in self.__sorgula("SELECT * FROM kaptanlar ORDER BY ad, soyad")]

    def kaptan_getir(self, kaptan_id):
        s = self.__tek_satir("SELECT * FROM kaptanlar WHERE id = ?", (kaptan_id,))
        return self.__kaptan_olustur(s) if s else None

    def kaptan_ekle(self, k):
        return self.__calistir(
            "INSERT INTO kaptanlar (ad, soyad, telefon, eposta, lisans_no, deneyim_yili, gunluk_ucret) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (k.ad, k.soyad, k.telefon, k.eposta, k.lisans_no, k.deneyim_yili, k.gunluk_ucret)).lastrowid

    def kaptan_guncelle(self, k):
        self.__calistir(
            "UPDATE kaptanlar SET ad = ?, soyad = ?, telefon = ?, eposta = ?, lisans_no = ?, "
            "deneyim_yili = ?, gunluk_ucret = ? WHERE id = ?",
            (k.ad, k.soyad, k.telefon, k.eposta, k.lisans_no, k.deneyim_yili, k.gunluk_ucret, k.id))

    def kaptan_sil(self, kaptan_id):
        self.__calistir("DELETE FROM kaptanlar WHERE id = ?", (kaptan_id,))

    # Kiralamalar
    @staticmethod
    def __kiralama_olustur(s):
        return Kiralama(musteri_id=s["musteri_id"], yat_id=s["yat_id"], baslangic=s["baslangic"],
                        bitis=s["bitis"], kisi_sayisi=s["kisi_sayisi"], kaptan_id=s["kaptan_id"],
                        toplam_tutar=s["toplam_tutar"], durum=s["durum"], id=s["id"])

    def kiralama_getir(self, kiralama_id):
        s = self.__tek_satir("SELECT * FROM kiralamalar WHERE id = ?", (kiralama_id,))
        return self.__kiralama_olustur(s) if s else None

    def yat_kiralamalari(self, yat_id):
        # tarih çakışması kontrolü için
        return [self.__kiralama_olustur(s)
                for s in self.__sorgula("SELECT * FROM kiralamalar WHERE yat_id = ?", (yat_id,))]

    def kiralama_listesi(self):
        # isimler + ödenen tutar, JOIN ile
        satirlar = self.__sorgula("""
            SELECT k.*,
                   m.ad || ' ' || m.soyad                     AS musteri_adi,
                   y.ad                                       AS yat_adi,
                   COALESCE(kp.ad || ' ' || kp.soyad, '—')    AS kaptan_adi,
                   COALESCE((SELECT SUM(o.tutar) FROM odemeler o
                             WHERE o.kiralama_id = k.id), 0)  AS odenen
            FROM kiralamalar k
            JOIN musteriler m      ON m.id = k.musteri_id
            JOIN yatlar y          ON y.id = k.yat_id
            LEFT JOIN kaptanlar kp ON kp.id = k.kaptan_id
            ORDER BY k.baslangic DESC
        """)
        return [{**dict(s), "nesne": self.__kiralama_olustur(s)} for s in satirlar]

    def kiralama_ekle(self, k):
        return self.__calistir(
            "INSERT INTO kiralamalar (musteri_id, yat_id, kaptan_id, baslangic, bitis, kisi_sayisi, "
            "toplam_tutar, durum) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (k.musteri_id, k.yat_id, k.kaptan_id, self.__tarih_metni(k.baslangic),
             self.__tarih_metni(k.bitis), k.kisi_sayisi, k.toplam_tutar, k.durum)).lastrowid

    def kiralama_guncelle(self, k):
        self.__calistir(
            "UPDATE kiralamalar SET musteri_id = ?, yat_id = ?, kaptan_id = ?, baslangic = ?, bitis = ?, "
            "kisi_sayisi = ?, toplam_tutar = ?, durum = ? WHERE id = ?",
            (k.musteri_id, k.yat_id, k.kaptan_id, self.__tarih_metni(k.baslangic),
             self.__tarih_metni(k.bitis), k.kisi_sayisi, k.toplam_tutar, k.durum, k.id))

    def kiralama_sil(self, kiralama_id):
        # ödemeleri de silinir (CASCADE)
        self.__calistir("DELETE FROM kiralamalar WHERE id = ?", (kiralama_id,))

    # Ödemeler
    @staticmethod
    def __odeme_olustur(s):
        return Odeme(kiralama_id=s["kiralama_id"], tutar=s["tutar"], yontem=s["yontem"],
                     tarih=s["tarih"], id=s["id"])

    def odeme_listesi(self, kiralama_id=None):
        # id verilirse sadece o kiralamanınkiler
        sql = """
            SELECT o.*, m.ad || ' ' || m.soyad AS musteri_adi, y.ad AS yat_adi
            FROM odemeler o
            JOIN kiralamalar k ON k.id = o.kiralama_id
            JOIN musteriler m  ON m.id = k.musteri_id
            JOIN yatlar y      ON y.id = k.yat_id
        """
        if kiralama_id is None:
            return self.__sorgula(sql + " ORDER BY o.tarih DESC")
        return self.__sorgula(sql + " WHERE o.kiralama_id = ? ORDER BY o.tarih DESC", (kiralama_id,))

    def odeme_getir(self, odeme_id):
        s = self.__tek_satir("SELECT * FROM odemeler WHERE id = ?", (odeme_id,))
        return self.__odeme_olustur(s) if s else None

    def odenen_toplam(self, kiralama_id, haric_odeme_id=None):
        # güncellenen ödeme hariç tutulabilir
        satir = self.__tek_satir(
            "SELECT COALESCE(SUM(tutar), 0) AS toplam FROM odemeler "
            "WHERE kiralama_id = ? AND id IS NOT ?", (kiralama_id, haric_odeme_id))
        return satir["toplam"]

    def odeme_ekle(self, o):
        return self.__calistir(
            "INSERT INTO odemeler (kiralama_id, tutar, yontem, tarih) VALUES (?, ?, ?, ?)",
            (o.kiralama_id, o.tutar, o.yontem, self.__tarih_metni(o.tarih))).lastrowid

    def odeme_guncelle(self, o):
        self.__calistir(
            "UPDATE odemeler SET kiralama_id = ?, tutar = ?, yontem = ?, tarih = ? WHERE id = ?",
            (o.kiralama_id, o.tutar, o.yontem, self.__tarih_metni(o.tarih), o.id))

    def odeme_sil(self, odeme_id):
        self.__calistir("DELETE FROM odemeler WHERE id = ?", (odeme_id,))

    # Raporlar (panel)
    def istatistikler(self):
        bugun = date.today().isoformat()
        return {
            "toplam_yat": self.__kayit_sayisi("yatlar"),
            "musait_yat": self.__tek_satir(
                "SELECT COUNT(*) AS s FROM yatlar WHERE durum = 'Müsait' AND id NOT IN "
                "(SELECT yat_id FROM kiralamalar WHERE durum = 'Aktif' AND baslangic <= ? AND bitis > ?)",
                (bugun, bugun))["s"],
            "aktif_kiralama": self.__tek_satir(
                "SELECT COUNT(*) AS s FROM kiralamalar WHERE durum = 'Aktif'")["s"],
            "musteri_sayisi": self.__kayit_sayisi("musteriler"),
            "toplam_tahsilat": self.__tek_satir(
                "SELECT COALESCE(SUM(tutar), 0) AS s FROM odemeler")["s"],
            "bekleyen_tahsilat": self.__tek_satir("""
                SELECT COALESCE(SUM(k.toplam_tutar - COALESCE(
                    (SELECT SUM(o.tutar) FROM odemeler o WHERE o.kiralama_id = k.id), 0)), 0) AS s
                FROM kiralamalar k WHERE k.durum != 'İptal'""")["s"],
        }

    def aylik_ciro(self, ay_sayisi=6):
        # son N ay, iptaller hariç
        satirlar = self.__sorgula("""
            SELECT substr(baslangic, 1, 7) AS ay, SUM(toplam_tutar) AS ciro
            FROM kiralamalar WHERE durum != 'İptal'
            GROUP BY ay ORDER BY ay DESC LIMIT ?""", (ay_sayisi,))
        return [(s["ay"], s["ciro"]) for s in reversed(satirlar)]

    def yaklasan_kiralamalar(self, adet=6):
        return self.__sorgula("""
            SELECT k.id, k.baslangic, k.bitis, y.ad AS yat_adi, m.ad || ' ' || m.soyad AS musteri_adi
            FROM kiralamalar k
            JOIN yatlar y ON y.id = k.yat_id
            JOIN musteriler m ON m.id = k.musteri_id
            WHERE k.durum = 'Aktif' AND k.bitis >= ?
            ORDER BY k.baslangic LIMIT ?""", (date.today().isoformat(), adet))
