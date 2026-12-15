"""Uygulamanın ana penceresi: sol menü + sayfalar arasında geçiş + açık/koyu tema."""

import customtkinter as ctk

from arayuz import tema
from arayuz.bilesenler import yazi, ttk_stil_uygula, Tablo, onay_al
from arayuz.panel_sayfasi import PanelSayfasi
from arayuz.sayfalar import (LimanlarSayfasi, YatlarSayfasi, MusterilerSayfasi, KaptanlarSayfasi,
                             KiralamalarSayfasi, OdemelerSayfasi)


class AnaPencere(ctk.CTk):
    MENU = [("panel", "📊   Gösterge Paneli"),
            ("kiralamalar", "📅   Kiralamalar"),
            ("odemeler", "💳   Ödemeler"),
            ("yatlar", "⛵   Yat Filosu"),
            ("musteriler", "👤   Müşteriler"),
            ("kaptanlar", "⚓   Kaptanlar"),
            ("limanlar", "📍   Limanlar")]

    def __init__(self, db, kullanici_adi):
        super().__init__()
        self.db = db
        self.cikis_yapildi = False
        self.title(f"{tema.UYGULAMA_ADI} — {tema.UYGULAMA_ALT_BASLIK}")
        self.geometry("1280x720")
        self.minsize(1100, 640)
        self.after(0, lambda: self.state("zoomed"))   # açılışta ekranı kaplar
        self.configure(fg_color=tema.ARKA_PLAN)
        ttk_stil_uygula(ctk.get_appearance_mode())

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.__kenar_cubugu(kullanici_adi)

        self.icerik = ctk.CTkFrame(self, fg_color="transparent")
        self.icerik.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        self.icerik.grid_columnconfigure(0, weight=1)
        self.icerik.grid_rowconfigure(0, weight=1)

        self.sayfalar = {
            "panel": PanelSayfasi(self.icerik, db, kullanici_adi),
            "kiralamalar": KiralamalarSayfasi(self.icerik, db),
            "odemeler": OdemelerSayfasi(self.icerik, db),
            "yatlar": YatlarSayfasi(self.icerik, db),
            "musteriler": MusterilerSayfasi(self.icerik, db),
            "kaptanlar": KaptanlarSayfasi(self.icerik, db),
            "limanlar": LimanlarSayfasi(self.icerik, db),
        }
        self.etkin = None
        self.goster("panel")

    def __kenar_cubugu(self, kullanici_adi):
        kenar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=tema.KENAR_CUBUGU)
        kenar.grid(row=0, column=0, sticky="nsw")
        kenar.grid_propagate(False)
        kenar.pack_propagate(False)

        logo = ctk.CTkFrame(kenar, fg_color="transparent")
        logo.pack(fill="x", padx=22, pady=(26, 30))
        ctk.CTkLabel(logo, text="⛵", font=yazi(26), width=46, height=46, corner_radius=12,
                     fg_color=tema.VURGU_KOYU, text_color="#FFFFFF").pack(side="left")
        metin = ctk.CTkFrame(logo, fg_color="transparent")
        metin.pack(side="left", padx=12)
        ctk.CTkLabel(metin, text=tema.UYGULAMA_ADI, font=yazi(18, True), text_color="#FFFFFF",
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(metin, text="Yat Kiralama", font=yazi(12), text_color=tema.KENAR_YAZI_SOLUK,
                     anchor="w").pack(fill="x")

        ctk.CTkLabel(kenar, text="MENÜ", font=yazi(11, True), text_color=tema.KENAR_YAZI_SOLUK,
                     anchor="w").pack(fill="x", padx=26, pady=(0, 6))
        self.menu_dugmeleri = {}
        for anahtar, etiket in self.MENU:
            d = ctk.CTkButton(kenar, text=etiket, anchor="w", height=42, corner_radius=10,
                              font=yazi(14), fg_color="transparent", text_color=tema.KENAR_YAZI,
                              hover_color=tema.KENAR_SECILI, command=lambda a=anahtar: self.goster(a))
            d.pack(fill="x", padx=14, pady=2)
            self.menu_dugmeleri[anahtar] = d

        alt = ctk.CTkFrame(kenar, fg_color="transparent")
        alt.pack(side="bottom", fill="x", padx=16, pady=20)
        self.tema_anahtari = ctk.CTkSwitch(alt, text="Koyu tema", font=yazi(13), text_color=tema.KENAR_YAZI,
                                           progress_color=tema.VURGU, command=self.__tema_degistir)
        self.tema_anahtari.pack(anchor="w", padx=8, pady=(0, 14))
        if ctk.get_appearance_mode() == "Dark":
            self.tema_anahtari.select()
        kullanici = ctk.CTkFrame(alt, fg_color=tema.KENAR_SECILI, corner_radius=12)
        kullanici.pack(fill="x")
        ctk.CTkLabel(kullanici, text=kullanici_adi[:1].upper(), width=36, height=36, corner_radius=18,
                     fg_color=tema.VURGU_KOYU, text_color="#FFFFFF", font=yazi(15, True)).pack(
            side="left", padx=10, pady=10)
        ctk.CTkLabel(kullanici, text=kullanici_adi, font=yazi(13, True), text_color="#FFFFFF",
                     anchor="w").pack(side="left", fill="x", expand=True)
        ctk.CTkButton(kullanici, text="⏻", width=34, height=34, corner_radius=8, font=yazi(15),
                      fg_color="transparent", hover_color=tema.KENAR_CUBUGU, text_color=tema.KENAR_YAZI,
                      command=self.__cikis).pack(side="right", padx=8)

    def goster(self, anahtar):
        if self.etkin:
            self.sayfalar[self.etkin].grid_forget()
            self.menu_dugmeleri[self.etkin].configure(fg_color="transparent", font=yazi(14))
        self.etkin = anahtar
        sayfa = self.sayfalar[anahtar]
        sayfa.grid(row=0, column=0, sticky="nsew")
        self.menu_dugmeleri[anahtar].configure(fg_color=tema.KENAR_SECILI, font=yazi(14, True))
        sayfa.yenile()

    def __tema_degistir(self):
        mod = "Dark" if self.tema_anahtari.get() else "Light"
        ctk.set_appearance_mode(mod)
        ttk_stil_uygula(mod)
        for sayfa in self.sayfalar.values():
            for tablo in self.__tablolari_bul(sayfa):
                tablo.renkleri_guncelle(mod)
        self.after(50, self.sayfalar["panel"].grafik.ciz)

    def __tablolari_bul(self, bilesen):
        for cocuk in bilesen.winfo_children():
            if isinstance(cocuk, Tablo):
                yield cocuk
            else:
                yield from self.__tablolari_bul(cocuk)

    def __cikis(self):
        if onay_al(self, "Oturumunuz kapatılacak ve giriş ekranına döneceksiniz.",
                   "Çıkış yapılsın mı?", "Çıkış Yap"):
            self.cikis_yapildi = True
            self.destroy()
