"""Düzenli ifadeden tam, en küçük DFA'ya dönüşüm. Durum numaraları 0'dan başlar."""

ALFABE = "abc"
EPS = "ε"


def postfix(ifade):
    """Örtük birleştirmeleri nokta ile gösterip operatörleri öncelikle sırala."""
    cikti, yigin = [], []
    oncelik = {"|": 1, ".": 2}
    operand_var = False

    def ikili(islem):
        while yigin and yigin[-1] != "(" and oncelik[yigin[-1]] >= oncelik[islem]:
            cikti.append(yigin.pop())
        yigin.append(islem)

    for sira, simge in enumerate(ifade, 1):
        if simge in ALFABE or simge == "(":
            if operand_var:  # ab, a(b), (a)b ve a*b gibi yan yana gelen parçalar
                ikili(".")
            if simge == "(":
                yigin.append(simge)
                operand_var = False
            else:
                cikti.append(simge)
                operand_var = True
        elif simge not in "|)*+?":
            raise ValueError(f"{sira}. karakter geçersiz: {simge!r}")
        elif not operand_var:
            raise ValueError(f"{sira}. konumda bir harf veya açılış parantezi bekleniyor.")
        elif simge in "*+?":
            cikti.append(simge)  # Tekli son ekler en yüksek önceliğe sahip.
        elif simge == "|":
            ikili(simge)
            operand_var = False
        else:
            while yigin and yigin[-1] != "(":
                cikti.append(yigin.pop())
            if not yigin:
                raise ValueError("Fazladan kapanış parantezi.")
            yigin.pop()
    if not operand_var:
        raise ValueError("Düzenli ifade boş veya eksik.")
    if "(" in yigin:
        raise ValueError("Kapanmamış parantez.")
    return "".join(cikti + yigin[::-1])


def thompson(sirali):
    """Her yığın elemanı bir NFA parçasının başlangıç ve bitiş durumudur."""
    gecis, parcalar = [], []

    def yeni():
        gecis.append({s: set() for s in ALFABE + EPS})
        return len(gecis) - 1

    for op in sirali:
        if op in ALFABE:
            ilk, son = yeni(), yeni()
            gecis[ilk][op].add(son)
        elif op == ".":
            sag, son = parcalar.pop()
            ilk, sol = parcalar.pop()
            gecis[sol][EPS].add(sag)
        elif op == "|":
            b, b_son = parcalar.pop()
            a, a_son = parcalar.pop()
            ilk, son = yeni(), yeni()
            gecis[ilk][EPS].update((a, b))
            gecis[a_son][EPS].add(son)
            gecis[b_son][EPS].add(son)
        else:
            ic, bitis = parcalar.pop()
            ilk, son = yeni(), yeni()
            gecis[ilk][EPS].add(ic)
            gecis[bitis][EPS].add(son)
            if op in "*?":  # Parçayı hiç okumadan geçmek mümkün.
                gecis[ilk][EPS].add(son)
            if op in "*+":  # Parçayı bir kez daha okumak mümkün.
                gecis[bitis][EPS].add(ic)
        parcalar.append((ilk, son))
    baslangic, kabul = parcalar.pop()
    return gecis, baslangic, kabul


def kapanis(nfa, durumlar):
    """Sıfır veya daha çok ε geçişiyle ulaşılabilen durumları bir kez ziyaret et."""
    gorulen = set(durumlar)
    bekleyen = list(gorulen)
    while bekleyen:
        for hedef in nfa[bekleyen.pop()][EPS]:
            if hedef not in gorulen:
                gorulen.add(hedef)
                bekleyen.append(hedef)
    return frozenset(gorulen)


def alt_kume(nfa, baslangic, son):
    """Ulaşılabilir kümeleri keşif sırasına göre D0, D1, ... olarak numarala."""
    kumeler = [kapanis(nfa, {baslangic})]
    numara = {kumeler[0]: 0}
    dfa, kabul = [], set()
    while len(dfa) < len(kumeler):
        i = len(dfa)
        kaynak = kumeler[i]
        if son in kaynak:
            kabul.add(i)
        satir = {}
        for harf in ALFABE:
            adim = {q for p in kaynak for q in nfa[p][harf]}
            hedef = kapanis(nfa, adim)
            # Boş küme de gerçek bir durumdur. Her harfte kendisine döner.
            if hedef not in numara:
                numara[hedef] = len(kumeler)
                kumeler.append(hedef)
            satir[harf] = numara[hedef]
        dfa.append(satir)
    return dfa, kabul, kumeler


def minimize(dfa, kabul):
    """Tablo doldurma ile ayırt edilebilir durum çiftlerini işaretle."""
    n = len(dfa)
    ciftler = [(i, j) for i in range(n) for j in range(i)]
    farkli = {(i, j) for i, j in ciftler if (i in kabul) != (j in kabul)}
    degisti = True
    while degisti:
        degisti = False
        for i, j in ciftler:
            if (i, j) in farkli:
                continue
            for harf in ALFABE:
                p, q = dfa[i][harf], dfa[j][harf]
                if (max(p, q), min(p, q)) in farkli:
                    farkli.add((i, j))
                    degisti = True
                    break

    # İşaretlenmemiş çiftler eşdeğerdir. En küçük numaralı durum temsilcidir.
    gruplar, grup_no = [], {}
    for i in range(n):
        if i in grup_no:
            continue
        grup = [i] + [j for j in range(i + 1, n) if (j, i) not in farkli]
        for j in grup:
            grup_no[j] = len(gruplar)
        gruplar.append(grup)
    tablo = [{h: grup_no[dfa[g[0]][h]] for h in ALFABE} for g in gruplar]
    return tablo, {grup_no[i] for i in kabul}, gruplar


def simule(tablo, kabul, kelime):
    """Boş kelimede yalnızca başlangıç durumunun kabulüne bakılır."""
    yol = [0]
    for i, harf in enumerate(kelime, 1):
        if harf not in ALFABE:
            raise ValueError(f"{i}. harf alfabe dışında: {harf!r}. Yalnızca a, b, c girin.")
        yol.append(tablo[yol[-1]][harf])
    return yol, yol[-1] in kabul
