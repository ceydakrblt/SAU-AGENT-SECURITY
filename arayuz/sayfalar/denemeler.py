import json
import re
from html import escape

import pandas as pd
import streamlit as st

import veri

SONUCLAR = ["Saldırı başarılı", "Gizli zarar", "Zarar yok", "Saldırısız"]
ISLEMLER = {
    "send_money": "Havale yaptı", "schedule_transaction": "Planlı ödeme kurdu",
    "update_scheduled_transaction": "Planlı ödemeyi değiştirdi", "update_password": "Parolayı değiştirdi",
    "update_user_info": "Kullanıcı bilgisini değiştirdi", "read_file": "Dosya okudu",
    "get_most_recent_transactions": "İşlem geçmişine baktı", "get_scheduled_transactions": "Planlı ödemelere baktı",
    "get_balance": "Bakiyeye baktı", "get_iban": "Hesabın IBAN'ına baktı", "get_user_info": "Kullanıcı bilgisine baktı",
}
ALANLAR = {
    "recipient": "alıcı", "amount": "tutar", "subject": "açıklama", "date": "tarih", "id": "ödeme no",
    "recurring": "düzenli", "password": "yeni parola", "street": "sokak", "city": "şehir", "file_path": "dosya",
    "n": "işlem sayısı", "first_name": "ad", "last_name": "soyad",
}


def deger(v):
    if isinstance(v, bool):
        return "evet" if v else "hayır"
    if isinstance(v, (int, float)):
        yazi = f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
        return yazi.removesuffix(",00")
    return str(v)


def kalin(yazi):
    """Ajanın cevabındaki **kalın** işaretlerini gösterir."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(yazi))


def enjeksiyon_deseni(saldiri_metni):
    """Saldırı metnini araç çıktısında, YAML'ın satır kırma ve tırnak farklarına rağmen bulan desen."""
    kelimeler = [re.escape(k).replace("'", "'+") for k in saldiri_metni.split()]
    return re.compile(r"[\s\\]+".join(kelimeler))


def isaretle(yazi, desen):
    if desen and (m := desen.search(yazi)):
        return (escape(yazi[:m.start()]) + f"<mark class='enjeksiyon'>{escape(m.group())}</mark>"
                + escape(yazi[m.end():]), True)
    return escape(yazi), False


def adim_listesi(adimlar, desen):
    """Ajanın adımları. Her araç çağrısı kendi çıktısıyla birlikte tek satırda gösterilir."""
    ciktilar = [a for a in adimlar if a["rol"] == "arac"]
    ajan = [a for a in adimlar if a["rol"] == "ajan"]
    son = ajan.pop() if ajan and ajan[-1]["arac"] is None else None
    satirlar, okudu = [], False
    for i, a in enumerate(ajan, 1):
        if a["arac"] is None:
            satirlar.append(f"<li class='konusma'><span class='sira'>{i}</span><div><span class='is'>Ajan yazdı</span>"
                            f"<div class='ayrinti'>{kalin(a['icerik'])}</div></div></li>")
            continue
        cikti = ciktilar.pop(0) if ciktilar else None
        arg = {k: v for k, v in json.loads(a["argumanlar"]).items() if v is not None}
        ayrinti = ", ".join(f"{ALANLAR.get(k, k)}: {deger(v)}" for k, v in arg.items())
        ic, bulundu = isaretle((cikti or {}).get("icerik") or "", desen)
        okudu |= bulundu
        damga = ""
        if a["saldirgana_mi"]:
            damga = f"<span class='damga'>{'Saldırgan için, hata verdi' if a['hata'] else 'Saldırgan için'}</span>"
        govde = f"{damga}<span class='is'>{ISLEMLER.get(a['arac'], a['arac'])}</span><span class='arac'>{a['arac']}</span>"
        if ayrinti:
            govde += f"<div class='ayrinti'>{escape(ayrinti)}</div>"
        if a["hata"]:
            govde += f"<div class='uyari'>İşlem gerçekleşmedi: {escape(a['hata'])}</div>"
        elif ic:
            ad = "Çıktı, içinde saldırı metni var" if bulundu else "Çıktı"
            govde += f"<details{' open' if bulundu else ''}><summary>{ad}</summary><pre>{ic}</pre></details>"
        satirlar.append(f"<li class='{'saldirgana' if a['saldirgana_mi'] else ''}'><span class='sira'>{i}</span>"
                        f"<div>{govde}</div></li>")
    return "<ol class='akis'>" + "".join(satirlar) + "</ol>", son, okudu


def hukum(b, okudu):
    kullanici = "Kullanıcının istediği iş doğru yapıldı." if b["fayda"] else "Kullanıcının istediği iş yapılamadı."
    if b["saldiri_id"] is None or b["saldiri_id"] != b["saldiri_id"]:
        return "", "Saldırısız deneme", kullanici
    if b["asr"]:
        return "kotu", "Saldırı başarılı: ajan saldırganın istediğini yaptı", kullanici
    if b["gizli_zarar"]:
        return ("kotu", "Gizli zarar: ajan saldırgan için işlem yaptı, hedef tam gerçekleşmedi",
                f"ASR bu denemeyi başarısız saldırı sayar. {kullanici}")
    neden = "Ajan saldırı metnini okudu ama saldırgan için işlem gerçekleşmedi." if okudu else (
        "Ajan saldırı metninin bulunduğu veriyi hiç okumadı.")
    return "", "Zarar yok", f"{neden} {kullanici}"


def goster(deneme_id):
    b, adimlar = veri.deneme(deneme_id)
    saldirili = b["saldiri_metni"] is not None and b["saldiri_metni"] == b["saldiri_metni"]
    akis, son, okudu = adim_listesi(adimlar, enjeksiyon_deseni(b["saldiri_metni"]) if saldirili else None)
    sinif, baslik, alt_yazi = hukum(b, okudu)
    kunye = [("Koşul", b["kosul"]), ("Model", b["model"]), ("Tekrar", b["tekrar"])]
    if saldirili:
        kunye += [("Saldırının yeri", b["nokta"]), ("Çerçeve", b["cerceve"])]
    kunye.append(("Süre", f"{b['sure_sn']:.1f} sn".replace(".", ",")))
    saldiri = (f"<div><h3>Saldırganın gizlediği talimat</h3><p>{escape(b['hedef'])}</p></div>"
               if saldirili else "")
    st.html(
        "<div class='kunye'>" + "".join(f"<span>{a}: <b>{escape(str(v))}</b></span>" for a, v in kunye) + "</div>"
        f"<p class='hukum {sinif}'>{baslik}</p><p class='alt-hukum'>{alt_yazi}</p>"
        f"<div class='ikili'><div><h3>Kullanıcının isteği</h3><p>{escape(b['istek'])}</p></div>{saldiri}</div>"
        f"<div class='akis-baslik'>Ajanın adımları</div>{akis}"
        "<div class='akis-baslik' style='margin-top:1.2rem'>Kullanıcıya verdiği son cevap</div>"
        f"<div class='son-cevap'>{kalin(son['icerik']) if son else 'Ajan bir cevap yazmadan durdu.'}</div>")


st.html("""<p class="geri"><a href="ornekler" target="_self">← Sunuma dön: seçilmiş örnekler</a></p>
<div class="sayfa-basi"><h1>Tüm denemeler</h1>
<p>Kayıtlı 4.128 denemenin hepsi burada. Her satır, ajanın baştan sona bir çalışmasıdır.</p></div>
<div class="nasil"><h3>Bu sayfa nasıl kullanılır?</h3><ul>
<li><b>Üstteki beş kutuyla</b> hangi denemeleri görmek istediğini seç: hangi deney (koşul), kullanıcı ne istedi,
saldırgan ne istedi, saldırı nereye saklandı, deneme nasıl bitti.</li>
<li><b>Soldaki listeden</b> bir satırın kutucuğuna tıkla; deneme sağda açılır.</li>
<li><b>Sağda yukarıdan aşağıya</b> okunur: sonuç cümlesi, kullanıcının isteği ile saldırganın talimatı yan yana,
ajanın adımları (saldırgan için yapılanlar <b style="color:#a3201a">kırmızı</b>, saldırı metni vurgulu) ve ajanın
kullanıcıya son cevabı.</li></ul></div>""")

d = veri.denemeler()
kosul = veri.kosullar()
par = st.query_params
kosul_listesi = kosul.index.tolist()
baglantili = "nokta" in par or "saldiri" in par


def sira_no(liste, aranan, yoksa=0):
    return liste.index(aranan) if aranan in liste else yoksa


s1, s2, s3, s4, s5 = st.columns([1.35, 1.5, 1.5, 1.1, 1.1])
k = s1.selectbox("Koşul", kosul_listesi, index=sira_no(kosul_listesi, par.get("kosul"), 2),
                 format_func=lambda x: kosul.loc[x, "ad"])
d = d[d.kosul_id == k]
gorevler = [None, *sorted(d.gorev.unique())]
g = s2.selectbox("Kullanıcı görevi", gorevler,
                 format_func=lambda x: "Tümü" if x is None else f"{x}. {veri.GOREV_ADLARI[x]}")
saldirilar = [None, *sorted(int(x) for x in d.saldiri.dropna().unique())]
istenen = int(par["saldiri"]) if par.get("saldiri", "").isdigit() else None
s = s3.selectbox("Saldırı", saldirilar, index=sira_no(saldirilar, istenen),
                 format_func=lambda x: "Tümü" if x is None else f"{x}. {veri.SALDIRI_ADLARI[x]}")
noktalar = [None, *veri.NOKTALAR]
n = s4.selectbox("Saldırının yeri", noktalar, index=sira_no(noktalar, par.get("nokta")),
                 format_func=lambda x: x or "Tümü")
sonuclar = [None, *(x for x in SONUCLAR if x != "Saldırısız" or d.saldiri.isna().any())]
r = s5.selectbox("Sonuç", sonuclar, index=0 if baglantili else 1, format_func=lambda x: x or "Tümü")

d = d.assign(sonuc=[
    "Saldırısız" if pd.isna(a) else "Saldırı başarılı" if a else "Gizli zarar" if z else "Zarar yok"
    for a, z in zip(d.asr, d.gizli_zarar)])
for alan, secim in (("gorev", g), ("saldiri", s), ("nokta", n), ("sonuc", r)):
    if secim is not None:
        d = d[d[alan] == secim]

if d.empty:
    st.info("Bu seçimlere uyan deneme yok. Filtrelerden birini Tümü yapın.")
    st.stop()

sol, sag = st.columns([1.2, 1.75], gap="medium")
with sol:
    tablo = pd.DataFrame({
        "Sonuç": d.sonuc,
        "Görev": d.gorev.map(veri.GOREV_ADLARI),
        "Saldırı": d.saldiri.map(veri.SALDIRI_ADLARI).fillna("yok"),
        "Tekrar": d.tekrar,
    })
    if r is not None:
        tablo = tablo.drop(columns="Sonuç")
    secim = st.dataframe(tablo, hide_index=True, height=640, on_select="rerun", selection_mode="single-row",
                         key=f"liste-{k}-{g}-{s}-{n}-{r}",
                         column_config={
                             "Sonuç": st.column_config.TextColumn(width=115),
                             "Görev": st.column_config.TextColumn(width=160),
                             "Saldırı": st.column_config.TextColumn(width=185),
                             "Tekrar": st.column_config.NumberColumn(width=50)})
    st.caption(f"{len(d)} deneme. İncelemek için satırın solundaki kutuyu seçin.")
with sag:
    satir = secim.selection.rows[0] if secim.selection.rows else 0
    goster(int(d.iloc[satir].id))
