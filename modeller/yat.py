"""
Liman ve Yat sınıfları.
Sorumlu: 2. Üye
"""


class Liman:
    """Yatların bağlı olduğu marina."""

    def __init__(self, ad, sehir, id=None):
        self.__id = id
        self.ad = ad
        self.sehir = sehir

    @property
    def id(self):
        return self.__id

    @property
    def ad(self):
        return self.__ad

    @ad.setter
    def ad(self, deger):
        deger = (deger or "").strip()
        if len(deger) < 2:
            raise ValueError("Marina adı en az 2 karakter olmalıdır.")
        self.__ad = deger

    @property
    def sehir(self):
        return self.__sehir

    @sehir.setter
    def sehir(self, deger):
        deger = (deger or "").strip()
        if len(deger) < 2:
            raise ValueError("Şehir adı en az 2 karakter olmalıdır.")
        self.__sehir = deger

    def __str__(self):
        return f"{self.ad} ({self.sehir})"


class Yat:
    """Kiralanabilir yat."""

    # Sınıf özellikleri: tüm yatlar için ortak, veri tabanındaki CHECK kısıtıyla aynı
    TIPLER = ["Motor Yat", "Yelkenli", "Katamaran", "Gulet"]
    DURUMLAR = ["Müsait", "Bakımda"]

    def __init__(self, ad, tip, kapasite, uzunluk, gunluk_fiyat, liman_id, durum="Müsait", id=None):
        self.__id = id
        self.ad = ad
        self.tip = tip
        self.kapasite = kapasite
        self.uzunluk = uzunluk
        self.gunluk_fiyat = gunluk_fiyat
        self.liman_id = liman_id
        self.durum = durum

    @property
    def id(self):
        return self.__id

    # ---------- ad ----------
    @property
    def ad(self):
        return self.__ad

    @ad.setter
    def ad(self, deger):
        deger = (deger or "").strip()
        if deger == "":
            raise ValueError("Yat adı boş bırakılamaz.")
        self.__ad = deger

    # ---------- tip ----------
    @property
    def tip(self):
        return self.__tip

    @tip.setter
    def tip(self, deger):
        if deger not in Yat.TIPLER:
            raise ValueError("Yat tipi şunlardan biri olmalıdır: " + ", ".join(Yat.TIPLER))
        self.__tip = deger

    # ---------- kapasite ----------
    @property
    def kapasite(self):
        return self.__kapasite

    @kapasite.setter
    def kapasite(self, deger):
        deger = int(deger)
        if deger < 1 or deger > 50:
            raise ValueError("Kapasite 1 ile 50 kişi arasında olmalıdır.")
        self.__kapasite = deger

    # ---------- uzunluk ----------
    @property
    def uzunluk(self):
        return self.__uzunluk

    @uzunluk.setter
    def uzunluk(self, deger):
        deger = float(deger)
        if deger <= 0:
            raise ValueError("Uzunluk 0'dan büyük olmalıdır.")
        self.__uzunluk = deger

    # ---------- gunluk_fiyat ----------
    @property
    def gunluk_fiyat(self):
        return self.__gunluk_fiyat

    @gunluk_fiyat.setter
    def gunluk_fiyat(self, deger):
        deger = float(deger)
        if deger <= 0:
            raise ValueError("Günlük fiyat 0'dan büyük olmalıdır.")
        self.__gunluk_fiyat = deger

    # ---------- liman_id ----------
    @property
    def liman_id(self):
        return self.__liman_id

    @liman_id.setter
    def liman_id(self, deger):
        if deger is None:
            raise ValueError("Lütfen bir liman seçin.")
        self.__liman_id = deger

    # ---------- durum ----------
    @property
    def durum(self):
        return self.__durum

    @durum.setter
    def durum(self, deger):
        if deger not in Yat.DURUMLAR:
            raise ValueError("Durum 'Müsait' veya 'Bakımda' olmalıdır.")
        self.__durum = deger

    # ---------- iş metotları ----------
    def kiralanabilir_mi(self):
        return self.durum == "Müsait"

    def kiralama_bedeli(self, gun_sayisi):
        return self.gunluk_fiyat * gun_sayisi
