"""Bir kiralamanın özetini, ödeme durumunu ve ödeme geçmişini gösteren ayrı pencere."""

import customtkinter as ctk

from arayuz import tema
from arayuz.bilesenler import Tablo, yazi, birincil_dugme, hata_goster, Bildirim
from modeller.kiralama import Odeme
from veritabani import VeriTabaniHatasi


class KiralamaDetayPenceresi(ctk.CTkToplevel):
    def __init__(self, ana, db, kiralama_id, kapaninca=None):
        super().__init__(ana)
        self.db = db
        self.kiralama_id = kiralama_id
        self.kapaninca = kapaninca
        self.title(f"Kiralama #{kiralama_id} — Detay")
        self.geometry("760x640")
        self.minsize(680, 560)
        self.configure(fg_color=tema.ARKA_PLAN)
        self.transient(ana.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self.__kapat)
        self.__arayuzu_kur()
        self.yenile()
        self.after(20, self.__odaklan)

    def __odaklan(self):
        self.grab_set()
        self.focus_force()

    def __arayuzu_kur(self):
        govde = ctk.CTkFrame(self, fg_color="transparent")
        govde.pack(fill="both", expand=True, padx=24, pady=20)

        self.baslik = ctk.CTkLabel(govde, text="", font=yazi(22, True), text_color=tema.YAZI, anchor="w")
        self.baslik.pack(fill="x")
        self.alt_baslik = ctk.CTkLabel(govde, text="", font=yazi(13), text_color=tema.YAZI_SOLUK, anchor="w")
        self.alt_baslik.pack(fill="x", pady=(0, 14))

        # Özet kartları
        kartlar = ctk.CTkFrame(govde, fg_color="transparent")
        kartlar.pack(fill="x")
        kartlar.grid_columnconfigure((0, 1, 2), weight=1, uniform="k")
        self.ozet = {}
        for sutun, (anahtar, baslik, renk) in enumerate([("toplam", "Toplam Tutar", tema.YAZI),
                                                         ("odenen", "Ödenen", tema.BASARI),
                                                         ("kalan", "Kalan", tema.UYARI)]):
            kart = ctk.CTkFrame(kartlar, fg_color=tema.KART, corner_radius=14, border_width=1,
                                border_color=tema.KART_KENAR)
            kart.grid(row=0, column=sutun, sticky="ew", padx=(0 if sutun == 0 else 6, 0 if sutun == 2 else 6))
            ctk.CTkLabel(kart, text=baslik, font=yazi(12, True), text_color=tema.YAZI_SOLUK).pack(
                anchor="w", padx=16, pady=(12, 0))
            self.ozet[anahtar] = ctk.CTkLabel(kart, text="", font=yazi(20, True), text_color=renk)
            self.ozet[anahtar].pack(anchor="w", padx=16, pady=(0, 12))

        self.ilerleme = ctk.CTkProgressBar(govde, height=10, corner_radius=5, progress_color=tema.BASARI)
        self.ilerleme.pack(fill="x", pady=(14, 2))
        self.ilerleme_metni = ctk.CTkLabel(govde, text="", font=yazi(12), text_color=tema.YAZI_SOLUK, anchor="w")
        self.ilerleme_metni.pack(fill="x")

        # Bilgi satırları
        self.bilgi = ctk.CTkLabel(govde, text="", font=yazi(13), text_color=tema.YAZI, justify="left", anchor="w")
        self.bilgi.pack(fill="x", pady=(10, 10))

        # Hızlı ödeme ekleme
        satir = ctk.CTkFrame(govde, fg_color=tema.KART, corner_radius=14, border_width=1,
                             border_color=tema.KART_KENAR)
        satir.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(satir, text="Hızlı ödeme al", font=yazi(13, True), text_color=tema.YAZI).pack(
            side="left", padx=(16, 12), pady=12)
        self.tutar = ctk.CTkEntry(satir, width=150, height=36, placeholder_text="Tutar (₺)",
                                  fg_color=tema.GIRIS_ALANI, border_color=tema.KART_KENAR)
        self.tutar.pack(side="left", padx=(0, 8))
        self.yontem = ctk.CTkComboBox(satir, values=Odeme.YONTEMLER, state="readonly", width=150, height=36,
                                      fg_color=tema.GIRIS_ALANI, border_color=tema.KART_KENAR,
                                      button_color=tema.VURGU_KOYU)
        self.yontem.set(Odeme.YONTEMLER[0])
        self.yontem.pack(side="left", padx=(0, 8))
        self.kalani_doldur = ctk.CTkButton(satir, text="Kalanı yaz", width=90, height=36, fg_color="transparent",
                                           border_width=1, border_color=tema.KART_KENAR, text_color=tema.YAZI,
                                           hover_color=tema.GIRIS_ALANI, command=self.__kalani_yaz)
        self.kalani_doldur.pack(side="left", padx=(0, 8))
        birincil_dugme(satir, "Ödeme Ekle", self.__odeme_ekle, width=120).pack(side="right", padx=16)

        ctk.CTkLabel(govde, text="Ödeme geçmişi", font=yazi(14, True), text_color=tema.YAZI,
                     anchor="w").pack(fill="x", pady=(0, 6))
        self.tablo = Tablo(govde, [("id", "#", 50), ("tarih", "Tarih", 120), ("yontem", "Yöntem", 150),
                                   ("tutar", "Tutar", 160)])
        self.tablo.pack(fill="both", expand=True)

    def yenile(self):
        satir = next((s for s in self.db.kiralama_listesi() if s["id"] == self.kiralama_id), None)
        if satir is None:
            self.__kapat()
            return
        self.kiralama = satir["nesne"]
        odenen = satir["odenen"]
        kalan = self.kiralama.kalan_tutar(odenen)
        self.kalan = kalan

        self.baslik.configure(text=f"{satir['yat_adi']}  ·  {satir['musteri_adi']}")
        self.alt_baslik.configure(text=f"Kiralama #{self.kiralama.id}  ·  {self.kiralama.durum}  ·  "
                                       f"Ödeme durumu: {self.kiralama.odeme_durumu(odenen)}")
        self.ozet["toplam"].configure(text=tema.para(self.kiralama.toplam_tutar))
        self.ozet["odenen"].configure(text=tema.para(odenen))
        self.ozet["kalan"].configure(text=tema.para(kalan))
        oran = odenen / self.kiralama.toplam_tutar if self.kiralama.toplam_tutar else 1
        self.ilerleme.set(min(oran, 1))
        self.ilerleme_metni.configure(text=f"Tahsilat oranı: %{oran * 100:.0f}")
        self.bilgi.configure(text=(
            f"📅  {self.kiralama.baslangic.strftime('%d.%m.%Y')} → {self.kiralama.bitis.strftime('%d.%m.%Y')}"
            f"   ({self.kiralama.gun_sayisi()} gün)\n"
            f"👥  {self.kiralama.kisi_sayisi} kişi        ⚓  Kaptan: {satir['kaptan_adi']}"))

        self.tablo.doldur([(o["id"], (o["id"], o["tarih"], o["yontem"], tema.para(o["tutar"])), None)
                           for o in self.db.odeme_listesi(self.kiralama_id)])

    def __kalani_yaz(self):
        self.tutar.delete(0, "end")
        self.tutar.insert(0, f"{self.kalan:.2f}")

    def __odeme_ekle(self):
        try:
            metin = self.tutar.get().strip().replace(",", ".")
            if not metin:
                raise ValueError("Tutar alanı boş bırakılamaz.")
            try:
                tutar = float(metin)
            except ValueError:
                raise ValueError("Tutar alanına sayısal bir değer girilmelidir.") from None
            odeme = Odeme(kiralama_id=self.kiralama_id, tutar=tutar, yontem=self.yontem.get())
            self.kiralama.odeme_kabul_et(odeme.tutar, self.db.odenen_toplam(self.kiralama_id))
            self.db.odeme_ekle(odeme)
        except (ValueError, TypeError) as hata:
            hata_goster(self, str(hata), "Geçersiz ödeme")
            return
        except VeriTabaniHatasi as hata:
            hata_goster(self, str(hata))
            return
        self.tutar.delete(0, "end")
        self.yenile()
        Bildirim(self, "Ödeme kaydedildi.")

    def __kapat(self):
        self.grab_release()
        self.destroy()
        if self.kapaninca:
            self.kapaninca()
