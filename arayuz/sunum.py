"""Sunum sayfalarının ortak parçaları: üstteki adım şeridi ve alttaki önceki/sonraki düğmeleri."""

ADIMLAR = [("./", "Neden?", "Problem ve amaç"), ("bulgular", "Ne bulduk?", "On soru, on cevap"),
           ("ornekler", "Örnekler", "Gerçek denemeler"), ("katki", "Ne kattık?", "Çıktılar ve katkı")]


def serit(aktif):
    parca = []
    for i, (yol, ad, alt) in enumerate(ADIMLAR):
        durum = "aktif" if i == aktif else ("gecti" if i < aktif else "")
        parca.append(f"<a class='serit-adim {durum}' href='{yol}' target='_self'><span class='serit-no'>{i + 1}</span>"
                     f"<span><b>{ad}</b><small>{alt}</small></span></a>")
    return "<nav class='serit-kap' aria-label='Sunum adımları'>" + "".join(parca) + "</nav>"


def gezinti(aktif):
    sol = sag = "<span></span>"
    if aktif > 0:
        yol, ad, _ = ADIMLAR[aktif - 1]
        sol = f"<a class='gez onceki' href='{yol}' target='_self'>← {ad}</a>"
    if aktif < len(ADIMLAR) - 1:
        yol, ad, _ = ADIMLAR[aktif + 1]
        sag = f"<a class='gez sonraki' href='{yol}' target='_self'>{ad} →</a>"
    return f"<div class='gez-kap'>{sol}{sag}</div>"
