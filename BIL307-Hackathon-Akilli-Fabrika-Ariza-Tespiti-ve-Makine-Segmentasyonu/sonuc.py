import json
from pathlib import Path

# Kimlik bilgileri yalnızca yerel ZIP oluşturulurken eklenir.
ortak_ozet = {
    "grup_no": 0,
    "uyeler": [{"ad_soyad": "Ad Soyad", "ogrenci_no": "B000000000"} for _ in range(3)],
    "veri_hazirlik": {
        "cikarilan_sutunlar": list(ATILACAK),
        "cikarma_gerekcesi": " ".join(f"{k} → {v}." for k, v in ATILACAK.items()),
        "eksik_deger_yontemi": (
            "Eksik veya geçersiz Celsius ölçümleri uygun Fahrenheit ölçümünden hesaplandı. "
            "Profil RF'de GMM tam gözlemlerden öğrenildi. Atamada mevcut sensörler kullanıldı. "
            "Orman eksikleri doğrudan işler. Diğer adaylarda eğitim katının medyanı kullanıldı."
        ),
        "aykiri_deger_yontemi": (
            "Fiziksel aralıklar dışındaki değerler eksik kabul edildi. "
            "Yalnızca IQR sınırını aşan geçerli ölçümler korundu."
        ),
        "olcekleme": "Her eğitim katında GMM öncesi StandardScaler uygulandı. Sıcaklık, titreşim ve akım profil içinde standartlaştırıldı. Bakım günleri (gün - 182) / 105 ile ölçeklendi.",
        "kategorik_kodlama": "Vardiya yazımları birleştirildi ve vardiya dışarıda bırakıldı. Profil RF dokuz sayısal özellik kullanır."
    },
    "siniflandirma": sinif_ozet,
    "kumeleme": km_ozet["kumeleme"],
    "pca": km_ozet["pca"],
    "gerekceler": {
        "secilen_model_neden": secim_gerekcesi,
        "fark_edilen_veri_sorunlari": (
            "Yedi ölçüm sütununda eksikler, sıcaklık, titreşim ve akımda -999 kodları ve "
            "%100 üzeri nem değerleri bulundu. Sıcaklık iki birimde tutulmuş. "
            "Teknisyen çağrısı arızadan sonra kaydedilmiş olabileceği için sızıntı riski taşıyor."
        ),
        "kumeleme_ve_siniflandirma_iliskisi": (
            "Yedi sensörle yapılan kümeleme dört makine profilini destekledi. Arıza modelinde "
            "beş sensörle her eğitim katında ayrı bir GMM kuruldu. Sıcaklık, titreşim ve akım "
            "kendi profillerine göre değerlendirildi. KM kayıtları eğitim verisine eklenmedi."
        )
    },
    "yapay_zeka_kullanimi": {
        "kullanildi": True,
        "araclar": ["ChatGPT (Codex)", "Claude (Claude Code)"],
        "ne_icin": (
            "İş bölümü, Git işlemleri, veri inceleme ve ön işleme, kod yazma, "
            "sınıflandırma modellerinin ve karar eşiklerinin karşılaştırılması, "
            "kümeleme, PCA, grafikler, sonuçları yorumlama, hata ayıklama, "
            "notebook birleştirme ve teslim dosyalarının hazırlanıp kontrol edilmesi."
        )
    }
}
ozet_yol = Path("teslim/ozet.json")
ozet_yol.write_text(json.dumps(ortak_ozet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Model {secilen} · F1 {f1_secim:.6f} · {len(cikti)} tahmin · {km_K} küme · {len(km_tahmin)} makine")
print("Teknik özet yazıldı. Kişisel bilgiler yalnızca teslim ZIP'ine eklenir.")
