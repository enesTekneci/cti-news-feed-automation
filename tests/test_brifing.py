#!/usr/bin/env python3
"""Uçtan uca brifing testi — main() feed'den giden e-postaya kadar (ağsız)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from onizleme import ORNEKLER, brifing_uret  # noqa: E402
from ortak import Sayac  # noqa: E402

s = Sayac()
kontrol = s.kontrol

mail = brifing_uret()
h = mail["html_body"]
acil = h[h.index("ACİL: Önce"):h.index("Diğer CVE")]
kontrol("konu satırı acil CVE sayısını söyler", "2 acil CVE" in mail["subject"], mail["subject"])
kontrol("ACİL paneli haberlerden önce", h.index("ACİL: Önce") < h.index("Fortigate SSL VPN&#x27;de"))
kontrol("CVSS 9.8'li ORTA haber, CVSS 8.8'li YÜKSEK haberden önce",
        h.index("<h3", h.index("Diğer CVE")) < h.index("ACİL · CVSS 9.8") + 200
        and h.rindex("NGINX HTTP/3 modülünde") < h.rindex("Fortigate SSL VPN&#x27;de"))
kontrol("analizi başarısız haberin kritik CVE'si kaybolmaz", "CVE-2026-3004" in acil)
kontrol("ürünle ilgisiz haberin CVE'si acil uyarı üretmez", "CVE-2026-3003" not in acil)
kontrol("ilgisiz haber yine de ek listede", "toy robot" in h)
kontrol("tüm CVE'ler listede", all(f"CVE-2026-{n}" in h for n in (*range(3101, 3105), *range(3201, 3209))))
kontrol("şablon yer tutucusu kalmaz", not any(p in h for p in ("{date}", "{content}", "{preheader}")))

sakin = brifing_uret(ORNEKLER[:1])
kontrol("acil CVE yoksa konu normal", "acil" not in sakin["subject"].lower(), sakin["subject"])
bos = brifing_uret([])
kontrol("eşleşme yoksa 'tehdit yok' maili", "Tehdit Yok" in bos["subject"] and "{preheader}" not in bos["html_body"])

s.bitir()
