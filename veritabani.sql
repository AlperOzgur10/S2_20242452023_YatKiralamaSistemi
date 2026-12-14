-- =====================================================================
--  Mavi Liman — Yat Kiralama Yönetim Sistemi
--  Veri tabanı: SQLite 3   (dosya: kod/yat_kiralama.db)
--  İçerik: 1) Tablolar  2) Örnek veriler  3) Uygulamanın kullandığı temel sorgular
--  Not: Uygulama, foreign key kısıtları için her bağlantıda
--       "PRAGMA foreign_keys = ON;" komutunu çalıştırır.
-- =====================================================================

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- 1) TABLOLAR
-- ---------------------------------------------------------------------
-- İlişkiler (ER özeti):
--   limanlar   1 ─── N  yatlar        (yatlar.liman_id)          ON DELETE RESTRICT
--   musteriler 1 ─── N  kiralamalar   (kiralamalar.musteri_id)   ON DELETE RESTRICT
--   yatlar     1 ─── N  kiralamalar   (kiralamalar.yat_id)       ON DELETE RESTRICT
--   kaptanlar  1 ─── N  kiralamalar   (kiralamalar.kaptan_id)    ON DELETE SET NULL (isteğe bağlı)
--   kiralamalar 1 ── N  odemeler      (odemeler.kiralama_id)     ON DELETE CASCADE

CREATE TABLE IF NOT EXISTS kullanicilar (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_adi   TEXT    NOT NULL UNIQUE,
    sifre_hash      TEXT    NOT NULL,            -- SHA-256 özeti, düz şifre saklanmaz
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
    kaptan_id     INTEGER,                        -- kaptansız kiralama olabilir
    baslangic     TEXT    NOT NULL,               -- 'YYYY-AA-GG'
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

-- ---------------------------------------------------------------------
-- 2) ÖRNEK VERİLER
-- ---------------------------------------------------------------------
-- Şifre: admin123  (SHA-256)
INSERT INTO kullanicilar (kullanici_adi, sifre_hash, ad_soyad) VALUES
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Sistem Yöneticisi');

INSERT INTO limanlar (ad, sehir) VALUES
('Milta Bodrum Marina', 'Muğla'),
('D-Marin Göcek', 'Muğla'),
('Setur Kuşadası Marina', 'Aydın'),
('Netsel Marmaris Marina', 'Muğla'),
('Kalamış Marina', 'İstanbul');

INSERT INTO yatlar (ad, tip, kapasite, uzunluk, gunluk_fiyat, durum, liman_id) VALUES
('Mavi Rüzgar', 'Yelkenli',  8, 14.5,  9500, 'Müsait',  1),
('Poseidon',    'Motor Yat', 10, 22.0, 32000, 'Müsait',  2),
('Ege Yıldızı', 'Gulet',     16, 28.0, 41000, 'Müsait',  4),
('Deniz Kızı',  'Katamaran', 10, 13.7, 18500, 'Müsait',  1),
('Lodos',       'Yelkenli',   6, 11.2,  7200, 'Bakımda', 3),
('Atlantis',    'Motor Yat', 12, 26.5, 45000, 'Müsait',  5),
('Karayel',     'Gulet',     20, 32.0, 52000, 'Müsait',  2),
('Martı',       'Katamaran',  8, 12.8, 16000, 'Müsait',  3);

INSERT INTO musteriler (ad, soyad, telefon, eposta, tc_no) VALUES
('Ayşe',   'Yılmaz', '05321234567', 'ayse.yilmaz@mail.com',  '12345678901'),
('Mehmet', 'Kaya',   '05339876543', 'mehmet.kaya@mail.com',  '23456789012'),
('Zeynep', 'Demir',  '05441112233', 'zeynep.demir@mail.com', '34567890123'),
('Can',    'Öztürk', '05055556677', 'can.ozturk@mail.com',   '45678901234'),
('Elif',   'Şahin',  '05362223344', 'elif.sahin@mail.com',   '56789012345'),
('Burak',  'Arslan', '05427778899', '',                      '67890123456');

INSERT INTO kaptanlar (ad, soyad, telefon, eposta, lisans_no, deneyim_yili, gunluk_ucret) VALUES
('Hasan', 'Denizci', '05301112233', 'hasan.denizci@mail.com', 'KPT-1045', 18, 4500),
('Selin', 'Akdeniz', '05312223344', 'selin.akdeniz@mail.com', 'KPT-2210',  9, 3500),
('Murat', 'Poyraz',  '05323334455', '',                       'KPT-3187', 25, 5500),
('Deniz', 'Kara',    '05334445566', 'deniz.kara@mail.com',    'KPT-4402',  4, 2800);

-- toplam_tutar = (yat günlük fiyatı + kaptan günlük ücreti) x gün ; 7+ günde %10 indirim
INSERT INTO kiralamalar (musteri_id, yat_id, kaptan_id, baslangic, bitis, kisi_sayisi, toplam_tutar, durum) VALUES
(1, 1, 2,    '2026-07-05', '2026-07-12',  6,  81900.0, 'Tamamlandı'),
(2, 2, 1,    '2026-08-01', '2026-08-04',  8, 109500.0, 'Tamamlandı'),
(3, 3, 3,    '2026-09-10', '2026-09-20', 14, 418500.0, 'Tamamlandı'),
(4, 4, NULL, '2026-10-15', '2026-10-18',  4,  55500.0, 'İptal'),
(5, 6, 1,    '2026-12-20', '2026-12-27', 10, 311850.0, 'Aktif'),
(1, 7, 3,    '2027-01-03', '2027-01-06', 18, 172500.0, 'Aktif'),
(6, 8, 4,    '2026-12-15', '2026-12-17',  5,  37600.0, 'Aktif');

INSERT INTO odemeler (kiralama_id, tutar, yontem, tarih) VALUES
(1,  81900.0, 'Kredi Kartı', '2026-06-20'),
(2,  50000.0, 'Havale/EFT',  '2026-07-15'),
(2,  59500.0, 'Kredi Kartı', '2026-08-04'),
(3, 418500.0, 'Havale/EFT',  '2026-08-30'),
(5, 100000.0, 'Havale/EFT',  '2026-12-01'),
(6,  50000.0, 'Nakit',       '2026-12-10');

-- ---------------------------------------------------------------------
-- 3) UYGULAMANIN KULLANDIĞI TEMEL SORGULAR
--    (Uygulamada "?" yer tutucularıyla parametreli çalıştırılır.)
-- ---------------------------------------------------------------------

-- Giriş kontrolü
SELECT ad_soyad FROM kullanicilar WHERE kullanici_adi = ? AND sifre_hash = ?;

-- CRUD örnekleri (aynı kalıp limanlar, musteriler, kaptanlar, kiralamalar, odemeler için de kullanılır)
SELECT * FROM yatlar ORDER BY ad;
INSERT INTO yatlar (ad, tip, kapasite, uzunluk, gunluk_fiyat, durum, liman_id) VALUES (?, ?, ?, ?, ?, ?, ?);
UPDATE yatlar SET ad = ?, tip = ?, kapasite = ?, uzunluk = ?, gunluk_fiyat = ?, durum = ?, liman_id = ? WHERE id = ?;
DELETE FROM yatlar WHERE id = ?;

-- Kiralama listesi: müşteri / yat / kaptan adları ve ödenen tutarla (JOIN + alt sorgu)
SELECT k.*,
       m.ad || ' ' || m.soyad                    AS musteri_adi,
       y.ad                                      AS yat_adi,
       COALESCE(kp.ad || ' ' || kp.soyad, '—')   AS kaptan_adi,
       COALESCE((SELECT SUM(o.tutar) FROM odemeler o WHERE o.kiralama_id = k.id), 0) AS odenen
FROM kiralamalar k
JOIN musteriler m      ON m.id = k.musteri_id
JOIN yatlar y          ON y.id = k.yat_id
LEFT JOIN kaptanlar kp ON kp.id = k.kaptan_id
ORDER BY k.baslangic DESC;

-- Tarih çakışması kontrolü için bir yatın kiralamaları
SELECT * FROM kiralamalar WHERE yat_id = ?;

-- Ödeme listesi (kiralama bilgisiyle)
SELECT o.*, m.ad || ' ' || m.soyad AS musteri_adi, y.ad AS yat_adi
FROM odemeler o
JOIN kiralamalar k ON k.id = o.kiralama_id
JOIN musteriler m  ON m.id = k.musteri_id
JOIN yatlar y      ON y.id = k.yat_id
ORDER BY o.tarih DESC;

-- Bir kiralama için ödenen toplam (güncellenen ödeme hariç)
SELECT COALESCE(SUM(tutar), 0) AS toplam FROM odemeler WHERE kiralama_id = ? AND id IS NOT ?;

-- Gösterge paneli: bugün müsait yat sayısı
SELECT COUNT(*) FROM yatlar
WHERE durum = 'Müsait'
  AND id NOT IN (SELECT yat_id FROM kiralamalar
                 WHERE durum = 'Aktif' AND baslangic <= date('now') AND bitis > date('now'));

-- Gösterge paneli: bekleyen tahsilat
SELECT COALESCE(SUM(k.toplam_tutar - COALESCE(
         (SELECT SUM(o.tutar) FROM odemeler o WHERE o.kiralama_id = k.id), 0)), 0)
FROM kiralamalar k WHERE k.durum != 'İptal';

-- Gösterge paneli: son 6 ayın cirosu (grafik)
SELECT substr(baslangic, 1, 7) AS ay, SUM(toplam_tutar) AS ciro
FROM kiralamalar WHERE durum != 'İptal'
GROUP BY ay ORDER BY ay DESC LIMIT 6;

-- Yaklaşan / süren kiralamalar
SELECT k.id, k.baslangic, k.bitis, y.ad AS yat_adi, m.ad || ' ' || m.soyad AS musteri_adi
FROM kiralamalar k
JOIN yatlar y ON y.id = k.yat_id
JOIN musteriler m ON m.id = k.musteri_id
WHERE k.durum = 'Aktif' AND k.bitis >= date('now')
ORDER BY k.baslangic LIMIT 6;
