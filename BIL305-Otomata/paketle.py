"""Proje/Rapor.pdf güncellendiğinde bu betikle üç ZIP'i yeniden oluşturun."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from shutil import copyfile

klasor = Path(__file__).resolve().parent
proje = klasor / "Proje"
dosyalar = ["Rapor.pdf", "README.txt", "kod/main.py", "kod/otomata.py",
            "kod/gorunum.py", "kod/test_otomata.py"]
uyeler = ["Kisi1", "Kisi2",
          "Kisi3"]

if __name__ == "__main__":
    for ad in dosyalar:
        if not (proje / ad).is_file():
            raise SystemExit(f"Eksik dosya: {ad}")
    if not (proje / "Rapor.pdf").read_bytes().startswith(b"%PDF"):
        raise SystemExit("Rapor.pdf geçerli bir PDF olmalı.")
    hedef = klasor / "ZIP"
    hedef.mkdir(exist_ok=True)
    ilk = hedef / (uyeler[0] + ".zip")
    with ZipFile(ilk, "w", ZIP_DEFLATED) as arsiv:
        for ad in dosyalar:
            arsiv.write(proje / ad, ad)
    for uye in uyeler[1:]:
        copyfile(ilk, hedef / (uye + ".zip"))
    print("Üç paket oluşturuldu.", hedef)
    print("Yüklemeden önce el yazısı fotoğraflarını, karşılaştırmayı ve imzaları kontrol edin.")
