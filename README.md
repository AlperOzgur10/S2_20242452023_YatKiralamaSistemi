# ⛵ Mavi Liman — Yat Kiralama Yönetim Sistemi

**MBP 207 Görsel Programlama · Dönem Sonu Projesi**

| |  |
|---|--|
| **Section / Grup** | S2_G05_YatKiralamaSistemi |
| **GitHub deposu** | https://github.com/AlperOzgur10/S2_20242452023_YatKiralamaSistemi |
| **GUI modülü** | CustomTkinter (Tkinter tabanlı) + `tkinter.ttk.Treeview` (tablolar) |
| **Veri tabanı** | SQLite 3 — `kod/yat_kiralama.db` (kurulum gerektirmez) |
| **Python** | 3.10 veya üzeri |

---

## 1. Projenin amacı

Bir yat kiralama işletmesi, filosundaki yatları, bağlı oldukları marinaları, müşterilerini, kaptanlarını,
rezervasyonlarını ve tahsilatlarını çoğu zaman Excel dosyaları ve telefon notlarıyla takip eder. Bu durum
**aynı yatın aynı tarihe iki kez kiralanmasına**, kapasite aşımına, yanlış fiyat hesabına ve ödemelerin
gözden kaçmasına yol açar.

**Mavi Liman**, bu iş problemine masaüstü bir çözüm sunar:

- Yat filosu, limanlar, müşteriler ve kaptanlar için **tam CRUD** (ekle, listele, güncelle, sil).
- Rezervasyon sırasında **tarih çakışması**, **kapasite** ve **bakım durumu** kontrolü.
- Yat günlük fiyatı + kaptan ücretinden **otomatik tutar hesabı**, 7 gün ve üzeri kiralamada **%10 indirim**.
- Ödeme takibi: kalan tutarı aşan ödeme engellenir; her kiralama için “Ödendi / Kısmi / Bekliyor” durumu.
- Gösterge paneli: anlık istatistikler, aylık ciro grafiği, yaklaşan kiralamalar.
- Kullanıcı girişi (şifre SHA-256 özetiyle saklanır), açık/koyu tema, tablo içi arama ve sütuna göre sıralama.

## 2. Grup üyeleri ve görev dağılımı

| Üye            | Öğrenci No  | GitHub kullanıcı adı | Sorumlu olduğu iş mantığı (OOP) sınıfları | Diğer katkıları |
|----------------|-------------|----------------------|-------------------------------------------|-----------------|
| Basri Öztürk   | 20252425259         | @ozturkbasri096 | `modeller/kisi.py` → **Kisi**, **Musteri**, **Kaptan** (kalıtım, soyut metot) | `testler/`, `.gitignore`, sunum |
| Metehan Kavdir | 20252425230         | @Natex808 | `modeller/yat.py` → **Liman**, **Yat** (kapsülleme, doğrulama) | `veritabani.py`, `requirements.txt` |
| Alper Özgür    | 20242452023 | @AlperOzgur10 | `modeller/kiralama.py` → **Kiralama**, **Odeme** (iş kuralları) | `arayuz/` (GUI), `main.py`, `veritabani.sql`, README, UML diyagramı, ekran görüntüleri |

> Her üye kendi dosyalarını **kendi GitHub hesabından** commit'ler (bkz. Yönerge Ek A).

## 3. Kurulum ve çalıştırma

1. Zip'i açın; `kod/` klasörünü **PyCharm → Open** ile açın.
2. PyCharm'ın önerdiği **Install requirements** uyarısını kabul edin
   *(veya Terminal sekmesinde)*:
   ```
   pip install -r requirements.txt
   ```
3. `main.py` dosyasına sağ tıklayıp **Run 'main'** deyin.
4. Giriş bilgileri: **kullanıcı adı:** `admin` · **şifre:** `admin123`

`yat_kiralama.db` dosyası yoksa uygulama ilk açılışta tabloları oluşturur ve örnek verileri yükler.
Örnek verilere dönmek için `.db` dosyasını silip uygulamayı yeniden başlatmanız yeterlidir.

**Testler** (`kod/` klasöründe):
```
python -m unittest discover testler -v
```

## 4. Proje yapısı (katmanlar ayrı dosyalarda)

```
kod/
├── main.py                  # Başlangıç noktası
├── requirements.txt         # customtkinter
├── yat_kiralama.db          # SQLite veri tabanı (ilk çalıştırmada oluşur)
├── veritabani.py            # VERİ TABANI KATMANI: VeriTabani + VeriTabaniHatasi (tüm SQL burada)
├── modeller/                # İŞ MANTIĞI KATMANI (OOP)
│   ├── kisi.py              #   Kisi (soyut) ← Musteri, Kaptan
│   ├── yat.py               #   Liman, Yat
│   └── kiralama.py          #   Kiralama, Odeme
├── arayuz/                  # ARAYÜZ KATMANI (GUI)
│   ├── giris_penceresi.py   #   Pencere 1: Giriş
│   ├── ana_pencere.py       #   Pencere 2: Ana pencere + sol menü
│   ├── panel_sayfasi.py     #   Gösterge paneli + ciro grafiği
│   ├── crud_sayfasi.py      #   Ortak CRUD iskeleti (soyut)
│   ├── sayfalar.py          #   Limanlar, Yatlar, Müşteriler, Kaptanlar, Kiralamalar, Ödemeler
│   ├── kiralama_detay.py    #   Pencere 3: Kiralama detay / ödeme
│   ├── bilesenler.py        #   Tablo, FormAlani, Diyalog, Bildirim, IstatistikKarti
│   └── tema.py              #   Renkler, yazı tipi, para biçimi
└── testler/test_modeller.py # Birim + entegrasyon testleri
```

## 5. Teknik gereksinimlerin karşılanması

| Gereksinim (grup) | Karşılandığı yer |
|---|---|
| ≥ 5 sınıf (GUI hariç) | **8 sınıf:** Kisi, Musteri, Kaptan, Liman, Yat, Kiralama, Odeme, VeriTabani (+ VeriTabaniHatasi) |
| Kalıtım | `Musteri(Kisi)`, `Kaptan(Kisi)` — `rol()` metodu override edilir; `VeriTabaniHatasi(Exception)` |
| Kapsülleme | Tüm sınıflarda `__init__`; özellikler private (`__ad`), `@property` + doğrulayan setter; `id` salt okunur |
| Ayrı veri tabanı sınıfı | `veritabani.py → VeriTabani`: tüm SQL tek sınıfta, **parametreli sorgular** (`?`) |
| ≥ 3 tablo, ≥ 1 FK | **7 tablo** (kullanicilar, limanlar, yatlar, musteriler, kaptanlar, kiralamalar, odemeler), **5 yabancı anahtar** |
| Kısıtlar | PRIMARY KEY, FOREIGN KEY (RESTRICT / SET NULL / CASCADE), NOT NULL, UNIQUE, CHECK |
| CRUD arayüzden | 6 sayfanın hepsinde Ekle / Listele / Güncelle / Sil + arama |
| ≥ 3 pencere/sekme | 3 pencere (Giriş, Ana, Kiralama Detay) + 7 sayfa |
| Hata yönetimi | Form alanı kontrolü (boş/sayısal), model setter doğrulamaları (`ValueError`), `try/except` ile veri tabanı hataları (`VeriTabaniHatasi`) → anlaşılır Türkçe mesaj penceresi |

## 6. Veri tabanı

ER özeti (ayrıntı: `veritabani.sql`):

```
limanlar 1──N yatlar 1──N kiralamalar N──1 musteriler
                              │  N
                              ├──────0..1 kaptanlar
                              1
                              └──N odemeler
```

- Kayıtlı yatı olan liman veya kiralaması olan müşteri/yat **silinemez** (ON DELETE RESTRICT), kullanıcıya açıklama gösterilir.
- Kaptan silinirse kiralama kaptansız kalır (ON DELETE SET NULL).
- Kiralama silinirse ödemeleri de silinir (ON DELETE CASCADE).

## 7. Teslim dosyaları

| Dosya | Açıklama |
|---|---|
| `kod/` | Tüm .py dosyaları, `main.py`, `requirements.txt`, `yat_kiralama.db` |
| `README.md` | Bu dosya |
| `sinif_diyagrami.pdf` | UML sınıf diyagramı (2 sayfa: iş mantığı + veri tabanı / arayüz) |
| `ekran_goruntuleri.pdf` | Tüm ekranlar, her birinin altında açıklama |
| `veritabani.sql` | CREATE TABLE, örnek INSERT'ler ve uygulamanın temel sorguları |
| `sunum.pptx` | Ders sunumu |
| `commit_gecmisi.pdf` | GitHub Commits + Insights → Contributors çıktısı (teslim günü) |

Zip adı: **`S2_20242452023_YatKiralamaSistemi.zip`** (depo adıyla aynı) (Türkçe karakter ve boşluk yok).

## 8. Yapay Zekâ Kullanım Beyanı


Kullanılan araç: **Claude Opus 5.5**

| Katman | Kural | Bizim kullanımımız |
|---|---|---|
| Arayüz | Serbest | Arayüz kodu YZ ile yazıldı |
| Veri tabanı | Destek alınabilir | Tablo tasarımı ve SQL'de destek |
| Dokümantasyon | Serbest | README, diyagram, sunum |
| OOP iş mantığı | Yasak | Bazı takıldığımız yerlerde yardım aldık |
