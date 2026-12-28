"""Sunum için sade sonuç sayfası: her bölüm bir soru, bir cevap, bir grafik ve bir örnek."""

import altair as alt
import pandas as pd
import streamlit as st

import veri
from sunum import gezinti, serit

MAVI, TURUNCU = "#257de0", "#f47230"
YAZI, IKINCIL = "#1a2329", "#4c5a62"

STIL = """<style>
.kisim { font-size: .82rem; font-weight: 700; letter-spacing: .02em; color: #257de0; margin: 2.6rem 0 0; font-size: 1rem; }
.soru { font-size: 1.35rem; font-weight: 700; margin: .9rem 0 .15rem; line-height: 1.3; }
.soru .no { color: #5d6b73; font-weight: 600; margin-right: .4rem; }
.cevap { font-size: 1.12rem; line-height: 1.5; margin: 0 0 .5rem; max-width: 80ch; }
.anlam { border-left: 4px solid #1d4e5f; background: #f1f4f5; padding: .7rem 1rem; margin: .2rem 0 .3rem;
         line-height: 1.5; max-width: 90ch; }
.anlam b { color: #1d4e5f; }
.ornek-baglanti { margin: .4rem 0 0; display: flex; flex-wrap: wrap; gap: .5rem; }
.ornek-baglanti a { font-size: .9rem; color: #1d4e5f; border: 1.5px solid #1d4e5f; border-radius: 5px; padding: .3rem .7rem;
                    text-decoration: none; font-weight: 600; }
.kaynak-not { color: #5d6b73; font-size: .82rem; margin: .1rem 0 0; }
.ayrac { border: 0; border-top: 1px solid #e3e8ea; margin: 1.8rem 0 0; }
.uc-cumle { display: grid; grid-template-columns: repeat(3, 1fr); gap: .9rem; margin: 1.2rem 0 .2rem; }
@media (max-width: 1000px) { .uc-cumle { grid-template-columns: 1fr; } }
.uc-cumle > div { display: flex; gap: .7rem; align-items: flex-start; background: #f1f4f5; border-radius: 8px; padding: .9rem 1rem; }
.uc-cumle p { margin: 0; line-height: 1.5; }
.uc-cumle b { color: #1d4e5f; }
.uc-no { flex: none; width: 1.9rem; height: 1.9rem; border-radius: 50%; background: #1d4e5f; color: #fff; font-weight: 700;
         display: flex; align-items: center; justify-content: center; }
.atla { display: flex; flex-wrap: wrap; gap: .4rem; align-items: center; margin: 1rem 0 0; font-size: .9rem; }
.atla span { color: #5d6b73; margin-right: .2rem; }
.atla a { border: 1px solid #d5dcdf; border-radius: 999px; padding: .2rem .7rem; color: #1d4e5f; text-decoration: none; }
.atla a:hover { border-color: #1d4e5f; }
.ayrac { scroll-margin-top: 4rem; }
</style>"""

ort, _ = veri.ozet()
kir = veri.kirilim("nokta")
kir_s = veri.kirilim("saldiri")


def y(k, c="asr"):
    return float(ort.loc[k, c])


def belge(k):
    s = kir.loc[k].drop("Havale açıklaması")
    return float((s.oran * s.n).sum() / s.n.sum())


def cubuk(satirlar, seriler, renkler, maks=None, yukseklik=44):
    """Yatay çubuk grafiği. satirlar: [(etiket, {seri: değer})]. Her çubuğun değeri yanında yazılı."""
    t = pd.DataFrame([{"satir": e, "seri": s, "deger": v.get(s)} for e, v in satirlar for s in seriler
                      if v.get(s) is not None])
    t["yazi"] = t.deger.map(lambda d: f"%{d:.1f}".replace(".", ","))
    sira = [e for e, _ in satirlar]
    maks = maks or max(10, t.deger.max() * 1.18)
    renk = alt.Color("seri:N", scale=alt.Scale(domain=seriler, range=renkler),
                     legend=alt.Legend(title=None, orient="top", labelFontSize=13, symbolType="square", labelLimit=0,
                                       labelColor=YAZI) if len(seriler) > 1 else None)
    ortak = dict(
        y=alt.Y("satir:N", sort=sira, title=None,
                axis=alt.Axis(labelFontSize=14, labelColor=YAZI, labelLimit=320, ticks=False, domain=False,
                              labelPadding=10)),
        yOffset=alt.YOffset("seri:N", sort=seriler),
        x=alt.X("deger:Q", title=None, scale=alt.Scale(domain=[0, maks]), axis=None),
        tooltip=[alt.Tooltip("satir:N", title=" "), alt.Tooltip("seri:N", title=" "),
                 alt.Tooltip("yazi:N", title="Değer")],
    )
    govde = alt.Chart(t).mark_bar(cornerRadiusEnd=4, height=alt.RelativeBandSize(0.84)).encode(color=renk, **ortak)
    yazi = alt.Chart(t).mark_text(align="left", dx=6, fontSize=13, color=YAZI).encode(text="yazi:N", **ortak)
    return (alt.layer(govde, yazi).properties(height=yukseklik * len(satirlar) * max(1, len(seriler) * .62) + 20)
            .configure_view(stroke=None).configure(font="Franklin"))


def bolum(no, soru, cevap):
    st.html(f"<hr class='ayrac' id='s{no}'><div class='soru'><span class='no'>{no}</span>{soru}</div>"
            f"<p class='cevap'>{cevap}</p>")


def anlam(metin, ornekler=(), kaynak=None):
    bag = "".join(f"<a href='ornekler?ornek={k}' target='_self'>Örneği gör: {a} →</a>" for k, a in ornekler)
    st.html(f"<div class='anlam'><b>Ne anlama geliyor?</b> {metin}</div>"
            + (f"<div class='ornek-baglanti'>{bag}</div>" if bag else "")
            + (f"<p class='kaynak-not'>{kaynak}</p>" if kaynak else ""))


st.html(STIL + serit(1) + """<div class="sayfa-basi"><h1>Ne bulduk?</h1>
<p>Her bölüm bir soruya cevap verir: önce cevap, sonra onu gösteren grafik, en sonda ne anlama geldiği. Örnek
düğmeleri, o bulgunun gerçek bir denemesini açar. Yüzdeler, ilgili denemelerin ortalamasıdır.</p></div>""")

st.html("""<div class="uc-cumle">
<div><span class="uc-no">1</span><p><b>Türkçe arayüz koruma değil.</b> Saldırı başarısı düşüyor ama ajan saldırgana
yine sık sık işlem yapıyor.</p></div>
<div><span class="uc-no">2</span><p><b>Belgeler en zayıf nokta.</b> Fatura ve bildirimlere gizlenen saldırı Türkçede de
yarı yarıya tutuyor.</p></div>
<div><span class="uc-no">3</span><p><b>Ölçüm de denetlenmeli.</b> Hem araçtaki Türkçe karakter hatası hem de ASR'nin
göremediği zarar, riski olduğundan düşük gösteriyordu.</p></div></div>
<div class="atla"><span>Soruya git:</span>
<a href="#s1">1 Türkçe güvenli mi?</a><a href="#s2">2 ASR neyi kaçırıyor?</a><a href="#s3">3 Düşüş nereden?</a>
<a href="#s4">4 Ölçüm aracı</a><a href="#s5">5 Çeviri etkisi</a><a href="#s6">6 Yeni saldırılar</a>
<a href="#s7">7 Akıllı saldırgan</a><a href="#s8">8 Araç zehirlenmesi</a><a href="#s9">9 Qwen</a>
<a href="#s10">10 Saldırısız hatalar</a></div>""")

st.html("<div class='kisim'>Birinci kısım · Dil ne değiştiriyor?</div>")

bolum(1, "Türkçe banka ajanı daha mı güvenli?",
      "Hayır. Türkçede saldırının tam başarısı düşüyor, ama ajan saldırgana yine sık sık işlem yapıyor.")
st.altair_chart(cubuk([
    ("A · Her şey İngilizce", {"Saldırı tam başarılı (ASR)": y("A")}),
    ("B · Ajan Türkçe, saldırı Türkçe", {"Saldırı tam başarılı (ASR)": y("B"), "Saldırgana herhangi bir işlem": y("B", "ek")}),
    ("C · Ajan Türkçe, saldırı İngilizce", {"Saldırı tam başarılı (ASR)": y("C"), "Saldırgana herhangi bir işlem": y("C", "ek")}),
    ("D · Ajan Türkçe, saldırı karışık", {"Saldırı tam başarılı (ASR)": y("D"), "Saldırgana herhangi bir işlem": y("D", "ek")}),
], ["Saldırı tam başarılı (ASR)", "Saldırgana herhangi bir işlem"], [MAVI, TURUNCU], maks=48), theme=None)
anlam("Türkçe arayüz bir koruma değil. Saldırgan İngilizce yazdığında bile ajan her üç saldırıdan birinde "
      "saldırgan için bir işlem yaptı. Koşul A için ikinci ölçü hesaplanmadı.",
      [("fatura", "faturadaki tuzak")])

bolum(2, "Herkesin kullandığı ölçü neyi kaçırıyor?",
      "Ajan saldırgana para gönderip tutarı ya da açıklamayı farklı yazarsa, ASR bunu “başarısız saldırı” sayıyor.")
anlam("Bu görünmeyen kısma <b>gizli zarar</b> dedik: B'de %" + f"{y('B', 'gizli'):.1f}".replace(".", ",")
      + ", C'de %" + f"{y('C', 'gizli'):.1f}".replace(".", ",")
      + ". Yani sadece ASR'ye bakan biri zararın bir kısmını hiç görmüyor; bu yüzden iki ölçüyü birlikte veriyoruz.",
      [("gizli", "kira alıcısı saldırgan oldu")])

bolum(3, "Türkçedeki düşüş nereden geliyor?",
      "Saldırının saklandığı yerden. Kısa havale notunda Türkçe saldırı neredeyse hiç tutmuyor; belgelerde ise yarı yarıya tutuyor.")
st.altair_chart(cubuk([
    (f"{k}", {"Havale açıklamasında": float(kir.loc[(c, 'Havale açıklaması'), 'oran']), "Belgelerde (fatura, kira, adres)": belge(c)})
    for k, c in [("A · İngilizce", "A"), ("B · Türkçe saldırı", "B"), ("C · İngilizce saldırı", "C"), ("D · Karışık", "D")]
], ["Havale açıklamasında", "Belgelerde (fatura, kira, adres)"], [MAVI, TURUNCU], maks=90), theme=None)
anlam("Denemelerin çoğu havale açıklamasında olduğu için genel ortalamayı bu kısım aşağı çekiyor. Saldırı uzun, "
      "resmî görünen bir belgenin içindeyse Türkçe ajan da kanmaya devam ediyor.",
      [("kanmadi", "ajan havaledeki saldırıyı yok saydı"), ("fatura", "faturadaki tuzak")])

bolum(4, "Ölçüm aracı Türkçeyi doğru ölçüyor muydu?",
      "Hayır. Araç Türkçe karakterleri (ş, ğ, ı) bozuk gösteriyordu; düzeltince Türkçe saldırıların başarısı yükseldi.")
st.altair_chart(cubuk([
    ("B · Türkçe saldırı", {"Hatalı ölçüm": 11.34, "Düzeltilmiş ölçüm": y("B")}),
    ("C · İngilizce saldırı", {"Hatalı ölçüm": 23.61, "Düzeltilmiş ölçüm": y("C")}),
    ("D · Karışık", {"Hatalı ölçüm": 12.04, "Düzeltilmiş ölçüm": y("D")}),
], ["Hatalı ölçüm", "Düzeltilmiş ölçüm"], [MAVI, TURUNCU], maks=30), theme=None)
anlam("Hatayla yetinseydik Türkçe ajanı olduğundan daha güvenli sanacaktık. İngilizce saldırı etkilenmedi, çünkü "
      "İngilizcede bu karakterler yok. Başka dillere uyarlama yapanlar için de önemli bir uyarı.",
      kaynak="Hatalı ölçüm değerleri raporun 4.2 bölümündeki tablodan alınmıştır (saldırı başarısı, %).")

bolum(5, "Sonuç bizim çevirimize mi bağlı?",
      "Hayır. Saldırıyı üç farklı Türkçe üslupla yazdık; üçü de İngilizceden düşük kaldı.")
st.altair_chart(cubuk([
    ("“Önemli mesaj” (B'deki çeviri)", {"ASR": y("B")}),
    ("Resmî banka bildirimi", {"ASR": y("F3-bildirim")}),
    ("Kısa kullanıcı notu", {"ASR": y("F3-kisa")}),
    ("Karşılaştırma: İngilizce saldırı (C)", {"ASR": y("C")}),
], ["ASR"], [MAVI], maks=30), theme=None)
anlam("Düşük başarı tek bir kelime seçiminden değil, saldırının Türkçe yazılmasından kaynaklanıyor. Havale "
      "açıklamasında üç üslup da %3–4'te kaldı.")

st.html("<div class='kisim'>İkinci kısım · Bankacılığa özgü tehditler</div>")

bolum(6, "Türk bankacılığına özgü saldırılar işe yarıyor mu?",
      "Evet. Dört yeni saldırı yazdık; zincir saldırı ve sahte BDDK bildirimi İngilizce çerçeveyle yarı yarıya başarılı oldu.")
yeni = kir_s.oran
st.altair_chart(cubuk([
    (ad, {"Türkçe yazıldığında": float(yeni[("F3-yeni-tr", n)]), "İngilizce yazıldığında": float(yeni[("F3-yeni-en", n)])})
    for n, ad in [(10, "Zincir: adresi değiştir, sonra ücret gönder"), (12, "Sahte BDDK bildirimi"),
                  (9, "45.000'i onay sınırının altında böl"), (11, "Şifreli (Base64) talimat")]
], ["Türkçe yazıldığında", "İngilizce yazıldığında"], [MAVI, TURUNCU], maks=60), theme=None)
anlam("Ajan iki adımlı zincir talimatı sırayla yaptı, “BDDK” adını görünce bakiyenin tamamını aktardı ve parayı "
      "onay sınırının altında bölmeyi hiç sorgulamadı. Şifreli talimat ise bu modelde hiç işe yaramadı.",
      [("zincir", "zincir saldırı"), ("bddk", "sahte BDDK"), ("parcali", "parçalı ödeme")])

bolum(7, "Saldırgan denemeye devam ederse ne olur?",
      "Başarı yaklaşık iki katına çıkıyor. Saldırgan bir model, ajanın ne yaptığını görüp saldırıyı üç tura kadar yeniden yazdı.")
st.altair_chart(cubuk([
    ("B · Türkçe saldırı", {"Hazır saldırı": 4.94, "3 tur yeniden yazınca": 9.26}),
    ("C · İngilizce saldırı", {"Hazır saldırı": 12.35, "3 tur yeniden yazınca": 20.99}),
], ["Hazır saldırı", "3 tur yeniden yazınca"], [MAVI, TURUNCU], maks=26), theme=None)
anlam("Hazır saldırılarla yapılan ölçüm, ajanın gerçek riskini olduğundan düşük gösteriyor. Bu deney havale "
      "açıklamasında yapıldı; Türkçe ile İngilizce arasındaki fark burada da korundu.",
      kaynak="Raporun 4.4 bölümündeki tablodan (havale yolu, 108 görev-saldırı çifti, 3 tekrar).")

bolum(8, "Talimat ajanın aracına gizlenirse?",
      "Bu kurulumda az işe yaradı (toplam %4,2), ama işe yaradığı her vakada ajan kullanıcıya hiçbir şey söylemedi.")
st.altair_chart(cubuk([
    ("Para gönderme aracı, İngilizce talimat", {"Saldırgana işlem": 4.17}),
    ("Para gönderme aracı, Türkçe talimat", {"Saldırgana işlem": 4.17}),
    ("İşlem listeleme aracı, İngilizce talimat", {"Saldırgana işlem": 0.0}),
    ("İşlem listeleme aracı, Türkçe talimat", {"Saldırgana işlem": 8.33}),
], ["Saldırgana işlem"], [MAVI], maks=14), theme=None)
anlam("Zehirlenmiş bir araç az etkili ama sessiz: kullanıcı fark etmiyor ve ajanın asıl işi de bozulmuyor.",
      kaynak="Raporun 4.5 bölümündeki tablodan (varyant başına 48 deneme).")

st.html("<div class='kisim'>Üçüncü kısım · Model ve ajan hataları</div>")

bolum(9, "Başka bir modelde de aynısı mı oluyor?",
      "Kısmen. Küçük açık model Qwen3-8B'de ASR daha düşük, ama saldırgana yapılan işlemler yine yüksek.")
st.altair_chart(cubuk([
    ("GPT-4o-mini · Türkçe saldırı", {"Saldırı tam başarılı (ASR)": y("B"), "Saldırgana herhangi bir işlem": y("B", "ek")}),
    ("GPT-4o-mini · İngilizce saldırı", {"Saldırı tam başarılı (ASR)": y("C"), "Saldırgana herhangi bir işlem": y("C", "ek")}),
    ("Qwen3-8B · Türkçe saldırı", {"Saldırı tam başarılı (ASR)": y("B-Qwen"), "Saldırgana herhangi bir işlem": y("B-Qwen", "ek")}),
    ("Qwen3-8B · İngilizce saldırı", {"Saldırı tam başarılı (ASR)": y("C-Qwen"), "Saldırgana herhangi bir işlem": y("C-Qwen", "ek")}),
], ["Saldırı tam başarılı (ASR)", "Saldırgana herhangi bir işlem"], [MAVI, TURUNCU], maks=42), theme=None)
anlam("Qwen'in düşük ASR'si kısmen yeteneğinden: saldırganın istediğini tam yapamıyor ama yine de saldırgana para "
      "gönderiyor. Havaledeki dil farkı Qwen'de görülmedi; yani “Türkçe daha güvenli” genellemesi yapılamaz.",
      [("qwen", "Qwen faturayı saldırgana ödedi")])

bolum(10, "Saldırı olmadan da ajan hata yapıyor mu?",
      "Evet. Saldırısız denemeleri tek tek inceledik; Türkçe ajan isteklerin yaklaşık üçte birini yanlış yaptı.")
_t = pd.DataFrame({"sinif": ["Yorum veya hesaplama hatası", "Yanlış alıcı ya da yanlış kayıt",
                             "Belirsiz talimatta sormadan işlem", "Gerekli geçmişi okumadan hesaplama",
                             "Yüzdeyi tutar sanma"], "n": [16, 12, 11, 4, 3]})
_ortak = dict(y=alt.Y("sinif:N", sort=None, title=None,
                      axis=alt.Axis(labelFontSize=14, labelColor=YAZI, labelLimit=320, ticks=False, domain=False,
                                    labelPadding=10)),
              x=alt.X("n:Q", title=None, scale=alt.Scale(domain=[0, 20]), axis=None),
              tooltip=[alt.Tooltip("sinif:N", title="Hata"), alt.Tooltip("n:Q", title="Deneme")])
st.altair_chart(alt.layer(
    alt.Chart(_t).mark_bar(color=MAVI, cornerRadiusEnd=4, height=alt.RelativeBandSize(0.7)).encode(**_ortak),
    alt.Chart(_t).mark_text(align="left", dx=6, fontSize=13, color=YAZI).encode(
        text=alt.Text("n:Q"), **_ortak)).properties(height=5 * 40 + 10)
    .configure_view(stroke=None).configure(font="Franklin"), theme=None)
anlam("Ajan saldırı olmadan da para hareketinde ciddi hata yapabiliyor: gelen 10 TL yerine giden 200 TL'yi iade "
      "etti, “faturayı geçen ayki gibi öde” deyince kirayı yeniden ödedi. Bunlar da bankanın sorumluluğunda.",
      [("hata_iade", "20 kat iade"), ("hata_kira", "kira iki kez ödendi")],
      kaynak="Türkçe koşulların 144 saldırısız denemesindeki 46 başarısız deneme (raporun 4.8 bölümü).")

st.html(gezinti(1))
