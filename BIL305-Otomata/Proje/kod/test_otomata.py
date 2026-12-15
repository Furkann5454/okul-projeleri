"""Çalıştırma: python3 kod/test_otomata.py"""
from itertools import product
from otomata import ALFABE, postfix, thompson, alt_kume, minimize, simule

GRUP = "(ab)*(a|b?)c+"


def g01_kurali(s):
    # Doğrudan dilin tanımını uygula. Son c bloğunu ve baştaki ab çiftlerini sil.
    if not s.endswith("c"):
        return False
    kalan = s.rstrip("c")
    while kalan.startswith("ab"):
        kalan = kalan[2:]
    return kalan in ("", "a", "b")


def ornek_iki(s):
    if not s.startswith("a"):
        return False
    orta = s[1:].removesuffix("a")
    return bool(orta) and all(x in "bc" for x in orta)


def ornek_uc(s):
    if not s.endswith("b"):
        return False
    kalan = s[:-1]
    while kalan:
        if kalan.startswith("ab"):
            kalan = kalan[2:]
        elif kalan.startswith("c"):
            kalan = kalan[1:]
        else:
            return False
    return True


def ayirt_edilebilir(tablo, kabul, x, y):
    # İki durumdan aynı kelimeleri oku. Farklı kabul sonucu veren bir son ek ara.
    bekleyen, gorulen = [(x, y)], {(x, y)}
    while bekleyen:
        p, q = bekleyen.pop()
        if (p in kabul) != (q in kabul):
            return True
        for h in ALFABE:
            cift = (tablo[p][h], tablo[q][h])
            if cift not in gorulen:
                gorulen.add(cift)
                bekleyen.append(cift)
    return False


def kontrol(ifade, kural, sinir):
    nfa = thompson(postfix(ifade))
    dfa, kabul, _ = alt_kume(*nfa)
    mini, son, _ = minimize(dfa, kabul)
    if ifade == GRUP:
        assert (len(nfa[0]), len(dfa), len(mini)) == (18, 6, 5)
    for i, satir in enumerate(mini):
        assert set(satir) == set(ALFABE)
        for j in range(i):
            assert ayirt_edilebilir(mini, son, i, j), (ifade, i, j)
    adet = 0
    for n in range(sinir + 1):
        for harfler in product(ALFABE, repeat=n):
            s = "".join(harfler)
            beklenen = kural(s)
            assert simule(dfa, kabul, s)[1] == beklenen, (ifade, s, "DFA")
            assert simule(mini, son, s)[1] == beklenen, (ifade, s, "Minimum DFA")
            adet += 1
    print(f"{ifade:18} {adet:5} kelime doğru, {len(mini)} minimum durum.")
    return adet


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Testler için -O seçeneğini kaldırın.")
    toplam = kontrol(GRUP, g01_kurali, 8)
    for ifade, kural in [
        ("(a|b)*abb", lambda s: s.endswith("abb") and "c" not in s),
        ("a(b|c)+a?", ornek_iki),
        ("(ab|c)*b", ornek_uc),
        ("a|bc*", lambda s: s == "a" or (s.startswith("b") and not s[1:].strip("c"))),
        ("(a|b|c)*", lambda s: True),
        ("(a?)*", lambda s: not s.strip("a")),
        ("(ab)+", lambda s: bool(s) and s == "ab" * (len(s) // 2)),
        ("a?", lambda s: s in ("", "a")),
    ]:
        toplam += kontrol(ifade, kural, 6)
    for ifade in ["", "(", ")", "a|", "|b", "d", "a(b", "()", "a||b", "*a", "a.b"]:
        try:
            postfix(ifade)
        except ValueError:
            continue
        raise AssertionError(ifade)
    try:
        simule([dict.fromkeys(ALFABE, 0)], {0}, "d")
    except ValueError:
        pass
    else:
        raise AssertionError("Alfabe dışı kelime reddedilmedi.")
    print(f"Toplam {toplam} kelime testi ve 12 hatalı girdi kontrolü geçti.")
