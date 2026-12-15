"""
Tüm kayıt yönetimi sayfalarının (Yatlar, Müşteriler, Kaptanlar...) ortak iskeleti.

Ekle / Listele / Güncelle / Sil akışı burada BİR KEZ yazılır; alt sınıflar yalnızca
sütunları, form alanlarını ve hangi model/veri tabanı metodunun çağrılacağını belirtir.
"""

import customtkinter as ctk

from arayuz import tema
from arayuz.bilesenler import (Tablo, Bildirim, yazi, hata_goster, onay_al,
                               birincil_dugme, ikincil_dugme, tehlike_dugme)
from veritabani import VeriTabaniHatasi


def tr_kucuk(metin):
    """Türkçe karakterleri doğru küçülterek arama yapabilmek için."""
    return str(metin).replace("I", "ı").replace("İ", "i").lower()


def secenek_metni(kayit_id, aciklama):
    return f"#{kayit_id} · {aciklama}"


def id_coz(secenek):
    """'#3 · Bodrum Marina' -> 3 ; boş veya '—' ile başlıyorsa None."""
    if not secenek or not secenek.startswith("#"):
        return None
    return int(secenek.split(" ")[0][1:])


class CrudSayfasi(ctk.CTkFrame):
    BASLIK = ""
    ACIKLAMA = ""
    SUTUNLAR = []          # [(anahtar, başlık, genişlik), ...]
    KAYIT_ADI = "kayıt"

    def __init__(self, ana, db):
        super().__init__(ana, fg_color="transparent")
        self.db = db
        self.kayitlar = []
        self.secili = None
        self.alanlar = self.alanlari_tanimla()
        self.__arayuzu_kur()

    # ---------------- Alt sınıfların dolduracağı metotlar ----------------
    def alanlari_tanimla(self):
        raise NotImplementedError

    def kayitlari_getir(self):
        raise NotImplementedError

    def satir_degerleri(self, kayit):
        raise NotImplementedError

    def form_degerleri(self, kayit):
        raise NotImplementedError

    def nesne_olustur(self, degerler, kayit_id=None):
        """Form değerlerinden model nesnesi üretir; kurala uymayan girdi ValueError fırlatır."""
        raise NotImplementedError

    def veritabanina_ekle(self, nesne):
        raise NotImplementedError

    def veritabaninda_guncelle(self, nesne):
        raise NotImplementedError

    def veritabanindan_sil(self, kayit_id):
        raise NotImplementedError

    def satir_etiketi(self, kayit):
        return None

    def silme_mesaji(self, kayit):
        return f"Seçili {self.KAYIT_ADI} kalıcı olarak silinecek."

    def ek_form_bilesenleri(self, cerceve):
        """Alt sınıf forma ek bileşen (önizleme, ek düğme vb.) eklemek isterse."""

    @staticmethod
    def kayit_id(kayit):
        return kayit.id if hasattr(kayit, "id") else kayit["id"]

    # ---------------- Arayüz ----------------
    def __arayuzu_kur(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ust = ctk.CTkFrame(self, fg_color="transparent")
        ust.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        basliklar = ctk.CTkFrame(ust, fg_color="transparent")
        basliklar.pack(side="left")
        ctk.CTkLabel(basliklar, text=self.BASLIK, font=yazi(26, True), text_color=tema.YAZI,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(basliklar, text=self.ACIKLAMA, font=yazi(13), text_color=tema.YAZI_SOLUK,
                     anchor="w").pack(fill="x")

        self.sayac = ctk.CTkLabel(ust, text="", font=yazi(12), text_color=tema.YAZI_SOLUK)
        self.sayac.pack(side="right", padx=(12, 0))
        self.arama = ctk.CTkEntry(ust, width=260, height=38, corner_radius=19, border_width=1,
                                  border_color=tema.KART_KENAR, fg_color=tema.KART,
                                  placeholder_text="🔍  Ara...", font=yazi(13))
        self.arama.pack(side="right")
        self.arama.bind("<KeyRelease>", lambda _e: self.__tabloyu_doldur())

        self.tablo = Tablo(self, self.SUTUNLAR, secim_olayi=self.__secildi, cift_tik_olayi=self.cift_tiklandi)
        self.tablo.grid(row=1, column=0, sticky="nsew", padx=(0, 16))

        kart = ctk.CTkFrame(self, width=330, fg_color=tema.KART, corner_radius=14, border_width=1,
                            border_color=tema.KART_KENAR)
        kart.grid(row=1, column=1, sticky="ns")
        kart.grid_propagate(False)
        kart.pack_propagate(False)

        baslik = ctk.CTkFrame(kart, fg_color="transparent")
        baslik.pack(fill="x", padx=20, pady=(18, 0))
        ctk.CTkLabel(baslik, text="Kayıt Bilgileri", font=yazi(16, True),
                     text_color=tema.YAZI).pack(side="left")
        self.mod_etiketi = ctk.CTkLabel(baslik, text="", font=yazi(11, True), corner_radius=10,
                                        height=24, padx=10)
        self.mod_etiketi.pack(side="right")

        dugmeler = ctk.CTkFrame(kart, fg_color="transparent")
        dugmeler.pack(side="bottom", fill="x", padx=20, pady=(8, 18))
        dugmeler.grid_columnconfigure((0, 1), weight=1)
        self.ekle_dugmesi = birincil_dugme(dugmeler, "＋  Ekle", self.__ekle)
        self.ekle_dugmesi.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        self.guncelle_dugmesi = birincil_dugme(dugmeler, "✎  Güncelle", self.__guncelle)
        self.guncelle_dugmesi.grid(row=1, column=0, sticky="ew", padx=(0, 4))
        self.sil_dugmesi = tehlike_dugme(dugmeler, "🗑  Sil", self.__sil)
        self.sil_dugmesi.grid(row=1, column=1, sticky="ew", padx=(4, 0))
        ikincil_dugme(dugmeler, "Formu Temizle", self.temizle).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        form = ctk.CTkScrollableFrame(kart, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=8, pady=(4, 0))
        for alan in self.alanlar:
            alan.olustur(form)
        self.ek_form_bilesenleri(form)
        self.__modu_ayarla()

    # ---------------- Akış ----------------
    def yenile(self):
        """Sayfa her gösterildiğinde verileri veri tabanından yeniden okur."""
        try:
            self.kayitlar = self.kayitlari_getir()
        except VeriTabaniHatasi as hata:
            hata_goster(self, str(hata))
            self.kayitlar = []
        for alan in self.alanlar:
            alan.secenekleri_yenile()
        self.__tabloyu_doldur()
        if self.secili is None or not self.__kayit_bul(self.secili):
            self.temizle()

    def __tabloyu_doldur(self):
        aranan = tr_kucuk(self.arama.get().strip())
        satirlar = []
        for kayit in self.kayitlar:
            degerler = self.satir_degerleri(kayit)
            if aranan and not any(aranan in tr_kucuk(d) for d in degerler):
                continue
            satirlar.append((self.kayit_id(kayit), degerler, self.satir_etiketi(kayit)))
        self.tablo.doldur(satirlar)
        self.sayac.configure(text=f"{len(satirlar)} / {len(self.kayitlar)} kayıt")
        if self.secili is not None and str(self.secili) in self.tablo.agac.get_children():
            self.tablo.agac.selection_set(str(self.secili))

    def __kayit_bul(self, kayit_id):
        return next((k for k in self.kayitlar if self.kayit_id(k) == kayit_id), None)

    def __secildi(self, kayit_id):
        kayit = self.__kayit_bul(kayit_id) if kayit_id is not None else None
        if kayit is None:
            return
        self.secili = kayit_id
        degerler = self.form_degerleri(kayit)
        for alan in self.alanlar:
            alan.yaz(degerler.get(alan.anahtar))
        self.__modu_ayarla()
        self.kayit_secildi(kayit)

    def kayit_secildi(self, kayit):
        """Alt sınıflar seçim sonrası ek iş yapmak isterse."""

    def cift_tiklandi(self, kayit_id):
        """Alt sınıflar satıra çift tıklanınca ek pencere açmak isterse."""

    def __modu_ayarla(self):
        if self.secili is None:
            self.mod_etiketi.configure(text="YENİ KAYIT", fg_color=tema.GIRIS_ALANI, text_color=tema.VURGU)
            self.guncelle_dugmesi.configure(state="disabled")
            self.sil_dugmesi.configure(state="disabled")
        else:
            self.mod_etiketi.configure(text=f"DÜZENLE · #{self.secili}", fg_color=tema.GIRIS_ALANI,
                                       text_color=tema.UYARI)
            self.guncelle_dugmesi.configure(state="normal")
            self.sil_dugmesi.configure(state="normal")

    def temizle(self):
        self.secili = None
        self.tablo.secimi_kaldir()
        for alan in self.alanlar:
            alan.temizle()
        self.__modu_ayarla()

    def form_oku(self):
        return {alan.anahtar: alan.oku() for alan in self.alanlar}

    def bildir(self, mesaj, tur="basari"):
        Bildirim(self.winfo_toplevel(), mesaj, tur)

    def __islem(self, is_fonksiyonu, basari_mesaji):
        """Ortak hata yönetimi: doğrulama ve veri tabanı hataları kullanıcıya gösterilir."""
        try:
            is_fonksiyonu()
        except (ValueError, TypeError) as hata:
            hata_goster(self, str(hata), "Geçersiz giriş")
            return False
        except VeriTabaniHatasi as hata:
            hata_goster(self, str(hata))
            return False
        self.yenile()
        self.bildir(basari_mesaji)
        return True

    def __ekle(self):
        def is_():
            nesne = self.nesne_olustur(self.form_oku())
            self.secili = self.veritabanina_ekle(nesne)
        self.__islem(is_, f"Yeni {self.KAYIT_ADI} eklendi.")
        self.__modu_ayarla()

    def __guncelle(self):
        if self.secili is None:
            return
        self.__islem(lambda: self.veritabaninda_guncelle(self.nesne_olustur(self.form_oku(), self.secili)),
                     f"{self.KAYIT_ADI.capitalize()} güncellendi.")

    def __sil(self):
        kayit = self.__kayit_bul(self.secili)
        if kayit is None or not onay_al(self, self.silme_mesaji(kayit)):
            return
        if self.__islem(lambda: self.veritabanindan_sil(self.secili), f"{self.KAYIT_ADI.capitalize()} silindi."):
            self.temizle()
