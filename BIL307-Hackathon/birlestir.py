"""Kaynak defterleri birleştirir ve yerel üye bilgileriyle teslim arşivlerini oluşturur."""
import argparse
import csv
import json
import os
import tempfile
import unicodedata
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

KOK = Path(__file__).resolve().parent
PARCALAR = ["gorev1_veri_hazirlik.ipynb", "gorev2_siniflandirma.ipynb", "gorev3_4_kumeleme_pca.ipynb"]
CIKTI_NB = KOK / "notebook.ipynb"
TESLIM = KOK / "teslim"

ATLANACAK = (
    re.compile(r"^\s*from hazirla import .*$"),
    re.compile(r"^\s*import hazirla\b.*$"),
    re.compile(r"^\s*sys\.path\.insert\(.*$"),
)


def hazirla_hucresi() -> str:
    kod = (KOK / "hazirla.py").read_text(encoding="utf-8")
    kod = re.sub(r'^""".*?"""\s*', "", kod, count=1, flags=re.S)  # modül açıklamasını at
    return "# ---- Ortak veri hazırlama fonksiyonları (hazirla.py) ----\n" + kod.strip()


def temizle_kod(kaynak: str) -> str:
    satirlar = [s for s in kaynak.splitlines() if not any(r.match(s) for r in ATLANACAK)]
    kaynak = "\n".join(satirlar)
    return kaynak.strip()


def birlestir():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.cells.append(nbf.v4.new_markdown_cell(
        "# BIL 307 Hackathon – Akıllı Fabrika: Arıza Tespiti ve Makine Segmentasyonu\n\n"
        "Bu notebook baştan sona çalıştırılabilir. Veri dosyaları `data/` klasöründe ya da "
        "notebook ile aynı klasörde olmalıdır. Tahmin dosyaları `teslim/` klasörüne yazılır."))
    nb.cells.append(nbf.v4.new_code_cell(hazirla_hucresi()))

    for dosya in PARCALAR:
        yol = KOK / dosya
        if not yol.exists():
            sys.exit(f"Eksik dosya: {dosya}")
        kaynak_nb = nbf.read(yol, as_version=4)
        # Bölüm başlıkları kaynak notebook içinde yer alır.
        for h in kaynak_nb.cells:
            if h.cell_type == "code":
                kod = temizle_kod(h.source)
                if kod:
                    nb.cells.append(nbf.v4.new_code_cell(kod, id=h.id))
            elif h.cell_type == "markdown":
                nb.cells.append(nbf.v4.new_markdown_cell(h.source, id=h.id))

    nb.cells.append(nbf.v4.new_markdown_cell(
        "# 5. Teslim özeti\n\nTahminlerle aynı çalıştırmadan üretilen model, kümeleme, PCA ve yapay zekâ kullanım bilgilerini kaydediyoruz.",
        id="teslim-aciklama"))
    nb.cells.append(nbf.v4.new_code_cell(
        (KOK / "sonuc.py").read_text(encoding="utf-8").strip(), id="teslim-ozet"))
    nb.cells[0].id = "baslik"
    nb.cells[1].id = "ortak-hazirlik"
    nbf.validate(nb)
    for hucre in nb.cells:
        if hucre.cell_type == "code":
            compile(hucre.source, hucre.id, "exec")
    return nb


def calistir(nb):
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
    def durum(cell, cell_index, **kwargs):
        if cell.cell_type == "code":
            print(f"{cell_index+1}/{len(nb.cells)}  {cell.id}", flush=True)
    NotebookClient(nb, timeout=1800, kernel_name="python3", record_timing=False,
                   on_cell_executed=durum).execute(cwd=str(KOK))
    nbf.validate(nb)
    gecici = CIKTI_NB.with_suffix(".ipynb.tmp")
    nbf.write(nb, gecici)
    gecici.replace(CIKTI_NB)


def kimlikler(yol):
    with yol.open(encoding="utf-8-sig", newline="") as f:
        return [satir["id"] for satir in csv.DictReader(f)]


def dosya_adi(uye):
    ad = uye["ad_soyad"].replace("ı", "i")
    ad = unicodedata.normalize("NFKD", ad).encode("ascii", "ignore").decode()
    ad = re.sub("[^A-Za-z]", "", ad)
    no = str(uye["ogrenci_no"])
    if not ad or not re.fullmatch("[0-9A-Za-z]+", no) or no == "B000000000":
        sys.exit("Öğrenci adını ve numarasını kontrol edin.")
    return f"{no}_{ad}.zip"


def paketle(nb, grup, klasor):
    kayit = nbf.read(CIKTI_NB, as_version=4)
    if [(h.cell_type, h.source) for h in nb.cells] != [(h.cell_type, h.source) for h in kayit.cells]:
        sys.exit("Kaynaklar değişmiş. Önce --calistir kullanın.")
    for h in kayit.cells:
        if h.cell_type == "code" and (h.execution_count is None or any(o.output_type == "error" for o in h.outputs)):
            sys.exit("Notebook tam çalışmamış. Önce --calistir kullanın.")
    ozet = json.loads((TESLIM / "ozet.json").read_text(encoding="utf-8"))
    uyeler = grup["uyeler"]
    if len(uyeler) != 3 or len({str(u["ogrenci_no"]) for u in uyeler}) != 3:
        sys.exit("Üç farklı üye gerekli.")
    ozet.update(grup_no=grup["grup_no"], uyeler=uyeler)
    veri = Path(os.environ.get("DATA_DIR", KOK / "data"))
    for etiket, kaynak in [("ariza", "test"), ("kume", "kumeleme")]:
        if kimlikler(TESLIM / f"tahmin_{etiket}.csv") != kimlikler(veri / f"{kaynak}.csv"):
            sys.exit(f"{etiket} kimlikleri veya sırası uyuşmuyor.")
    hedefler = [klasor / dosya_adi(u) for u in uyeler]
    klasor.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=klasor) as tmp:
        arsiv = Path(tmp) / "kontrol.zip"
        with zipfile.ZipFile(arsiv, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("ozet.json", json.dumps(ozet, ensure_ascii=False, indent=2) + "\n")
            for yol in [CIKTI_NB, TESLIM / "tahmin_ariza.csv", TESLIM / "tahmin_kume.csv"]:
                z.write(yol, yol.name)
        sonuc = subprocess.run([sys.executable, str(KOK / "data/kontrol.py"), str(arsiv)],
                               capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        print(sonuc.stdout)
        if sonuc.returncode or "[HATA]" in sonuc.stdout or "Yuklemeye hazir." not in sonuc.stdout:
            sys.exit(sonuc.stderr or "Kontrol başarısız. Arşivler yazılmadı.")
        icerik = arsiv.read_bytes()
        if any(h.exists() for h in hedefler):
            sys.exit("Hedefte arşiv var. --cikti ile farklı bir klasör seçin.")
        for hedef in hedefler:
            with hedef.open("xb") as dosya:
                dosya.write(icerik)
    print("Üç özdeş ZIP hazır.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--calistir", action="store_true", help="Yeni notebook oluşturup tüm hücreleri çalıştır")
    p.add_argument("--uyeler", help="Yerel JSON dosyası veya standart girdi için -")
    p.add_argument("--cikti", type=Path, default=TESLIM, help="ZIP dosyalarının klasörü")
    args = p.parse_args()
    nb = birlestir()
    if args.calistir:
        calistir(nb)
    if args.uyeler:
        grup = json.load(sys.stdin) if args.uyeler == "-" else json.loads(Path(args.uyeler).read_text(encoding="utf-8-sig"))
        paketle(nb, grup, args.cikti)
    elif not args.calistir:
        hedef = KOK / "taslak.ipynb" if CIKTI_NB.exists() else CIKTI_NB
        nbf.write(nb, hedef)
        print(f"{hedef.name} oluşturuldu. Tahminleri üretmek için --calistir kullanın.")
