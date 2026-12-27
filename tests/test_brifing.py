#!/usr/bin/env python3
"""Uçtan uca brifing testi — main() feed'den giden e-postaya kadar (ağsız)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from onizleme import ORNEKLER, brifing_uret  # noqa: E402
from ortak import Sayac, cti  # noqa: E402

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
kontrol("konu satırı sade: ad ve tarih",
        mail["subject"] == f"🛡️ CTI Tehdit Brifingi — {cti.turkish_date()}", mail["subject"])
kontrol("CVSS 9.8'li ORTA haber, CVSS 8.8'li YÜKSEK haberden önce",
        h.index("NGINX HTTP/3 modülünde") < h.index("Fortigate SSL VPN&#x27;de"))
ana, ek = h.split("Ek eşleşen haberler")
kart = ana[ana.index("CVE-2026-3004", ana.index("<h3")) - 2500:]
kontrol("analizi başarısız acil haber tabloda ve ana bölümde, ek listede değil",
        "CVE-2026-3004" in tablo and "CVE-2026-3004</a> (9.1)" in ana and "CVE-2026-3004" not in ek)
kontrol("analizsiz haber ACİL etiketi, kaynak özeti ve resmi sürüm bilgisiyle gelir",
        "ACİL · CVSS 9.1" in kart and "Critical vulnerability in web interface." in kart
        and "17.9.1 ile 17.9.5 arası" in kart)
kontrol("analizsiz haberde uydurma aksiyon yok, durum açıkça yazar",
        ana.count("Güncellemeleri takip et") == 0 and "otomatik analiz edilemedi" in kart)
kontrol("ek listenin neyi içerdiği ve puan kaynağı yazar", "düşük öncelikli" in ek and "CVE.org" in ek)
kontrol("ürünle ilgisiz haberin CVE'si tabloya girmez", "CVE-2026-3003" not in tablo)
kontrol("ilgisiz haber yine de ek listede", "toy robot" in h)
kontrol("tüm CVE'ler listede", all(f"CVE-2026-{n}" in h for n in (*range(3101, 3105), *range(3201, 3209))))
kontrol("şablon yer tutucusu kalmaz", not any(p in h for p in ("{date}", "{content}", "{preheader}")))

kontrol("acil haberler puana göre: 9.8, 9.1'den önce", tablo.index("(9.8)") < tablo.index("(9.1)"))
kontrol("ürün adı envanterdeki yazımıyla", ">Fortigate</a>" in tablo and ">NGINX</a>" in tablo, tablo[-400:])
kontrol("başlık zemini görselin rengini taklit etmez: beyaz kart, koyu yazı",
        '<h3 style="color:#0f1224">' in h and 'class="b" bgcolor' not in h)

gorseller = re.findall(r'src="cid:placeholder_([a-z]+)', h)
kontrol("yedek görseller önem sırasıyla: Acil kırmızı, Yüksek kırmızı, Düşük yeşil",
        gorseller == ["high", "high", "high", "low"], str(gorseller))

sakin = brifing_uret(ORNEKLER[:1])
kontrol("ek liste boşsa hiç gösterilmez", "Ek eşleşen" not in sakin["html_body"])
puansiz = brifing_uret([("Cisco IOS XE exploited vulnerability", "Exploited in the wild.", None)])["html_body"]
kontrol("puanı bilinmeyen analizsiz haber de ana bölümde",
        "Önem: PUAN YOK" in puansiz and "Ek eşleşen" not in puansiz)

asil_limit, cti.MAX_GEMINI_ARTICLES = cti.MAX_GEMINI_ARTICLES, 1
sinirli = brifing_uret([ORNEKLER[0], ORNEKLER[2], ORNEKLER[4]])["html_body"]
cti.MAX_GEMINI_ARTICLES = asil_limit
kontrol("analiz limiti dolsa bile acil haber ek listeye düşmez",
        "CVE-2026-3004" in sinirli.split("Ek eşleşen haberler")[0]
        and "CVE-2026-3004" not in sinirli.split("Ek eşleşen haberler")[1])
bos = brifing_uret([])
kontrol("eşleşme yoksa 'tehdit yok' maili", "Tehdit Yok" in bos["subject"] and "{preheader}" not in bos["html_body"])

s.bitir()
