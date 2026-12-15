"""Kullanıcı giriş penceresi."""

import customtkinter as ctk

from arayuz import tema
from arayuz.bilesenler import yazi, birincil_dugme
from veritabani import VeriTabaniHatasi


class GirisPenceresi(ctk.CTk):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.kullanici = None
        self.deneme = 0
        self.title(f"{tema.UYGULAMA_ADI} — Giriş")
        self.geometry("900x560")
        self.resizable(False, False)
        self.configure(fg_color=tema.ARKA_PLAN)
        self.grid_columnconfigure((0, 1), weight=1, uniform="yari")
        self.grid_rowconfigure(0, weight=1)
        self.__tanitim_paneli()
        self.__form_paneli()
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 900) // 2
        y = (self.winfo_screenheight() - 560) // 3
        self.geometry(f"900x560+{x}+{y}")

    def __tanitim_paneli(self):
        panel = ctk.CTkFrame(self, corner_radius=0, fg_color=tema.KENAR_CUBUGU)
        panel.grid(row=0, column=0, sticky="nsew")
        ic = ctk.CTkFrame(panel, fg_color="transparent")
        ic.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(ic, text="⛵", font=yazi(56), width=110, height=110, corner_radius=28,
                     fg_color=tema.VURGU_KOYU, text_color="#FFFFFF").pack()
        ctk.CTkLabel(ic, text=tema.UYGULAMA_ADI, font=yazi(34, True), text_color="#FFFFFF").pack(pady=(22, 0))
        ctk.CTkLabel(ic, text=tema.UYGULAMA_ALT_BASLIK, font=yazi(15), text_color=tema.KENAR_YAZI).pack()
        ozellikler = ("✓  Yat filosu ve liman yönetimi\n"
                      "✓  Çakışma kontrollü rezervasyon\n"
                      "✓  Kaptan ataması ve otomatik fiyat\n"
                      "✓  Ödeme ve tahsilat takibi")
        ctk.CTkLabel(ic, text=ozellikler, font=yazi(13), text_color=tema.KENAR_YAZI_SOLUK,
                     justify="left").pack(pady=(28, 0))

    def __form_paneli(self):
        panel = ctk.CTkFrame(self, fg_color="transparent")
        panel.grid(row=0, column=1, sticky="nsew")
        form = ctk.CTkFrame(panel, fg_color="transparent", width=320)
        form.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(form, text="Tekrar hoş geldiniz", font=yazi(26, True), text_color=tema.YAZI,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(form, text="Devam etmek için hesabınıza giriş yapın", font=yazi(13),
                     text_color=tema.YAZI_SOLUK, anchor="w").pack(fill="x", pady=(0, 26))

        ctk.CTkLabel(form, text="Kullanıcı adı", font=yazi(12, True), text_color=tema.YAZI_SOLUK,
                     anchor="w").pack(fill="x")
        self.kullanici_adi = self.__giris(form, "admin")
        ctk.CTkLabel(form, text="Şifre", font=yazi(12, True), text_color=tema.YAZI_SOLUK,
                     anchor="w").pack(fill="x", pady=(14, 0))
        self.sifre = self.__giris(form, "••••••••", gizli=True)

        self.goster = ctk.CTkCheckBox(form, text="Şifreyi göster", font=yazi(12), text_color=tema.YAZI_SOLUK,
                                      checkbox_width=18, checkbox_height=18, border_width=1,
                                      fg_color=tema.VURGU, command=self.__sifre_goster)
        self.goster.pack(anchor="w", pady=(10, 0))

        self.hata = ctk.CTkLabel(form, text="", font=yazi(12), text_color=tema.TEHLIKE, anchor="w",
                                 height=22)
        self.hata.pack(fill="x", pady=(10, 4))
        birincil_dugme(form, "Giriş Yap", self.__giris_yap, width=320, height=44).pack(fill="x")
        ctk.CTkLabel(form, text="Demo hesabı:  admin  /  admin123", font=yazi(12),
                     text_color=tema.YAZI_SOLUK).pack(pady=(18, 0))

        self.bind("<Return>", lambda _e: self.__giris_yap())
        self.after(100, self.kullanici_adi.focus_set)

    @staticmethod
    def __giris(ana, ipucu, gizli=False):
        alan = ctk.CTkEntry(ana, width=320, height=42, corner_radius=10, border_width=1,
                            border_color=tema.KART_KENAR, fg_color=tema.KART, placeholder_text=ipucu,
                            font=yazi(14), show="•" if gizli else "")
        alan.pack(fill="x", pady=(4, 0))
        return alan

    def __sifre_goster(self):
        self.sifre.configure(show="" if self.goster.get() else "•")

    def __giris_yap(self):
        kullanici_adi = self.kullanici_adi.get().strip()
        sifre = self.sifre.get()
        if not kullanici_adi or not sifre:
            self.hata.configure(text="Kullanıcı adı ve şifre boş bırakılamaz.")
            return
        try:
            ad_soyad = self.db.kullanici_dogrula(kullanici_adi, sifre)
        except VeriTabaniHatasi as hata:
            self.hata.configure(text=str(hata))
            return
        if ad_soyad is None:
            self.deneme += 1
            self.hata.configure(text=f"Kullanıcı adı veya şifre hatalı. (Deneme: {self.deneme})")
            self.sifre.delete(0, "end")
            return
        self.kullanici = ad_soyad
        self.destroy()
