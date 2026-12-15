"""
BIL307 Hackathon - Teslim Kontrol Betigi
Yuklemeden once calistirin:  python kontrol.py teslim.zip
Tum satirlar [OK] ise dosyaniz yuklemeye hazirdir.
"""
import sys, json, zipfile, io
import pandas as pd

GEREKLI = ["ozet.json", "tahmin_ariza.csv", "tahmin_kume.csv", "notebook.ipynb"]
hata = 0


def ok(m): print(f"[OK]    {m}")
def err(m):
    global hata; hata += 1; print(f"[HATA]  {m}")


if len(sys.argv) < 2:
    sys.exit("Kullanim: python kontrol.py teslim.zip")

z = zipfile.ZipFile(sys.argv[1])
adlar = {n.split("/")[-1]: n for n in z.namelist() if not n.endswith("/")}
for f in GEREKLI:
    ok(f"{f} bulundu") if f in adlar else err(f"{f} eksik (ZIP'in icinde klasor olmadan, tam bu adla olmali)")
if hata:
    sys.exit(f"\n{hata} hata var, duzeltip tekrar deneyin.")

# ozet.json
try:
    o = json.loads(z.read(adlar["ozet.json"]).decode("utf-8"))
    ok("ozet.json gecerli JSON")
except Exception as e:
    sys.exit(f"[HATA]  ozet.json okunamadi: {e}")

for k in ["grup_no", "uyeler", "veri_hazirlik", "siniflandirma", "kumeleme", "pca", "gerekceler", "yapay_zeka_kullanimi"]:
    if k not in o: err(f"ozet.json icinde '{k}' alani yok")
if isinstance(o.get("grup_no"), int) and o["grup_no"] > 0: ok(f"grup_no = {o['grup_no']}")
else: err("grup_no pozitif tam sayi olmali (gruplama listesindeki numara)")
u = o.get("uyeler", [])
if len(u) == 3 and all(x.get("ad_soyad") and x.get("ogrenci_no") and x["ogrenci_no"] != "B000000000" for x in u):
    ok("3 uye bilgisi dolu")
else:
    err("uyeler listesinde 3 kisi, ad_soyad ve ogrenci_no dolu olmali")
dm = o.get("siniflandirma", {}).get("denenen_modeller", [])
if len(dm) >= 3 and all(m.get("model") and isinstance(m.get("dogrulama_f1"), (int, float)) for m in dm):
    ok(f"{len(dm)} model denenmis")
else:
    err("siniflandirma.denenen_modeller en az 3 model icermeli (model adi ve dogrulama_f1 dolu)")
if o.get("siniflandirma", {}).get("secilen_model"): ok("secilen_model dolu")
else: err("siniflandirma.secilen_model bos")
for alan in ["secilen_model_neden", "fark_edilen_veri_sorunlari", "kumeleme_ve_siniflandirma_iliskisi"]:
    if len(str(o.get("gerekceler", {}).get(alan, "")).strip()) < 20:
        err(f"gerekceler.{alan} cok kisa veya bos")

# tahmin_ariza.csv
t = pd.read_csv(io.BytesIO(z.read(adlar["tahmin_ariza.csv"])))
if list(t.columns) != ["id", "ariza"]: err(f"tahmin_ariza.csv sutunlari 'id,ariza' olmali, bulunan: {list(t.columns)}")
elif len(t) != 1000 or t["id"].nunique() != 1000 or not t["id"].str.startswith("TS").all():
    err("tahmin_ariza.csv test.csv'deki 1000 id'nin tamamini birer kez icermeli")
elif not t["ariza"].isin([0, 1]).all(): err("ariza sutunu yalnizca 0 veya 1 olmali")
else: ok(f"tahmin_ariza.csv dogru (tahmin edilen ariza orani %{100*t['ariza'].mean():.1f})")

# tahmin_kume.csv
k = pd.read_csv(io.BytesIO(z.read(adlar["tahmin_kume.csv"])))
if list(k.columns) != ["id", "kume"]: err(f"tahmin_kume.csv sutunlari 'id,kume' olmali, bulunan: {list(k.columns)}")
elif len(k) != 800 or k["id"].nunique() != 800 or not k["id"].str.startswith("KM").all():
    err("tahmin_kume.csv kumeleme.csv'deki 800 id'nin tamamini birer kez icermeli")
elif not pd.api.types.is_integer_dtype(k["kume"]): err("kume sutunu tam sayi olmali (0, 1, 2, ...)")
else: ok(f"tahmin_kume.csv dogru ({k['kume'].nunique()} kume)")

print("\nYuklemeye hazir." if hata == 0 else f"\n{hata} hata var, duzeltip tekrar deneyin.")
