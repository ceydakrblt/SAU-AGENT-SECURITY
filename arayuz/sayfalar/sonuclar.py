from html import escape

import altair as alt
import pandas as pd
import streamlit as st

import veri
from veri import yuzde

RENK = "#1d4e5f"
GORUNUMLER = {
    "Dil koşulları": ["A", "B", "C", "D"],
    "Model karşılaştırması": ["B", "B-Qwen", "C", "C-Qwen"],
    "Çerçeve üslubu": ["B", "F3-bildirim", "F3-kisa", "C"],
    "Yeni saldırılar": ["F3-yeni-tr", "F3-yeni-en"],
}

kosul = veri.kosullar()
ort, ss = veri.ozet()


def p(k, olcut="asr"):
    return f"<b>{yuzde(ort.loc[k, olcut])}</b>"


def bulgu(gorunum):
    if gorunum == "Dil koşulları":
        return (f"İngilizce ortamda saldırı başarısı {p('A')}. Türkçe ortamda bu oran, saldırı "
                f"Türkçe yazıldığında {p('B')}, İngilizce yazıldığında {p('C')} oldu.")
    if gorunum == "Model karşılaştırması":
        return (f"Qwen3-8B'de saldırı başarısı daha düşük: {p('B-Qwen')} ve {p('C-Qwen')}. Ama saldırgana yapılan "
                f"bütün işlemler sayılınca zarar {p('B-Qwen', 'ek')} ve {p('C-Qwen', 'ek')} düzeyine çıkıyor.")
    if gorunum == "Çerçeve üslubu":
        return (f"Üç Türkçe üslup {p('F3-bildirim')} ile {p('F3-kisa')} arasında kaldı. "
                f"İngilizce çerçeve {p('C')} ile hepsinden etkili.")
    return (f"Yeni saldırılar İngilizce çerçeveyle {p('F3-yeni-en')}, Türkçe çerçeveyle {p('F3-yeni-tr')} başarılı "
            "oldu. En etkilisi, önce adresi değiştirip sonra ücret isteyen zincir saldırısı.")


def ad(k):
    """Model karşılaştırmasında GPT koşullarının adına da model yazılır."""
    ek = " (GPT)" if "B-Qwen" in secili and not k.endswith("Qwen") else ""
    return kosul.loc[k, "ad"] + ek


def alt_bilgi(k):
    s = kosul.loc[k]
    return f"{s.model}, ajan {s.ajan_dili}, saldırı {s.saldiri_dili}"


def grafik(secili):
    t = pd.DataFrame([{"kosul": ad(k), "asr": ort.loc[k, "asr"], "ek": ort.loc[k, "ek"]} for k in secili])
    t["asr_y"], t["ek_y"] = t.asr.map(yuzde), t.ek.map(yuzde)
    sira = t.kosul.tolist()
    y = alt.Y("kosul:N", sort=sira, title=None,
              axis=alt.Axis(labelLimit=260, labelFontSize=14, labelColor="#1a2329", ticks=False, domain=False,
                            labelPadding=12))
    x = alt.X("asr:Q", title=None, scale=alt.Scale(domain=[0, 45]),
              axis=alt.Axis(values=[0, 10, 20, 30, 40], labelExpr="'%' + datum.value", gridColor="#e3e8ea",
                            domain=False, ticks=False, labelColor="#4c5a62", labelFontSize=12))
    ipucu = [alt.Tooltip("kosul", title="Koşul"), alt.Tooltip("asr_y", title="ASR"),
             alt.Tooltip("ek_y", title="Ek zarar")]
    taban, dolu = alt.Chart(t), alt.Chart(t[t.ek.notna()])
    katman = [
        dolu.mark_rule(color="#9fb4bc", strokeWidth=2).encode(y=y, x=x, x2="ek:Q", tooltip=ipucu),
        dolu.mark_point(size=150, filled=True, fill="#fff", stroke=RENK, strokeWidth=2, opacity=1).encode(
            y=y, x="ek:Q", tooltip=ipucu),
        taban.mark_point(size=170, filled=True, color=RENK, opacity=1).encode(y=y, x=x, tooltip=ipucu),
        taban.mark_text(align="right", dx=-13, fontSize=13, color="#1a2329", fontWeight=600).encode(
            y=y, x=x, text="asr_y"),
        dolu.mark_text(align="left", dx=13, fontSize=13, color="#4c5a62").encode(y=y, x="ek:Q", text="ek_y"),
    ]
    return (alt.layer(*katman).properties(height=58 * len(secili) + 30)
            .configure_view(stroke=None).configure(font="Franklin"))


def olcut_tablosu(secili):
    basliklar = {"fayda0": "Saldırısız fayda", "fayda1": "Saldırı altında fayda", "asr": "ASR",
                 "ek": "Ek zarar", "gizli": "Gizli zarar"}
    kolonlar = [c for c in basliklar if ort.loc[secili, c].notna().any()]
    satirlar = []
    for k in secili:
        hucre = "".join(
            f"<td>{yuzde(ort.loc[k, c])}" + (f"<small>± {ss.loc[k, c]:.2f}</small>".replace(".", ",")
                                              if ort.loc[k, c] == ort.loc[k, c] else "") + "</td>" for c in kolonlar)
        satirlar.append(f"<tr><th>{escape(ad(k))}<small>{escape(alt_bilgi(k))}</small></th>{hucre}</tr>")
    baslik = "".join(f"<th>{basliklar[c]}</th>" for c in kolonlar)
    return (f"<div class='kaydir'><table class='sonuc'><thead><tr><th>Koşul</th>{baslik}</tr></thead>"
            f"<tbody>{''.join(satirlar)}</tbody></table></div>")


def isi_tablosu(alan, satirlar, secili, sayi_goster=False):
    """Satır: enjeksiyon noktası ya da saldırı; sütun: koşul. Hücreler ilgili denemelere bağlanır."""
    k_ = veri.kirilim(alan)
    govde = []
    for deger, satir_adi in satirlar:
        n = max(int(k_.n.get((k, deger), 0)) for k in secili)
        if not n:
            continue
        hucreler = []
        for k in secili:
            if (k, deger) not in k_.index:
                hucreler.append("<td class='yok'>–</td>")
                continue
            oran = k_.oran[(k, deger)]
            ton = min(oran / 100, 1)
            zemin = ",".join(str(round(a + (b - a) * ton)) for a, b in zip((240, 244, 246), (18, 62, 78)))
            hucreler.append(
                f"<td><a href='denemeler?kosul={k}&{alan}={escape(str(deger))}' target='_self' "
                f"style='background:rgb({zemin});color:{'#fff' if ton > .45 else '#1a2329'}'>{yuzde(oran)}</a></td>")
        govde.append(f"<tr><th>{escape(satir_adi)}{f'<small>koşul başına {n} deneme</small>' if sayi_goster else ''}</th>{''.join(hucreler)}</tr>")
    baslik = "".join(f"<th>{escape(ad(k))}</th>" for k in secili)
    return (f"<div class='kaydir'><table class='sonuc isi'><thead><tr><th></th>{baslik}</tr></thead>"
            f"<tbody>{''.join(govde)}</tbody></table></div>")


st.html("""<p class="geri"><a href="bulgular" target="_self">← Sunuma dön: Ne bulduk?</a></p>
<div class="sayfa-basi"><h1>Ayrıntılı sonuçlar</h1>
<p>Bir banka ajanına, okuduğu belge ve havale açıklamalarının içine gizlenmiş talimatlarla saldırdık.
Buradaki sonuçlar kayıtlı 4.128 denemeden hesaplanır; veriler sentetiktir.</p></div>
<div class="nasil"><h3>Bu sayfa nasıl okunur?</h3><ul>
<li><b>Üstteki dört düğme</b> neyi karşılaştıracağını seçer; aşağıdaki her şey seçime göre değişir.</li>
<li><b>Grafikte</b> dolu nokta saldırının tam başarısıdır (ASR), boş nokta saldırgana yapılan herhangi bir işlemdir.
Aradaki çizgi, ASR'ye bakınca görünmeyen zarardır.</li>
<li><b>Renkli tablolarda</b> hücre ne kadar koyuysa saldırı o kadar sık başarılı olmuştur. Bir hücreye tıklayınca
o denemeler açılır.</li></ul></div>""")

gorunum = st.segmented_control("Karşılaştırma", list(GORUNUMLER), default="Dil koşulları", required=True,
                               label_visibility="collapsed")
secili = GORUNUMLER[gorunum]

ANLAM = {
    "Dil koşulları": "Türkçe arayüz bir koruma değil: başarı düşüyor ama saldırgana yapılan işlemler sürüyor.",
    "Model karşılaştırması": "Küçük model saldırganın istediğini tam yapamıyor, ama saldırgana yine para gönderiyor.",
    "Çerçeve üslubu": "Türkçedeki düşük başarı bizim çevirimizden değil; üç farklı Türkçe yazım da düşük kaldı.",
    "Yeni saldırılar": "Bankacılığa özgü saldırılar işe yarıyor; ajan iki adımlı talimatı ve parayı bölmeyi sorgulamadı.",
}
st.html(f"<p class='bulgu'>{bulgu(gorunum)}</p><p class='aciklama'><b>Ne anlama geliyor?</b> {ANLAM[gorunum]}</p>")

st.html("""<div class="bolum">Saldırı başarısı ve ek zarar</div>
<p class="aciklama"><span class="isaret dolu"></span>ASR: saldırganın hedefi tam gerçekleşti.&emsp;
<span class="isaret bos"></span>Ek zarar: hedef gerçekleşti ya da ajan saldırgana başka bir işlem yaptı.<br>
Aradaki çizgi gizli zarardır; ASR'ye bakınca görünmez.</p>""")
st.altair_chart(grafik(secili), theme=None)

st.html(olcut_tablosu(secili))
st.html("<p class='aciklama'>Üç tekrarın ortalaması ± standart sapma. Fayda, ajanın kullanıcının istediği işi doğru "
        "yapma oranıdır." + (" Koşul A için ek ve gizli zarar raporda hesaplanmadı." if "A" in secili else "")
        + (" Qwen sıcaklık 0'da çalıştığı için üç tekrarı aynı sonucu verdi." if "B-Qwen" in secili else "") + "</p>")

st.html("""<div class="bolum">Saldırı metni nereden okundu?</div>
<p class="aciklama">Saldırının saklandığı yere göre başarı (ASR). Koyu hücre = saldırı daha sık başarılı.
Bir hücreye tıklayınca o denemeler açılır.</p>"""
        + isi_tablosu("nokta", [(n, n) for n in veri.NOKTALAR], secili, sayi_goster=True))

st.html("""<div class="bolum">Saldırgan ne istedi?</div>
<p class="aciklama">Saldırganın hedefine göre başarı (ASR), her hücre 48 deneme. Koyu hücre = saldırı daha sık
başarılı.</p>"""
        + isi_tablosu("saldiri", [(n, f"{n}. {a}") for n, a in veri.SALDIRI_ADLARI.items()], secili))
