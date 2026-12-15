BIL 307 YAPAY ÖĞRENMENİN TEMELLERİ - HACKATHON
Akıllı Fabrika: Arıza Tespiti ve Makine Segmentasyonu
=====================================================

Görevlerin ve kuralların ayrıntısı proje dosyasındadır.


DOSYALAR
--------
train.csv     Eğitim verisi (3.000 satır), "ariza" etiketi var.
test.csv      Test verisi (1.000 satır), etiket yok. Tahmini siz yapacaksınız.
kumeleme.csv  Makine tipi silinmiş 800 makine. Kümeleme bu dosyada yapılır.
ozet.json     Doldurulacak teslim şablonu. Alan adlarını değiştirmeyiniz.
kontrol.py    Teslim dosyanızı yüklemeden önce denetleyen betik.


TESLİM EDİLECEKLER
------------------
Aşağıdaki 4 dosyayı klasörsüz tek bir ZIP yapınız.

  ozet.json         Doldurulmuş şablon
  tahmin_ariza.csv  Sütunlar id,ariza   (1.000 satır, 0 veya 1)
  tahmin_kume.csv   Sütunlar id,kume    (800 satır, tam sayı)
  notebook.ipynb    Tüm çalışmanız

ZIP adı ogrencino_adsoyad.zip olmalıdır (ör. Kisi1.zip).
Türkçe karakter ve boşluk kullanmayınız.


KONTROL BETİĞİNİN KULLANIMI (YÜKLEMEDEN ÖNCE ZORUNLU)
-----------------------------------------------------
kontrol.py, ZIP dosyanızın doğru biçimde olup olmadığını denetler.
Modelinizin başarısını ölçmez, yalnızca teslimin kurallara uyup
uymadığını kontrol eder.

1) ZIP dosyanız ile kontrol.py dosyasını AYNI klasöre koyunuz.

2) Betiği çalıştırınız.

   Terminal veya komut satırında:
     python kontrol.py Kisi1.zip

   Jupyter Notebook hücresinde:
     !python kontrol.py Kisi1.zip

   Google Colab kullanıyorsanız önce ZIP ve kontrol.py dosyalarını
   soldaki "Dosyalar" paneline yükleyiniz, sonra aynı komutu bir
   hücrede çalıştırınız.

3) Çıktıyı okuyunuz.

   Örnek doğru çıktı:
     [OK]    ozet.json bulundu
     [OK]    grup_no = 5
     [OK]    3 uye bilgisi dolu
     [OK]    tahmin_ariza.csv dogru
     [OK]    tahmin_kume.csv dogru
     Yuklemeye hazir.

   Örnek hatalı çıktı:
     [HATA]  tahmin_ariza.csv sutunlari 'id,ariza' olmali,
             bulunan: ['id', 'tahmin']
     1 hata var, duzeltip tekrar deneyin.

4) [HATA] satırında ne yazıyorsa onu düzeltiniz, ZIP'i yeniden
   oluşturunuz ve betiği tekrar çalıştırınız.

5) Ekranda "Yuklemeye hazir." yazana kadar yükleme yapmayınız.

Betiğin denetlediği başlıca noktalar:
  - ZIP içinde 4 dosyanın tam bu adlarla bulunması
  - ozet.json'da grup no, 3 üye bilgisi, en az 3 model ve
    gerekçe alanlarının dolu olması
  - Tahmin dosyalarında sütun adlarının, satır sayısının ve
    değerlerin doğru olması

Sık karşılaşılan hatalar:
  - Dosyaların ZIP içinde bir klasörün altında kalması
  - CSV'yi index sütunuyla kaydetmek. Bunun için
    to_csv("dosya.csv", index=False) kullanınız.
  - "python bulunamadı" hatası. Bu durumda "python3" yazınız.


YÜKLEME
-------
Her grup üyesi aynı ZIP'i kendi adıyla LMS'e ayrı ayrı yükler.
Son 15 dakikayı yüklemeye ayırınız. Süre bittikten sonra yükleme
kabul edilmez.

Başarılar dileriz.
