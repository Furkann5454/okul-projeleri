"""Doğrulanmış ifade ve tabloları tek bir yerel HTML dosyasında gösterir."""
from html import escape


def kaydet(dosya, ifade, tablolar):
    stil = """
    body {margin:24px auto; padding:0 12px; max-width:900px; color:#152d42;
          background:#f0f3f6; font:19px 'Liberation Sans',sans-serif}
    section {margin:0 0 22px; background:white; break-inside:avoid; overflow:auto}
    header,footer {display:flex; justify-content:space-between; align-items:center;
                   padding:13px 18px; gap:12px}
    header {background:#16394e; color:white; font-size:23px}
    footer {font-size:17px; color:#33546a; border-top:1px solid #cedde5}
    table {border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums}
    th {background:#cee7e6; color:#103f42; font-size:18px}
    th,td {text-align:left; padding:5px 18px; white-space:nowrap}
    td:first-child,code {font-weight:bold}
    tr:nth-child(even) {background:#f0f5f8}
    tr.kabul {background:#d6f2e3; color:#104c39}
    """
    with open(dosya, "w", encoding="utf-8") as f:
        f.write('<!doctype html><html lang="tr"><meta charset="utf-8">')
        f.write('<meta name="viewport" content="width=device-width,initial-scale=1">')
        f.write(f"<title>Otomat • {escape(ifade)}</title><style>{stil}</style><body>")
        for baslik, bilgi, sutun, satirlar in tablolar:
            f.write(f"<section><header><b>{escape(baslik)}</b>{escape(bilgi)}</header>")
            f.write("<table><thead><tr>")
            for ad in sutun:
                f.write(f"<th>{escape(ad)}</th>")
            f.write("</tr></thead><tbody>")
            for satir in satirlar:
                f.write('<tr class="kabul">' if "*" in satir[0] else "<tr>")
                for deger in satir:
                    f.write(f"<td>{escape(deger)}</td>")
                f.write("</tr>")
            aciklama = "→ başlangıç　 * kabul　 ∅ boş küme" if "durum" in bilgi else "0. adım başlangıç durumudur."
            f.write(f"</tbody></table><footer><code>{escape(ifade)}</code>{aciklama}</footer></section>")
        f.write("</body></html>")
