"""Ortak veri hazırlama modülü (Görev 1).

Veri analizi ve sınıflandırma aynı kuralları kullanır.
Birleştirme betiği fonksiyonları teslim notebook'una gömer.

Kararların kanıtı gorev1_veri_hazirlik.ipynb içindedir.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HEDEF = "ariza"

# Modele girmeyecek sütunlar ve nedenleri (raporda/sunumda bu gerekçeler sorulur)
ATILACAK = {
    "id": "Kayıt kimliği, bilgi taşımaz (çıktı dosyası için ayrıca saklanır)",
    "seri_no": "3.000 satırda 2.996 farklı kimlik var. Yalnızca doğrulama katlarını oluştururken kullandık",
    "sicaklik_f": "sicaklik_c ile aynı bilgi (F = C*9/5+32, fark yuvarlama kadar); yalnızca bozuk °C değerlerini kurtarmak için kullanılır",
    "kalibrasyon_kodu": "Arızayla ilişkisi yok (ki-kare p=0.57, karşılıklı bilgi ~0)",
    "teknisyen_cagrildi": "Çağrı arıza sonrasında yapılmış olabilir. Tahmin anında bilindiği doğrulanamadı",
    "vardiya": "Ki-kare testinde p=0,13. Sütun çıkarma deneyinde vardiya kaldırılınca F1 0,746'dan 0,764'e çıktı",
}

SAYISAL = [
    "sicaklik_c", "titresim_mm_s", "basinc_bar", "devir_rpm", "akim_a",
    "nem_yuzde", "gurultu_db", "calisma_saati", "son_bakim_gun",
]
KATEGORIK = []  # vardiya atıldı (bkz. ATILACAK); geri eklemek için ["vardiya"] yazın

# Fiziksel olarak mümkün aralıklar; dışındakiler hatalı sensör kaydı sayılıp NaN yapılır
SINIRLAR = {
    "sicaklik_c": (-30, 200),
    "titresim_mm_s": (0, 100),
    "basinc_bar": (0, 400),
    "devir_rpm": (0, 20000),
    "akim_a": (0, 1000),
    "nem_yuzde": (0, 100),
    "gurultu_db": (0, 150),
    "calisma_saati": (0, 200000),
    "son_bakim_gun": (0, 3650),
}

VARDIYA_ESLE = {"sabah": "Sabah", "aksam": "Aksam", "akşam": "Aksam", "gece": "Gece"}


def temizle(df: pd.DataFrame) -> pd.DataFrame:
    """Satır sayısını değiştirmeden veriyi düzeltir; eksik değerleri DOLDURMAZ.

    Doldurma (imputation) Pipeline içinde yapılır ki çapraz doğrulamada
    doğrulama katmanının bilgisi eğitime sızmasın.
    """
    df = df.copy()

    # 1) Sayısal sütunlara zorla (ör. "12,5" veya "?" gibi kayıtlar)
    for s in SAYISAL + ["sicaklik_f"]:
        if s in df and not pd.api.types.is_numeric_dtype(df[s]):
            df[s] = pd.to_numeric(df[s].astype(str).str.replace(",", "."), errors="coerce")

    # 2) Fiziksel sınır dışı değerler -> NaN (veride -999 hata kodu ve %150 nem var)
    for s, (alt, ust) in SINIRLAR.items():
        if s in df:
            df.loc[(df[s] < alt) | (df[s] > ust), s] = np.nan

    # 3) °C eksik/hatalıysa °F'den geri hesapla (F = C*9/5+32); sicaklik_f sonra atılır
    if "sicaklik_c" in df and "sicaklik_f" in df:
        hesap = (df["sicaklik_f"] - 32) * 5 / 9
        hesap = hesap.where(hesap.between(*SINIRLAR["sicaklik_c"]))
        df["sicaklik_c"] = df["sicaklik_c"].fillna(hesap)

    # 4) Vardiya yazımını standartlaştır
    if "vardiya" in df:
        v = df["vardiya"].astype("string").str.strip().str.lower()
        df["vardiya"] = v.map(VARDIYA_ESLE)

    return df


def ozellikler(df: pd.DataFrame) -> pd.DataFrame:
    """Modele girecek sütunları döndürür (hedef ve atılacaklar hariç)."""
    tut = [s for s in SAYISAL + KATEGORIK if s in df.columns]
    return df[tut]


def on_isleyici(sayisal=None, kategorik=None, olcekle=True) -> ColumnTransformer:
    """Eksik doldurma + ölçekleme + one-hot. Modelle birlikte Pipeline'a konur."""
    sayisal = SAYISAL if sayisal is None else sayisal
    kategorik = KATEGORIK if kategorik is None else kategorik
    say_adim = [("doldur", SimpleImputer(strategy="median"))]
    if olcekle:
        say_adim.append(("olcekle", StandardScaler()))
    parcalar = [("say", Pipeline(say_adim), sayisal)]
    if kategorik:
        parcalar.append(("kat", Pipeline([
            ("doldur", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), kategorik))
    return ColumnTransformer(parcalar)


def aykiri_rapor(df: pd.DataFrame) -> pd.DataFrame:
    """Her sayısal sütun için eksik, sınır dışı ve IQR aykırı sayısı (EDA için)."""
    satirlar = []
    for s in SAYISAL:
        if s not in df:
            continue
        x = pd.to_numeric(df[s], errors="coerce")
        q1, q3 = x.quantile([0.25, 0.75])
        iqr = q3 - q1
        alt, ust = SINIRLAR.get(s, (-np.inf, np.inf))
        satirlar.append({
            "sutun": s,
            "eksik": int(x.isna().sum()),
            "sinir_disi": int(((x < alt) | (x > ust)).sum()),
            "iqr_aykiri": int(((x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)).sum()),
            "min": x.min(), "medyan": x.median(), "max": x.max(),
        })
    return pd.DataFrame(satirlar).set_index("sutun")
