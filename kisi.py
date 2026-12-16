"""
Kişi Sınıfları : üst sınıf == Kisi
                alt sınıflar == Müsteri ve Kaptan
Sorumlu :Basri Öztürk
"""

class Kisi:
    def __init__(self, ad, soyad, telefon, eposta="", id=None):
        self.ad = ad
        self.soyad = soyad
        self.telefon = telefon
        self.eposta = eposta
        self.__id = id

    @property
    def ad(self):
        return self.__ad

    @ad.setter
    def ad(self, deger):
        self.__ad = self._isim_kontrol(deger, "Ad")


    @property
    def soyad(self):
        return self.__soyad

    @soyad.setter
    def soyad(self, deger):
        self.__soyad = self._isim_kontrol(deger, "Soyad")



    @property
    def telefon(self):return self.__telefon

    @telefon.setter
    def telefon(self,deger):
        deger = str(deger).replace(" ","")
        if not deger.isdigit() or len(deger)<10 or len(deger)>11:
            raise ValueError("Telefon numaranız 11 haneli ve yalnızca rakam içermelidir")
        self.__telefon = deger



    @property
    def eposta(self):return self.__eposta

    @eposta.setter
    def eposta(self,deger):
        deger = (deger or "").strip()
        if deger != "" and ("@" not in deger or "." not in deger):
            raise ValueError("Geçerli bir e-posta adresi giriniz !")
        self.__eposta = deger



    @property
    def id(self):return self.__id



    def _isim_kontrol(self, deger, ad_soyad):
        deger = (deger or "").strip()
        if len(deger)<2:
            raise ValueError(f"{ad_soyad} minimum iki karakterli olmalıdır !!!")
        for harf in deger:
            if harf.isdigit():
                raise ValueError(f"{ad_soyad} rakam içeremez !!!")
        return deger


    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def rol(self):
        raise NotImplementedError("rol() metodu alt sınıfta yazılmalıdır.")

    def __str__(self):
        return f"{self.ad} {self.soyad}"

class Musteri(Kisi):

    def __init__(self, ad, soyad, telefon, eposta, tc_no, id=None):
        super().__init__(ad, soyad, telefon, eposta, id)
        self.tc_no = tc_no

    @property
    def tc_no(self):return self.__tc_no

    @tc_no.setter
    def tc_no(self,deger):
        deger = str(deger).strip()
        if len(deger) != 11 or not deger.isdigit():
            raise ValueError("TC kimlik numarası 11 haneli olmalıdır ve yalızca rakam içermelidir.")
        if deger[0] == "0":
            raise ValueError("TC kimlik numarası 0 ile başlayamaz.")
        self.__tc_no = deger

    def rol(self):
        return "Müşteri"

class Kaptan(Kisi):

    def __init__(self, ad, soyad, telefon, eposta, lisans_no, deneyim_yili, gunluk_ucret, id=None):
        super().__init__(ad, soyad, telefon, eposta, id)
        self.lisans_no = lisans_no
        self.deneyim_yili = deneyim_yili
        self.gunluk_ucret = gunluk_ucret

    @property
    def lisans_no(self):
        return self.__lisans_no

    @lisans_no.setter
    def lisans_no(self,deger):
        deger = str(deger or "").strip()
        if deger == "":
            raise ValueError("Lisans numarası boş bırakılamaz !!!")
        self.__lisans_no = deger.upper()

    @property
    def deneyim_yili(self):
        return self.__deneyim_yili

    @deneyim_yili.setter
    def deneyim_yili(self,deger):
        deger = int(deger)
        if deger < 0 or deger > 60:
            raise ValueError("Deneyim yılı 0 ile 60 yıl arasında olmalıdır.")
        self.__deneyim_yili = deger

    @property
    def gunluk_ucret(self):
        return self.__gunluk_ucret

    @gunluk_ucret.setter
    def gunluk_ucret(self,deger):
        deger = float(deger)
        if deger <= 0:
            raise ValueError("Günlük ücret 0'dan büyük olmalıdır !!!")
        self.__gunluk_ucret = deger

    def ucret_hesapla(self, gun_sayisi):
        return self.gunluk_ucret * gun_sayisi

    def rol(self):
        return "Kaptan"