# BIL 307 · Akıllı fabrika

[Çalıştırılmış ortak notebook](notebook.ipynb) tüm veri hazırlığını, arıza tahminini, kümelemeyi ve PCA'yı içerir. Tek başına çalışması için üç CSV dosyasını notebook'un yanına veya `data/` klasörüne koyun. Yerel Python modüllerine ihtiyaç duymaz.

## Sonuçlar

| Görev | Yöntem | Sonuç |
|---|---|---|
| Arıza tahmini | Profil RF · makine profiline göre özellikler ve Random Forest | 5 dış katta birleşik F1 **0,851406** |
| İkinci aday | Random Forest ve HistGradientBoosting olasılık ortalaması | 0,771084 |
| Makine segmentasyonu | Diyagonal kovaryanslı Gauss karışımı | 800 makine, 4 küme |
| PCA | Standartlaştırılmış 7 sensör | İlk 4 bileşen toplam varyansın %95,17'sini açıklıyor |

Ana karşılaştırmada Profil RF, 382 arızanın 318'ini yakaladı. 64 arıza kaçtı ve 47 yanlış alarm oluştu. Önceki RF + HGB modeline göre aynı veride 30 ek arıza yakalandı ve 30 yanlış alarm önlendi.

Her eğitim katında beş sensörle dört makine profili öğrenildi. Sıcaklık, titreşim ve akımın o profile göre sapmaları son bakımdan geçen süreyle birlikte değerlendirildi. 120 ağaçlı ormanda yaprak başına en az üç kayıt kullanıldı. Kümeleme görevindeki KM kimlikleri sınıflandırmaya girmedi.

**Doğrulama.** Aynı seri numarası tek bir katta tutuldu. Her dış katın karar eşiği diğer dört katın iç doğrulama puanlarından öğrenildi. Özetteki F1 değeri 42 tohumuyla alınan 3.000 kat dışı tahmini kapsıyor. Tüm eğitim verisinde son eşik 0,328804 olarak belirlendi. Bin test kaydı için [126 arıza tahmini](teslim/tahmin_ariza.csv) üretildi.

**Kararlılık.** [Altı bölmenin sonuçlarında](rapor/f1_karsilastirma.csv) Profil RF'nin ortalama F1'i 0,8481, önceki modelinki 0,7778. Bu ölçümler aynı eğitim kayıtlarını kullanıyor. Model ve özellik seçimi de bu kayıtlara dayandığı için skorlar iyimser olabilir. Gizli test F1 ve ARI değerleri henüz bilinmiyor.

## Çalıştırma

Python 3.14 ile test edildi. PowerShell'de proje kökünde çalıştırın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m notebook notebook.ipynb
```

Kurulumdan sonra Windows'ta `Baslat.cmd` de kullanılabilir. macOS ve Linux'ta Python yolu `.venv/bin/python` olur. Çekirdeği yeniden başlatıp tüm hücreleri sırayla çalıştırın. Son hücre [teknik özeti](teslim/ozet.json) günceller.

## Kaynaklar ve yeniden üretim

| Dosya | İçerik |
|---|---|
| [Veri analizi](gorev1_veri_hazirlik.ipynb) ve [temizleme](hazirla.py) | Aralıklar, eksikler, tekrarlar ve veri sızıntısı |
| [Sınıflandırma](gorev2_siniflandirma.ipynb) | 13 aday, karar eşiği, hata matrisi ve özellik önemi |
| [Kümeleme ve PCA](gorev3_4_kumeleme_pca.ipynb) | BIC, siluet, kararlılık, sensör profilleri ve varyans |
| [Özet](sonuc.py) | Modelleri, ölçümleri, gerekçeleri ve yapay zekâ kullanımını kaydeden son hücre |

Değişiklikleri ilgili kaynakta yapın. Aşağıdaki komut üç bölümü birleştirir, tüm hücreleri çalıştırır ve `notebook.ipynb`, `teslim/tahmin_ariza.csv`, `teslim/tahmin_kume.csv` ile `teslim/ozet.json` dosyalarını günceller.

```powershell
.\.venv\Scripts\python.exe birlestir.py --calistir
```

## Kişisel teslimler

Arşivdeki özette üye adları anonimdir ve öğrenci numaraları boştur. Proje klasöründe Git'in yok saydığı `grup.yerel.json` dosyasına [şablondaki](data/ozet.json) `grup_no` ve üç kişilik `uyeler` alanlarını doldurun. Öğrenci numaralarını metin olarak saklayın. Kişisel bilgileri takip edilen dosyalara eklemeyin.

```powershell
.\.venv\Scripts\python.exe birlestir.py --uyeler grup.yerel.json --cikti teslim
```

Betik dersin [kontrol programını](data/kontrol.py) çalıştırır. Kontrol geçerse her üye için aynı içerikle ayrı bir ZIP oluşturur. Mevcut ZIP'leri korur. Yeni denemede farklı bir çıktı klasörü seçin. Her üye kendi dosyasını LMS'ye ayrı yükler.

## Tarihler

- Hackathon teslimi 15 Aralık 2026, ders bitimi
- Rapor teslimi 20 Aralık 2026, 23.59
- Sunum 22 Aralık 2026, en fazla 5 slayt

## Proje raporu

[Anonim rapor](rapor/Rapor.pdf) proje klasöründe ayrı tutulur. [Teslim arşivi](teslim/Anonim.zip) notebook, özet ve iki tahmin dosyasını içerir.
