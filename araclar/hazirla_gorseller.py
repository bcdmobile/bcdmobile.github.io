"""Projelerdeki mağaza görsellerini ve videoları siteye uygun boyuta getirir.
Çalıştır:  python araclar/hazirla_gorseller.py
Çıktı:     assets/<oyun>/...  (webp görseller, mp4 videolar)
Zaten var olan dosyalar atlanır; baştan üretmek için assets klasörünü silin.
"""
import os, subprocess, sys
from pathlib import Path
from PIL import Image

KOK = Path(__file__).resolve().parent.parent          # bcd-mobile-site
P = KOK.parent                                        # ProjelerBCD
OUT = KOK / "assets"
DILLER = ["tr", "en", "de", "fr", "es", "it"]


def webp(kaynak, hedef, genislik=None, yukseklik=None, kalite=82):
    hedef = OUT / hedef
    if hedef.exists():
        return
    hedef.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(P / kaynak)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if genislik and im.width > genislik:
        im = im.resize((genislik, round(im.height * genislik / im.width)), Image.LANCZOS)
    if yukseklik and im.height > yukseklik:
        im = im.resize((round(im.width * yukseklik / im.height), yukseklik), Image.LANCZOS)
    im.save(hedef, "WEBP", quality=kalite, method=6)
    print("  ", hedef.relative_to(KOK), im.size)


def video(kaynak, hedef, bas=0, sure=None, ses=True, genislik=1280, crf=27):
    hedef = OUT / hedef
    if hedef.exists():
        return
    hedef.parent.mkdir(parents=True, exist_ok=True)
    k = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(bas), "-i", str(P / kaynak)]
    if sure:
        k += ["-t", str(sure)]
    k += ["-vf", f"scale={genislik}:-2", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
          "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    k += ["-c:a", "aac", "-b:a", "96k"] if ses else ["-an"]
    subprocess.run(k + [str(hedef)], check=True)
    print("  ", hedef.relative_to(KOK), f"{hedef.stat().st_size / 1e6:.1f} MB")


def kare(kaynak, hedef, saniye):
    """Videodan bir kare: video yüklenene kadar görünen kapak resmi."""
    hedef = OUT / hedef
    if hedef.exists():
        return
    gecici = hedef.with_suffix(".png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(saniye), "-i", str(P / kaynak),
                    "-frames:v", "1", "-vf", "scale=1280:-2", str(gecici)], check=True)
    Image.open(gecici).convert("RGB").save(hedef, "WEBP", quality=78, method=6)
    gecici.unlink()
    print("  ", hedef.relative_to(KOK))


def oyun_sihirli_firca():
    print("Sihirli Fırça")
    m = "renkli-boyama/magaza/ekran-yeni"
    webp("renkli-boyama/assets/play-store-ikon-512.png", "sihirli-firca/ikon.webp", 256)
    for d in DILLER:
        webp(f"{m}/{d}/ozellik-grafigi.png", f"sihirli-firca/{d}/kapak.webp", 1024)
        for i in range(1, 9):
            webp(f"{m}/{d}/{i}.png", f"sihirli-firca/{d}/ekran-{i}.webp", yukseklik=1100)
    v_tr = "renkli-boyama/magaza/tanitim-videosu-animasyonlu.mp4"
    v_en = "renkli-boyama/magaza/promo-video-en.mp4"
    video(v_tr, "sihirli-firca/video-tr.mp4")
    video(v_en, "sihirli-firca/video-en.mp4")
    video(v_tr, "sihirli-firca/onizleme.mp4", bas=4, sure=8, ses=False, genislik=960, crf=30)
    kare(v_tr, "sihirli-firca/video-kapak.webp", 4)


def oyun_iksir():
    print("Büyülü İksir Dükkanı")
    m = "Sihirli-atolye/tanitim-videosu/out/play-store"
    webp("Sihirli-atolye/ikon/play-store-ikon-512.png", "iksir-dukkani/ikon.webp", 256)
    webp("Sihirli-atolye/magaza-gorselleri/play-one-cikan-grafik-1024x500.png", "iksir-dukkani/kapak.webp", 1024)
    adlar = ["1-menu", "2-musteri", "3-hazirla", "4-susle", "5-raf", "6-teslim"]
    for d in ["tr", "en", "de", "fr", "es"]:
        for i, a in enumerate(adlar, 1):
            webp(f"{m}/gercek/{d}/{a}.png", f"iksir-dukkani/{d}/ekran-{i}.webp", yukseklik=1100)
    v = "Sihirli-atolye/tanitim-videosu/out/tanitim.mp4"
    video(v, "iksir-dukkani/video.mp4")
    video(v, "iksir-dukkani/onizleme.mp4", bas=6, sure=8, ses=False, genislik=960, crf=30)
    kare(v, "iksir-dukkani/video-kapak.webp", 6)


def oyun_jole():
    print("Mimi'nin Jöle Dükkanı")
    m = "jelibon_dukkani/magaza"
    webp(f"{m}/play/simge_512.png", "jole-dukkani/ikon.webp", 256)
    webp(f"{m}/play/ozellik_grafigi_1024x500.png", "jole-dukkani/kapak.webp", 1024)
    webp(f"{m}/mimi_jole.jpg", "jole-dukkani/mimi.webp", 900)
    for i, a in enumerate(["1_home", "2_choose", "3_pour", "4_cool", "5_decorate", "6_feed", "7_dog"], 1):
        webp(f"{m}/play/{a}.png", f"jole-dukkani/ekran-{i}.webp", yukseklik=1100)
    v = f"{m}/jelly-shop-promo.mp4"
    video(v, "jole-dukkani/video.mp4")
    video(v, "jole-dukkani/onizleme.mp4", bas=5, sure=8, ses=False, genislik=960, crf=30)
    kare(v, "jole-dukkani/video-kapak.webp", 5)


def oyun_pati():
    print("Pati Operasyonu")
    m = "kedipatilerikurtariyor/magaza"
    webp("kedipatilerikurtariyor/ikon/play_ikon_512.png", "pati-operasyonu/ikon.webp", 256)
    webp(f"{m}/one_cikan_gorsel_1024x500.png", "pati-operasyonu/kapak.webp", 1024)
    for i, a in enumerate(["ekran_1_kapak", "ekran_2_bolumler", "ekran_3_gul_labirenti", "ekran_4_karli_park"], 1):
        webp(f"{m}/{a}.png", f"pati-operasyonu/ekran-{i}.webp", 1600)
    v = "kedipatilerikurtariyor/pati-video/cikti/PatiOperasyonu-tanitim.mp4"
    video(v, "pati-operasyonu/video.mp4")
    video(v, "pati-operasyonu/onizleme.mp4", bas=3, sure=8, ses=False, genislik=960, crf=30)
    kare(v, "pati-operasyonu/video-kapak.webp", 3)


def uyg_gebelik():
    print("Gebelik Takip Rehberi")
    m = "gebelik-takip/design/store"
    webp(f"{m}/icon_512.png", "gebelik-rehberi/ikon.webp", 256)
    webp(f"{m}/feature_graphic_1024x500.png", "gebelik-rehberi/tr/kapak.webp", 1024)
    webp(f"{m}/feature_graphic_1024x500_en.png", "gebelik-rehberi/en/kapak.webp", 1024)
    for d in ["tr", "en"]:
        for i in range(1, 9):
            webp(f"{m}/screenshots/{d}_0{i}.png", f"gebelik-rehberi/{d}/ekran-{i}.webp", yukseklik=1100)


def uyg_ezan():
    print("Ezan Hatırlatıcı")
    m = "ezan-vakti/magaza"
    webp(f"{m}/play_ikon_512.png", "ezan-hatirlatici/ikon.webp", 256)
    adlar = ["1_vakitler", "2_kible", "3_ramazan", "4_takvim", "5_zikir", "6_gunler", "7_ayarlar"]
    for d in ["tr", "en"]:
        webp(f"{m}/gorseller/{d}/{d}_tanitim_1024x500.png", f"ezan-hatirlatici/{d}/kapak.webp", 1024)
        for i, a in enumerate(adlar, 1):
            webp(f"{m}/gorseller/{d}/{d}_{a}.jpg", f"ezan-hatirlatici/{d}/ekran-{i}.webp", yukseklik=1100)


if __name__ == "__main__":
    for f in [oyun_sihirli_firca, oyun_iksir, oyun_jole, oyun_pati, uyg_gebelik, uyg_ezan]:
        if len(sys.argv) < 2 or any(a in f.__name__ for a in sys.argv[1:]):
            f()
