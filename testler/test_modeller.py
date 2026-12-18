"""
Sözleşme testleri: model sınıflarının arayüz ve veri tabanı katmanının beklediği gibi
davranıp davranmadığını DIŞARIDAN kontrol eder. Çalıştırma (kod/ klasöründe):

    python -m unittest discover testler -v
"""

import os
import sys
import tempfile
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modeller.kisi import Kisi, Musteri, Kaptan
from modeller.yat import Liman, Yat
from modeller.kiralama import Kiralama, Odeme


def musteri(**kw):
    v = dict(ad="Ayşe", soyad="Yılmaz", telefon="05321234567", eposta="a@b.com", tc_no="12345678901")
    v.update(kw)
    return Musteri(**v)


def kaptan(**kw):
    v = dict(ad="Hasan", soyad="Denizci", telefon="05301112233", eposta="", lisans_no="kpt-1",
             deneyim_yili=10, gunluk_ucret=1000)
    v.update(kw)
    return Kaptan(**v)


def yat(**kw):
    v = dict(ad="Lodos", tip="Yelkenli", kapasite=8, uzunluk=12.5, gunluk_fiyat=5000, liman_id=1)
    v.update(kw)
    return Yat(**v)


def kiralama(**kw):
    v = dict(musteri_id=1, yat_id=1, baslangic="2027-06-01", bitis="2027-06-04", kisi_sayisi=4)
    v.update(kw)
    return Kiralama(**v)


class KisiTestleri(unittest.TestCase):
    def test_kalitim(self):
        self.assertTrue(issubclass(Musteri, Kisi))
        self.assertTrue(issubclass(Kaptan, Kisi))

    def test_roller_ve_tam_ad(self):
        self.assertEqual(musteri().rol(), "Müşteri")
        self.assertEqual(kaptan().rol(), "Kaptan")
        self.assertEqual(musteri().tam_ad(), "Ayşe Yılmaz")

    def test_id_salt_okunur(self):
        m = musteri(id=5)
        self.assertEqual(m.id, 5)
        with self.assertRaises(AttributeError):
            m.id = 7

    def test_gecersiz_girisler(self):
        for hatali in [dict(ad=""), dict(ad="A"), dict(ad="Ay3e"), dict(telefon="12ab"),
                       dict(telefon="123"), dict(eposta="gecersiz"), dict(tc_no="123"),
                       dict(tc_no="02345678901"), dict(tc_no="1234567890a")]:
            with self.subTest(hatali=hatali), self.assertRaises(ValueError):
                musteri(**hatali)

    def test_setter_dogrular(self):
        m = musteri()
        with self.assertRaises(ValueError):
            m.ad = ""
        m.ad = "  Elif  "
        self.assertEqual(m.ad, "Elif")

    def test_kaptan(self):
        k = kaptan()
        self.assertEqual(k.lisans_no, "KPT-1")
        self.assertEqual(k.ucret_hesapla(3), 3000)
        for hatali in [dict(deneyim_yili=-1), dict(deneyim_yili=61), dict(gunluk_ucret=0), dict(lisans_no=" ")]:
            with self.subTest(hatali=hatali), self.assertRaises(ValueError):
                kaptan(**hatali)


class YatTestleri(unittest.TestCase):
    def test_liman(self):
        self.assertEqual(str(Liman(ad="Göcek", sehir="Muğla")), "Göcek (Muğla)")
        with self.assertRaises(ValueError):
            Liman(ad="", sehir="Muğla")

    def test_sabitler(self):
        self.assertEqual(Yat.TIPLER, ["Motor Yat", "Yelkenli", "Katamaran", "Gulet"])
        self.assertEqual(Yat.DURUMLAR, ["Müsait", "Bakımda"])

    def test_yat_dogrulama(self):
        for hatali in [dict(ad=""), dict(tip="Kano"), dict(kapasite=0), dict(kapasite=51),
                       dict(uzunluk=0), dict(gunluk_fiyat=-5), dict(liman_id=None), dict(durum="Satıldı")]:
            with self.subTest(hatali=hatali), self.assertRaises(ValueError):
                yat(**hatali)

    def test_yat_metotlari(self):
        self.assertTrue(yat().kiralanabilir_mi())
        self.assertFalse(yat(durum="Bakımda").kiralanabilir_mi())
        self.assertEqual(yat().kiralama_bedeli(3), 15000)


class KiralamaTestleri(unittest.TestCase):
    def test_tarihler_date_olarak_saklanir(self):
        k = kiralama()
        self.assertIsInstance(k.baslangic, date)
        self.assertEqual(k.gun_sayisi(), 3)
        self.assertEqual(kiralama(baslangic=date(2027, 1, 1), bitis=date(2027, 1, 2)).gun_sayisi(), 1)

    def test_gecersiz_kiralama(self):
        for hatali in [dict(bitis="2027-06-01"), dict(bitis="2027-05-30"), dict(baslangic="01.06.2027"),
                       dict(kisi_sayisi=0), dict(musteri_id=None), dict(yat_id=None), dict(durum="Bekliyor")]:
            with self.subTest(hatali=hatali), self.assertRaises(ValueError):
                kiralama(**hatali)

    def test_tutar_ve_indirim(self):
        self.assertEqual(kiralama().tutar_hesapla(yat()), 15000)
        self.assertEqual(kiralama().tutar_hesapla(yat(), kaptan()), 18000)
        uzun = kiralama(bitis="2027-06-08")             # 7 gün -> %10 indirim
        self.assertEqual(uzun.tutar_hesapla(yat(), kaptan()), 37800)
        self.assertEqual(uzun.toplam_tutar, 37800)

    def test_kapasite_ve_bakim(self):
        with self.assertRaises(ValueError):
            kiralama(kisi_sayisi=9).tutar_hesapla(yat())
        with self.assertRaises(ValueError):
            kiralama().tutar_hesapla(yat(durum="Bakımda"))
        kiralama(durum="Tamamlandı").tutar_hesapla(yat(durum="Bakımda"))   # eski kayıt güncellenebilir

    def test_cakisma(self):
        mevcut = kiralama(id=1, baslangic="2027-06-10", bitis="2027-06-15")
        with self.assertRaises(ValueError):
            kiralama(baslangic="2027-06-12", bitis="2027-06-20").cakisma_kontrol([mevcut])
        kiralama(baslangic="2027-06-15", bitis="2027-06-18").cakisma_kontrol([mevcut])   # uç uca: sorun yok
        kiralama(id=1, baslangic="2027-06-11", bitis="2027-06-14").cakisma_kontrol([mevcut])  # kendisi
        iptal = kiralama(id=2, baslangic="2027-06-10", bitis="2027-06-15", durum="İptal")
        kiralama(baslangic="2027-06-12", bitis="2027-06-13").cakisma_kontrol([iptal])

    def test_odeme_kurallari(self):
        k = kiralama(toplam_tutar=1000)
        self.assertEqual(k.kalan_tutar(400), 600)
        self.assertEqual(k.odeme_durumu(0), "Bekliyor")
        self.assertEqual(k.odeme_durumu(400), "Kısmi")
        self.assertEqual(k.odeme_durumu(1000), "Ödendi")
        k.odeme_kabul_et(600, 400)
        with self.assertRaises(ValueError):
            k.odeme_kabul_et(601, 400)
        with self.assertRaises(ValueError):
            kiralama(toplam_tutar=1000, durum="İptal").odeme_kabul_et(10, 0)


class OdemeTestleri(unittest.TestCase):
    def test_odeme(self):
        self.assertEqual(Odeme.YONTEMLER, ["Nakit", "Kredi Kartı", "Havale/EFT"])
        o = Odeme(kiralama_id=1, tutar=500, yontem="Nakit")
        self.assertEqual(o.tarih, date.today())
        self.assertEqual(Odeme(kiralama_id=1, tutar=5, yontem="Nakit", tarih="2026-01-02").tarih, date(2026, 1, 2))

    def test_gecersiz_odeme(self):
        yarin = (date.today() + timedelta(days=1)).isoformat()
        for hatali in [dict(tutar=0), dict(yontem="Çek"), dict(kiralama_id=None), dict(tarih=yarin),
                       dict(tarih="2026/01/01")]:
            v = dict(kiralama_id=1, tutar=100, yontem="Nakit")
            v.update(hatali)
            with self.subTest(hatali=hatali), self.assertRaises(ValueError):
                Odeme(**v)


class VeriTabaniEntegrasyonTestleri(unittest.TestCase):
    """Model sınıflarının VeriTabani sınıfıyla birlikte çalıştığını kontrol eder (geçici .db ile)."""

    def setUp(self):
        from veritabani import VeriTabani
        self.klasor = tempfile.mkdtemp()
        self.db = VeriTabani(os.path.join(self.klasor, "test.db"))

    def tearDown(self):
        self.db.kapat()

    def test_ornek_veriler_nesneye_donusur(self):
        self.assertTrue(all(isinstance(y, Yat) for y in self.db.yatlari_getir()))
        self.assertTrue(all(isinstance(m, Musteri) for m in self.db.musterileri_getir()))
        self.assertTrue(all(isinstance(k, Kaptan) for k in self.db.kaptanlari_getir()))
        self.assertTrue(all(isinstance(s["nesne"], Kiralama) for s in self.db.kiralama_listesi()))

    def test_crud_dongusu(self):
        yeni_id = self.db.musteri_ekle(musteri(tc_no="98765432109"))
        m = next(m for m in self.db.musterileri_getir() if m.id == yeni_id)
        m.telefon = "05550000000"
        self.db.musteri_guncelle(m)
        self.assertEqual(next(x for x in self.db.musterileri_getir() if x.id == yeni_id).telefon, "05550000000")
        self.db.musteri_sil(yeni_id)
        self.assertFalse(any(x.id == yeni_id for x in self.db.musterileri_getir()))

    def test_ornek_tutarlar_kurala_uygun(self):
        for s in self.db.kiralama_listesi():
            k = s["nesne"]
            kayitli = k.toplam_tutar
            kpt = self.db.kaptan_getir(k.kaptan_id) if k.kaptan_id else None
            if k.durum != "İptal":
                self.assertAlmostEqual(k.tutar_hesapla(self.db.yat_getir(k.yat_id), kpt), kayitli, places=2)


if __name__ == "__main__":
    unittest.main()
