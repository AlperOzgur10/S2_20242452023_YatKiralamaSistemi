"""
Mavi Liman — Yat Kiralama Yönetim Sistemi
Uygulamanın başlangıç noktası. PyCharm'da bu dosyaya sağ tıklayıp "Run 'main'" deyin.
"""

import os
import sys

# Uygulama hangi klasörden çalıştırılırsa çalıştırılsın modüller ve .db dosyası bu klasörde aranır
KOD_KLASORU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOD_KLASORU)

try:
    import customtkinter as ctk
except ImportError:
    print("CustomTkinter kurulu değil. Lütfen önce şunu çalıştırın:  pip install -r requirements.txt")
    sys.exit(1)

try:
    from veritabani import VeriTabani, VeriTabaniHatasi
    from arayuz.giris_penceresi import GirisPenceresi
    from arayuz.ana_pencere import AnaPencere
except ImportError as eksik:
    print(f"Model sınıfları eksik veya hatalı: {eksik}\n"
          "modeller/ klasöründeki sınıfları MODEL_SOZLESMESI.md dosyasına göre yazın,\n"
          "ardından 'python -m unittest discover testler' ile kontrol edin.")
    sys.exit(1)

VERITABANI_DOSYASI = os.path.join(KOD_KLASORU, "yat_kiralama.db")


def main():
    ctk.set_appearance_mode("Dark")
    try:
        db = VeriTabani(VERITABANI_DOSYASI)
    except VeriTabaniHatasi as hata:
        print(f"Veri tabanı açılamadı: {hata}")
        sys.exit(1)

    try:
        while True:
            giris = GirisPenceresi(db)
            giris.mainloop()
            if giris.kullanici is None:      # giriş penceresi kapatıldı
                break
            ana = AnaPencere(db, giris.kullanici)
            ana.mainloop()
            if not ana.cikis_yapildi:        # pencere kapatıldı (çıkış değil)
                break
    finally:
        db.kapat()


if __name__ == "__main__":
    main()
