"""Uygulamanın renk paleti ve yazı tipleri. (açık, koyu) renk çiftleri CustomTkinter içindir."""

UYGULAMA_ADI = "Mavi Liman"
UYGULAMA_ALT_BASLIK = "Yat Kiralama Yönetim Sistemi"

# Ana renkler
VURGU = ("#0E7490", "#22D3EE")          # okyanus turkuazı
VURGU_KOYU = ("#155E75", "#0891B2")
VURGU_YAZI = ("#FFFFFF", "#04121F")
TEHLIKE = ("#DC2626", "#F87171")
TEHLIKE_KOYU = ("#B91C1C", "#EF4444")
BASARI = ("#059669", "#34D399")
UYARI = ("#D97706", "#FBBF24")

# Yüzeyler
ARKA_PLAN = ("#EEF3F8", "#0B1220")
KENAR_CUBUGU = ("#0F2942", "#08101C")
KART = ("#FFFFFF", "#111C2E")
KART_KENAR = ("#DCE5EF", "#1E2B40")
GIRIS_ALANI = ("#F5F8FB", "#0D1726")

# Yazılar
YAZI = ("#0F172A", "#E2E8F0")
YAZI_SOLUK = ("#64748B", "#8193AD")
KENAR_YAZI = "#CFE3F5"
KENAR_YAZI_SOLUK = "#7E98B5"
KENAR_SECILI = "#1C4466"

YAZI_AILESI = "Segoe UI"


def renk(cift, mod):
    """(açık, koyu) çiftinden etkin temaya ait rengi seçer (ttk bileşenleri için)."""
    return cift[1] if mod == "Dark" else cift[0]


def para(tutar):
    """1234567.5 -> '₺1.234.567,50' (Türkçe biçim)."""
    metin = f"{tutar:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"₺{metin}"
