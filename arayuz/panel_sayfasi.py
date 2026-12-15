"""Gösterge paneli: özet sayılar, aylık ciro grafiği ve yaklaşan kiralamalar."""

import tkinter as tk
from datetime import date

import customtkinter as ctk

from arayuz import tema
from arayuz.bilesenler import IstatistikKarti, Tablo, yazi

AY_ADLARI = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


class CiroGrafigi(ctk.CTkFrame):
    """Tek seri çubuk grafik (tk.Canvas). Üzerine gelince ayın cirosu gösterilir."""

    def __init__(self, ana):
        super().__init__(ana, fg_color=tema.KART, corner_radius=14, border_width=1, border_color=tema.KART_KENAR)
        ctk.CTkLabel(self, text="Aylık Kiralama Cirosu", font=yazi(15, True), text_color=tema.YAZI,
                     anchor="w").pack(fill="x", padx=18, pady=(14, 0))
        ctk.CTkLabel(self, text="Başlangıç ayına göre, iptaller hariç", font=yazi(12),
                     text_color=tema.YAZI_SOLUK, anchor="w").pack(fill="x", padx=18)
        self.tuval = tk.Canvas(self, highlightthickness=0, height=230)
        self.tuval.pack(fill="both", expand=True, padx=14, pady=(6, 14))
        self.veriler = []
        self.tuval.bind("<Configure>", lambda _e: self.ciz())
        self.tuval.bind("<Motion>", self.__fare_hareketi)
        self.tuval.bind("<Leave>", lambda _e: self.tuval.delete("ipucu"))

    def ayarla(self, veriler):
        self.veriler = veriler
        self.ciz()

    def ciz(self):
        mod = ctk.get_appearance_mode()
        t = self.tuval
        t.delete("all")
        t.configure(bg=tema.renk(tema.KART, mod))
        g, y = t.winfo_width(), t.winfo_height()
        if g < 50 or not self.veriler:
            t.create_text(g / 2, y / 2, text="Henüz veri yok", fill=tema.renk(tema.YAZI_SOLUK, mod),
                          font=(tema.YAZI_AILESI, 11))
            return
        sol, sag, ust, alt = 56, 10, 22, 28
        en_buyuk = max(c for _, c in self.veriler) or 1
        olcek = self.__yuvarla(en_buyuk)
        izgara = tema.renk(tema.KART_KENAR, mod)
        soluk = tema.renk(tema.YAZI_SOLUK, mod)
        for i in range(5):
            deger = olcek * i / 4
            yy = alt_y = y - alt - (y - ust - alt) * i / 4
            t.create_line(sol, yy, g - sag, yy, fill=izgara, dash=(2, 4) if i else ())
            t.create_text(sol - 8, alt_y, text=self.__kisa(deger), anchor="e", fill=soluk,
                          font=(tema.YAZI_AILESI, 9))
        adim = (g - sol - sag) / len(self.veriler)
        genislik = min(44, adim * 0.55)
        renk = tema.renk(tema.VURGU, mod)
        self.cubuklar = []
        for i, (ay, ciro) in enumerate(self.veriler):
            orta = sol + adim * i + adim / 2
            yukseklik = (y - ust - alt) * ciro / olcek
            x0, x1, y0, y1 = orta - genislik / 2, orta + genislik / 2, y - alt - yukseklik, y - alt
            r = min(4, yukseklik)
            # Üst köşeleri 4px yuvarlatılmış, tabana oturan çubuk
            t.create_rectangle(x0, y0 + r, x1, y1, fill=renk, outline="")
            t.create_oval(x0, y0, x0 + 2 * r, y0 + 2 * r, fill=renk, outline="")
            t.create_oval(x1 - 2 * r, y0, x1, y0 + 2 * r, fill=renk, outline="")
            t.create_rectangle(x0 + r, y0, x1 - r, y0 + r, fill=renk, outline="")
            yil, ay_no = ay.split("-")
            t.create_text(orta, y - alt + 14, text=f"{AY_ADLARI[int(ay_no) - 1]} {yil[2:]}", fill=soluk,
                          font=(tema.YAZI_AILESI, 9))
            self.cubuklar.append((orta - adim / 2, orta + adim / 2, orta, y0, ay, ciro))

    def __fare_hareketi(self, olay):
        t = self.tuval
        t.delete("ipucu")
        mod = ctk.get_appearance_mode()
        for x0, x1, orta, ust_y, ay, ciro in getattr(self, "cubuklar", []):
            if x0 <= olay.x <= x1:
                yil, ay_no = ay.split("-")
                metin = f"{AY_ADLARI[int(ay_no) - 1]} {yil}:  {tema.para(ciro)}"
                kimlik = t.create_text(orta, ust_y - 14, text=metin, tags="ipucu",
                                       fill=tema.renk(tema.YAZI, mod), font=(tema.YAZI_AILESI, 10, "bold"))
                x_a, y_a, x_b, y_b = t.bbox(kimlik)
                kayma = max(0, 4 - x_a) - max(0, x_b - t.winfo_width() + 4)
                t.move(kimlik, kayma, 0)
                arka = t.create_rectangle(x_a - 8 + kayma, y_a - 4, x_b + 8 + kayma, y_b + 4, tags="ipucu",
                                          fill=tema.renk(tema.GIRIS_ALANI, mod),
                                          outline=tema.renk(tema.KART_KENAR, mod))
                t.tag_lower(arka, kimlik)
                break

    @staticmethod
    def __yuvarla(deger):
        """Eksen üst sınırını okunaklı bir değere yuvarlar (ör. 418500 -> 500000)."""
        us = 10 ** (len(str(int(deger))) - 1)
        for carpan in (1, 2, 2.5, 5, 10):
            if deger <= carpan * us:
                return carpan * us
        return deger

    @staticmethod
    def __kisa(deger):
        if deger >= 1_000_000:
            return f"{deger / 1_000_000:g}M"
        if deger >= 1000:
            return f"{deger / 1000:g}B"
        return f"{deger:g}"


class PanelSayfasi(ctk.CTkFrame):
    def __init__(self, ana, db, kullanici_adi):
        super().__init__(ana, fg_color="transparent")
        self.db = db
        self.grid_columnconfigure((0, 1, 2), weight=1, uniform="kart")
        self.grid_rowconfigure(3, weight=1)

        saat = date.today()
        ctk.CTkLabel(self, text=f"Hoş geldiniz, {kullanici_adi} 👋", font=yazi(26, True),
                     text_color=tema.YAZI, anchor="w").grid(row=0, column=0, columnspan=3, sticky="ew")
        ctk.CTkLabel(self, text=f"Bugün {saat.strftime('%d.%m.%Y')} · Filonuzun genel durumu",
                     font=yazi(13), text_color=tema.YAZI_SOLUK, anchor="w").grid(
            row=1, column=0, columnspan=3, sticky="ew", pady=(0, 16))

        tanimlar = [("toplam_yat", "Toplam Yat", "⛵", tema.VURGU),
                    ("musait_yat", "Bugün Müsait", "✓", tema.BASARI),
                    ("aktif_kiralama", "Aktif Kiralama", "📅", tema.VURGU),
                    ("musteri_sayisi", "Müşteri", "👤", tema.VURGU),
                    ("toplam_tahsilat", "Toplam Tahsilat", "₺", tema.BASARI),
                    ("bekleyen_tahsilat", "Bekleyen Tahsilat", "⏳", tema.UYARI)]
        self.kartlar = {}
        kart_alani = ctk.CTkFrame(self, fg_color="transparent")
        kart_alani.grid(row=2, column=0, columnspan=3, sticky="ew")
        kart_alani.grid_columnconfigure((0, 1, 2), weight=1, uniform="k")
        for i, (anahtar, baslik, simge, renk) in enumerate(tanimlar):
            kart = IstatistikKarti(kart_alani, baslik, simge, renk)
            kart.grid(row=i // 3, column=i % 3, sticky="ew", padx=(0 if i % 3 == 0 else 8, 0 if i % 3 == 2 else 8),
                      pady=(0, 16))
            self.kartlar[anahtar] = kart

        self.grafik = CiroGrafigi(self)
        self.grafik.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=(0, 8))

        yaklasan = ctk.CTkFrame(self, fg_color="transparent")
        yaklasan.grid(row=3, column=2, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(yaklasan, text="Yaklaşan / Süren Kiralamalar", font=yazi(15, True), text_color=tema.YAZI,
                     anchor="w").pack(fill="x", pady=(0, 6))
        self.tablo = Tablo(yaklasan, [("yat", "Yat", 100), ("musteri", "Müşteri", 110), ("tarih", "Başlangıç", 90)])
        self.tablo.pack(fill="both", expand=True)

    def yenile(self):
        ist = self.db.istatistikler()
        for anahtar, kart in self.kartlar.items():
            deger = ist[anahtar]
            kart.ayarla(tema.para(deger) if "tahsilat" in anahtar else str(deger))
        self.grafik.ayarla(self.db.aylik_ciro())
        self.tablo.doldur([(s["id"], (s["yat_adi"], s["musteri_adi"], s["baslangic"]), None)
                           for s in self.db.yaklasan_kiralamalar()])
