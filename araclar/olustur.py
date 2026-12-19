"""Siteyi üretir: her dil için ayrı sayfa (/tr/, /en/, ...), dil yönlendiren ana sayfa,
gizlilik sayfaları ve app-ads.txt.
Çalıştır:  python araclar/olustur.py
"""
import json, html, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from icerik import DILLER, ARAYUZ, OYUNLAR, ILETISIM

KOK = Path(__file__).resolve().parent.parent
ADMOB = "google.com, pub-1447754940386411, DIRECT, f08c47fec0942fa0"
e = html.escape

SVG_LOGO = """<svg viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#ffd27a"/><stop offset=".5" stop-color="#ff8fc8"/><stop offset="1" stop-color="#b79cff"/></linearGradient></defs>
<rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M16 6.5l2.3 6.2 6.2 2.3-6.2 2.3L16 23.5l-2.3-6.2-6.2-2.3 6.2-2.3z" fill="#1a1238"/>
<circle cx="23.5" cy="23.5" r="2" fill="#1a1238"/></svg>"""
SVG_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3.8v16.4c0 .8.9 1.3 1.6.9l14-8.2c.7-.4.7-1.4 0-1.8l-14-8.2C5.9 2.5 5 3 5 3.8z" fill="currentColor"/></svg>'
SVG_DUNYA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>'
SVG_SOL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
SVG_SAG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'


def sec(deger, dil):
    """{dil: x, '*': y} ya da tek değer → o dil için değer (yoksa en, yoksa ilk)."""
    if not isinstance(deger, dict):
        return deger
    for k in (dil, "*", "en"):
        if k in deger:
            return deger[k]
    return next(iter(deger.values()))


def play_url(paket, dil):
    return f"https://play.google.com/store/apps/details?id={paket}&hl={dil}"


def oyun_verisi(o, dil):
    m = sec(o["metin"], dil)
    a = f"../assets/{o['id']}/"
    v = {
        "id": o["id"], "ad": m["ad"], "kisa": m["kisa"], "giris": m["giris"], "oz": m["oz"],
        "ikon": a + "ikon.webp", "kapak": a + sec(o["kapak"], dil),
        "ekranlar": [a + x for x in sec(o["ekranlar"], dil)], "yatay": o.get("yatay", False),
        "play": play_url(o["play"], dil) if o["play"] else None,
        "yas": o["yas"], "dil_sayisi": o["dil_sayisi"], "renk": o["renk"],
        "gizlilik": (f"../gizlilik/{o['id']}-{dil if dil in GIZLILIK.get(o['id'], {}) else 'en'}.html"
                     if o.get("gizlilik") else None),
    }
    if o.get("video"):
        v["video"] = a + sec(o["video"], dil)
        v["poster"] = a + "video-kapak.webp"
        v["onizleme"] = a + "onizleme.mp4"
    v["karo"] = a + o["karo"] if o.get("karo") else v.get("poster", v["kapak"])
    return v


def rozet(o, t):
    return f'<span class="rozet canli">{e(t["canli"])}</span>' if o["play"] else f'<span class="rozet yakinda">{e(t["yakinda"])}</span>'


def kart(o, v, t):
    onz = f'<video muted loop playsinline preload="none" data-src="{v["onizleme"]}"></video>' if v.get("onizleme") else ""
    return f'''<button class="kart" data-oyun="{o["id"]}" aria-label="{e(v["ad"])}">
  <div class="resim"><img src="{v["kapak"]}" alt="" loading="lazy" decoding="async">{onz}{rozet(o, t)}</div>
  <div class="alt"><img src="{v["ikon"]}" alt="" loading="lazy"><div><h3>{e(v["ad"])}</h3><p>{e(v["kisa"])}</p></div></div>
</button>'''


def uyg_kart(o, v, t):
    cipler = "".join(f'<span class="cip">{s} {e(b)}</span>' for s, b, _ in v["oz"])
    teller = "".join(f'<div class="tel-k"><img src="{x}" alt="" loading="lazy" decoding="async"></div>' for x in v["ekranlar"][:3])
    return f'''<button class="uyg belir" data-oyun="{o["id"]}" aria-label="{e(v["ad"])}" style="--renk:{o["renk"]}">
  <div class="yazi">
    <div class="kimlik"><img src="{v["ikon"]}" alt="" loading="lazy"><div><h3>{e(v["ad"])}</h3>{rozet(o, t)}</div></div>
    <p>{e(v["kisa"])}</p>
    <div class="cipler">{cipler}</div>
  </div>
  <div class="teller">{teller}</div>
</button>'''


def dil_menusu(dil, yol=""):
    secili = ' aria-current="true"'
    oge = "".join(
        f'<li><a href="../{k}/{yol}" hreflang="{k}" lang="{k}" data-dil="{k}"{secili if k == dil else ""}>{ad}<span>{k}</span></a></li>'
        for k, ad in DILLER.items())
    return f'''<div class="dil"><button aria-haspopup="true" aria-expanded="false" aria-label="{e(ARAYUZ[dil]["dil"])}">{SVG_DUNYA}{dil.upper()}</button><ul>{oge}</ul></div>'''


def bas(dil, baslik, aciklama, yol="", alternatif=True):
    alternatif = "\n".join(f'<link rel="alternate" hreflang="{k}" href="../{k}/{yol}">' for k in DILLER) if alternatif else ""
    return f'''<!DOCTYPE html>
<html lang="{dil}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(baslik)}</title>
<meta name="description" content="{e(aciklama)}">
<meta name="theme-color" content="#120e2a">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<meta property="og:image" content="../assets/sihirli-firca/en/kapak.webp">
{alternatif}
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../stil.css">
</head>'''


def gokyuzu():
    return '<div class="gokyuzu" aria-hidden="true"><div class="yildizlar"></div></div>'


def menu(dil, t, ana=True):
    on = "" if ana else "index.html"
    return f'''<header class="menu"><div class="kap">
  <a class="logo" href="{on or '#'}">{SVG_LOGO}BCD Mobile</a>
  <nav><a href="{on}#oyunlar">{e(t["m_oyunlar"])}</a><a href="{on}#uygulamalar">{e(t["m_uygulamalar"])}</a><a href="{on}#iletisim">{e(t["m_iletisim"])}</a></nav>
  {dil_menusu(dil)}
</div></header>'''


def alt_bilgi(dil, t, veri):
    oyun = "".join(f'<li><a href="#oyun/{v["id"]}" data-oyun="{v["id"]}">{e(v["ad"])}</a></li>' for v in veri if v["tur"] == "oyun")
    giz = "".join(f'<li><a href="{v["gizlilik"]}">{e(t["gizlilik"])} – {e(v["ad"].split(":")[0])}</a></li>' for v in veri if v.get("gizlilik"))
    eposta = f'<p><a href="mailto:{ILETISIM}">{ILETISIM}</a></p>' if ILETISIM else ""
    return f'''<footer id="iletisim"><div class="kap">
  <div><a class="logo" href="#">{SVG_LOGO}BCD Mobile</a><p>{e(t["f_hakkinda"])}</p>{eposta}</div>
  <div><h4>{e(t["m_oyunlar"])}</h4><ul>{oyun}</ul></div>
  <div><h4>{e(t["f_yasal"])}</h4><ul>{giz}</ul></div>
  <div class="telif">© 2026 BCD Mobile. {e(t["telif"])}</div>
</div></footer>'''


def sayfa(dil):
    t = ARAYUZ[dil]
    veri = []
    for o in OYUNLAR:
        v = oyun_verisi(o, dil)
        v["tur"] = o["tur"]
        veri.append(v)
    oyunlar = [(o, v) for o, v in zip(OYUNLAR, veri) if o["tur"] == "oyun"]
    uyglar = [(o, v) for o, v in zip(OYUNLAR, veri) if o["tur"] == "uygulama"]
    one_o, one_v = oyunlar[0]
    yeni = f'<span class="yeni">{e(t["etiket_b"])}</span>'
    mozaik = "".join(
        f'<button class="karo k{i}" data-oyun="{v["id"]}" aria-label="{e(v["ad"])}"><img src="{v["karo"]}" alt="" decoding="async">'
        f'{yeni if o["play"] else ""}'
        f'<span class="ad"><img src="{v["ikon"]}" alt="">{e(v["ad"].split(":")[0])}</span></button>'
        for i, (o, v) in enumerate(oyunlar, 1))
    guven = "".join(f'<div><span class="simge">{s}</span><div><h3>{e(b)}</h3><p>{e(m)}</p></div></div>' for s, b, m in t["guven"])
    sayilar = (f'<div class="sayilar belir"><span><b>{len(oyunlar)}</b>{e(t["s_oyun"])}</span>'
               f'<span><b>{len(uyglar)}</b>{e(t["s_uyg"])}</span><span><b>{len(DILLER)}</b>{e(t["s_dil"])}</span></div>')
    metinler = {k: t[k] for k in ["canli", "yakinda", "yakinda_uzun", "indir", "video", "ekranlar", "ozellikler", "gizlilik", "kapat", "yas", "ucretsiz", "dil_sayisi"]}
    js_veri = json.dumps({"t": metinler, "oyunlar": veri}, ensure_ascii=False).replace("</", "<\\/")

    return f'''{bas(dil, t["baslik"], t["aciklama"])}
<body>
{gokyuzu()}
{menu(dil, t)}
<main>
<section class="acilis"><div class="kap">
  <div>
    <a class="etiket belir" href="#oyun/{one_v["id"]}" data-oyun="{one_v["id"]}"><b>{e(t["etiket_b"])}</b>{e(t["etiket"])}</a>
    <h1 class="belir">{e(t["h1_a"])}<br><span class="parlak">{e(t["h1_b"])}</span></h1>
    <p class="giris belir">{e(t["giris"])}</p>
    <div class="dugmeler belir">
      <a class="dugme ana" href="#oyunlar">{e(t["kesfet"])}</a>
      <a class="dugme ikinci" href="{one_v["play"]}" target="_blank" rel="noopener">{SVG_PLAY}{e(t["play"])}</a>
    </div>
    {sayilar}
  </div>
  <div class="mozaik belir">{mozaik}</div>
</div></section>

<section class="bolum" id="oyunlar">
  <div class="kap"><div class="bolum-bas belir">
    <div><p class="ust-yazi">{e(t["oyun_ust"])}</p><h2>{e(t["oyun_bas"])}</h2><p>{e(t["oyun_alt"])}</p></div>
    <div class="oklar"><button data-yon="-1" aria-label="←">{SVG_SOL}</button><button data-yon="1" aria-label="→">{SVG_SAG}</button></div>
  </div></div>
  <div class="serit-dis belir"><div class="serit">{"".join(kart(o, v, t) for o, v in oyunlar)}</div></div>
</section>

<section class="bolum" id="uygulamalar"><div class="kap">
  <div class="bolum-bas belir"><div><p class="ust-yazi">{e(t["uyg_ust"])}</p><h2>{e(t["uyg_bas"])}</h2><p>{e(t["uyg_alt"])}</p></div></div>
  <div class="uygulamalar">{"".join(uyg_kart(o, v, t) for o, v in uyglar)}</div>
</div></section>
<section class="bolum ince"><div class="kap">
  <div class="guven belir"><p class="ust-yazi">{e(t["guven_ust"])}</p>{guven}</div>
</div></section>
</main>
{alt_bilgi(dil, t, veri)}

<div class="perde" hidden></div>
<div class="pencere" role="dialog" aria-modal="true" aria-hidden="true" hidden>
  <button class="kapat" aria-label="{e(t["kapat"])}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
  <div class="kaydir"></div>
</div>
<script id="veri" type="application/json">{js_veri}</script>
<script src="../site.js" defer></script>
</body>
</html>
'''


GIZLILIK = {
    "sihirli-firca": {
        "tr": ("Gizlilik Politikası", "Son güncelleme: 19 Aralık 2026", [
            ("", "Bu gizlilik politikası, “Sihirli Fırça: Çiz ve Boya” adlı Android uygulaması için geçerlidir. Uygulama çocuklara yönelik bir boyama oyunudur ve Google Play Aileler politikasına uygun olarak hazırlanmıştır."),
            ("1. Topladığımız bilgiler", "Uygulama sizden veya çocuğunuzdan hiçbir kişisel bilgi istemez ve toplamaz. Ad, e-posta, telefon numarası, fotoğraf, konum, kişiler veya mikrofon gibi verilere erişilmez. Hesap oluşturma veya giriş yapma yoktur. Oyun ilerlemesi (bitirilen resimler, kazanılan yıldızlar, ayarlar) yalnızca cihazın kendi hafızasında saklanır; bize veya başka birine gönderilmez. Uygulama silindiğinde bu bilgiler de silinir."),
            ("2. Reklamlar (Google AdMob)", "Uygulama ücretsizdir ve Google AdMob aracılığıyla reklam gösterir. Reklamlar çocuklara yönelik olarak işaretlenmiştir (COPPA ve GDPR kapsamında “çocuklara yönelik işlem”), kişiselleştirilmemiştir ve yalnızca “Genel izleyici” (G) içerik derecesindeki reklamlarla sınırlıdır. Tam ekran reklamlar yalnızca bir resim bittikten sonraki doğal molalarda gösterilir; Hayvanlar bölümünde çizgi takibi sırasında ekranın altında küçük bir reklam alanı bulunabilir. Uygulama, cihazın reklam kimliğine erişmez. Reklamların gösterilebilmesi ve sahtekârlığın önlenebilmesi için Google AdMob IP adresi (yaklaşık konum), cihaz türü ve işletim sistemi, uygulama içi reklam etkileşimleri ve hata/tanılama bilgileri gibi teknik bilgiler toplayabilir. Bu bilgiler Google tarafından kendi gizlilik politikasına göre işlenir: https://policies.google.com/privacy"),
            ("3. Bilgilerin paylaşılması", "Hiçbir kişisel bilgiyi satmaz, kiralamaz veya üçüncü kişilerle paylaşmayız. Yukarıda belirtilen reklam bilgileri yalnızca reklam hizmeti sağlayıcısı Google ile, reklam gösterme amacıyla paylaşılır. Google AdMob'a giden veriler internet üzerinden şifreli (HTTPS) olarak aktarılır."),
            ("4. Çocukların gizliliği", "Uygulama 13 yaşından küçük çocuklar için tasarlanmıştır. Çocuklardan bilerek kişisel bilgi toplamayız. Bir çocuğun bize kişisel bilgi gönderdiğini düşünüyorsanız aşağıdaki adresten bize ulaşın; bilgiyi hemen sileriz."),
            ("5. Değişiklikler", "Bu politika güncellenirse yeni hali bu sayfada yayınlanır ve “Son güncelleme” tarihi değiştirilir."),
            ("6. İletişim", f"Sorularınız için: {ILETISIM}" if ILETISIM else "Sorularınız için uygulamanın Google Play sayfasındaki geliştirici e-posta adresinden bize ulaşabilirsiniz."),
        ]),
        "en": ("Privacy Policy", "Last updated: December 19, 2026", [
            ("", "This privacy policy applies to the Android app “Magic Brush: Draw & Color” (Sihirli Fırça). The app is a coloring game for children and is designed to comply with the Google Play Families Policy."),
            ("1. Information we collect", "The app does not ask for or collect any personal information from you or your child. It does not access the camera, microphone, contacts or location. There are no accounts or logins. Game progress is stored only on the device and is never sent to us; it is deleted when the app is uninstalled."),
            ("2. Ads (Google AdMob)", "The app is free and shows ads through Google AdMob. Ads are tagged as child-directed (COPPA / GDPR), are non-personalized and are limited to “General audience” (G) content. Full-screen ads appear only at natural breaks after a picture is finished; a small banner may be shown at the bottom of the screen while tracing lines in the Animals mode. The app does not access the device's advertising ID. To serve ads and prevent fraud, Google AdMob may collect technical data such as IP address (approximate location), device and OS type, ad interactions and diagnostics. Google processes this data under its own policy: https://policies.google.com/privacy"),
            ("3. Sharing", "We do not sell, rent or share personal information. The ad data above is shared only with Google, for the purpose of showing ads, and is encrypted in transit (HTTPS)."),
            ("4. Children's privacy", "The app is designed for children under 13. We do not knowingly collect personal information from children. If you believe a child has sent us personal information, contact us and we will delete it."),
            ("5. Changes", "If this policy changes, the new version will be published on this page with an updated date."),
            ("6. Contact", f"Questions: {ILETISIM}" if ILETISIM else "You can reach us via the developer email address on the app's Google Play page."),
        ]),
    },
}


def gizlilik_sayfasi(oyun_id, diller):
    """Bir ya da birden çok dilde gizlilik politikası; ilk dil sayfanın dili olur."""
    o = next(x for x in OYUNLAR if x["id"] == oyun_id)
    ilk = diller[0]
    parcalar = []
    for i, d in enumerate(diller):
        baslik, tarih, bolumler = GIZLILIK[oyun_id][d]
        ad = sec(o["metin"], d)["ad"]
        govde = "".join((f"<h2>{e(b)}</h2>" if b else "") + f"<p>{e(p)}</p>" for b, p in bolumler)
        ayrac = '<hr style="border:0;border-top:1px solid var(--kenar);margin:60px 0">' if i else ""
        parcalar.append(f'{ayrac}<section lang="{d}"><p class="ust-yazi">{e(ad)}</p><h1>{e(baslik)}</h1><p class="tarih">{e(tarih)}</p>{govde}</section>')
    baslik0 = GIZLILIK[oyun_id][ilk][0]
    ad0 = sec(o["metin"], ilk)["ad"]
    return f'''{bas(ilk, f"{baslik0} – {ad0}", baslik0, alternatif=False)}
<body>
{gokyuzu()}
<header class="menu"><div class="kap"><a class="logo" href="../{ilk}/">{SVG_LOGO}BCD Mobile</a></div></header>
<main class="belge"><div class="kap">
  {"".join(parcalar)}
  <p style="margin-top:40px"><a class="dugme ikinci" href="../{ilk}/">← {e(ARAYUZ[ilk]["geri"])}</a></p>
</div></main>
</body></html>
'''


YONLENDIR = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>BCD Mobile</title><meta name="theme-color" content="#120e2a">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<script>
(function () {
  var diller = %s, secim = null;
  try { secim = localStorage.getItem("dil"); } catch (e) {}
  if (diller.indexOf(secim) < 0) {
    var tercih = navigator.languages || [navigator.language || "en"];
    for (var i = 0; i < tercih.length && !secim; i++) {
      var k = String(tercih[i]).slice(0, 2).toLowerCase();
      if (diller.indexOf(k) >= 0) secim = k;
    }
  }
  location.replace((secim && diller.indexOf(secim) >= 0 ? secim : "en") + "/" + location.hash);
})();
</script></head>
<body style="background:#120e2a;color:#f7f3ff;font-family:system-ui;text-align:center;padding:40px">
<noscript>%s</noscript></body></html>
"""

FAVICON = SVG_LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"')


def yaz(yol, icerik):
    p = KOK / yol
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(icerik, encoding="utf-8", newline="\n")
    print("  ", yol)


if __name__ == "__main__":
    for d in DILLER:
        yaz(f"{d}/index.html", sayfa(d))
    for oid in GIZLILIK:
        yaz(f"gizlilik/{oid}.html", gizlilik_sayfasi(oid, list(GIZLILIK[oid])))   # Play Console'a bu adres
        for d in GIZLILIK[oid]:
            yaz(f"gizlilik/{oid}-{d}.html", gizlilik_sayfasi(oid, [d]))
    linkler = " · ".join(f'<a href="{k}/" style="color:#ffd27a">{ad}</a>' for k, ad in DILLER.items())
    yaz("index.html", YONLENDIR % (json.dumps(list(DILLER)), linkler))
    yaz("favicon.svg", FAVICON)
    yaz("app-ads.txt", ADMOB + "\n")
    yaz(".nojekyll", "")
