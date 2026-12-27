#!/usr/bin/env python3
"""Haber bloğu görünüm testleri — tarih biçimi ve yedek görsel boyutu. Ağsız."""
import sys
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from PIL import ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import Sayac, cti  # noqa: E402

s = Sayac()
kontrol = s.kontrol


def blok(**alanlar):
    return cti.render_briefing_block({"title": "x", "link": "https://ornek.test", **alanlar}, {}, None)


kontrol("tarih Türkçe ve Türkiye saatiyle yazılır",
        "26 Aralık 2026, 17:01<" in blok(pubDate="Sat, 26 Dec 2026 15:01:26 +0100"))
kontrol("gece yarısını aşan saatte gün de değişir",
        "1 Ocak 2027, 01:30<" in blok(pubDate="Thu, 31 Dec 2026 22:30:00 GMT"))
kontrol("saati olmayan tarihe saat uydurulmaz", "26 Aralık 2026<" in blok(pubDate="2026-12-26"))
kontrol("okunamayan tarih olduğu gibi kalır", "dün &lt;akşam&gt;" in blok(pubDate="dün <akşam>"))

eslesen = cti.match_articles([{
    "title": "Fortigate RCE CVE-2026-1", "description": "rce", "link": "l",
    "pubDate": "26. Dezember 2026 15:01", "parsed_date": datetime(2026, 12, 26, 14, 1, tzinfo=timezone.utc)}])
kontrol("kaynağa özgü biçimde feedparser'ın tarihi kullanılır", "26 Aralık 2026, 17:01<" in blok(**eslesen[0]))

BOYUT = (1280, 400)


def simge_kutusu(img):
    """Parlak simgenin (sol, üst, sağ, alt) kutusu; ince çizgi ve noktalar sayılmaz."""
    maske = cti.Image.eval(img.convert("HSV").getchannel("V"), lambda v: 255 if v > 150 else 0)
    maske = maske.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))
    return maske.getbbox()


kutular = {}
for severite in ("YÜKSEK", "ORTA", "DÜŞÜK"):
    for varyant in (0, 1):
        _, veri = cti.get_placeholder_image(severite, varyant)
        img = cti.Image.open(BytesIO(veri))
        ad = f"{severite} {varyant + 1}"
        kontrol(f"yedek görsel ortak boyutta: {ad}", img.size == BOYUT, str(img.size))
        kutular[ad] = simge_kutusu(img)
for ad, (sol, ust, sag, alt) in kutular.items():
    kontrol(f"simge ortalı ve aynı yükseklikte: {ad}",
            abs((sol + sag) / 2 - 640) <= 12 and abs((ust + alt) / 2 - 200) <= 12 and abs(alt - ust - 240) <= 16,
            str((sol, ust, sag, alt)))


def haber_gorseli(genislik, yukseklik, mod="RGB", logo=False):
    """`logo`: beyaz zeminde ortada mavi kare. Değilse sol kenarı kırmızı, sağ kenarı mavi bir haber görselini process_image'dan geçir."""
    img = cti.Image.new(mod, (genislik, yukseklik), "white")
    kenar = max(genislik // 8, 1)
    if logo:
        img.paste("blue", (genislik // 3, yukseklik // 3, genislik * 2 // 3, yukseklik * 2 // 3))
    else:
        img.paste("red", (0, 0, kenar, yukseklik))
        img.paste("blue", (genislik - kenar, 0, genislik, yukseklik))
    out = BytesIO()
    img.save(out, "PNG")
    asil = cti._guvenli_indir
    cti._guvenli_indir = lambda *a: (SimpleNamespace(headers={}), out.getvalue())
    try:
        return cti.Image.open(BytesIO(cti.process_image(f"https://ornek.test/{genislik}x{yukseklik}{mod}{logo}", "")))
    finally:
        cti._guvenli_indir = asil


for g, y, mod in ((1200, 630, "RGB"), (400, 1200, "RGB"), (3000, 200, "RGB"), (120, 80, "RGBA")):
    img = haber_gorseli(g, y, mod)
    orta = [img.getpixel((x, img.height // 2)) for x in range(img.width)]
    kontrol(f"haber görseli ortak boyutta: {g}x{y}", img.size == BOYUT, str(img.size))
    kontrol(f"haber görseli kırpılmaz: {g}x{y}",
            any(r > 200 and gr < 60 and b < 60 for r, gr, b in orta)
            and any(b > 200 and r < 60 and gr < 60 for r, gr, b in orta))

kose = haber_gorseli(400, 400, logo=True).getpixel((5, 5))
kontrol("düz zeminli logonun yanı kendi rengiyle dolar", min(kose) > 245, str(kose))
kose = haber_gorseli(400, 400).getpixel((5, 5))
kontrol("kenarları farklı renkte fotoğrafın yanı lacivert kalır", max(kose) < 50, str(kose))

s.bitir()
