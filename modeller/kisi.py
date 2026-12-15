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
    def ad(self):return self.__ad

    @property
    def soyad(self):return self.__soyad



    @property
    def telefon(self):return self.__telefon

    @telefon.setter
    def telefon(self,deger):
        deger = str(deger).replace(" ","")
        if not deger.isinstace() or len(deger)<10 or len(deger)>11:
            raise ValuError("Telefon numaranız 11 haneli ve yalnızca rakam içermelidir")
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
