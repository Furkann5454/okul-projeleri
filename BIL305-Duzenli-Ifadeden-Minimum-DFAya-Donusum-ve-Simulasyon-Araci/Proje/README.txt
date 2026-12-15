BIL 305 • G01
Düzenli İfadeden Minimum DFA'ya Dönüşüm ve Simülasyon Aracı

Python 3.9 veya üzeri yeterlidir. Harici paket ve internet bağlantısı gerekmez.
Program Python 3.12.3 ile sınandı. ZIP'i açın ve README.txt'nin bulunduğu
klasörde bir terminal başlatın.

Etkileşimli kullanım

    Linux / macOS     python3 kod/main.py
    Windows           py -3 kod/main.py

1. Düzenli ifadeyi boşluksuz girin. G01 için (ab)*(a|b?)c+ yazın.
2. NFA, DFA ve minimum DFA tabloları sırayla gösterilir.
3. Her satıra bir kelime yazın. Boş kelime için doğrudan Enter'a basın.
4. Yeni bir ifadeye geçmek için :yeni, çıkmak için :q yazın.

Alfabe a, b ve c harflerinden oluşur. Parantezler gruplama yapar.
Öncelik sırası *, + ve ? işlemleri, yan yana yazma ve | işlemidir.
* sıfır veya daha fazla, + en az bir, ? sıfır veya bir tekrardır.
Boş kelime yalnızca kelime isteminde boş satırla girilir.
Tablolarda → başlangıcı, * kabulü, ∅ boş kümeyi ve ε boş kelimeyi gösterir.

Tek komutla örnek çalışma

    python3 kod/main.py "(ab)*(a|b?)c+" abbcc ca ""

18 NFA, 6 DFA ve tuzak dahil 5 minimum DFA durumu görülür.
abbcc için KABUL, ca ve boş kelime için RED beklenir.

Tarayıcıda okunabilen bir çıktı oluşturmak için

    python3 kod/main.py --html sonuc.html "(ab)*(a|b?)c+" abbcc

Oluşan sonuc.html dosyasını açın. Aynı adı kullanırsanız dosya yenilenir.
Dönüşüm ve simülasyon terminalde de görünür.

Testleri çalıştırmak için

    python3 kod/test_otomata.py

Testler, G01 için uzunluğu 0 ile 8 arasındaki tüm kelimeleri, sekiz ek
ifadeyi, durumların ayırt edilebilirliğini ve hatalı girdileri kontrol eder.
Windows'ta örnek komutlarda python3 yerine py -3 kullanılabilir.

Dosyalar

    kod/main.py           Kullanıcı girdisi, tablolar ve simülasyon çıktısı
    kod/otomata.py        Ayrıştırma, Thompson, alt küme, tablo doldurma ve iz
    kod/gorunum.py        İsteğe bağlı çevrimdışı HTML çıktısı
    kod/test_otomata.py   Otomatik kontroller
