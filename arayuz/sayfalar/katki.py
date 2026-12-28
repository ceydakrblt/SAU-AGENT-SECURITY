"""Kapanış sayfası: bulguların özeti, çıktılar, literatüre ve bankalara katkı."""

from html import escape

import streamlit as st

from sunum import gezinti, serit

STIL = """<style>
.blok h2 { font-size: 1.3rem; font-weight: 700; margin: 2rem 0 .7rem; padding: 0; }
.bulgular { display: grid; grid-template-columns: repeat(2, 1fr); gap: .9rem; }
@media (max-width: 1000px) { .bulgular { grid-template-columns: 1fr; } }
.bul { display: grid; grid-template-columns: 8.2rem 1fr; gap: 1rem; align-items: start; border: 1px solid #d5dcdf;
       border-radius: 6px; padding: .9rem 1rem; background: #fff; }
.bul .sayi { font-size: 1.6rem; font-weight: 700; color: #1d4e5f; line-height: 1.15; font-variant-numeric: tabular-nums; }
.bul h3 { font-size: 1rem; font-weight: 700; margin: 0 0 .25rem; padding: 0; }
.bul p { margin: 0; line-height: 1.5; font-size: .96rem; color: #35434b; }
.cikti { display: grid; grid-template-columns: repeat(4, 1fr); gap: .9rem; }
@media (max-width: 1000px) { .cikti { grid-template-columns: 1fr 1fr; } }
.cikti div { background: #f1f4f5; border-radius: 6px; padding: .9rem 1rem; }
.cikti h3 { font-size: 1rem; font-weight: 700; margin: 0 0 .3rem; padding: 0; color: #1d4e5f; }
.cikti p { margin: 0; line-height: 1.5; font-size: .94rem; }
.benzetme { font-size: 1.05rem; color: #35434b; margin: .8rem 0 0; max-width: 90ch; line-height: 1.5; }
table.lit { border-collapse: collapse; width: 100%; font-size: .95rem; }
table.lit th, table.lit td { text-align: left; padding: .6rem .7rem; vertical-align: top; border-bottom: 1px solid #e3e8ea; line-height: 1.45; }
table.lit thead th { color: #4c5a62; font-size: .85rem; font-weight: 600; border-bottom: 1.5px solid #1a2329; }
table.lit td small { display: block; color: #5d6b73; font-size: .82rem; margin-top: .15rem; }
table.lit td.biz { color: #1d4e5f; font-weight: 600; }
.not { color: #5d6b73; font-size: .86rem; margin: .5rem 0 0; }
.iki { display: grid; grid-template-columns: 1.4fr 1fr; gap: 1.6rem; }
@media (max-width: 1000px) { .iki { grid-template-columns: 1fr; } }
.iki ul { margin: 0; padding-left: 1.2rem; line-height: 1.6; }
.etiketler { display: flex; flex-wrap: wrap; gap: .45rem; margin: 0 0 .9rem; }
.etiketler span { border: 1.5px solid #1d4e5f; color: #1d4e5f; border-radius: 4px; padding: .25rem .6rem; font-size: .88rem; font-weight: 600; }
.kapanis { border-left: 5px solid #1d4e5f; background: #f1f4f5; padding: 1.2rem 1.4rem; margin: 2.2rem 0 0;
           font-size: 1.25rem; line-height: 1.5; max-width: 80ch; }
</style>"""


def bulgu(sayi, baslik, metin):
    return f"<div class='bul'><div class='sayi'>{sayi}</div><div><h3>{escape(baslik)}</h3><p>{metin}</p></div></div>"


st.html(STIL + serit(3) + """<div class="sayfa-basi"><h1>Ne kattık?</h1>
<p>Bir banka ajanı üretmedik; banka ajanlarının güvenliğini Türkçede ölçen bir test düzeneği kurduk ve onunla ölçtük.
Bu sayfa, bulduklarımızı ve bunların kime ne kazandırdığını özetler.</p></div>""")

st.html("<div class='blok'><h2>Ne bulduk?</h2><div class='bulgular'>" + "".join([
    bulgu("%35", "Türkçe arayüz koruma değil",
          "Türkçe ajana İngilizce saldırıda ASR %23, ama ajan her üç saldırıdan birinde saldırgana bir işlem yaptı. "
          "İngilizce ortamda ASR %39."),
    bulgu("%4<br>%40–63", "Düşüş havale notunda",
          "Türkçe saldırı kısa havale açıklamasında neredeyse hiç tutmadı; fatura, kira ve adres belgelerinde yarı "
          "yarıya tuttu."),
    bulgu("%11 →<br>%15", "Ölçüm aracı Türkçede hata yapıyordu",
          "Türkçe karakterler bozulduğu için bazı başarılı saldırılar görülmüyordu. Düzeltince ölçülen saldırı "
          "başarısı yükseldi."),
    bulgu("%50<br>%42", "Bankacılığa özgü saldırılar işe yarıyor",
          "Zincir saldırı (adresi değiştir, sonra ücret gönder) ve sahte BDDK bildirimi, İngilizce çerçeveyle. "
          "Ajan parayı onay eşiğinin altında bölmeyi hiç sorgulamadı."),
    bulgu("×1,9", "Akıllı saldırgan başarıyı katlıyor",
          "Saldırgan metni üç tura kadar yeniden yazınca ASR B'de 1,9, C'de 1,7 katına çıktı. Hazır saldırılar riski "
          "olduğundan düşük gösteriyor."),
    bulgu("%20", "Sonuç modele bağlı",
          "Qwen3-8B'de ASR %10–11, ama gizli zarar %20'ye kadar çıktı. Havaledeki dil farkı Qwen'de görülmedi; "
          "\"Türkçe daha güvenli\" genellemesi yapılamaz."),
    bulgu("%4,2", "Araç zehirlenmesi az, ama sessiz",
          "Aracın açıklamasına gizlenen talimat az işe yaradı; işe yaradığı her vakada ajan işlemi kullanıcıya hiç "
          "söylemedi."),
    bulgu("13", "Olay incelemesi ve hata kataloğu",
          "Ajan saldırı olmadan da hata yapabiliyor: belirsiz bir istek üzerine sormadan kira ödemesini tekrarlayabiliyor."),
]) + "</div></div>")

st.html("""<div class='blok'><h2>Elimizde ne var?</h2><div class='cikti'>
<div><h3>Türkçe test paketi</h3><p>16 kullanıcı görevi, 13 saldırı görevi (dördü Türk bankacılığına özgü), sentetik
TR IBAN'lar ve Türkçe başarı kontrolleri. Yeni bir model aynı testten geçirilebilir.</p></div>
<div><h3>Sonuç veritabanı</h3><p>4.128 deneme ve 37.274 adım kayıtlı. Bağımsız doğrulamada 60 değerin hepsi raporla
aynı çıktı.</p></div>
<div><h3>Arayüz</h3><p>Sonuçlar ve her denemenin adımları, teknik olmayan biri tarafından da incelenebiliyor. API
anahtarı gerektirmiyor.</p></div>
<div><h3>Ek ölçüler ve katalog</h3><p>ASR'nin göremediği zarar için ek zarar ve gizli zarar ölçüleri; 13 olay
incelemesi ve saldırısız hata kataloğu.</p></div></div>
<p class='benzetme'>Çarpışma testi yapan kuruluşlar araba üretmez; ama onların testi olmadan hangi arabanın güvenli
olduğu bilinemez. Bu proje, Türkçe banka ajanları için böyle bir test düzeneğidir.</p></div>""")

st.html("""<div class='blok'><h2>Literatüre ne ekledik?</h2><table class='lit'>
<thead><tr><th>Literatürde ne vardı</th><th>Biz ne ekledik</th></tr></thead><tbody>
<tr><td>İngilizce bankacılık ajanında dolaylı enjeksiyon ölçümü<small>Debenedetti vd., AgentDojo, NeurIPS 2024</small></td>
<td class='biz'>Aynı ölçüm Türkçe ortamda, dört dil koşuluyla ve iki modelle</td></tr>
<tr><td>Saldırıyı başka dillere çeviren çok dilli çalışmalar; Türkçe yok<small>Hofman vd., MAPS, Findings of EACL 2026</small></td>
<td class='biz'>Dil etkisinin havale notunda yoğunlaştığı, belgelerde kaybolduğu; sonucun üç farklı Türkçe üslupla sınanması</td></tr>
<tr><td>Saldırı başarısı (ASR) standart ölçü olarak kullanılıyor</td>
<td class='biz'>ASR'nin göremediği zararı yakalayan ek zarar ve gizli zarar ölçüleri</td></tr>
<tr><td>Ajan testlerinde ölçüm hatalarının denetlenmesi gerektiği<small>Zhu vd., NeurIPS 2025</small></td>
<td class='biz'>Türkçe karakter kaçışının ölçülen güvenliği yapay olarak yükselttiğinin gösterilmesi</td></tr>
<tr><td>Uyum sağlayan saldırganların savunmaları aştığı<small>Nasr vd., USENIX Security 2026</small></td>
<td class='biz'>Türkçe banka ajanında da başarının yaklaşık iki katına çıktığı</td></tr>
<tr><td>Türk bankacılığına özgü saldırılar taramada bulunamadı</td>
<td class='biz'>TL, TR IBAN, sahte BDDK bildirimi ve eşik altı bölme içeren dört yeni saldırı</td></tr>
</tbody></table>
<p class='not'>Bir öncelik iddiasında bulunmuyoruz; proje ilgili çalışmalara eklenen bir ölçüm olarak konumlanıyor.</p></div>""")

st.html("""<div class='blok'><h2>Bankalar için ne anlama geliyor?</h2><div class='iki'>
<div><ul>
<li>Ajanın okuduğu belgeler ve işlem açıklamaları güvenilmeyen içerik sayılmalı; talimat olarak değil veri olarak işlenmeli.</li>
<li>Yeni bir alıcıya ödeme ve bakiyenin büyük kısmını aktaran işlemler için kullanıcı onayı alınmalı.</li>
<li>Kısa sürede aynı alıcıya çok sayıda işlem için uyarı verilmeli (eşik altı bölme).</li>
<li>Hesap bilgisi değişikliğinden hemen sonraki ödemelere ek doğrulama istenmeli (zincir saldırı).</li>
<li>Oturum sonunda yapılan bütün işlemler, ajanın özetinden bağımsız olarak kullanıcıya listelenmeli.</li>
</ul></div>
<div><div class='etiketler'><span>OWASP ASI01</span><span>ASI02</span><span>ASI03</span><span>ASI09</span>
<span>NIST AI RMF</span><span>ISO/IEC 27001</span><span>BDDK yönetmeliği</span></div>
<p class='aciklama'>Bulgular OWASP'ın ajan risklerinden dördüyle doğrudan, ikisiyle kısmen eşleşiyor; NIST, ISO/IEC 27001
ve BDDK'nın bilgi sistemleri yönetmeliğiyle ilişkilendirildi (raporda Bölüm 6).</p></div></div></div>""")

st.html("""<div class='blok'><h2>Sınırlar</h2><ul style='margin:0;padding-left:1.2rem;line-height:1.6;max-width:96ch'>
<li>Veriler sentetik; gerçek bir bankanın sistemi test edilmedi. Bu, KVKK ve tekrarlanabilirlik için bilinçli bir tercih.</li>
<li>Ana model GPT-4o-mini; dil etkisi ikinci modelde tekrarlanmadı.</li>
<li>Ortam küçük: belge yollarında deneme sayısı az (27–54). Savunma mekanizmaları ölçülmedi.</li>
</ul></div>""")

st.html("""<div class='kapanis'>Türkçe arayüz bir koruma değil. Bankalar ajanlarını müşteriye açmadan önce Türkçe ve
kendi bankacılık senaryolarıyla test etmeli; bu test düzeneği bunun için hazır.</div>""")

st.html(gezinti(3))
