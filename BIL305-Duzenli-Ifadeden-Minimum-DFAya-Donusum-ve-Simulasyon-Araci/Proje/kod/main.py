"""Konsol arayüzü ve isteğe bağlı çevrimdışı HTML çıktısı."""
import sys
from otomata import ALFABE, EPS, postfix, thompson, alt_kume, minimize, simule


def isaret(ad, baslangic, kabul):
    return ("→" if baslangic else "") + ("*" if kabul else "") + ad


def kume(sayilar, onek=""):
    if not sayilar:
        return "∅"
    return "{" + ", ".join(onek + str(i) for i in sorted(sayilar)) + "}"


def donustur(ifade):
    nfa, ilk, son = thompson(postfix(ifade))
    dfa, kabul, kumeler = alt_kume(nfa, ilk, son)
    mini, bitis, gruplar = minimize(dfa, kabul)
    # Her tabloyu aynı biçimde hem terminale hem HTML dosyasına gönderebiliriz.
    n_satir = []
    for i, satir in enumerate(nfa):
        ad = isaret(f"q{i}", i == ilk, i == son)
        n_satir.append([ad] + [kume(satir[h], "q") for h in ALFABE + EPS])
    d_satir = []
    for i, satir in enumerate(dfa):
        ad = isaret(f"D{i}", i == 0, i in kabul)
        d_satir.append([ad, kume(kumeler[i])] + [f"D{satir[h]}" for h in ALFABE])
    m_satir = []
    for i, satir in enumerate(mini):
        ad = isaret(f"M{i}", i == 0, i in bitis)
        if i not in bitis and all(q == i for q in satir.values()):
            ad += " (tuzak)"
        m_satir.append([ad, kume(gruplar[i], "D")] + [f"M{satir[h]}" for h in ALFABE])
    tablolar = [
        ("Thompson ε-NFA", f"{len(nfa)} durum", ["Durum", *ALFABE, EPS], n_satir),
        ("Alt küme yapısı", f"{len(dfa)} durum", ["DFA", "NFA durum numaraları", *ALFABE], d_satir),
        ("Minimum DFA", f"{len(mini)} durum", ["Durum", "DFA sınıfı", *ALFABE], m_satir),
    ]
    return tablolar, mini, bitis


def simulasyon(tablo, kabul, kelime):
    yol, sonuc = simule(tablo, kabul, kelime)
    satirlar = [["0", "—", "—", "M0"]]
    for i, h in enumerate(kelime, 1):
        satirlar.append([str(i), f"M{yol[i-1]}", h, f"M{yol[i]}"])
    karar = "KABUL" if sonuc else "RED"
    return f"Kelime simülasyonu • {kelime or EPS}", karar, ["Adım", "Önce", "Harf", "Sonra"], satirlar


def yaz(baslik, oz, sutun, satirlar):
    print(f"\n{baslik}  |  {oz}")
    genislik = [max(map(len, kolon)) for kolon in zip(sutun, *satirlar)]
    for i, satir in enumerate([sutun] + satirlar):
        print(" | ".join(x.ljust(w) for x, w in zip(satir, genislik)))
        if i == 0:
            print("-+-".join("-" * w for w in genislik))


def calistir(ifade, kelimeler=None, dosya=None):
    tablolar, mini, kabul = donustur(ifade)
    print(f"\nİfade: {ifade}    Alfabe: {{a, b, c}}")
    print("→ başlangıç    * kabul    ∅ boş küme    ε boş kelime")
    for tablo in tablolar:
        yaz(*tablo)
    if kelimeler is None:
        while True:
            kelime = input("\nKelime (Enter = ε, :yeni = yeni ifade, :q = çıkış): ")
            if kelime == ":q":
                return False
            if kelime == ":yeni":
                return True
            try:
                yaz(*simulasyon(mini, kabul, kelime))
            except ValueError as hata:
                print("Hata:", hata)
    for kelime in kelimeler:
        tablo = simulasyon(mini, kabul, kelime)
        yaz(*tablo)
        tablolar.append(tablo)
    if dosya:
        from gorunum import kaydet
        kaydet(dosya, ifade, tablolar)
        print("Kaydedildi:", dosya)


def main():
    args = sys.argv[1:]
    if args:
        dosya = None
        if args[0] == "--html":
            if len(args) < 3 or not args[1].endswith(".html"):
                sys.exit('Kullanım: python3 main.py --html sonuc.html "ifade" "kelime"')
            dosya, args = args[1], args[2:]
        try:
            calistir(args[0], args[1:], dosya)
        except (ValueError, OSError) as hata:
            sys.exit(f"Hata: {hata}")
        return
    print("BIL 305   Düzenli ifadeden minimum DFA'ya")
    print("Harfler: a b c    İşlemler: |  *  +  ?  ( )  ve yan yana yazma")
    while True:
        ifade = input("\nDüzenli ifade (:q = çıkış): ")
        if ifade == ":q":
            return
        try:
            if not calistir(ifade):
                return
        except ValueError as hata:
            print("Hata:", hata)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
