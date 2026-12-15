"""Arayüzde tekrar tekrar kullanılan bileşenler: tablo, form alanı, bildirim, diyalog, istatistik kartı."""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from arayuz import tema


def yazi(boyut=13, kalin=False):
    return ctk.CTkFont(family=tema.YAZI_AILESI, size=boyut, weight="bold" if kalin else "normal")


def ttk_stil_uygula(mod):
    """ttk.Treeview CustomTkinter temasını otomatik izlemediği için renkleri burada ayarlanır."""
    stil = ttk.Style()
    stil.theme_use("clam")
    kart = tema.renk(tema.KART, mod)
    stil.configure("Liman.Treeview", background=kart, fieldbackground=kart,
                   foreground=tema.renk(tema.YAZI, mod), rowheight=34, borderwidth=0,
                   font=(tema.YAZI_AILESI, 11))
    stil.configure("Liman.Treeview.Heading", background=tema.renk(tema.GIRIS_ALANI, mod),
                   foreground=tema.renk(tema.YAZI_SOLUK, mod), relief="flat",
                   font=(tema.YAZI_AILESI, 10, "bold"), padding=(8, 8))
    stil.map("Liman.Treeview.Heading", background=[("active", tema.renk(tema.KART_KENAR, mod))])
    stil.map("Liman.Treeview",
             background=[("selected", tema.renk(tema.VURGU_KOYU, mod))],
             foreground=[("selected", "#FFFFFF")])
    stil.layout("Liman.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    return mod


class Tablo(ctk.CTkFrame):
    """Kaydırılabilir, sütun başlığına tıklayınca sıralanan ve satırları renklendirilebilen tablo."""

    def __init__(self, ana, sutunlar, secim_olayi=None, cift_tik_olayi=None, **kw):
        super().__init__(ana, fg_color=tema.KART, corner_radius=14, border_width=1,
                         border_color=tema.KART_KENAR, **kw)
        self.__sutunlar = sutunlar
        self.__ters_sirala = {}
        anahtarlar = [s[0] for s in sutunlar]

        self.agac = ttk.Treeview(self, columns=anahtarlar, show="headings",
                                 style="Liman.Treeview", selectmode="browse")
        for anahtar, baslik, genislik in sutunlar:
            self.agac.heading(anahtar, text=baslik, command=lambda a=anahtar: self.__sirala(a))
            self.agac.column(anahtar, width=genislik, minwidth=50, anchor="w")
        kaydirma = ctk.CTkScrollbar(self, command=self.agac.yview)
        self.agac.configure(yscrollcommand=kaydirma.set)
        self.agac.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        kaydirma.pack(side="right", fill="y", padx=(0, 6), pady=10)

        if secim_olayi:
            self.agac.bind("<<TreeviewSelect>>", lambda _e: secim_olayi(self.secili_id()))
        if cift_tik_olayi:
            self.agac.bind("<Double-1>", lambda _e: self.secili_id() and cift_tik_olayi(self.secili_id()))
        self.renkleri_guncelle(ctk.get_appearance_mode())

    def renkleri_guncelle(self, mod):
        self.agac.tag_configure("cift", background=tema.renk(tema.GIRIS_ALANI, mod))
        self.agac.tag_configure("tek", background=tema.renk(tema.KART, mod))
        self.agac.tag_configure("basari", foreground=tema.renk(tema.BASARI, mod))
        self.agac.tag_configure("uyari", foreground=tema.renk(tema.UYARI, mod))
        self.agac.tag_configure("tehlike", foreground=tema.renk(tema.TEHLIKE, mod))

    def doldur(self, satirlar):
        """satirlar: [(kayit_id, (deger1, deger2, ...), etiket_veya_None), ...]"""
        self.agac.delete(*self.agac.get_children())
        for sira, (kayit_id, degerler, etiket) in enumerate(satirlar):
            etiketler = ["cift" if sira % 2 else "tek"]
            if etiket:
                etiketler.append(etiket)
            self.agac.insert("", "end", iid=str(kayit_id), values=degerler, tags=etiketler)

    def secili_id(self):
        secim = self.agac.selection()
        return int(secim[0]) if secim else None

    def secimi_kaldir(self):
        self.agac.selection_remove(self.agac.selection())

    def __sirala(self, anahtar):
        ters = self.__ters_sirala.get(anahtar, False)
        satirlar = [(self.agac.set(iid, anahtar), iid) for iid in self.agac.get_children("")]

        def anahtar_fn(oge):
            metin = oge[0].replace("₺", "").replace(".", "").replace(",", ".")
            try:
                return 0, float(metin)
            except ValueError:
                return 1, oge[0].lower()

        satirlar.sort(key=anahtar_fn, reverse=ters)
        for sira, (_, iid) in enumerate(satirlar):
            self.agac.move(iid, "", sira)
            etiketler = [e for e in self.agac.item(iid, "tags") if e not in ("cift", "tek")]
            self.agac.item(iid, tags=["cift" if sira % 2 else "tek", *etiketler])
        self.__ters_sirala[anahtar] = not ters


class FormAlani:
    """Bir form alanının tanımı. tur: 'metin' | 'secim' | 'tarih'. veri_tipi: str | int | float."""

    def __init__(self, anahtar, etiket, tur="metin", veri_tipi=str, zorunlu=True,
                 secenekler=None, ipucu=""):
        self.anahtar = anahtar
        self.etiket = etiket
        self.tur = tur
        self.veri_tipi = veri_tipi
        self.zorunlu = zorunlu
        self.secenekler = secenekler      # liste ya da liste döndüren fonksiyon
        self.ipucu = ipucu
        self.bilesen = None

    def olustur(self, ana):
        ctk.CTkLabel(ana, text=self.etiket + (" *" if self.zorunlu else ""), font=yazi(12, True),
                     text_color=tema.YAZI_SOLUK, anchor="w").pack(fill="x", pady=(6, 2))
        if self.tur == "secim":
            self.bilesen = ctk.CTkComboBox(ana, values=[""], state="readonly", height=36,
                                           corner_radius=8, border_width=1,
                                           border_color=tema.KART_KENAR, fg_color=tema.GIRIS_ALANI,
                                           button_color=tema.VURGU_KOYU, font=yazi(13),
                                           dropdown_font=yazi(13))
            self.secenekleri_yenile()
        else:
            ipucu = "YYYY-AA-GG" if self.tur == "tarih" and not self.ipucu else self.ipucu
            self.bilesen = ctk.CTkEntry(ana, height=36, corner_radius=8, border_width=1,
                                        border_color=tema.KART_KENAR, fg_color=tema.GIRIS_ALANI,
                                        placeholder_text=ipucu, font=yazi(13))
        self.bilesen.pack(fill="x")
        return self.bilesen

    def secenekleri_yenile(self):
        if self.tur != "secim":
            return
        degerler = self.secenekler() if callable(self.secenekler) else list(self.secenekler or [])
        self.bilesen.configure(values=degerler or [""])

    def oku(self):
        """Ham değeri okuyup veri tipine çevirir; hatalıysa anlaşılır ValueError fırlatır."""
        ham = self.bilesen.get().strip()
        if not ham:
            if self.zorunlu:
                raise ValueError(f"'{self.etiket}' alanı boş bırakılamaz.")
            return None
        if self.veri_tipi is int:
            try:
                return int(ham)
            except ValueError:
                raise ValueError(f"'{self.etiket}' alanına tam sayı girilmelidir.") from None
        if self.veri_tipi is float:
            try:
                return float(ham.replace(",", "."))
            except ValueError:
                raise ValueError(f"'{self.etiket}' alanına sayısal bir değer girilmelidir.") from None
        return ham

    def yaz(self, deger):
        metin = "" if deger is None else str(deger)
        if self.tur == "secim":
            self.bilesen.set(metin)
        else:
            self.bilesen.delete(0, "end")
            if metin:
                self.bilesen.insert(0, metin)

    def temizle(self):
        if self.tur == "secim":
            degerler = self.bilesen.cget("values")
            self.bilesen.set(degerler[0] if degerler and self.zorunlu else "")
        else:
            self.bilesen.delete(0, "end")
            # Boş alanda ipucu metninin yeniden görünmesi için odak dışına alınır
            self.bilesen.master.focus_set()


class IstatistikKarti(ctk.CTkFrame):
    def __init__(self, ana, baslik, simge, renk):
        super().__init__(ana, fg_color=tema.KART, corner_radius=16, border_width=1,
                         border_color=tema.KART_KENAR)
        ust = ctk.CTkFrame(self, fg_color="transparent")
        ust.pack(fill="x", padx=18, pady=(16, 0))
        ctk.CTkLabel(ust, text=baslik, font=yazi(12, True), text_color=tema.YAZI_SOLUK).pack(side="left")
        ctk.CTkLabel(ust, text=simge, font=yazi(18), text_color=renk, width=34, height=34,
                     corner_radius=10, fg_color=tema.GIRIS_ALANI).pack(side="right")
        self.deger = ctk.CTkLabel(self, text="—", font=yazi(24, True), text_color=tema.YAZI, anchor="w")
        self.deger.pack(fill="x", padx=18, pady=(2, 16))

    def ayarla(self, metin):
        self.deger.configure(text=metin)


class Bildirim(ctk.CTkFrame):
    """Pencerenin sağ altında birkaç saniye görünen başarı/hata bildirimi."""

    def __init__(self, pencere, mesaj, tur="basari"):
        renk = {"basari": tema.BASARI, "hata": tema.TEHLIKE, "bilgi": tema.VURGU}[tur]
        simge = {"basari": "✓", "hata": "✕", "bilgi": "ℹ"}[tur]
        super().__init__(pencere, fg_color=tema.KART, corner_radius=12, border_width=2, border_color=renk)
        ctk.CTkLabel(self, text=simge, font=yazi(16, True), text_color=renk).pack(side="left", padx=(14, 8), pady=12)
        ctk.CTkLabel(self, text=mesaj, font=yazi(13), text_color=tema.YAZI).pack(side="left", padx=(0, 18))
        self.place(relx=0.985, rely=0.975, anchor="se")
        self.lift()
        self.after(2800, self.destroy)


class Diyalog(ctk.CTkToplevel):
    """Modal mesaj / onay penceresi. sonuc: onaylandıysa True."""

    def __init__(self, ana, baslik, mesaj, tur="bilgi", onay=False, onay_metni="Tamam"):
        super().__init__(ana)
        self.sonuc = False
        self.title(baslik)
        self.resizable(False, False)
        self.configure(fg_color=tema.KART)
        renk = {"bilgi": tema.VURGU, "hata": tema.TEHLIKE, "uyari": tema.UYARI}[tur]
        simge = {"bilgi": "ℹ", "hata": "!", "uyari": "?"}[tur]

        govde = ctk.CTkFrame(self, fg_color="transparent")
        govde.pack(fill="both", expand=True, padx=26, pady=(24, 12))
        ctk.CTkLabel(govde, text=simge, width=46, height=46, corner_radius=23, fg_color=renk,
                     text_color="#FFFFFF", font=yazi(20, True)).pack(side="left", anchor="n")
        metinler = ctk.CTkFrame(govde, fg_color="transparent")
        metinler.pack(side="left", fill="both", expand=True, padx=(16, 0))
        ctk.CTkLabel(metinler, text=baslik, font=yazi(16, True), text_color=tema.YAZI,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(metinler, text=mesaj, font=yazi(13), text_color=tema.YAZI_SOLUK, anchor="w",
                     justify="left", wraplength=340).pack(fill="x", pady=(4, 0))

        alt = ctk.CTkFrame(self, fg_color="transparent")
        alt.pack(fill="x", padx=26, pady=(8, 22))
        ctk.CTkButton(alt, text=onay_metni, width=110, height=36, font=yazi(13, True),
                      fg_color=TEHLIKE_VE_VURGU[onay][0], hover_color=TEHLIKE_VE_VURGU[onay][1],
                      text_color="#FFFFFF", command=self.__onayla).pack(side="right")
        if onay:
            ctk.CTkButton(alt, text="Vazgeç", width=100, height=36, font=yazi(13),
                          fg_color="transparent", border_width=1, border_color=tema.KART_KENAR,
                          text_color=tema.YAZI, hover_color=tema.GIRIS_ALANI,
                          command=self.destroy).pack(side="right", padx=(0, 10))

        self.bind("<Return>", lambda _e: self.__onayla())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.transient(ana.winfo_toplevel())
        self.update_idletasks()
        ust = ana.winfo_toplevel()
        x = ust.winfo_rootx() + (ust.winfo_width() - self.winfo_width()) // 2
        y = ust.winfo_rooty() + (ust.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.after(10, self.__odaklan)
        self.wait_window()

    def __odaklan(self):
        self.grab_set()
        self.focus_force()

    def __onayla(self):
        self.sonuc = True
        self.destroy()


# Diyalogdaki ana düğme rengi: onay sorusunda kırmızı (silme), bilgide turkuaz
TEHLIKE_VE_VURGU = {True: (tema.TEHLIKE, tema.TEHLIKE_KOYU), False: (tema.VURGU, tema.VURGU_KOYU)}


def hata_goster(ana, mesaj, baslik="İşlem yapılamadı"):
    Diyalog(ana, baslik, mesaj, tur="hata")


def onay_al(ana, mesaj, baslik="Emin misiniz?", onay_metni="Sil"):
    return Diyalog(ana, baslik, mesaj, tur="uyari", onay=True, onay_metni=onay_metni).sonuc


def __dugme(ana, metin, komut, varsayilan, kw):
    ayarlar = dict(height=38, corner_radius=9)
    ayarlar.update(varsayilan)
    ayarlar.update(kw)
    return ctk.CTkButton(ana, text=metin, command=komut, **ayarlar)


def birincil_dugme(ana, metin, komut, **kw):
    return __dugme(ana, metin, komut, dict(font=yazi(13, True), fg_color=tema.VURGU,
                                           hover_color=tema.VURGU_KOYU, text_color=tema.VURGU_YAZI), kw)


def ikincil_dugme(ana, metin, komut, **kw):
    return __dugme(ana, metin, komut, dict(font=yazi(13), fg_color="transparent", border_width=1,
                                           border_color=tema.KART_KENAR, text_color=tema.YAZI,
                                           hover_color=tema.GIRIS_ALANI), kw)


def tehlike_dugme(ana, metin, komut, **kw):
    return __dugme(ana, metin, komut, dict(font=yazi(13, True), fg_color=tema.TEHLIKE,
                                           hover_color=tema.TEHLIKE_KOYU, text_color="#FFFFFF"), kw)