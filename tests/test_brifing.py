#!/usr/bin/env python3
"""Uçtan uca brifing testi — main() feed'den giden e-postaya kadar (ağsız)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from onizleme import ORNEKLER, brifing_uret  # noqa: E402
from ortak import Sayac  # noqa: E402

s = Sayac()
kontrol = s.kontrol

mail = brifing_uret()
h = mail["html_body"]
tablo = h[h.index("Zafiyetler"):h.index("<h3")]
hedefler = re.findall(r'href="#([^"]+)"', tablo)
kontrol("tablodaki her satır maildeki kendi haberine iner",
        len(set(hedefler)) == 4 and all(h.count(f'<a name="{x}"></a>') == 1 for x in hedefler), str(hedefler))
kontrol("NGINX satırı NGINX haberine iner",
        h.index(f'<a name="{hedefler[0]}"></a>') < h.index("<h3") < h.index("Fortigate SSL VPN&#x27;de", h.index("<h3")))
kontrol("konu satırı acil CVE sayısını söyler", "2 acil CVE" in mail["subject"], mail["subject"])
kontrol("CVSS 9.8'li ORTA haber, CVSS 8.8'li YÜKSEK haberden önce",
        h.index("NGINX HTTP/3 modülünde") < h.index("Fortigate SSL VPN&#x27;de"))
kontrol("analizi başarısız haberin kritik CVE'si kaybolmaz", "CVE-2026-3004" in tablo)
ek = h[h.index("Ek eşleşen haberler"):]
kontrol("analiz edilmeyen haberin CVE'si ve puanı kendi satırında", "CVE-2026-3004</a> (9.1)" in ek)
kontrol("listenin neden analiz edilmediği ve puan kaynağı yazar",
        "ayrıntılı analiz edilmedi" in ek and "CVE.org" in ek)
kontrol("ürünle ilgisiz haberin CVE'si tabloya girmez", "CVE-2026-3003" not in tablo)
kontrol("ilgisiz haber yine de ek listede", "toy robot" in h)
kontrol("tüm CVE'ler listede", all(f"CVE-2026-{n}" in h for n in (*range(3101, 3105), *range(3201, 3209))))
kontrol("şablon yer tutucusu kalmaz", not any(p in h for p in ("{date}", "{content}", "{preheader}")))

gorseller = re.findall(r'src="cid:placeholder_([a-z]+)', h)
kontrol("yedek görseller önem sırasıyla: Acil kırmızı, Yüksek kırmızı, Düşük yeşil",
        gorseller == ["high", "high", "low"], str(gorseller))

sakin = brifing_uret(ORNEKLER[:1])
kontrol("acil CVE yoksa konu normal", "acil" not in sakin["subject"].lower(), sakin["subject"])
bos = brifing_uret([])
kontrol("eşleşme yoksa 'tehdit yok' maili", "Tehdit Yok" in bos["subject"] and "{preheader}" not in bos["html_body"])

s.bitir()
