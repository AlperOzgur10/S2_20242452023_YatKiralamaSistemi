"""Kayıt yönetimi sayfaları. Her sayfa CrudSayfasi'ndan türetilir ve yalnızca farklı olan kısmı tanımlar."""

from datetime import date

import customtkinter as ctk

from arayuz import tema
from arayuz.bilesenler import FormAlani, yazi, ikincil_dugme, hata_goster
from arayuz.crud_sayfasi import CrudSayfasi, secenek_metni, id_coz
from arayuz.kiralama_detay import KiralamaDetayPenceresi
from modeller.kisi import Musteri, Kaptan
from modeller.yat import Liman, Yat
from modeller.kiralama import Kiralama, Odeme
from veritabani import VeriTabaniHatasi

KAPTANSIZ = "— Kaptansız —"


# ======================================================================
class LimanlarSayfasi(CrudSayfasi):
    BASLIK = "Limanlar"
    ACIKLAMA = "Yatların bağlı olduğu marinaları yönetin"
    SUTUNLAR = [("id", "#", 50), ("ad", "Marina Adı", 260), ("sehir", "Şehir", 160)]
    KAYIT_ADI = "liman"

    def alanlari_tanimla(self):
        return [FormAlani("ad", "Marina adı", ipucu="ör. D-Marin Göcek"),
                FormAlani("sehir", "Şehir", ipucu="ör. Muğla")]

    def kayitlari_getir(self):
        return self.db.limanlari_getir()

    def satir_degerleri(self, l):
        return l.id, l.ad, l.sehir

    def form_degerleri(self, l):
        return {"ad": l.ad, "sehir": l.sehir}

    def nesne_olustur(self, d, kayit_id=None):
        return Liman(ad=d["ad"], sehir=d["sehir"], id=kayit_id)

    def veritabanina_ekle(self, n):
        return self.db.liman_ekle(n)

    def veritabaninda_guncelle(self, n):
        self.db.liman_guncelle(n)

    def veritabanindan_sil(self, kayit_id):
        self.db.liman_sil(kayit_id)

    def silme_mesaji(self, l):
        return f"'{l.ad}' limanı silinecek. Bu limana kayıtlı yat varsa silme işlemi engellenir."


# ======================================================================
class YatlarSayfasi(CrudSayfasi):
    BASLIK = "Yat Filosu"
    ACIKLAMA = "Kiralanabilir yatları ekleyin, fiyat ve durumlarını güncelleyin"
    SUTUNLAR = [("id", "#", 45), ("ad", "Yat Adı", 140), ("tip", "Tip", 100), ("kapasite", "Kişi", 60),
                ("uzunluk", "Boy (m)", 70), ("fiyat", "Günlük Fiyat", 120), ("liman", "Liman", 170),
                ("durum", "Durum", 85)]
    KAYIT_ADI = "yat"

    def __init__(self, ana, db):
        self.__limanlar = {}
        super().__init__(ana, db)

    def __liman_secenekleri(self):
        self.__limanlar = {l.id: l for l in self.db.limanlari_getir()}
        return [secenek_metni(l.id, l.ad) for l in self.__limanlar.values()]

    def alanlari_tanimla(self):
        return [FormAlani("ad", "Yat adı", ipucu="ör. Mavi Rüzgar"),
                FormAlani("tip", "Yat tipi", "secim", secenekler=Yat.TIPLER),
                FormAlani("kapasite", "Kapasite (kişi)", veri_tipi=int, ipucu="ör. 8"),
                FormAlani("uzunluk", "Uzunluk (metre)", veri_tipi=float, ipucu="ör. 14.5"),
                FormAlani("gunluk_fiyat", "Günlük fiyat (₺)", veri_tipi=float, ipucu="ör. 9500"),
                FormAlani("liman", "Bağlı olduğu liman", "secim", secenekler=self.__liman_secenekleri),
                FormAlani("durum", "Durum", "secim", secenekler=Yat.DURUMLAR)]

    def kayitlari_getir(self):
        self.__liman_secenekleri()
        return self.db.yatlari_getir()

    def satir_degerleri(self, y):
        liman = self.__limanlar.get(y.liman_id)
        return (y.id, y.ad, y.tip, y.kapasite, f"{y.uzunluk:g}", tema.para(y.gunluk_fiyat),
                liman.ad if liman else "?", y.durum)

    def satir_etiketi(self, y):
        return "basari" if y.kiralanabilir_mi() else "uyari"

    def form_degerleri(self, y):
        liman = self.__limanlar.get(y.liman_id)
        return {"ad": y.ad, "tip": y.tip, "kapasite": y.kapasite, "uzunluk": y.uzunluk,
                "gunluk_fiyat": y.gunluk_fiyat, "durum": y.durum,
                "liman": secenek_metni(liman.id, liman.ad) if liman else ""}

    def nesne_olustur(self, d, kayit_id=None):
        return Yat(ad=d["ad"], tip=d["tip"], kapasite=d["kapasite"], uzunluk=d["uzunluk"],
                   gunluk_fiyat=d["gunluk_fiyat"], liman_id=id_coz(d["liman"]), durum=d["durum"],
                   id=kayit_id)

    def veritabanina_ekle(self, n):
        return self.db.yat_ekle(n)

    def veritabaninda_guncelle(self, n):
        self.db.yat_guncelle(n)

    def veritabanindan_sil(self, kayit_id):
        self.db.yat_sil(kayit_id)

    def silme_mesaji(self, y):
        return f"'{y.ad}' yatı silinecek. Yata ait kiralama kaydı varsa silme işlemi engellenir."


# ======================================================================
class KisiSayfasi(CrudSayfasi):
    """Müşteri ve Kaptan sayfalarının ortak kısmı (ikisi de Kisi sınıfından türer)."""

    def ortak_alanlar(self):
        return [FormAlani("ad", "Ad"), FormAlani("soyad", "Soyad"),
                FormAlani("telefon", "Telefon", ipucu="05XXXXXXXXX"),
                FormAlani("eposta", "E-posta", zorunlu=False, ipucu="ad@ornek.com")]

    @staticmethod
    def ortak_form_degerleri(k):
        return {"ad": k.ad, "soyad": k.soyad, "telefon": k.telefon, "eposta": k.eposta}

    def silme_mesaji(self, k):
        return f"{k.tam_ad()} ({k.rol().lower()}) silinecek."


class MusterilerSayfasi(KisiSayfasi):
    BASLIK = "Müşteriler"
    ACIKLAMA = "Yat kiralayan müşterilerin iletişim ve kimlik bilgileri"
    SUTUNLAR = [("id", "#", 45), ("ad", "Ad Soyad", 180), ("telefon", "Telefon", 120),
                ("eposta", "E-posta", 210), ("tc", "TC Kimlik No", 120)]
    KAYIT_ADI = "müşteri"

    def alanlari_tanimla(self):
        return self.ortak_alanlar() + [FormAlani("tc_no", "TC kimlik no", ipucu="11 haneli")]

    def kayitlari_getir(self):
        return self.db.musterileri_getir()

    def satir_degerleri(self, m):
        return m.id, m.tam_ad(), m.telefon, m.eposta or "—", m.tc_no

    def form_degerleri(self, m):
        return {**self.ortak_form_degerleri(m), "tc_no": m.tc_no}

    def nesne_olustur(self, d, kayit_id=None):
        return Musteri(ad=d["ad"], soyad=d["soyad"], telefon=d["telefon"], eposta=d["eposta"] or "",
                       tc_no=d["tc_no"], id=kayit_id)

    def veritabanina_ekle(self, n):
        return self.db.musteri_ekle(n)

    def veritabaninda_guncelle(self, n):
        self.db.musteri_guncelle(n)

    def veritabanindan_sil(self, kayit_id):
        self.db.musteri_sil(kayit_id)


class KaptanlarSayfasi(KisiSayfasi):
    BASLIK = "Kaptanlar"
    ACIKLAMA = "Kiralamalara atanabilecek lisanslı kaptanlar"
    SUTUNLAR = [("id", "#", 45), ("ad", "Ad Soyad", 170), ("telefon", "Telefon", 120),
                ("lisans", "Lisans No", 100), ("deneyim", "Deneyim", 80), ("ucret", "Günlük Ücret", 120)]
    KAYIT_ADI = "kaptan"

    def alanlari_tanimla(self):
        return self.ortak_alanlar() + [
            FormAlani("lisans_no", "Lisans no", ipucu="ör. KPT-1045"),
            FormAlani("deneyim_yili", "Deneyim (yıl)", veri_tipi=int),
            FormAlani("gunluk_ucret", "Günlük ücret (₺)", veri_tipi=float)]

    def kayitlari_getir(self):
        return self.db.kaptanlari_getir()

    def satir_degerleri(self, k):
        return k.id, k.tam_ad(), k.telefon, k.lisans_no, f"{k.deneyim_yili} yıl", tema.para(k.gunluk_ucret)

    def form_degerleri(self, k):
        return {**self.ortak_form_degerleri(k), "lisans_no": k.lisans_no,
                "deneyim_yili": k.deneyim_yili, "gunluk_ucret": k.gunluk_ucret}

    def nesne_olustur(self, d, kayit_id=None):
        return Kaptan(ad=d["ad"], soyad=d["soyad"], telefon=d["telefon"], eposta=d["eposta"] or "",
                      lisans_no=d["lisans_no"], deneyim_yili=d["deneyim_yili"],
                      gunluk_ucret=d["gunluk_ucret"], id=kayit_id)

    def veritabanina_ekle(self, n):
        return self.db.kaptan_ekle(n)

    def veritabaninda_guncelle(self, n):
        self.db.kaptan_guncelle(n)

    def veritabanindan_sil(self, kayit_id):
        self.db.kaptan_sil(kayit_id)


# ======================================================================
class KiralamalarSayfasi(CrudSayfasi):
    BASLIK = "Kiralamalar"
    ACIKLAMA = "Rezervasyon oluşturun; tutar, çakışma ve kapasite kontrolü otomatik yapılır"
    SUTUNLAR = [("id", "#", 34), ("musteri", "Müşteri", 105), ("yat", "Yat", 88),
                ("kaptan", "Kaptan", 100), ("bas", "Başlangıç", 86), ("bit", "Bitiş", 86),
                ("gun", "Gün", 38), ("tutar", "Tutar", 100), ("odeme", "Ödeme", 70), ("durum", "Durum", 96)]
    KAYIT_ADI = "kiralama"

    def alanlari_tanimla(self):
        return [FormAlani("musteri", "Müşteri", "secim", secenekler=lambda: [
                    secenek_metni(m.id, m.tam_ad()) for m in self.db.musterileri_getir()]),
                FormAlani("yat", "Yat", "secim", secenekler=lambda: [
                    secenek_metni(y.id, f"{y.ad} ({y.tip}, {y.kapasite} kişi)")
                    for y in self.db.yatlari_getir()]),
                FormAlani("kaptan", "Kaptan", "secim", zorunlu=False, secenekler=lambda: [KAPTANSIZ] + [
                    secenek_metni(k.id, k.tam_ad()) for k in self.db.kaptanlari_getir()]),
                FormAlani("baslangic", "Başlangıç tarihi", "tarih"),
                FormAlani("bitis", "Bitiş tarihi", "tarih"),
                FormAlani("kisi_sayisi", "Kişi sayısı", veri_tipi=int),
                FormAlani("durum", "Durum", "secim", secenekler=Kiralama.DURUMLAR)]

    def ek_form_bilesenleri(self, cerceve):
        kutu = ctk.CTkFrame(cerceve, fg_color=tema.GIRIS_ALANI, corner_radius=10)
        kutu.pack(fill="x", pady=(14, 4))
        ctk.CTkLabel(kutu, text="Hesaplanan tutar", font=yazi(11, True),
                     text_color=tema.YAZI_SOLUK).pack(anchor="w", padx=12, pady=(10, 0))
        self.tutar_etiketi = ctk.CTkLabel(kutu, text="—", font=yazi(20, True), text_color=tema.VURGU)
        self.tutar_etiketi.pack(anchor="w", padx=12)
        self.tutar_aciklama = ctk.CTkLabel(kutu, text="7 gün ve üzeri kiralamada %10 indirim",
                                           font=yazi(11), text_color=tema.YAZI_SOLUK, anchor="w",
                                           justify="left", wraplength=250)
        self.tutar_aciklama.pack(anchor="w", padx=12, pady=(0, 10))
        ikincil_dugme(cerceve, "Tutarı Hesapla", self.__onizle).pack(fill="x", pady=(4, 0))
        ikincil_dugme(cerceve, "Ödemeler ve Detay  →", self.__detay_ac).pack(fill="x", pady=(8, 0))

    def kayitlari_getir(self):
        return self.db.kiralama_listesi()

    def satir_degerleri(self, s):
        k = s["nesne"]
        return (k.id, s["musteri_adi"], s["yat_adi"], s["kaptan_adi"], k.baslangic.isoformat(),
                k.bitis.isoformat(), k.gun_sayisi(), tema.para(k.toplam_tutar),
                k.odeme_durumu(s["odenen"]), k.durum)

    def satir_etiketi(self, s):
        return {"Aktif": "basari", "İptal": "tehlike"}.get(s["durum"])

    def form_degerleri(self, s):
        k = s["nesne"]
        return {"musteri": secenek_metni(k.musteri_id, s["musteri_adi"]),
                "yat": self.__secenek_bul("yat", k.yat_id),
                "kaptan": self.__secenek_bul("kaptan", k.kaptan_id) if k.kaptan_id else KAPTANSIZ,
                "baslangic": k.baslangic.isoformat(), "bitis": k.bitis.isoformat(),
                "kisi_sayisi": k.kisi_sayisi, "durum": k.durum}

    def __secenek_bul(self, anahtar, kayit_id):
        alan = next(a for a in self.alanlar if a.anahtar == anahtar)
        return next((s for s in alan.bilesen.cget("values") if id_coz(s) == kayit_id), "")

    def kayit_secildi(self, s):
        self.tutar_etiketi.configure(text=tema.para(s["nesne"].toplam_tutar))
        self.tutar_aciklama.configure(text=f"{s['nesne'].gun_sayisi()} gün · kayıtlı tutar")

    def temizle(self):
        super().temizle()
        if hasattr(self, "tutar_etiketi"):
            self.tutar_etiketi.configure(text="—")
            self.tutar_aciklama.configure(text="7 gün ve üzeri kiralamada %10 indirim")
            next(a for a in self.alanlar if a.anahtar == "kaptan").yaz(KAPTANSIZ)
            next(a for a in self.alanlar if a.anahtar == "baslangic").yaz(date.today().isoformat())

    def nesne_olustur(self, d, kayit_id=None):
        kiralama = Kiralama(musteri_id=id_coz(d["musteri"]), yat_id=id_coz(d["yat"]),
                            baslangic=d["baslangic"], bitis=d["bitis"], kisi_sayisi=d["kisi_sayisi"],
                            kaptan_id=id_coz(d["kaptan"]), durum=d["durum"], id=kayit_id)
        yat = self.db.yat_getir(kiralama.yat_id)
        kaptan = self.db.kaptan_getir(kiralama.kaptan_id) if kiralama.kaptan_id else None
        # İş kuralları model sınıfında: tarih çakışması, kapasite, bakım durumu, indirimli tutar
        kiralama.cakisma_kontrol(self.db.yat_kiralamalari(kiralama.yat_id))
        kiralama.tutar_hesapla(yat, kaptan)
        return kiralama

    def veritabanina_ekle(self, n):
        return self.db.kiralama_ekle(n)

    def veritabaninda_guncelle(self, n):
        self.db.kiralama_guncelle(n)

    def veritabanindan_sil(self, kayit_id):
        self.db.kiralama_sil(kayit_id)

    def __onizle(self):
        try:
            k = self.nesne_olustur(self.form_oku(), self.secili)
        except (ValueError, TypeError, VeriTabaniHatasi) as hata:
            hata_goster(self, str(hata), "Tutar hesaplanamadı")
            return
        self.tutar_etiketi.configure(text=tema.para(k.toplam_tutar))
        indirim = " · %10 indirim uygulandı" if k.gun_sayisi() >= 7 else ""
        self.tutar_aciklama.configure(text=f"{k.gun_sayisi()} gün{indirim}")

    def __detay_ac(self):
        if self.secili is None:
            self.bildir("Önce tablodan bir kiralama seçin.", "bilgi")
            return
        KiralamaDetayPenceresi(self, self.db, self.secili, kapaninca=self.yenile)

    def cift_tiklandi(self, kayit_id):
        KiralamaDetayPenceresi(self, self.db, kayit_id, kapaninca=self.yenile)

    def silme_mesaji(self, s):
        return (f"#{s['id']} numaralı kiralama ({s['musteri_adi']} – {s['yat_adi']}) silinecek.\n"
                "Bu kiralamaya ait tüm ödeme kayıtları da silinir.")


# ======================================================================
class OdemelerSayfasi(CrudSayfasi):
    BASLIK = "Ödemeler"
    ACIKLAMA = "Kiralamalara ait tahsilatlar; kalan tutarı aşan ödeme kabul edilmez"
    SUTUNLAR = [("id", "#", 45), ("kiralama", "Kiralama", 80), ("musteri", "Müşteri", 150),
                ("yat", "Yat", 130), ("tutar", "Tutar", 130), ("yontem", "Yöntem", 110), ("tarih", "Tarih", 100)]
    KAYIT_ADI = "ödeme"

    def alanlari_tanimla(self):
        return [FormAlani("kiralama", "Kiralama", "secim", secenekler=lambda: [
                    secenek_metni(s["id"], f"{s['musteri_adi']} – {s['yat_adi']}")
                    for s in self.db.kiralama_listesi() if s["durum"] != "İptal"]),
                FormAlani("tutar", "Tutar (₺)", veri_tipi=float),
                FormAlani("yontem", "Ödeme yöntemi", "secim", secenekler=Odeme.YONTEMLER),
                FormAlani("tarih", "Ödeme tarihi", "tarih", zorunlu=False,
                          ipucu="Boş bırakılırsa bugün")]

    def kayitlari_getir(self):
        return self.db.odeme_listesi()

    def satir_degerleri(self, s):
        return (s["id"], f"#{s['kiralama_id']}", s["musteri_adi"], s["yat_adi"], tema.para(s["tutar"]),
                s["yontem"], s["tarih"])

    def form_degerleri(self, s):
        return {"kiralama": secenek_metni(s["kiralama_id"], f"{s['musteri_adi']} – {s['yat_adi']}"),
                "tutar": s["tutar"], "yontem": s["yontem"], "tarih": s["tarih"]}

    def nesne_olustur(self, d, kayit_id=None):
        odeme = Odeme(kiralama_id=id_coz(d["kiralama"]), tutar=d["tutar"], yontem=d["yontem"],
                      tarih=d["tarih"], id=kayit_id)
        kiralama = self.db.kiralama_getir(odeme.kiralama_id)
        kiralama.odeme_kabul_et(odeme.tutar, self.db.odenen_toplam(odeme.kiralama_id, kayit_id))
        return odeme

    def veritabanina_ekle(self, n):
        return self.db.odeme_ekle(n)

    def veritabaninda_guncelle(self, n):
        self.db.odeme_guncelle(n)

    def veritabanindan_sil(self, kayit_id):
        self.db.odeme_sil(kayit_id)

    def silme_mesaji(self, s):
        return f"{tema.para(s['tutar'])} tutarındaki ödeme kaydı silinecek."
