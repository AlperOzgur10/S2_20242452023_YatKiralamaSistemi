"""
Kiralama ve Odeme sınıfları (iş kuralları).
Sorumlu: 3. Üye
"""

from datetime import date


def tarihe_cevir(deger, alan_adi):
    """'YYYY-AA-GG' metnini veya date nesnesini date nesnesine çevirir."""
    if isinstance(deger, date):
        return deger
    try:
        return date.fromisoformat(str(deger).strip())
    except ValueError:
        raise ValueError(f"{alan_adi} YYYY-AA-GG biçiminde olmalıdır (ör. 2027-06-01).") from None


class Kiralama:
    """Bir müşterinin bir yatı belirli tarihler arasında kiralaması."""

    DURUMLAR = ["Aktif", "Tamamlandı", "İptal"]
    INDIRIM_GUN = 7        # bu kadar gün ve üzerinde indirim uygulanır
    INDIRIM_ORANI = 0.10   # %10

    def __init__(self, musteri_id, yat_id, baslangic, bitis, kisi_sayisi,
                 kaptan_id=None, toplam_tutar=0.0, durum="Aktif", id=None):
        self.__id = id
        self.musteri_id = musteri_id
        self.yat_id = yat_id
        self.kaptan_id = kaptan_id
        # Tarihler birlikte kontrol edildiği için önce ikisi de çevrilir
        self.__baslangic = tarihe_cevir(baslangic, "Başlangıç tarihi")
        self.bitis = bitis
        self.kisi_sayisi = kisi_sayisi
        self.toplam_tutar = toplam_tutar
        self.durum = durum

    @property
    def id(self):
        return self.__id

    # ---------- musteri_id / yat_id / kaptan_id ----------
    @property
    def musteri_id(self):
        return self.__musteri_id

    @musteri_id.setter
    def musteri_id(self, deger):
        if deger is None:
            raise ValueError("Lütfen bir müşteri seçin.")
        self.__musteri_id = deger

    @property
    def yat_id(self):
        return self.__yat_id

    @yat_id.setter
    def yat_id(self, deger):
        if deger is None:
            raise ValueError("Lütfen bir yat seçin.")
        self.__yat_id = deger

    @property
    def kaptan_id(self):
        return self.__kaptan_id

    @kaptan_id.setter
    def kaptan_id(self, deger):
        self.__kaptan_id = deger   # None olabilir: kaptansız kiralama

    # ---------- tarihler ----------
    @property
    def baslangic(self):
        return self.__baslangic

    @baslangic.setter
    def baslangic(self, deger):
        deger = tarihe_cevir(deger, "Başlangıç tarihi")
        if self.__bitis <= deger:
            raise ValueError("Bitiş tarihi, başlangıç tarihinden sonra olmalıdır.")
        self.__baslangic = deger

    @property
    def bitis(self):
        return self.__bitis

    @bitis.setter
    def bitis(self, deger):
        deger = tarihe_cevir(deger, "Bitiş tarihi")
        if deger <= self.__baslangic:
            raise ValueError("Bitiş tarihi, başlangıç tarihinden sonra olmalıdır.")
        self.__bitis = deger

    # ---------- kisi_sayisi / toplam_tutar / durum ----------
    @property
    def kisi_sayisi(self):
        return self.__kisi_sayisi

    @kisi_sayisi.setter
    def kisi_sayisi(self, deger):
        deger = int(deger)
        if deger < 1:
            raise ValueError("Kişi sayısı en az 1 olmalıdır.")
        self.__kisi_sayisi = deger

    @property
    def toplam_tutar(self):
        return self.__toplam_tutar

    @toplam_tutar.setter
    def toplam_tutar(self, deger):
        deger = float(deger)
        if deger < 0:
            raise ValueError("Toplam tutar negatif olamaz.")
        self.__toplam_tutar = deger

    @property
    def durum(self):
        return self.__durum

    @durum.setter
    def durum(self, deger):
        if deger not in Kiralama.DURUMLAR:
            raise ValueError("Durum 'Aktif', 'Tamamlandı' veya 'İptal' olmalıdır.")
        self.__durum = deger

    # ---------- iş kuralları ----------
    def gun_sayisi(self):
        return (self.bitis - self.baslangic).days

    def tutar_hesapla(self, yat, kaptan=None):
        """Yat ve (varsa) kaptan ücretinden toplam tutarı hesaplar ve kaydeder."""
        if self.durum == "Aktif" and not yat.kiralanabilir_mi():
            raise ValueError(f"{yat.ad} yatı bakımda olduğu için kiralanamaz.")
        if self.kisi_sayisi > yat.kapasite:
            raise ValueError(f"{yat.ad} yatının kapasitesi {yat.kapasite} kişidir; "
                             f"{self.kisi_sayisi} kişi kabul edilemez.")
        gun = self.gun_sayisi()
        tutar = yat.kiralama_bedeli(gun)
        if kaptan is not None:
            tutar = tutar + kaptan.ucret_hesapla(gun)
        if gun >= Kiralama.INDIRIM_GUN:
            tutar = tutar * (1 - Kiralama.INDIRIM_ORANI)
        self.toplam_tutar = round(tutar, 2)
        return self.toplam_tutar

    def cakisma_kontrol(self, diger_kiralamalar):
        """Aynı yatın başka bir kiralamasıyla tarihler çakışıyorsa hata fırlatır."""
        if self.durum == "İptal":
            return
        for diger in diger_kiralamalar:
            if self.id is not None and diger.id == self.id:
                continue   # kendisiyle karşılaştırılmaz (güncelleme durumu)
            if diger.durum == "İptal":
                continue
            if self.baslangic < diger.bitis and diger.baslangic < self.bitis:
                raise ValueError(f"Bu yat {diger.baslangic} – {diger.bitis} tarihleri "
                                 "arasında zaten kiralanmış.")

    def kalan_tutar(self, odenen):
        kalan = self.toplam_tutar - odenen
        if kalan < 0:
            return 0.0
        return kalan

    def odeme_durumu(self, odenen):
        if self.durum == "İptal":
            return "—"
        if odenen >= self.toplam_tutar:
            return "Ödendi"
        if odenen > 0:
            return "Kısmi"
        return "Bekliyor"

    def odeme_kabul_et(self, tutar, odenen):
        """Yeni bir ödemenin alınıp alınamayacağını kontrol eder."""
        if self.durum == "İptal":
            raise ValueError("İptal edilmiş kiralama için ödeme alınamaz.")
        kalan = self.kalan_tutar(odenen)
        if tutar > kalan + 0.009:   # kuruş yuvarlama payı
            # 1,234.50 -> 1.234,50 (Türkçe para biçimi)
            metin = f"{kalan:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            raise ValueError(f"Bu kiralama için kalan tutar {metin} ₺; daha fazlası alınamaz.")


class Odeme:
    """Bir kiralamaya yapılan ödeme (tahsilat)."""

    YONTEMLER = ["Nakit", "Kredi Kartı", "Havale/EFT"]

    def __init__(self, kiralama_id, tutar, yontem, tarih=None, id=None):
        self.__id = id
        self.kiralama_id = kiralama_id
        self.tutar = tutar
        self.yontem = yontem
        self.tarih = tarih

    @property
    def id(self):
        return self.__id

    @property
    def kiralama_id(self):
        return self.__kiralama_id

    @kiralama_id.setter
    def kiralama_id(self, deger):
        if deger is None:
            raise ValueError("Lütfen bir kiralama seçin.")
        self.__kiralama_id = deger

    @property
    def tutar(self):
        return self.__tutar

    @tutar.setter
    def tutar(self, deger):
        deger = float(deger)
        if deger <= 0:
            raise ValueError("Ödeme tutarı 0'dan büyük olmalıdır.")
        self.__tutar = deger

    @property
    def yontem(self):
        return self.__yontem

    @yontem.setter
    def yontem(self, deger):
        if deger not in Odeme.YONTEMLER:
            raise ValueError("Ödeme yöntemi şunlardan biri olmalıdır: " + ", ".join(Odeme.YONTEMLER))
        self.__yontem = deger

    @property
    def tarih(self):
        return self.__tarih

    @tarih.setter
    def tarih(self, deger):
        if deger is None or deger == "":
            deger = date.today()
        deger = tarihe_cevir(deger, "Ödeme tarihi")
        if deger > date.today():
            raise ValueError("Ödeme tarihi ileri bir tarih olamaz.")
        self.__tarih = deger
